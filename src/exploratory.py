"""Exploratory analyses listed in preregistration/prereg.md section 9.

Everything here is EXPLORATORY and descriptive: estimates with 95% confidence
intervals, no p-values, no hypothesis tests. Differences between the two sites
are differences in environment, recording context (montage, field teams,
setting) and data quality, never traits of a population.

1. Between-site comparison, ages 18-64 only (the age range both sites cover):
   per site, the share with an alpha peak (Wilson CI), and the mean IAF, aperiodic
   exponent and alpha power (t-based CI), and India minus Tanzania with a Welch
   CI (difference of proportions: Newcombe hybrid score interval). The raw
   means are not adjusted for age, sex or quality.
2. Income and IAF / exponent (India): the H3/H4 models with the income rank
   (z) added, and with the ordinal income bin index (0-6, column income_ord) instead.
3. Theta peaks: share of recordings with a detected theta peak, per site.
4. Blink rate eyes-closed as a compliance check: median and share > 5 per min.

Under-18 Indian participants are excluded upstream (src/metadata.py keeps
adults only), so the descriptive under-18 item of section 9 cannot be run on
the derived tables; it is reported as not done.

Blocked until the pre-registration is committed (models.load needs features).

Run:  .venv/bin/python src/exploratory.py
Output: results/exploratory.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg  # noqa: E402
import models as M  # noqa: E402
from prereg_guard import require_prereg  # noqa: E402


def _mean_ci(x):
    x = pd.Series(x).dropna()
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x))
    t = stats.t.ppf(0.975, len(x) - 1)
    return len(x), m, m - t * se, m + t * se


def _welch_diff(a, b):
    a, b = pd.Series(a).dropna(), pd.Series(b).dropna()
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = np.sqrt(va + vb)
    dof = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    d = a.mean() - b.mean()
    t = stats.t.ppf(0.975, dof)
    return d, d - t * se, d + t * se


def _newcombe(k1, n1, k2, n2):
    """Difference of two proportions, Newcombe (1998) hybrid score interval."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = M.wilson(k1, n1)
    l2, u2 = M.wilson(k2, n2)
    d = p1 - p2
    return d, d - np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def row(analysis, measure, site, n, est, lo, hi, note=""):
    return dict(analysis=analysis, measure=measure, site=site, n=n, estimate=est, ci_low=lo, ci_high=hi,
                note=note)


def site_comparison(df):
    rows = []
    d = df[(df["age_years"] >= 18) & (df["age_years"] < 65)]
    a = "Between-site comparison, ages 18-64 (exploratory, unadjusted)"
    # presence: all usable recordings
    k = {s: (int(g["alpha_present"].sum()), len(g)) for s, g in d.groupby("site")}
    for s, (ks, ns) in k.items():
        lo, hi = M.wilson(ks, ns)
        rows.append(row(a, "alpha peak present (share)", s, ns, ks / ns, lo, hi))
    dd = _newcombe(*k["India"], *k["Tanzania"])
    rows.append(row(a, "alpha peak present (share)", "India minus Tanzania", k["India"][1] + k["Tanzania"][1], *dd))
    gf = d[d["good_fit"]]
    for y, need_peak, lab in [("iaf", True, "IAF (Hz), alpha present, good fit"),
                              ("exponent", False, "aperiodic exponent, good fit"),
                              ("alpha_pw", True, "alpha power above 1/f (log10), alpha present, good fit"),
                              ("alpha_band_flat", False, "alpha-band power above 1/f (log10), good fit")]:
        x = gf[gf["alpha_present"]] if need_peak else gf
        for s, g in x.groupby("site"):
            rows.append(row(a, lab, s, *_mean_ci(g[y])))
        di = x[x["site"] == "India"][y]
        ta = x[x["site"] == "Tanzania"][y]
        rows.append(row(a, lab, "India minus Tanzania", di.notna().sum() + ta.notna().sum(), *_welch_diff(di, ta)))
    for s, g in d.groupby("site"):
        rows.append(row(a, "age group midpoint (years), median", s, len(g), g["age_years"].median(), np.nan, np.nan,
                        "the samples differ in age even within 18-64"))
    return rows


def income_models(df):
    rows = []
    g = df[(df["site"] == "India") & df["good_fit"]].copy()
    a = "Income and IAF / exponent, India (exploratory)"
    cov = M.covariates("India", g)
    for y, need_peak in [("iaf", True), ("exponent", False)]:
        x = g[g["alpha_present"]] if need_peak else g
        for term in ("income_rank_z", "income_ord"):
            if term not in x.columns:
                rows.append(row(a, f"{y} ~ {term}", "India", 0, np.nan, np.nan, np.nan, "column not available"))
                continue
            xx = x.dropna(subset=[term, y])
            m = smf.ols(f"{y} ~ {term} + {cov}", xx).fit(cov_type="HC3")
            b, se = m.params[term], m.bse[term]
            rows.append(row(a, f"{y} ~ {term} (+ H3/H4 covariates), slope", "India", int(m.nobs), b,
                            b - 1.96 * se, b + 1.96 * se))
    return rows


def theta_and_blinks(df):
    rows = []
    for s, g in df.groupby("site"):
        th = M.as_bool(g["theta_present"]) & g["fit_ok"]
        k, n = int(th.sum()), int(g["fit_ok"].sum())
        lo, hi = M.wilson(k, n)
        rows.append(row("Theta peaks (exploratory)", "theta peak present (share)", s, n, k / n, lo, hi))
        b = g["blinks_per_min"].dropna()
        rows.append(row("Eyes-closed blink rate (compliance check)", "blinks per min, median", s, len(b),
                        b.median(), np.nan, np.nan))
        k5 = int((b > 5).sum())
        lo, hi = M.wilson(k5, len(b))
        rows.append(row("Eyes-closed blink rate (compliance check)", "share with > 5 blinks per min", s, len(b),
                        k5 / len(b), lo, hi))
    return rows


def run() -> pd.DataFrame:
    require_prereg()
    df = M.load()
    out = pd.DataFrame(site_comparison(df) + income_models(df) + theta_and_blinks(df))
    out.to_csv(cfg.RESULTS / "exploratory.csv", index=False)
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    pd.set_option("display.max_colwidth", 70)
    print(run().round(4).to_string())
