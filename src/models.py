"""Confirmatory models for H1-H5 and the reactivity check V1.

Every model is fitted separately per site. Field researcher enters as a
fixed effect (too few clusters for reliable random effects), data quality as
a covariate, and Holm's correction is applied across the confirmatory
family. See preregistration/prereg.md section 7.

Blocked until the pre-registration is committed.

Run:  .venv/bin/python src/models.py
Output: results/confirmatory.csv (one row per test), results/model_tables.txt,
        results/descriptives.csv
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg  # noqa: E402
from prereg_guard import require_prereg  # noqa: E402

QUALITY_VARS = ["EQ_roi", "CQ_roi", "share_epochs_kept", "interpolated_share", "log_line_noise"]
# Tests whose pre-registered rule is "one-sided p < .025". Their p-values are doubled
# before Holm's correction so that every test in the family is judged against .05.
ONE_SIDED_025 = ("H1", "H3", "H4")


def quality_composite(df: pd.DataFrame) -> pd.Series:
    """First principal component of the z-scored quality metrics, within site.
    Signed so that higher = better quality (positive loading on EQ_roi)."""
    out = pd.Series(np.nan, index=df.index)
    for site, g in df.groupby("site"):
        X = g[QUALITY_VARS].astype(float)
        X = X.loc[:, X.std() > 0]
        X = (X - X.mean()) / X.std()
        X = X.fillna(0.0)
        _, _, vt = np.linalg.svd(X.values, full_matrices=False)
        w = vt[0]
        if "EQ_roi" in X.columns and w[list(X.columns).index("EQ_roi")] < 0:
            w = -w
        pc = X.values @ w
        out.loc[g.index] = (pc - pc.mean()) / pc.std()
    return out


def as_bool(s: pd.Series) -> pd.Series:
    """CSV round trips turn booleans with gaps into strings/objects; missing -> False."""
    return s.map(lambda v: str(v).strip().lower() in ("true", "1", "1.0")).astype(bool)


def load() -> pd.DataFrame:
    meta = pd.read_csv(cfg.RESULTS / "participants_clean.csv")
    qc = pd.read_csv(cfg.RESULTS / "qc_summary.csv")
    ln = pd.read_csv(cfg.RESULTS / "line_noise.csv")
    ft = pd.read_csv(cfg.RESULTS / "features.csv")
    ec = (ft[ft["task"] == "ec"]
          .merge(qc[qc["task"] == "ec"], on=["participant_id", "task"])
          .merge(ln[ln["task"] == "ec"], on=["participant_id", "task"], how="left")
          .merge(meta, on="participant_id"))
    ec = ec[as_bool(ec["usable"])].copy()
    for col in ("alpha_present", "fit_ok", "sg_present"):
        ec[col] = as_bool(ec[col])
    ec["log_line_noise"] = np.log(ec["line_noise_ratio"])
    ec["quality"] = quality_composite(ec)
    ec["age_dec"] = (ec["age_years"] - ec["age_years"].mean()) / 10
    ec["absent"] = (~ec["alpha_present"]).astype(int)
    ec["good_fit"] = good_fit(ec)
    return ec


def good_fit(d: pd.DataFrame, level: float | None = None) -> pd.Series:
    """Fits that enter H3-H5 (review item A3): R^2 floor (draft) or fit-error ceiling."""
    ok = as_bool(d["fit_ok"])
    if cfg.FIT_QUALITY_RULE == "r2":
        return ok & (d["r2"] >= (cfg.R2_FLOOR if level is None else level))
    if cfg.FIT_QUALITY_RULE == "mae":
        return ok & (d["fit_error"] <= (cfg.MAE_CEILING if level is None else level))
    raise ValueError(f"unknown FIT_QUALITY_RULE {cfg.FIT_QUALITY_RULE!r}")


def wilson(k: int, n: int, alpha: float = 0.05):
    return proportion_confint(k, n, alpha=alpha, method="wilson")


def covariates(site: str, g: pd.DataFrame | None = None, quality: bool = True, researcher: bool = True) -> str:
    """Right-hand side shared by all models. A factor with a single level is dropped.
    researcher=False drops the field-researcher term (H2 fallback, review item C3)."""
    terms = ["age_dec", "C(sex)"] + (["quality"] if quality else []) + (["C(researcher_cluster)"] if researcher else [])
    if site == "Tanzania":
        terms.append("C(montage_family)")
    if g is not None:
        for col in ("sex", "researcher_cluster", "montage_family"):
            if col in g and g[col].nunique() < 2:
                terms = [t for t in terms if t != f"C({col})"]
    return " + ".join(terms)


def firth_logit(X: np.ndarray, y: np.ndarray, max_iter: int = 200, tol: float = 1e-8):
    """Firth's bias-reduced logistic regression (Jeffreys-prior penalty).

    It stays finite when a predictor separates the outcome perfectly, which
    ordinary maximum likelihood does not. Confirmatory for H2 when
    cfg.H2_ESTIMATOR = "firth"; otherwise a sensitivity analysis.
    Returns (coefficients, standard errors).
    """
    b = np.zeros(X.shape[1])
    for _ in range(max_iter):
        p = 1 / (1 + np.exp(-X @ b))
        w = p * (1 - p)
        info = X.T @ (X * w[:, None])
        inv = np.linalg.pinv(info)
        h = np.einsum("ij,jk,ik->i", X * np.sqrt(w)[:, None], inv, X * np.sqrt(w)[:, None])
        step = inv @ (X.T @ (y - p + h * (0.5 - p)))
        step = np.clip(step, -5, 5)
        b = b + step
        if np.abs(step).max() < tol:
            break
    p = 1 / (1 + np.exp(-X @ b))
    info = X.T @ (X * (p * (1 - p))[:, None])
    return b, np.sqrt(np.diag(np.linalg.pinv(info)))


def _row(test, site, n, est, lo, hi, p, rule, supported, note=""):
    return dict(test=test, site=site, n=int(n), estimate=est, ci_low=lo, ci_high=hi, p=p,
                rule=rule, supported_raw=bool(supported), note=note)


def h1_presence(g, site):
    k, n = int(g["alpha_present"].sum()), len(g)
    lo, hi = wilson(k, n)
    p = stats.binomtest(k, n, cfg.PRESENCE_BAR, alternative="greater").pvalue
    return _row("H1 presence", site, n, k / n, lo, hi, p, f"Wilson 95% CI low > {cfg.PRESENCE_BAR}",
                lo > cfg.PRESENCE_BAR)


def h2_absence(g, site, quality=True, income_missing="indicator"):
    """Logistic model for a missing peak. Returns (rows, table text).

    Missing income (India; prereg section 4.7: "income missing -> excluded from H2b and
    from the income estimate in the H2 model only"). income_missing chooses how:
      "indicator" (primary): participants without income stay in the model; their
        income rank is set to 0 and an indicator income_missing = 1 is added, so the
        income odds ratio is estimated from participants with income only.
      "complete_case": participants without income are dropped from the whole model
        (what the first real run of 2026-12-08 did by mistake; kept as sensitivity).
      "drop_term": no income term, everyone with sex and quality (sensitivity).
    Only "indicator" rows can be confirmatory; the others are labelled sensitivity.

    cfg.H2_ESTIMATOR chooses which fit is confirmatory: ordinary maximum likelihood
    ("ml", draft) or Firth's penalised likelihood ("firth"). The other one is reported
    as a sensitivity row. cfg.H2B_OUTCOME = "absence_or" makes the income odds ratio
    of this model the confirmatory H2b test (draft); otherwise it is reported as an
    estimate only and H2b is tested by h2b_band_power().

    Events-per-parameter fallback (review item C3): if the smaller outcome class
    (missing or present peaks) has fewer than cfg.H2_MIN_EVENTS_PER_PARAM cases per
    model parameter (intercept excluded), the confirmatory model drops the
    field-researcher fixed effect. Both models are always reported; the one not used
    for the decision is labelled as a sensitivity analysis.
    """
    import patsy
    india = site == "India"
    income = india and income_missing != "drop_term"
    d = g.dropna(subset=["sex"] + (["quality"] if quality else [])).copy()
    extra = ""
    if income and income_missing == "complete_case":
        d = d.dropna(subset=["income_rank_z"])
        extra = " + income_rank_z"
    elif income:
        d["income_missing"] = d["income_rank_z"].isna().astype(int)
        d["income_rank_z"] = d["income_rank_z"].fillna(0.0)
        extra = " + income_rank_z" + (" + income_missing" if d["income_missing"].any() else "")
    variant = {"indicator": "", "complete_case": "complete cases for income",
               "drop_term": "no income term"}[income_missing] if india else ""
    f_full = "absent ~ " + covariates(site, d, quality) + extra
    f_red = "absent ~ " + covariates(site, d, quality, researcher=False) + extra
    n_params = patsy.dmatrices(f_full, d, return_type="dataframe")[1].shape[1] - 1
    n_events = int(min(d["absent"].sum(), len(d) - d["absent"].sum()))
    epp = n_events / max(n_params, 1)
    use_reduced = (epp < cfg.H2_MIN_EVENTS_PER_PARAM) and f_red != f_full
    note = f"{int(d['absent'].sum())} absent of {len(d)}; {epp:.1f} events per parameter (full model)"
    if income and income_missing == "indicator" and "income_missing" in d:
        note += f"; {int(d['income_missing'].sum())} without income kept via a missing-income indicator"
    rows, tables = [], []
    for f, tag, confirmatory in [(f_full, "full model", not use_reduced),
                                 (f_red, "no researcher term", use_reduced)]:
        if tag == "no researcher term" and f_red == f_full:
            continue
        if variant:
            tag, confirmatory = f"{variant}, {tag}", False
        r, t = _h2_fit(d, f, site, quality, income, note, confirmatory, tag)
        rows += r
        tables.append(t)
    return rows, "\n\n".join(tables)


def _h2_fit(d, f, site, quality, income, note, confirmatory, model_tag):
    import patsy
    rows = []
    m = None
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            m = smf.logit(f, d).fit(disp=False, maxiter=200)
        if any("separation" in str(x.message).lower() or "converge" in str(x.message).lower() for x in w) \
                or not np.isfinite(m.bse).all() or (m.bse > 20).any():
            note += "; ML fit unstable (separation or non-convergence)"
            ml_ok = False
        else:
            ml_ok = True
    except Exception as exc:
        note += f"; ML fit failed ({type(exc).__name__})"
        ml_ok = False
    yy, XX = patsy.dmatrices(f, d, return_type="dataframe")
    fb, fse = firth_logit(XX.values, yy.values.ravel())
    firth = dict(zip(XX.columns, zip(fb, fse)))
    est = {"ml": {k: (m.params[k], m.bse[k]) for k in XX.columns} if m is not None else None, "firth": firth}
    primary = cfg.H2_ESTIMATOR
    other = "firth" if primary == "ml" else "ml"
    lb, ub = np.log(cfg.EQUIV_OR_BOUNDS[0]), np.log(cfg.EQUIV_OR_BOUNDS[1])
    tag = {"ml": "ML", "firth": "Firth"}

    def label(base, which, forced_sensitivity=False):
        parts = []
        if which != primary or forced_sensitivity:
            parts.append(tag[which])
        if not confirmatory:
            parts.append(model_tag)
        if parts or forced_sensitivity:
            parts.append("sensitivity")
        return base + (f" ({', '.join(parts)})" if parts else "")

    def tost(b, se):
        return max(stats.norm.sf((b - lb) / se), stats.norm.cdf((b - ub) / se))

    def quality_row(which, rule):
        lab = label("H2a quality -> absence", which)
        rule = rule if "sensitivity" not in lab else "not confirmatory"
        e = est[which]
        if e is None or (which == "ml" and not ml_ok):
            # an ML fit that failed or is unstable is "not supported" (p = 1 in Holm if confirmatory)
            b, se = (e["quality"] if e is not None else (np.nan, np.nan))
            return _row(lab, site, len(d), np.exp(b), np.exp(b - 1.96 * se), np.exp(b + 1.96 * se), np.nan,
                        rule, False, note)
        b, se = e["quality"]
        p = 2 * stats.norm.sf(abs(b / se))
        return _row(lab, site, len(d), np.exp(b), np.exp(b - 1.96 * se), np.exp(b + 1.96 * se), p, rule,
                    (p < .05) and (b < 0), note)

    def income_row(which, base, rule, forced_sensitivity=False):
        lab = label(base, which, forced_sensitivity)
        rule = rule if "sensitivity" not in lab else "not confirmatory"
        e = est[which]
        if e is None or (which == "ml" and not ml_ok):
            b, se = (e["income_rank_z"] if e is not None else (np.nan, np.nan))
            return _row(lab, site, len(d), np.exp(b), np.exp(b - 1.645 * se), np.exp(b + 1.645 * se), np.nan,
                        rule, False, note)
        b, se = e["income_rank_z"]
        lo90, hi90 = np.exp(b - 1.645 * se), np.exp(b + 1.645 * se)
        return _row(lab, site, len(d), np.exp(b), lo90, hi90, tost(b, se), rule,
                    (lo90 > cfg.EQUIV_OR_BOUNDS[0]) and (hi90 < cfg.EQUIV_OR_BOUNDS[1]), note)

    if quality:
        for which in (primary, other):
            rows.append(quality_row(which, "OR < 1 and two-sided p < .05"))
    if income:
        for which in (primary, other):
            if cfg.H2B_OUTCOME == "absence_or":
                rows.append(income_row(which, "H2b income equivalence", "90% CI within 0.80-1.25"))
            else:
                rows.append(income_row(which, "Income odds ratio for a missing peak, estimate only",
                                       "not confirmatory", forced_sensitivity=True))
    table = (f"=== H2 {site} ({'with' if quality else 'without'} quality; {model_tag}"
             f"{'' if confirmatory else ', sensitivity'}; confirmatory estimator: {tag[primary]})\n"
             f"formula: {f}\n" +
             (str(m.summary()) if m is not None else "ML fit failed") +
             "\nFirth coefficients (log-odds, SE):\n" +
             "\n".join(f"  {k}: {v[0]:.4f} ({v[1]:.4f})" for k, v in firth.items()))
    return rows, table


def h2b_band_power(g, site, quality=True):
    """H2b on a continuous outcome (review item A2): income rank vs 1/f-removed alpha-band
    power, all usable recordings with an acceptable fit, India only. Equivalence within
    +/- cfg.EQUIV_INCOME_STD SD of band power per SD of income rank (TOST, 90% CI)."""
    d = g[g["good_fit"]].dropna(subset=["sex", "income_rank_z", "alpha_band_flat"] + (["quality"] if quality else []))
    d = d.copy()
    d["band_z"] = (d["alpha_band_flat"] - d["alpha_band_flat"].mean()) / d["alpha_band_flat"].std()
    d["income_z"] = (d["income_rank_z"] - d["income_rank_z"].mean()) / d["income_rank_z"].std()
    m = smf.ols(f"band_z ~ income_z + {covariates(site, d, quality)}", d).fit(cov_type="HC3")
    b, se = m.params["income_z"], m.bse["income_z"]
    eq = cfg.EQUIV_INCOME_STD
    p = max(stats.norm.sf((b + eq) / se), stats.norm.cdf((b - eq) / se))
    confirm = cfg.H2B_OUTCOME == "band_power"
    label = "H2b income equivalence" if confirm else "Income vs alpha-band power (estimate only, sensitivity)"
    row = _row(label, site, m.nobs, b, b - 1.645 * se, b + 1.645 * se, p,
               f"90% CI within +/-{eq} SD per SD of income rank" if confirm else "not confirmatory",
               (b - 1.645 * se > -eq) and (b + 1.645 * se < eq))
    return row, f"=== Income vs alpha-band power {site}\n{m.summary()}"


def h3_h4_h5(g, site, quality=True):
    """OLS with HC3 errors for IAF, exponent and (standardised) alpha power. Returns (rows, tables)."""
    rows, tables = [], []
    gf = g[g["good_fit"]].dropna(subset=["sex"] + (["quality"] if quality else []))
    for test, y, need_peak in [("H3 IAF ~ age", "iaf", True), ("H4 exponent ~ age", "exponent", False)]:
        d = gf[gf["alpha_present"]] if need_peak else gf
        m = smf.ols(f"{y} ~ {covariates(site, d, quality)}", d).fit(cov_type="HC3")
        tables.append(f"=== {test} {site}\n{m.summary()}")
        b, se = m.params["age_dec"], m.bse["age_dec"]
        p1 = float(stats.norm.cdf(b / se))            # one-sided p for slope < 0
        rows.append(_row(test, site, m.nobs, b, b - 1.96 * se, b + 1.96 * se, p1,
                         "slope < 0, one-sided p < .025", (b < 0) and (p1 < .025)))
    d = gf[gf["alpha_present"]].copy()
    d["alpha_pw_z"] = (d["alpha_pw"] - d["alpha_pw"].mean()) / d["alpha_pw"].std()
    m = smf.ols(f"alpha_pw_z ~ {covariates(site, d, quality)}", d).fit(cov_type="HC3")
    tables.append(f"=== H5 alpha power ~ age {site}\n{m.summary()}")
    b, se = m.params["age_dec"], m.bse["age_dec"]
    eq = cfg.EQUIV_STD_SLOPE
    p_tost = max(stats.norm.sf((b + eq) / se), stats.norm.cdf((b - eq) / se))
    rows.append(_row("H5 alpha power equivalence", site, m.nobs, b, b - 1.645 * se, b + 1.645 * se, p_tost,
                     f"90% CI within +/-{eq} SD per decade",
                     (b - 1.645 * se > -eq) and (b + 1.645 * se < eq)))
    # Companion to H5 that does not condition on a detected peak (review item A4):
    # 1/f-removed power averaged over the whole alpha band, all acceptable fits.
    if "alpha_band_flat" in gf:
        d = gf.dropna(subset=["alpha_band_flat"]).copy()
        d["band_z"] = (d["alpha_band_flat"] - d["alpha_band_flat"].mean()) / d["alpha_band_flat"].std()
        m = smf.ols(f"band_z ~ {covariates(site, d, quality)}", d).fit(cov_type="HC3")
        tables.append(f"=== Alpha-band power (no peak required) ~ age {site}\n{m.summary()}")
        b, se = m.params["age_dec"], m.bse["age_dec"]
        rows.append(_row("Alpha-band power ~ age, no peak required (sensitivity)", site, m.nobs, b,
                         b - 1.645 * se, b + 1.645 * se,
                         max(stats.norm.sf((b + eq) / se), stats.norm.cdf((b - eq) / se)), "not confirmatory",
                         (b - 1.645 * se > -eq) and (b + 1.645 * se < eq)))
    return rows, tables


def v1_reactivity(g, site):
    r = g["reactivity_log10"].dropna()
    k, n = int((r > 0).sum()), len(r)
    lo, hi = wilson(k, n)
    return _row("V1 reactivity", site, n, k / n, lo, hi,
                stats.binomtest(k, n, cfg.PRESENCE_BAR, alternative="greater").pvalue,
                f"Wilson 95% CI low > {cfg.PRESENCE_BAR} (not in the Holm family)", lo > cfg.PRESENCE_BAR)


def holm(res: pd.DataFrame) -> pd.DataFrame:
    """Holm correction across the 11 confirmatory tests.

    Tests judged one-sided at .025 have their p doubled first (p_family), so every
    adjusted p-value is compared with .05. supported = raw rule AND Holm-adjusted p < .05.
    """
    res = res.copy()
    confirm = res["test"].str.match(r"H[1-5]") & ~res["test"].str.contains("sensitivity")
    assert confirm.sum() <= 11, "the confirmatory family has 11 tests"
    res["p_family"] = np.nan
    one = res["test"].str[:2].isin(ONE_SIDED_025)
    res.loc[confirm, "p_family"] = np.where(one[confirm], np.minimum(1, 2 * res.loc[confirm, "p"]),
                                            res.loc[confirm, "p"])
    # A confirmatory model that could not be fitted stays in the family with p = 1
    # (not supported), so the family always has the pre-registered 11 tests.
    res.loc[confirm & res["p_family"].isna(), "p_family"] = 1.0
    res["p_holm"] = np.nan
    if confirm.any():
        res.loc[confirm, "p_holm"] = multipletests(res.loc[confirm, "p_family"], method="holm")[1]
    res["supported"] = res["supported_raw"]
    res.loc[confirm, "supported"] = res.loc[confirm, "supported_raw"] & (res.loc[confirm, "p_holm"] < cfg.ALPHA_LEVEL)
    return res


def analyse(df: pd.DataFrame, quality: bool = True) -> tuple[pd.DataFrame, list[str]]:
    """All confirmatory tests for both sites. quality=False is the pre-registered
    sensitivity analysis without the quality covariate (prereg section 8.6)."""
    rows, tables = [], []
    for site, g in df.groupby("site"):
        rows.append(h1_presence(g, site))
        r, t = h2_absence(g, site, quality)
        rows += r
        tables.append(t)
        if site == "India":
            for variant in ("complete_case", "drop_term"):
                r, t = h2_absence(g, site, quality, income_missing=variant)
                rows += r
                tables.append(t)
        if site == "India" and "alpha_band_flat" in g:
            r, t = h2b_band_power(g, site, quality)
            rows.append(r)
            tables.append(t)
        r, t = h3_h4_h5(g, site, quality)
        rows += r
        tables += t
        if "reactivity_log10" in g:
            rows.append(v1_reactivity(g, site))
    return holm(pd.DataFrame(rows)), tables


def descriptives(df: pd.DataFrame) -> pd.DataFrame:
    """Table 1: sample, quality and fit quality by site (eyes-closed, usable recordings)."""
    rows = []
    for site, g in df.groupby("site"):
        rows.append({
            "site": site, "n_usable": len(g), "female_pct": 100 * (g["sex"] == "F").mean(),
            "sex_missing": int(g["sex"].isna().sum()),
            "age_midpoint_median": g["age_years"].median(),
            "age_55plus_pct": 100 * (g["age_years"] >= 55).mean(),
            "clean_sec_median": g["clean_sec"].median(),
            "share_epochs_kept_median": g["share_epochs_kept"].median(),
            "EQ_roi_median": g["EQ_roi"].median(),
            "line_noise_ratio_median": g["line_noise_ratio"].median(),
            "fit_failures": int((~g["fit_ok"]).sum()),
            "r2_median": g["r2"].median(),
            "r2_below_floor": int((g["fit_ok"] & (g["r2"] < cfg.R2_FLOOR)).sum()),
            "fit_error_median": g["fit_error"].median(),
            "fit_error_above_ceiling": int((g["fit_ok"] & (g["fit_error"] > cfg.MAE_CEILING)).sum()),
            "not_good_fit_under_rule": int((~g["good_fit"]).sum()),
            "tallest_pw_median": g["tallest_pw"].median() if "tallest_pw" in g else np.nan,
            "alpha_present_pct": 100 * g["alpha_present"].mean(),
            # review item A7: IAF estimates near the edges of the 7-14 Hz window are less accurate
            "iaf_within_0.5Hz_of_band_edge": int(((g["iaf"] - cfg.ALPHA_BAND[0] <= 0.5)
                                                  | (cfg.ALPHA_BAND[1] - g["iaf"] <= 0.5)).sum()),
            "n_researcher_clusters": g["researcher_cluster"].nunique(),
        })
    return pd.DataFrame(rows)


def exclusions() -> pd.DataFrame:
    """Why analysable adults were not usable (eyes closed), by site; time-domain QC only.

    Review item C7: recordings with no clean epoch at all are a named category,
    because the Emotiv-flag rule can reject every epoch when flags are spread out.
    """
    meta = pd.read_csv(cfg.RESULTS / "participants_clean.csv")
    qc = pd.read_csv(cfg.RESULTS / "qc_summary.csv")
    qc = qc[qc["task"] == "ec"].merge(meta[["participant_id", "site", "analysable"]], on="participant_id")
    qc = qc[as_bool(qc["analysable"])]
    usable = as_bool(qc["usable"])
    error = qc["status"].astype(str) != "ok"
    flat = ~error & (qc["roi_sd_uv"] < 1.0)
    zero = ~error & ~flat & (qc["n_epochs_kept"] == 0)
    short = ~error & ~flat & ~zero & ~usable
    rows = []
    for site, idx in qc.groupby("site").groups.items():
        rows.append(dict(site=site, analysable=len(idx), usable=int(usable[idx].sum()),
                         excluded_processing_error=int(error[idx].sum()),
                         excluded_flat_O1_O2=int(flat[idx].sum()),
                         excluded_zero_clean_epochs=int(zero[idx].sum()),
                         excluded_under_60s_clean=int(short[idx].sum())))
    return pd.DataFrame(rows)


def run() -> pd.DataFrame:
    df = load()
    exclusions().to_csv(cfg.RESULTS / "exclusions.csv", index=False)
    res, tables = analyse(df)
    res.to_csv(cfg.RESULTS / "confirmatory.csv", index=False)
    (cfg.RESULTS / "model_tables.txt").write_text("\n\n".join(tables))
    descriptives(df).to_csv(cfg.RESULTS / "descriptives.csv", index=False)
    return res


def main() -> None:
    print("Pre-registration commit:", require_prereg())
    res = run()
    print(res.drop(columns=["rule", "note"]).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
