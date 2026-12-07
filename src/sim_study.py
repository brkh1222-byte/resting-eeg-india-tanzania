"""Dress rehearsal: a SIMULATED copy of the dataset on disk, as EDF files.

Writes a folder that looks like OpenNeuro ds007358 (participants.tsv, one EDF and
one channels.tsv per participant and condition, Emotiv-style quality channels)
but contains only simulated signals with planted effects. The whole pipeline can
then be run on it from the first script to the last, exactly as on the real data:

    SIM_ROOT=data/sim/study sh run_all.sh

The folder deliberately includes the oddities of the real dataset, so that the
exclusion rules are exercised: participants under 18, a stray age label "21", a
Hindi sex label, missing sex and income, layouts without O1/O2, firmware counter
channels, a 256 Hz recording, a very short recording, a recording whose flags
leave no clean epoch, and an eyes-open file without occipital channels.

Run (normally through run_all.sh):
    ALPHA_SIM_ROOT=DIR .venv/bin/python src/sim_study.py --n-per-site 150
"""
import argparse
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import simulate as S  # noqa: E402

EPOC14 = ["AF3", "AF4", "F3", "F4", "F7", "F8", "FC5", "FC6", "T7", "T8", "P7", "P8", "O1", "O2"]
MONTAGES = {
    "India": [(EPOC14, 0.90), (EPOC14 + ["FwBufferSize", "FwClockTime"], 0.08),
              ([c for c in EPOC14 if c not in ("O1", "O2")] + ["O9", "O10"], 0.02)],
    "Tanzania": [(["Fp1", "Fp2", "AF3", "AF4", "F5", "F6", "F1", "F2", "FC5", "FC6", "CP5", "CP6", "T7", "T8",
                   "P7", "P8", "O1", "O2"], 0.55),
                 (["Fp1", "Fp2", "AF3", "AF4", "F5", "F6", "F1", "F2", "FC5", "FC6", "CP5", "CP6", "O1", "O2"], 0.17),
                 (["Fp1", "Fp2", "AF3", "AF4", "F7", "F5", "FC3", "FC2", "F6", "F8"], 0.10),   # no posterior channel
                 (["AF3", "AF4", "FC5", "FC6", "P5", "P6", "PO7", "PO8", "O1", "O2"], 0.10),
                 (["AF3", "AF4", "F3", "F4", "FC5", "FC6", "C3", "C4", "O1", "O2", "P3", "P4"], 0.08)],
}
INDIA_INCOME = (["<1250", "1250-3750", "3750-6250", "10000-15000", "15000-25000", "n/a"],
                [0.21, 0.44, 0.18, 0.10, 0.04, 0.03])


def write_recording(pid: str, task: str, x_uv: np.ndarray, sfreq: float, chans: list[str], flag, eq: float) -> None:
    import mne
    mne.set_log_level("ERROR")
    raw = S.make_raw(x_uv, sfreq, chans, flag, eq)
    folder = C.DATA / pid / "eeg"
    folder.mkdir(parents=True, exist_ok=True)
    mne.export.export_raw(folder / f"{pid}_task-{task}_eeg.edf", raw, fmt="edf", overwrite=True)
    pd.DataFrame({"name": raw.ch_names, "type": "EEG", "units": "µV"}).to_csv(
        folder / f"{pid}_task-{task}_channels.tsv", sep="\t", index=False)


def build(n_per_site: int, seed: int = 11) -> None:
    assert C.SIMULATION, "sim_study only runs with ALPHA_SIM_ROOT set"
    rng = np.random.default_rng(seed)
    C.DATA.mkdir(parents=True, exist_ok=True)
    C.RESULTS.mkdir(parents=True, exist_ok=True)
    (C.BASE / "SIMULATED_DATA").write_text("Everything in this folder is simulated.\n")
    people, truth = [], []
    for site in ("India", "Tanzania"):
        cl_shift = {c: rng.normal(0, 0.05) for c in S.CLUSTERS[site]}
        layouts, probs = zip(*MONTAGES[site])
        for i in range(n_per_site):
            cl = S.CLUSTERS[site][rng.integers(len(S.CLUSTERS[site]))]
            pid = f"sub-{cl}{1000 + i}"
            ag = str(rng.choice(list(S.AGE_P), p=np.array(list(S.AGE_P.values())) / sum(S.AGE_P.values())))
            label = ag
            if site == "India" and rng.random() < 0.15:
                label = "<18"                                   # excluded by the adult rule
            elif i % 97 == 5:
                label = "n/a"                                   # no age group -> excluded
            elif ag == "21-24" and i % 9 == 0:
                label = "21"                                    # stray label, counts as 21-24
            dec = (C.AGE_MIDPOINTS[ag] - 38) / 10
            q = rng.normal()
            t_ec = S.draw_truth(dec, cl_shift[cl], q, rng)
            chans = list(layouts[rng.choice(len(layouts), p=np.array(probs) / sum(probs))])
            sex = str(rng.choice(["F", "M"]))
            if site == "India" and i % 60 == 7:
                sex = "n/a"
            elif site == "India" and i % 71 == 3:
                sex = "महिला"
            income = str(rng.choice(INDIA_INCOME[0], p=INDIA_INCOME[1])) if site == "India" else \
                str(rng.choice(["<1000", "n/a"], p=[0.55, 0.45]))
            sf = 256.0 if (site == "India" and i == 1) else S.SFREQ
            for task in ("ec", "eo"):
                t = t_ec if task == "ec" else S.eyes_open(t_ec)
                sec = float(rng.uniform(170, 200))
                flag_p = t.flag_fraction
                ch = list(chans)
                if i == 2:
                    sec = 25.0                                  # far too short
                if i == 3:
                    flag_p = 0.02                               # flags everywhere -> no clean epoch
                if i == 4 and task == "eo" and "O1" in ch:
                    ch = [c for c in ch if c not in ("O1", "O2")]   # like sub-KAGU1058 eyes-open
                real = [c for c in ch if not c.startswith("Fw")]
                x = S.synthesise(t, sec, sf, rng, n_channels=len(real))
                if len(real) < len(ch):                         # firmware counters: ramps, not EEG
                    x = np.vstack([x, np.tile(np.arange(x.shape[1]) % 256, (len(ch) - len(real), 1))])
                    ch = real + [c for c in ch if c.startswith("Fw")]
                flag = (rng.random(x.shape[1]) < flag_p).astype(float)
                eq = float(np.clip(3.4 + 0.4 * q + rng.normal(0, 0.2), 0, 4))
                write_recording(pid, task, x, sf, ch, flag, eq)
            people.append(dict(participant_id=pid, site=site, age="n/a", age_group=label, income_usd=income,
                               mhq_score=round(float(rng.normal(90, 40)), 1), sex=sex))
            truth.append(dict(participant_id=pid, site=site, quality_latent=q, age_label=label,
                              **{k: v for k, v in asdict(t_ec).items() if k != "extra_peaks"}))
    pd.DataFrame(people).to_csv(C.DATA / "participants.tsv", sep="\t", index=False)
    pd.DataFrame(truth).to_csv(C.RESULTS / "truth.csv", index=False)
    print(f"simulated dataset written to {C.DATA} ({2 * n_per_site} participants)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-per-site", type=int, default=150)
    args = ap.parse_args()
    if (C.DATA / "participants.tsv").exists():
        print("simulated dataset exists, not rebuilt")
        return
    build(args.n_per_site)


if __name__ == "__main__":
    main()
