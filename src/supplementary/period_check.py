"""Re-estimate the Model A discharge association in an earlier, non-overlapping window."""
from contextlib import chdir
from itertools import combinations, permutations
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t

from src import clean_data as clean, build_database as database
from src._infra.input_provenance import SCHEMA
from src._infra.model_publication import digest
from src._infra.results import followup, load_inputs, model_a_sample
from src.cohort import ADJUST, EXPOSURES, OUTCOMES, imp_terms, construct
from src.setting_heterogeneity import (
    added_fit, check_setting, compare_slopes, contrasts, linear_design, slope_models,
)

PAC = Path("data/raw/pac22.csv")
ARCHIVE = Path("data/raw/irf24.zip")
EXPECTED = {
    PAC: "63dd9e3c1a69c3e0233116cb0e68330715be99fe6644735293a1408201c6109a",
    ARCHIVE: "7ac5d418b9520fdbca2ce4a6721bb9f0269f50815c460df859ae9631626a5ace",
}
FILES = ["period_discharge.csv", "period_fit.csv", "period_reversal.csv",
         "period_decomposition.csv", "period_volume.csv"]


def earlier_cohort():
    """Use the same cleaners and database in a private, temporary workspace."""
    for path, expected in EXPECTED.items():
        if digest(path) != expected:
            raise ValueError(f"Check the historical CMS download for {path}")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        raw = root / "data/raw"
        raw.mkdir(parents=True)
        # The FY 2022 copy needs the same code and SQL schema as FY 2024.
        for name in ("src/clean_data.py", "src/build_database.py",
                     "src/_infra/input_provenance.py", SCHEMA):
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            copyfile(name, dest)
        copyfile(PAC, raw / clean.FILES["pac"])
        with ZipFile(ARCHIVE) as archive:
            for key, title in [("general", "General_Information"), ("conditions", "Conditions"),
                               ("qrp", "Provider_Data")]:
                data = archive.read(f"Inpatient_Rehabilitation_Facility-{title}_Sep2024.csv")
                (raw / clean.FILES[key]).write_bytes(data)
        with chdir(root):
            clean.clean_facilities(year=2022)
            database.build_database()
            cohort, _ = construct()
    return cohort.set_index("ccn")


def shared_ids(early, recent):
    # Require consistent utilization and original certification numbers.
    both = early.index.intersection(recent.index)
    cols = ["ccn_source", "unit", "state"]
    same = early.loc[both, cols].eq(recent.loc[both, cols]).all(axis=1)
    return both[same]


def check_pairs(early, late):
    """Keep each facility aligned with the same source ID, state and setting."""
    fixed = ["ccn_source", "unit", "state"]
    aligned = early.index.is_unique and early.index.equals(late.index)
    if not aligned or not early[fixed].equals(late[fixed]):
        raise ValueError("Expected the same facilities aligned by source ID, state and setting")


def estimates(s, models):
    pooled = models["common"]
    lo, hi = pooled.conf_int()[0]
    yield dict(variant="model_a", contrast="pooled", coef=pooled.params[0],
               se=pooled.bse[0], ci_low=lo, ci_high=hi)
    for name, fit in [("linear", models["setting"]), ("volume_interaction", models["both"])]:
        yield from contrasts(fit, s, "DTC", name)


def gains(s, predictors, *, jackknife=False):
    """Percentage of common-model residual variation removed by each interaction."""
    z = s[predictors + [OUTCOMES["DTC"]]].copy()
    z["setting"] = s.group10 * s.unit
    z["volume"] = s.group10 * (s.log_stays - np.log(300)) / np.log(2)
    # Deleting a whole state leaves the other state means unchanged.
    within = z - z.groupby(s.state).transform("mean")
    X = within[predictors].to_numpy(float)
    y = within[OUTCOMES["DTC"]].to_numpy(float)
    interactions = within[["setting", "volume"]].to_numpy(float)

    def fit_subset(keep):
        data = np.column_stack([X[keep], y[keep], interactions[keep]])
        if np.linalg.matrix_rank(data) != data.shape[1]:
            raise ValueError("Insufficient independent variation for the fit comparison")
        return added_fit(X[keep], y[keep], interactions[keep])

    estimates = [fit_subset(slice(None))]
    if jackknife:
        for state in s.state.unique():
            estimates.append(fit_subset(s.state.ne(state)))
    return 100 * np.array(estimates)


def decompose(scores, blocks):
    """Average the change from switching each block over every possible order."""
    total = scores[frozenset(blocks)] - scores[frozenset()]
    changes = {key: [] for key in blocks}
    # Four blocks give 24 possible orders. Each step changes one block.
    for order in permutations(blocks):
        current = frozenset()
        for key in order:
            updated = current | {key}
            changes[key].append(scores[updated] - scores[current])
            current = updated
    means = {k: np.mean(v, axis=0) for k, v in changes.items()}
    np.testing.assert_allclose(sum(means.values()), total, atol=1e-10)
    for key, values in dict(total=total, **means).items():
        estimate, deletions = values[0], values[1:]
        g = len(deletions)
        se = np.sqrt((g - 1) / g * np.sum((deletions - deletions.mean()) ** 2))
        half = t.ppf(0.975, g - 1) * se
        paths = np.array(changes[key])[:, 0] if key in changes else [estimate]
        yield dict(component=key, change_pp=estimate, order_min=min(paths), order_max=max(paths),
                   clusters=g, jackknife_se=se, ci_low=estimate - half, ci_high=estimate + half)


def volume_checks(early, late, predictors, ratio):
    """Summarize the large changes and check alternative paired restrictions."""
    movement = np.log(ratio).abs()
    masks = {"all": ratio.notna(), "outside_twofold": ~ratio.between(0.5, 2)}
    for factor in (2, 1.5, 1.25):
        masks[f"factor_{factor}"] = ratio.between(1 / factor, factor)
    for pct in (1, 5, 10):
        masks[f"trim_{pct}pct"] = movement <= movement.quantile(1 - pct / 100)

    for name, mask in masks.items():
        a, b = early.loc[mask], late.loc[mask]
        row = dict(sample=name, n=len(a), units=int(a.unit.sum()),
                   more_than_double=int((ratio[mask] > 2).sum()), below_half=int((ratio[mask] < 0.5).sum()),
                   median_abs_share_change_pp=10 * (b.group10 - a.group10).abs().median())
        for year, s in [(2022, a), (2024, b)]:
            row[f"median_stays_{year}"] = s.tot_epsd_stay_cnt.median()
            row[f"median_share_pct_{year}"] = 10 * s.group10.median()
            if name != "outside_twofold":  # Too few facilities for the adjusted models.
                setting, volume = gains(s, predictors)[0]
                row[f"gap_pp_{year}"] = volume - setting
        yield row


def volume_scenarios(early, late, stable):
    """Keep the matched pairs fixed while varying only the change in log stays."""
    change = late.log_stays - early.log_stays
    mean_change = change.groupby(early.unit).transform("mean")
    return [
        ("setting_means", mean_change),
        ("within_settings", change - mean_change),
        ("capped", change.clip(-np.log(2), np.log(2))),
        ("outside_twofold_only", change.where(~stable, 0)),
        ("within_twofold_only", change.where(stable, 0)),
    ]


def reversal(early, late, terms):
    """Switch matched facilities' measured inputs, keeping state and setting fixed."""
    check_pairs(early, late)
    predictors = ["group10", *terms]
    blocks = {
        "stays": ["log_stays"],
        "therapy": EXPOSURES,
        "other": [c for c in terms if c not in EXPOSURES + ["unit", "log_stays"]],
        "discharge": [OUTCOMES["DTC"]],
    }
    rows, contributions = [], []
    ratio = late.tot_epsd_stay_cnt / early.tot_epsd_stay_cnt
    stable = ratio.between(0.5, 2)

    def record(sample, switched, s, jackknife=False):
        values = gains(s, predictors, jackknife=jackknife)
        gap = values[:, 1] - values[:, 0]
        rows.append(dict(sample=sample, from_2024=switched, n=len(s), units=int(s.unit.sum()),
                         setting_gain_pct=values[0, 0], volume_gain_pct=values[0, 1], gap_pp=gap[0]))
        return gap

    for sample, keep in [("shared", ratio.notna()), ("within_twofold", stable)]:
        scores = {}
        # Try each combination of FY 2024 inputs once, then reuse the fitted gaps.
        for size in range(len(blocks) + 1):
            for keys in combinations(blocks, size):
                s = early.loc[keep, predictors + ["state", OUTCOMES["DTC"]]].copy()
                for key in keys:
                    s[blocks[key]] = late.loc[keep, blocks[key]]
                label = "+".join(keys) or "none"
                scores[frozenset(keys)] = record(sample, label, s, jackknife=True)
        contributions.extend(dict(sample=sample, **row) for row in decompose(scores, blocks))

    for name, delta in volume_scenarios(early, late, stable):
        for label, data in [("none", early), ("therapy+other+discharge", late)]:
            adjusted = data.assign(log_stays=early.log_stays + delta)
            record(name, label, adjusted)
    checks = pd.DataFrame(volume_checks(early, late, predictors, ratio))
    return pd.DataFrame(rows), pd.DataFrame(contributions), checks


def compare(earlier, batch):
    """Compare both years in the full and matched samples, then examine the change in fit."""
    recent, members, primary = load_inputs(batch)
    terms = EXPOSURES[1:] + ADJUST + imp_terms(recent)
    fields = [OUTCOMES["DTC"], "state", "group10", *terms]
    samples = {
        2022: earlier.dropna(subset=fields),
        2024: model_a_sample(recent, members, "DTC", ["group10", *terms]),
    }
    shared = shared_ids(samples[2022], samples[2024])
    rows, comparisons = [], []
    for year, sample in samples.items():
        check_setting(sample)
        for label, s in [("full", sample), ("shared", sample.loc[shared])]:
            medians = s.groupby("unit").group10.median() * 10
            models = slope_models(s, linear_design(s, terms))
            comparisons.append(dict(fy=year, sample=label, **compare_slopes(models)))
            for result in estimates(s, models):
                rows.append(dict(fy=year, sample=label, n=len(s), units=int(s.unit.sum()),
                                 states=s.state.nunique(), median_free_pct=medians[0],
                                 median_unit_pct=medians[1], **{k: result[k] for k in
                                 ["variant", "contrast", "coef", "se", "ci_low", "ci_high"]}))
    frame = pd.DataFrame(rows)
    main = frame.query("fy == 2024 and sample == 'full' and variant == 'model_a'").iloc[0]
    ref = primary.loc[("DTC", "group10")]
    np.testing.assert_allclose([main.coef, main.se], [ref.coef, ref.se], atol=1e-8, rtol=0)
    paired = reversal(samples[2022].loc[shared], samples[2024].loc[shared], terms)
    fits = pd.DataFrame(comparisons)
    # Independently verify that the matched residual calculations recover both original fits.
    shared_fits = fits.loc[fits["sample"].eq("shared")].set_index("fy")
    observed = paired[0].query("sample == 'shared'").set_index("from_2024")
    for year, key in [(2022, "none"), (2024, "stays+therapy+other+discharge")]:
        row = shared_fits.loc[year]
        expected_gap = 100 * (row.r2_volume - row.r2_setting) / (1 - row.r2_common)
        np.testing.assert_allclose(observed.loc[key, "gap_pp"], expected_gap, atol=1e-9)
    return frame, fits, *paired


if __name__ == "__main__":
    extra = [PAC, ARCHIVE, "src/setting_heterogeneity.py",
             "src/supplementary/group_share_nonlinearity.py"]
    with followup(__file__, FILES, extra=extra) as (dest, batch):
        tables = compare(earlier_cohort(), batch)
        for name, table in zip(FILES, tables, strict=True):
            table.to_csv(dest / name, index=False, float_format="%.10g", lineterminator="\n")
        print(tables[0].query("contrast in ['pooled', 'unit_minus_free']").to_string(index=False))
