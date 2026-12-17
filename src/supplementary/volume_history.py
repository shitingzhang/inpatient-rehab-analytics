"""Trace large changes in Medicare stays across paired Model A facilities."""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from src._infra.model_publication import digest
from src._infra.results import followup, load_inputs, load_outcome_sample
from src.cohort import ADJUST, EXPOSURES, MODEL_A, OUTCOMES, imp_terms, minute_exposures
from src.supplementary.period_check import ARCHIVE, PAC, check_pairs, earlier_cohort, gains, shared_ids

PRE = Path("data/raw/pac21.csv")
MID = Path("data/raw/pac23.csv")
GENERAL = Path("data/raw/irf_general_information.csv")
FILES = ["volume_history.csv", "volume_mix.csv", "volume_baseline.csv", "volume_timing.csv"]
FIGURE = "volume_history.png"


def certification(source):
    d = pd.read_csv(source, dtype=str).set_index("CMS Certification Number (CCN)")
    if not d.index.is_unique:
        raise ValueError("Duplicate certification number")
    return pd.to_datetime(d["Certification Date"], format="%m/%d/%Y")


def annual(path, year, expected):
    if digest(path) != expected:
        raise ValueError(f"Check the FY {year} CMS download")
    raw = pd.read_csv(path, dtype=str)
    d = raw.loc[raw.SMRY_CTGRY.eq("PROVIDER")].set_index("PRVDR_ID")
    if not d.index.is_unique or not (d.YEAR.eq(str(year)) & d.YEAR_TYPE.eq("FY") & d.SRVC_CTGRY.eq("IRF")).all():
        raise ValueError("Unexpected provider keys, utilization period or setting")
    result = pd.DataFrame({"stays": pd.to_numeric(d.TOT_EPSD_STAY_CNT), "state": d.STATE})
    if year == 2023:
        result["risk"] = pd.to_numeric(d.BENE_AVG_RISK_SCRE.replace("*", np.nan))
        result["share"] = minute_exposures(raw).group10 * 10
    return result


def paired_summary(x, y):
    delta = (y - x).dropna()
    return dict(n=len(delta), median_22=x.loc[delta.index].median(), median_24=y.loc[delta.index].median(),
                median_change=delta.median(), median_abs_change=delta.abs().median(),
                increased=int((delta > 0).sum()), decreased=int((delta < 0).sum()))


def volume_change(a, b):
    """Split the paired change in log stays into patient count and stays per patient."""
    people = a.bene_dstnct_cnt
    later = b.bene_dstnct_cnt
    if not (people.gt(0) & later.gt(0)).all():
        raise ValueError("Expected positive beneficiary counts in both years")
    freq = a.tot_epsd_stay_cnt / people
    later_freq = b.tot_epsd_stay_cnt / later
    return dict(people22=people.median(), people24=later.median(),
                people_increased=int(later.gt(people).sum()), people_decreased=int(later.lt(people).sum()),
                stays_per_person22=freq.median(), stays_per_person24=later_freq.median(),
                people_factor=np.exp(np.log(later / people).mean()),
                frequency_factor=np.exp(np.log(later_freq / freq).mean()),
                stay_factor=np.exp(np.log(b.tot_epsd_stay_cnt / a.tot_epsd_stay_cnt).mean()))


def facility_history(early, late):
    """Align stay counts and certification dates by facility before selecting groups."""
    with ZipFile(ARCHIVE) as archive:
        with archive.open("Inpatient_Rehabilitation_Facility-General_Information_Sep2024.csv") as f:
            old = early.ccn_source.map(certification(f))
    new = early.ccn_source.map(certification(GENERAL))
    same = old.eq(new)
    archived = old.between("2021-10-01", "2022-09-30")
    confirmed = same & archived
    prior = same & old.lt("2021-10-01")
    stays22 = early.tot_epsd_stay_cnt
    stays24 = late.tot_epsd_stay_cnt
    before = annual(PRE, 2021, "4e80df42bddae31aecc20e990dfab9dc3b5cb17c8b372812e800e40c2312cc68")
    middle = annual(MID, 2023, "0524e65fab86026b1eac2110f7f5d9be2b8d82ae9c86c24a0217222d1185e421")
    before, middle = before.reindex(early.index), middle.reindex(early.index)
    for frame in (before, middle):
        if (frame.state.notna() & frame.state.ne(early.state)).any():
            raise ValueError("Provider state changed across years")
    stays23 = middle.stays
    if stays23.isna().any() or not stays23.gt(0).all():
        raise ValueError("Expected FY 2023 stays for every matched facility")
    ratio = stays24 / stays22
    big = ~ratio.between(0.5, 2)
    if big.sum() != 30 or len(early) != 748:
        raise ValueError("Recheck paired cohort before interpreting the 30 facilities")
    return pd.DataFrame({
        "certified": old, "archived": archived, "confirmed": confirmed, "prior": prior,
        "stays21": before.stays, "stays22": stays22, "stays23": stays23, "stays24": stays24,
        "risk23": middle.risk, "share23": middle.share, "ratio": ratio, "large": big,
    })


def volume_groups(data, early):
    large = data.large
    growth = data.ratio > 2
    return {
        "archive_fy22_large": large & data.archived,
        "large_prior": large & data.prior,
        "archive_fy22_all": data.archived,
        "prior_all": data.prior,
        "prior_growth": data.prior & growth,
        "large": large,
        "growth": growth,
        "decline": data.ratio < 0.5,
        "other_growth": growth & ~data.confirmed,
        "remaining": ~large,
        "large_fy22": large & data.confirmed,
        "large_other": large & ~data.confirmed,
        "remaining_free": ~large & early.unit.eq(0),
    }


def certification_timing(data):
    # Include all FY 2022 certifications, even if subsequent growth was small.
    rows = []
    spring = data.certified >= "2022-04-01"
    for label, eligible in [("archived", data.archived), ("consistent", data.confirmed)]:
        for half, mask in [("Oct-Mar", ~spring), ("Apr-Sep", spring)]:
            group = data.loc[eligible & mask]
            rows.append(dict(
                dates=label, certified=half, n=len(group),
                more_than_double=(group.ratio > 2).sum(),
                stays22=group.stays22.median(), stays23=group.stays23.median(),
                stays24=group.stays24.median(),
                median_ratio_22_to_23=(group.stays22 / group.stays23).median(),
            ))
    return pd.DataFrame(rows)


def summarize_group(name, data, early, late):
    stays22, stays23, stays24 = data.stays22, data.stays23, data.stays24
    first_change = stays23 - stays22
    second_change = stays24 - stays23
    return dict(
        sample=name, n=len(data), units=int(early.unit.sum()),
        prior=data.prior.sum(), fy22=data.confirmed.sum(),
        unresolved=(~(data.confirmed | data.prior)).sum(),
        linked23=stays23.count(), linked21=data.stays21.count(), stays21=data.stays21.median(),
        dip22=((data.stays21 > stays22) & (stays23 > stays22)).sum(),
        risk23=data.risk23.median(), share23=data.share23.median(),
        share23_n=data.share23.count(), risk23_n=data.risk23.count(),
        both_up=((late.risk > early.risk) & (late.group10 > early.group10)).sum(),
        stays22=stays22.median(), stays23=stays23.median(), stays24=stays24.median(),
        doubled_by23=(stays23 > 2 * stays22).sum(),
        first_jump_larger=(first_change.abs() > second_change.abs()).sum(),
        monotone_growth=((first_change > 0) & (second_change > 0)).sum(),
        **volume_change(early, late),
    )


def analyze(early, late, terms):
    check_pairs(early, late)
    data = facility_history(early, late)
    scales = {"age": 1, "risk": 1, "alos_days": 1, "group10": 10, "cotreat5": 5, "pt5": 5, "slp5": 5}
    scales.update({column: 10 for column in imp_terms(early)})
    history, mix = [], []
    for name, mask in volume_groups(data, early).items():
        start, end = early.loc[mask], late.loc[mask]
        history.append(summarize_group(name, data.loc[mask], start, end))
        if len(start) < 5:
            continue
        for measure, scale in scales.items():
            changes = paired_summary(start[measure] * scale, end[measure] * scale)
            mix.append(dict(sample=name, measure=measure, **changes))

    checks = []
    restrictions = {
        "all": data.ratio.notna(), "exclude_fy22": ~data.confirmed, "prior_only": data.prior,
        "exclude_archive_fy22": ~data.archived, "present_2021": data.stays21.notna(),
    }
    for name, keep in restrictions.items():
        row = dict(sample=name, n=keep.sum(), large=(keep & data.large).sum())
        for year, cohort in [(2022, early), (2024, late)]:
            setting, volume = gains(cohort.loc[keep], terms)[0]
            row[f"gap_pp_{year}"] = volume - setting
        checks.append(row)
    return pd.DataFrame(history), pd.DataFrame(mix), pd.DataFrame(checks), certification_timing(data)


def plot_history(history, mix, path):
    from matplotlib.figure import Figure

    h = history.set_index("sample")
    m = mix.set_index(["sample", "measure"])
    groups = [
        ("archive_fy22_large", "FY 2022 certification (22)", "#076B64"),
        ("large_prior", "Earlier certification (8)", "#AD4C24"),
        ("remaining", "Other matched facilities (718)", "#576E85"),
    ]
    fig = Figure(figsize=(12, 4.9))
    axes = fig.subplots(1, 3)
    fig.subplots_adjust(left=0.055, right=0.965, top=0.70, bottom=0.21, wspace=0.32)
    fig.text(0.033, 0.9, "Medicare stays, patient risk and therapy mix", size=18, weight="bold", color="#193449")
    for ax, metric, title, limits in zip(
        axes, ["stays", "risk", "group10"],
        ["Medicare stays", "Mean HCC risk score", "Group or concurrent share (%)"],
        [(0, 650), (1.9, 2.75), (0, 12)], strict=True,
    ):
        ax.set_title(title, loc="left", size=12, color="#193449", weight="bold", pad=10)
        for group, label, color in groups:
            if metric == "stays":
                values = h.loc[group, ["stays22", "stays23", "stays24"]].to_numpy(float)
            else:
                ends = m.loc[(group, metric)]
                middle = "risk23" if metric == "risk" else "share23"
                values = [ends.median_22, h.loc[group, middle], ends.median_24]
            ax.plot(["2022", "2023", "2024"], values, "o-", lw=2.4, ms=6, label=label, color=color)
        ax.set_ylim(*limits)
        ax.margins(x=0.10)
        ax.grid(axis="y", color="#DFE7EA")
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=5, colors="#42566A")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.025, 0.87),
               ncol=3, frameon=False, fontsize=11)
    fig.text(0.033, 0.075, "Facility medians by fiscal year. The first two groups cover the 30 facilities "
             "whose stays more than doubled or fell below half.", fontsize=10, color="#42566A")
    fig.text(0.033, 0.032, "Certification dates come from the September 2024 CMS directory. "
             "Three of the 22 dates differ in the later release.", fontsize=10, color="#42566A")
    fig.savefig(path, dpi=150)


if __name__ == "__main__":
    extra = [ARCHIVE, PAC, GENERAL, PRE, MID, "src/supplementary/period_check.py",
             "src/setting_heterogeneity.py", "src/supplementary/group_share_nonlinearity.py"]
    with followup(__file__, [*FILES, FIGURE], extra=extra) as (dest, batch):
        recent, members, _ = load_inputs(batch)
        terms = EXPOSURES + ADJUST + imp_terms(recent)
        a = earlier_cohort().dropna(subset=terms + ["state", OUTCOMES["DTC"]])
        b = load_outcome_sample(recent, members, MODEL_A, "DTC")
        ids = shared_ids(a, b)
        tables = analyze(a.loc[ids], b.loc[ids], terms)
        plot_history(tables[0], tables[1], dest / FIGURE)
        for file, table in zip(FILES, tables, strict=True):
            table.to_csv(dest / file, index=False, float_format="%.10g", lineterminator="\n")
