# CLAUDE.md

This is a research project by a researcher affiliated with Pinecone Academy. It reanalyses open resting EEG from 1,000 Indian and 1,000 Tanzanian adults (OpenNeuro ds007358, CC0) with specparam, to test whether alpha is really "absent" in some populations and how alpha and the aperiodic exponent change with age. Read PROPOSAL.md first.

- **Stack:** Python with MNE, specparam/fooof, statsmodels, pandas and matplotlib. Laptop-scale; no GPU needed.
- **Pre-registration:** `preregistration/prereg.md` must be committed before any outcome statistics are computed. Never edit it after commit; add dated amendments.
- **Data:** EEG files under `data/` are git-ignored. Only derived feature tables go in `results/`.
- **Framing:** describe population differences as environment, recording context or data quality, never as innate or racial traits.
- **Roles:** the researcher pilots; Claude writes and runs the analysis and simulation code, makes the figures and checks the references; the researcher drafted the paper (`paper/main.tex`), approves the work and is responsible for it (the researcher's statement of 2026-12-09). The paper carries an AI-use disclosure. Author: Berkh Jadamba (affiliation: Pinecone Academy; correspondence brkh1222@gmail.com; Hologemma is the author's startup and provided the computing devices, so it stays in the funding and competing-interest statements). The AI-use statement in the paper must stay accurate to how the work was done.
- **Integrity:** explain methods when implementing them. Verify every citation (Crossref/PubMed) and log every number with its source in `paper/notes.md`. Never compute, plot or inspect a real-data spectrum before the pre-registration is approved and committed by the researcher (`src/prereg_guard.py`).
- **Status log:** `notes/STATUS.md`.
