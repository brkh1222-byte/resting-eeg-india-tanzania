# resting-eeg-india-tanzania

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24991020.svg)](https://doi.org/10.5281/zenodo.24991020)

Is alpha really missing? This repo models the periodic and aperiodic components of resting EEG across age and income in 2,000 adults from India and Tanzania, all recorded on identical hardware (OpenNeuro ds007358).

📄 **Read the research proposal:** [PROPOSAL.md](PROPOSAL.md) · **Tasks:** [TASKS.md](TASKS.md)

## Plan

Download ds007358 → pre-register → MNE preprocessing → Welch PSD → specparam (alpha, aperiodic exponent) → mixed models → preprint

## Status

🟢 Dec 2026: pre-registration registered (commit `65d86f8`, tag `prereg-v1`), real-data analysis run, and the preprint is ready for bioRxiv.

- Paper: [paper/main.tex](paper/main.tex). Build it with `cd paper && tectonic -X compile main.tex`. Every number and its source is in [paper/notes.md](paper/notes.md).
- Pre-registration: [preregistration/prereg.md](preregistration/prereg.md)
- Simulation validation: [notes/simulation_validation.md](notes/simulation_validation.md) · Status log: [notes/STATUS.md](notes/STATUS.md)

## Run order

```
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python src/download.py        # ~12.6 GB, eyes-closed + eyes-open only
.venv/bin/python src/metadata.py        # participants + montage census (no spectra)
.venv/bin/python src/preprocess.py      # epochs + quality metrics (no spectra)
.venv/bin/python -m pytest tests -q     # tests on simulated data only
# --- the researcher approves and commits preregistration/prereg.md here ---
sh run_all.sh                           # psd -> fit_specparam -> models -> robustness -> figures
```

## Data credit

Vianney et al. (2025), *eNeuro*, doi:10.1523/ENEURO.0006-25.2025; OpenNeuro ds007358 (CC0).

## Citation and licence

Cite the archived version on Zenodo: [doi:10.5281/zenodo.24991020](https://doi.org/10.5281/zenodo.24991020) (all versions; v1.0.0 is doi:10.5281/zenodo.24991021) or use GitHub's "Cite this repository" button ([CITATION.cff](CITATION.cff)).

Code is under the MIT licence ([LICENSE](LICENSE)). The paper, pre-registration, notes, results and figures are under CC BY 4.0 ([LICENSE-CC-BY-4.0.txt](LICENSE-CC-BY-4.0.txt)).

The work was done with an AI assistant (Claude, Anthropic) under the author's direction; see the AI-use statement in the paper.

