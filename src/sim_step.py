"""Run one gated pipeline step on SIMULATED data (used by `SIM_ROOT=... sh run_all.sh`).

The main() of every spectral script refuses to run until the pre-registration is
committed, and this file does not change that. It calls the same run() functions,
and only when all of the following hold: ALPHA_SIM_ROOT is set, the folder carries
the marker file SIMULATED_DATA written by the simulator, and the data folder is not
the repository's real data folder. It can therefore never compute a spectrum of a
real recording.

    ALPHA_SIM_ROOT=DIR .venv/bin/python src/sim_step.py psd|fit_specparam|models|robustness|figures|compare
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402


def check_simulated() -> None:
    real = (C.ROOT / "data" / "ds007358").resolve()
    if not C.SIMULATION:
        sys.exit("sim_step.py: ALPHA_SIM_ROOT is not set. For real data use the gated scripts.")
    if not (C.BASE / "SIMULATED_DATA").exists():
        sys.exit(f"sim_step.py: {C.BASE} has no SIMULATED_DATA marker; refusing to run.")
    if C.DATA.resolve() == real or real in C.DATA.resolve().parents or C.DATA.is_symlink():
        sys.exit("sim_step.py: the data folder points at the real dataset; refusing to run.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["psd", "fit_specparam", "models", "robustness", "figures", "compare"])
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args()
    check_simulated()
    print(f"SIMULATED DATA ({C.BASE}); presence rule {C.PRESENCE_RULE}, fit-quality rule {C.FIT_QUALITY_RULE}, "
          f"H2 estimator {C.H2_ESTIMATOR}, H2b outcome {C.H2B_OUTCOME}")
    if args.step == "psd":
        import psd
        out = psd.run(args.jobs)
        print(f"{(out['status'] == 'ok').sum()} spectra written, {(out['status'] != 'ok').sum()} failed")
    elif args.step == "fit_specparam":
        import fit_specparam
        feats, _ = fit_specparam.run(args.jobs, True)
        print(feats.groupby("task")[["fit_ok", "alpha_present", "sg_present"]].mean())
    elif args.step == "models":
        import models
        print(models.run().drop(columns=["rule", "note"]).round(4).to_string(index=False))
    elif args.step == "robustness":
        import robustness
        print(robustness.run().round(3).T)
    elif args.step == "figures":
        import figures
        figures.run()
    else:
        import simulate
        print(simulate.compare_with_truth().round(3).to_string(index=False))


if __name__ == "__main__":
    main()
