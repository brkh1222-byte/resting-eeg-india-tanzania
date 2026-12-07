"""Robustness analyses (pre-registered, section 8 of prereg.md).

1. Specification curve: presence rate, IAF-age slope and exponent-age slope
   for every combination of region x fit range x aperiodic mode x peak
   threshold x R^2 floor (3 x 3 x 2 x 6 x 3 = 324 per site).
2. Leave-one-researcher-out: H1 rate and H3/H4 slopes with each cluster dropped.
3. Raw peak pick (Vianney et al., 2025 style): tallest point in 7-12 Hz of the
   raw spectrum, vs specparam IAF.
4. Second-detector agreement: Cohen's kappa between specparam and the SG detector.
5. Null calibration: specparam false-positive rate on simulated aperiodic-only
   spectra whose noise level matches the observed fit error (as drafted in the
   pre-registration), plus a stricter time-domain version in which aperiodic-only
   recordings of the same length go through the whole pipeline.
6. The confirmatory models without the quality covariate (prereg section 8.6).
7. H1 and H3-H5 without the participants recorded at 256 Hz (prereg section 5.2).
8. Named sensitivity versions of H3-H5 (results/sensitivity_models.csv):
   the draft fit-quality rule R^2 >= 0.90 (review item A3); without age groups
   that have fewer than 10 people at a site (item C9); H4 with the exponent from
   a 3-30 Hz fit (item A5).
9. Presence under the draft rule (any returned peak in 7-14 Hz), for comparison
   with earlier studies (item A1), and under mean-Welch spectra (item A6).

Run:  .venv/bin/python src/robustness.py
Outputs: results/spec_curve.csv, results/loro.csv, results/robustness_summary.csv,
         results/sensitivity_no_quality.csv, results/sensitivity_models.csv
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as cfg  # noqa: E402
from models import analyse, as_bool, covariates, h3_h4_h5, load  # noqa: E402
from prereg_guard import require_prereg  # noqa: E402


def slope(d: pd.DataFrame, y: str, site: str) -> float:
    d = d.dropna(subset=[y, "sex", "quality"])
    if len(d) < 50:
        return np.nan
    return smf.ols(f"{y} ~ {covariates(site, d)}", d).fit().params["age_dec"]


def spec_curve(base: pd.DataFrame) -> pd.DataFrame:
    grid = pd.read_csv(cfg.RESULTS / "features_grid.csv")
    keep = ["participant_id", "site", "age_dec", "sex", "quality", "researcher_cluster", "montage_family"]
    grid = grid.merge(base[keep], on="participant_id")
    grid["fit_ok"] = as_bool(grid["fit_ok"])
    grid["alpha_present"] = as_bool(grid["alpha_present"])
    rows = []
    qkey = "r2_floor" if cfg.FIT_QUALITY_RULE == "r2" else "mae_ceiling"
    for (site, roi, fr, mode, lname, h), g in grid.groupby(["site", "roi", "fit_range", "mode", "level_name", "level"]):
        for q in cfg.GRID[qkey]:
            # "no floor" keeps every recording (failed fits count as "no peak"), as in H1
            if qkey == "r2_floor":
                d = g if q == 0 else g[g["fit_ok"] & (g["r2"] >= q)]
            else:
                d = g if q >= 9 else g[g["fit_ok"] & (g["fit_error"] <= q)]
            rows.append(dict(site=site, roi=roi, fit_range=fr, mode=mode, level_name=lname, level=h,
                             quality_rule=qkey, quality_level=q,
                             n=len(d), presence=d["alpha_present"].mean(),
                             iaf_slope=slope(d[d["alpha_present"]], "iaf", site),
                             exponent_slope=slope(d, "exponent", site)))
    return pd.DataFrame(rows)


def loro(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for site, g in df.groupby("site"):
        for cl in sorted(g["researcher_cluster"].unique()):
            d = g[g["researcher_cluster"] != cl]
            gf = d[d["good_fit"]]
            rows.append(dict(site=site, dropped=cl, n=len(d), presence=d["alpha_present"].mean(),
                             iaf_slope=slope(gf[gf["alpha_present"]], "iaf", site),
                             exponent_slope=slope(gf, "exponent", site)))
    return pd.DataFrame(rows)


def kappa(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a.astype(bool), b.astype(bool)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


def null_calibration(df: pd.DataFrame, n_sim: int = 500) -> pd.DataFrame:
    """Share of aperiodic-only simulated spectra in which specparam 'finds' alpha.

    spectrum method (as drafted in the pre-registration): fooof's generator, with
        white noise in log power whose SD is the observed fit error. Note that the
        fit error is a mean absolute error, which is about 0.8 x the noise SD, so
        this version slightly understates the noise.
    time-domain method: an aperiodic-only recording with the participant's
        exponent, offset and number of clean seconds is synthesised at 128 Hz and
        sent through the real filter, epoching, median-Welch and fit.
    """
    from fooof.sim.gen import gen_power_spectrum
    from fit_specparam import features, fit_one
    import simulate as S
    rng = np.random.default_rng(2026)
    rows = []
    for site, g in df.groupby("site"):
        g = g[g["fit_ok"]]
        for i in range(n_sim):
            r = g.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
            np.random.seed(int(rng.integers(1e9)))
            f, p = gen_power_spectrum([1, 45], [r["offset"], r["exponent"]], [], nlv=float(r["fit_error"]),
                                      freq_res=0.25)
            fp_spec = features(fit_one(f, p))["alpha_present"]
            sim = S.simulate_and_fit(S.Truth(exponent=float(r["exponent"]), offset=float(r["offset"]),
                                             alpha_height=0.0), clean_sec=float(r["clean_sec"]),
                                     rng=np.random.default_rng(int(rng.integers(1e9))))
            rows.append(dict(site=site, null_fp_spectrum_method=fp_spec,
                             null_fp_time_domain=sim["alpha_present"]))
    return pd.DataFrame(rows).groupby("site")[["null_fp_spectrum_method", "null_fp_time_domain"]].mean().reset_index()


def native_128hz_only(g: pd.DataFrame, site: str) -> dict:
    """prereg §5.2: repeat H1 and H3-H5 without the 7 Indian participants recorded at 256 Hz."""
    d = g[g["sfreq"] == 128]
    gf = d[d["good_fit"] & d["alpha_present"]].copy()
    gf["alpha_pw_z"] = (gf["alpha_pw"] - gf["alpha_pw"].mean()) / gf["alpha_pw"].std()
    return dict(n_128hz=len(d), presence_128hz=d["alpha_present"].mean(),
                iaf_slope_128hz=slope(gf, "iaf", site),
                exponent_slope_128hz=slope(d[d["good_fit"]], "exponent", site),
                alpha_power_z_slope_128hz=slope(gf, "alpha_pw_z", site))


def primary_grid_level() -> float:
    """Level of the grid's presence factor that equals the primary analysis."""
    return {"any_peak": cfg.MIN_PEAK_HEIGHT, "fixed_height": cfg.PRESENCE_MIN_FITTED_HEIGHT,
            "noise_scaled": cfg.PRESENCE_NOISE_K}[cfg.PRESENCE_RULE]


def sensitivity_models(df: pd.DataFrame) -> pd.DataFrame:
    """Named sensitivity versions of H3-H5 (not confirmatory; no Holm correction)."""
    out = []

    def add(version, d, keep=None):
        for site, g in d.groupby("site"):
            try:
                rows, _ = h3_h4_h5(g, site)
            except Exception as exc:          # a sensitivity version must not stop the run
                out.append({"version": version, "test": keep or "H3-H5", "site": site,
                            "note": f"not estimable ({type(exc).__name__}: {exc})"})
                continue
            for r in rows:
                if keep is None or r["test"].startswith(keep):
                    out.append({"version": version, **r})

    # A3: the draft rule R^2 >= 0.90 instead of the fit-error ceiling
    d = df.copy()
    d["good_fit"] = as_bool(d["fit_ok"]) & (d["r2"] >= cfg.R2_FLOOR)
    add(f"fit quality R2 >= {cfg.R2_FLOOR} (draft rule)", d)
    # C9: age groups with very few people at a site (India 65-74: 1; Tanzania 85+: 1)
    # have high leverage on a linear age slope; drop groups with < 10 usable people
    size = df.groupby(["site", "age_years"])["participant_id"].transform("size")
    add("age groups with >= 10 people per site", df[size >= 10].copy())
    # A5: H4 with the exponent from a 3-30 Hz fit (O1+O2, fixed mode)
    if (3.0, 30.0) not in cfg.GRID["fit_range"]:
        return pd.DataFrame(out)              # reduced test grid only
    grid = pd.read_csv(cfg.RESULTS / "features_grid.csv")
    sel = grid[(grid["roi"] == "O1O2") & (grid["fit_range"] == "3-30") & (grid["mode"] == "fixed")
               & np.isclose(grid["level"], primary_grid_level())]
    sel = sel.drop_duplicates("participant_id")[["participant_id", "fit_ok", "exponent", "r2", "fit_error"]]
    d = df.drop(columns=["exponent", "r2", "fit_error"]).merge(
        sel.rename(columns={"fit_ok": "fit_ok_330"}), on="participant_id", how="left")
    d["fit_ok"] = as_bool(d["fit_ok"]) & as_bool(d["fit_ok_330"].fillna(False))
    from models import good_fit
    d["good_fit"] = good_fit(d)
    add("H4 with exponent from a 3-30 Hz fit", d, keep="H4")
    return pd.DataFrame(out)


def run(n_null: int = 500) -> pd.DataFrame:
    df = load()
    sc = spec_curve(df)
    sc.to_csv(cfg.RESULTS / "spec_curve.csv", index=False)
    lr = loro(df)
    lr.to_csv(cfg.RESULTS / "loro.csv", index=False)
    noq, _ = analyse(df, quality=False)
    noq.to_csv(cfg.RESULTS / "sensitivity_no_quality.csv", index=False)
    sensitivity_models(df).to_csv(cfg.RESULTS / "sensitivity_models.csv", index=False)

    summ = []
    for site, g in df.groupby("site"):
        s = sc[sc["site"] == site]
        l = lr[lr["site"] == site]
        gf = g[g["good_fit"] & g["alpha_present"]]
        summ.append(dict(site=site,
                         presence_min=s["presence"].min(), presence_median=s["presence"].median(),
                         presence_max=s["presence"].max(),
                         share_specs_presence_above_bar=(s["presence"] > cfg.PRESENCE_BAR).mean(),
                         share_specs_iaf_slope_negative=(s["iaf_slope"] < 0).mean(),
                         share_specs_exponent_slope_negative=(s["exponent_slope"] < 0).mean(),
                         loro_presence_min=l["presence"].min(), loro_presence_max=l["presence"].max(),
                         loro_iaf_slope_min=l["iaf_slope"].min(), loro_iaf_slope_max=l["iaf_slope"].max(),
                         loro_exponent_slope_min=l["exponent_slope"].min(),
                         loro_exponent_slope_max=l["exponent_slope"].max(),
                         kappa_specparam_vs_sg=kappa(g["alpha_present"].values, g["sg_present"].values),
                         sg_presence=g["sg_present"].mean(),
                         raw_peak_slope=slope(g, "raw_peak_7_12", site),
                         specparam_iaf_slope=slope(gf, "iaf", site),
                         presence_good_fit_only=g.loc[g["good_fit"], "alpha_present"].mean(),
                         presence_draft_any_peak=(as_bool(g["fit_ok"]) & g["tallest_pw"].notna()).mean()
                         if "tallest_pw" in g else np.nan,
                         presence_mean_welch=as_bool(g["mw_alpha_present"]).mean() if "mw_alpha_present" in g else np.nan,
                         kappa_median_vs_mean_welch=kappa(g["alpha_present"].values, as_bool(g["mw_alpha_present"]).values)
                         if "mw_alpha_present" in g else np.nan,
                         **native_128hz_only(g, site)))
    summ = pd.DataFrame(summ).merge(null_calibration(df, n_null), on="site")
    summ.to_csv(cfg.RESULTS / "robustness_summary.csv", index=False)
    return summ


def main() -> None:
    print("Pre-registration commit:", require_prereg())
    print(run().round(3).T)


if __name__ == "__main__":
    main()
