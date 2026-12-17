"""Fit a linear model with standard errors clustered by state."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests


def fit(sample, outcome, terms, state_fe=True, weights=None):
    """Regress one outcome on the selected predictors, clustering by state."""
    X, names = design(sample, terms, state_fe)
    if isinstance(weights, pd.Series):
        weights = weights.loc[sample.index].to_numpy(float)
    result = clustered_fit(sample[outcome], X, sample["state"], weights)
    return coefficient_table(result, names)


def design(sample, terms, state_fe=True):
    """Use the first state as the reference category."""
    predictors = sample[list(terms)].copy()
    predictors.insert(0, "Intercept", 1.0)
    if state_fe:
        states = pd.get_dummies(sample["state"], prefix="st", drop_first=True)
        predictors = pd.concat([predictors, states], axis=1)
    return predictors.to_numpy(float), list(predictors.columns)


def clustered_fit(y, X, groups, weights=None):
    """Use ordinary least squares unless the analysis supplies facility weights."""
    states = pd.Series(groups)
    if states.isna().any() or states.nunique() < 2:
        raise ValueError("Clustering requires known states and at least two groups")
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    if not np.isfinite(y).all() or not np.isfinite(X).all():
        raise ValueError("Missing or nonfinite outcome or predictor")
    if np.linalg.matrix_rank(X) < X.shape[1]:
        raise ValueError("Rank-deficient design")

    if weights is None:
        model = sm.OLS(y, X)
    else:
        weights = np.asarray(weights, float)
        if not np.isfinite(weights).all() or (weights <= 0).any():
            raise ValueError("Weights must be positive and finite")
        model = sm.WLS(y, X, weights=weights)

    result = model.fit(cov_type="cluster", cov_kwds={"groups": states.to_numpy()}, use_t=True)
    if not np.isfinite(result.bse).all():
        raise ValueError("Undefined standard error")
    return result


def coefficient_table(result, names):
    low, high = result.conf_int().T
    return pd.DataFrame({
        "coef": result.params, "se": result.bse, "ci_low": low,
        "ci_high": high, "p": result.pvalues,
    }, index=pd.Index(names, name="term"))


def adjusted_pvalues(p, method):
    p = np.asarray(p, float)
    if p.ndim != 1 or not p.size or not ((0 <= p) & (p <= 1)).all():
        raise ValueError(f"{method} requires a valid p-value for every test")
    return multipletests(p, method=method)[1]


def holm(p):
    return adjusted_pvalues(p, "holm")


def cross_check(sample, outcome, terms, table):
    """Check the unweighted coefficients and state-clustered errors independently."""
    X, names = design(sample, terms, True)
    y = sample[outcome].to_numpy(float)
    inverse = np.linalg.pinv(X)
    beta = inverse @ y
    residuals = y - X @ beta
    # Sum each state's contributions before applying the CR1 correction.
    contributions = pd.DataFrame(inverse.T * residuals[:, None])
    by_state = contributions.groupby(sample.state.to_numpy()).sum()
    n, k = X.shape
    g = len(by_state)
    correction = (g / (g - 1)) * ((n - 1) / (n - k))
    se = np.sqrt(correction * by_state.pow(2).sum().to_numpy())
    coef_error = np.max(np.abs(table.loc[names, "coef"].to_numpy() - beta))
    se_error = np.max(np.abs(table.loc[names, "se"].to_numpy() - se))
    if not (coef_error < 1e-6 and se_error < 1e-6):
        raise RuntimeError("Independent regression check failed")
    return dict(n=n, clusters=g, design_columns=k, coefficient_error=coef_error, se_error=se_error)


def deletion_estimates(result, index):
    """Update a slope after omitting each facility with leverage below one."""
    leverage = result.get_influence().hat_matrix_diag
    valid = 1 - leverage > 1e-10
    residual = result.resid[valid] / (1 - leverage[valid])
    return result.params[index] - result.model.pinv_wexog[index, valid] * residual
