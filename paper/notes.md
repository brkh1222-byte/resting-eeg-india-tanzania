# Results notes

Every number used in the paper goes here first, with the file it came from. Leave a cell as TBD until the script has produced it.

## Pre-registration
- Commit hash and date: 65d86f8270f48f1809e6d79fbe3fd6dbc585722e, 2026-12-08T10:29:31+08:00, tag `prereg-v1` (printed by `src/psd.py`, results/run_logs/psd.log). Committed by Claude on the researcher's instruction ("go do it yourself", 2026-12-08).
- Amendments: none yet

## Sample (results/qc_summary.csv, participants_clean.csv)
| | India | Tanzania |
|---|---|---|
| All participants | 1,000 | 1,000 |
| Adults, known age group | 700 | 990 |
| + O1 and O2 | 694 | 832 |
| + ≥ 60 s clean eyes-closed data (usable) | 680 | 786 |
| Usable eyes-open | 679 | 766 |
| Usable in both conditions (the V1 sample) | 670 | 752 |
| Mean absolute fit error ≤ 0.10 (H2b, H3–H5) | 673 | 775 |
| R² ≥ 0.90 (draft rule, robustness only) | 588 | 612 |

QC facts (results/qc_summary.csv, 2026-11-22; no spectra):
- Excluded for < 60 s clean eyes-closed data: India 14, Tanzania 46 (one Tanzanian file, sub-THMA2619, is 3 s long).
- Median clean eyes-closed data: India 176 s, Tanzania 166 s. Median share of epochs kept: 0.85 / 0.84.
- CQ at O1/O2 = 4 (maximum) in 89% (India) and 96% (Tanzania) of usable eyes-closed recordings.
- Sampling rate: 128 Hz, except 7 Indian participants at 256 Hz (sensitivity check in robustness.py).
- Median blink rate, usable recordings, eyes-closed / eyes-open: India 0.2 / 4.5 per min; Tanzania 0.0 / 5.3 per min (recomputed 2026-11-25; the earlier 4.6 / 6.0 could not be reproduced).
- Of the 60 analysable adults excluded for < 60 s clean data, 17 (India 3, Tanzania 14) have zero clean epochs. Rechecked 2026-12-08 with `models.exclusions()`: India 3 zero / 11 short; Tanzania 14 zero / 32 short; no flat or failed recordings.
- Sex missing among usable Indian participants: 9; income missing: 22. Usable aged 65+: India 1 (65–74), Tanzania 62 (65–74: 46, 75–84: 15, 85+: 1). Age groups with < 10 usable people: India 65–74 (1), Tanzania 85+ (1). (2026-12-08, `participants_clean.csv` × `qc_summary.csv`.)
- Usable researcher groups: India 6 + 'other' (7 people); Tanzania 13. Tanzanian montage families among usable: Ta1 491, Ta2 120, other 175. India montage In1 669 of 680.

## Confirmatory tests (results/confirmatory.csv, real run 2026-12-08)
Spectra: 2,911 written, 0 failed (results/run_logs/psd.log); fit failures 0 (results/fit_failures.csv). All spectra files postdate the registration commit (checked with `find -newer`).

| Test | India | Tanzania | Supported after Holm? |
|---|---|---|---|
| H1 presence, % [95% Wilson CI] | 90.3 [87.8, 92.3], n = 680; p_Holm = 5.5e-12 | 87.3 [84.8, 89.4], n = 786; p_Holm = 1.0e-6 | yes / yes |
| H2a quality OR per SD [95% CI], Firth | 0.787 [0.622, 0.995], raw p = .046, p_Holm = .27, n = 671 (corrected 2026-12-09; first run n = 650: 0.787 [0.622, 0.995]) | 1.12 [0.90, 1.40], p = .32, p_Holm = 1, n = 786 | no / no |
| H2b income slope on alpha-band power, SD per SD [90% CI] | 0.048 [−0.019, 0.114], TOST p = .099, p_Holm = .49, n = 643 | — | no (not equivalent: inconclusive) |
| Income OR for a missing peak [90% CI], Firth, estimate only | 1.01 [0.81, 1.25] (p column = TOST p against 0.80–1.25, .052) | — | — |
| H2 model used | no researcher term (C3 fallback): 66 absent of 671, 6.0 events per parameter in the full model (first run: 650, 6.6) | no researcher term (C3 fallback): 100 absent of 786, 5.9 per parameter | — |
| H3 IAF slope, Hz/decade [95% CI] | −0.085 [−0.144, −0.027], n = 600, p_Holm = .030 | −0.097 [−0.160, −0.034], n = 676, p_Holm = .021 | yes / yes |
| H4 exponent slope, /decade [95% CI] | 0.004 [−0.018, 0.025], n = 664, p_Holm = 1 | −0.043 [−0.061, −0.025], n = 775, p_Holm = 2.7e-5 | no / yes |
| H5 alpha power slope, SD/decade [90% CI] | −0.143 [−0.193, −0.093], TOST p = .92 | −0.090 [−0.132, −0.047], TOST p = .34 | no / no (not equivalent; both estimates negative) |
| Alpha-band power slope, no peak required, SD/decade [90% CI] (sensitivity) | −0.134 [−0.183, −0.086] | −0.072 [−0.110, −0.034] | — |
| V1 reactivity, % with stronger alpha eyes-closed [95% CI] | 95.2 [93.3, 96.6], n = 670 | 94.3 [92.4, 95.7], n = 752 | passes / passes |

Notes:
- H2a full model (with researcher term), Firth, sensitivity: India OR 0.79 [0.63, 1.00], p = .054 (ML unstable); Tanzania 1.15 [0.92, 1.44], p = .21.
- Holm family: 11 tests (H1 ×2, H2a ×2, H2b, H3 ×2, H4 ×2, H5 ×2). 5 of 11 supported: H1 both, H3 both, H4 Tanzania.
- Units: age in decades (midpoint centred, /10). H5 outcome z-scored within site. H2b outcome z-scored alpha-band power (7–14 Hz, 1/f removed).
- Descriptives (results/descriptives.csv): fit error median 0.056 / 0.059; fits above the 0.10 ceiling 7 / 11; R² median 0.969 / 0.957; R² < 0.90 in 92 / 174; median fitted height of the tallest alpha peak 0.88 / 0.83; IAF within 0.5 Hz of a band edge 0 / 19; median clean data 176 / 166 s; female 57% / 52%; aged 55+ 7.4% / 18.3%.
- Fits with R² < 0.90 (computed 2026-12-08 from models.load()): median exponent 0.46 (India) / 0.42 (Tanzania) vs 1.06 / 1.00 for R² ≥ 0.90; kept by the fit-error rule 88 of 92 / 172 of 174. Figure 2 middle example: fitted alpha height 0.250, exponent 0.59, fit error 0.079.
- Medians among good fits (computed 2026-12-08 from models.load()): IAF 10.08 / 10.03 Hz (alpha present); exponent 0.999 / 0.896.

## Robustness (results/robustness_summary.csv, spec_curve.csv, loro.csv, sensitivity_models.csv, sensitivity_no_quality.csv)
- Presence across 324 versions: India 69.9–99.4% (median 90.1%), Tanzania 68.8–99.3% (median 87.3%); share of versions with presence above 80%: 88.6% / 78.1%. At the pre-registered height 0.25 every version is above 80% (India min 80.3%, Tanzania min 81.7%); at 0.40 the medians are 79.2% / 75.5%.
- IAF slope negative in 100% of versions in both sites (range India −0.145 to −0.017, Tanzania −0.171 to −0.032 Hz/decade; spec_curve.csv).
- Exponent slope: negative in 100% of Tanzanian versions (−0.065 to −0.004) and in 50% of Indian versions (−0.017 to 0.013). The 18 Tanzanian versions near zero (−0.018 to −0.004) are all the 3–30 Hz knee fit on any posterior channel; all other Tanzanian versions are −0.035 to −0.065.
- Leave-one-researcher-out: presence India 89.7–91.2%, Tanzania 86.6–88.1%; IAF slope India −0.102 to −0.072, Tanzania −0.113 to −0.080; exponent slope India −0.004 to 0.016, Tanzania −0.047 to −0.039.
- Raw 7–12 Hz maximum vs specparam IAF age slope: India −0.166 vs −0.085; Tanzania −0.056 vs −0.097 Hz/decade.
- κ specparam vs SG detector: 0.66 (India), 0.68 (Tanzania); SG presence 87.1% / 82.8%.
- Presence with good fits only: 90.5% / 87.2%. Presence under the draft "any peak" rule: 97.1% / 96.2%. Mean-Welch presence 91.5% / 88.3%; κ median vs mean Welch 0.88 / 0.82.
- 128 Hz only (India n = 673): presence 90.2%, IAF −0.086, exponent 0.004, alpha power −0.142 (Tanzania unchanged, all 128 Hz).
- Null calibration, false "present": spectrum method 0.000 / 0.002; time-domain 0.000 / 0.000.
- Without the quality covariate: no conclusion changes (H3 India −0.083, Tanzania −0.097; H4 −0.001 / −0.042; H5 −0.148 / −0.088; H2b 0.048 [−0.019, 0.115]).
- Named sensitivity versions (sensitivity_models.csv): R² ≥ 0.90: H3 −0.088 / −0.076, H4 0.002 / −0.024, H5 −0.149 / −0.103. Age groups with ≥ 10 people: H3 −0.081 / −0.097, H4 0.002 / −0.042, H5 −0.147 / −0.088. H4 from 3–30 Hz fixed fit: 0.001 / −0.049. Every direction and every supported/not-supported call is unchanged.

## Exploratory (results/exploratory.csv; src/exploratory.py; no p-values)
- Ages 18–64, unadjusted, India vs Tanzania: presence 90.3% [87.8, 92.3] (n = 679) vs 87.4% [84.8, 89.7] (n = 724), difference 2.9 points [−0.5, 6.1]. IAF 10.12 [10.05, 10.20] vs 10.21 [10.11, 10.31] Hz, difference −0.09 [−0.21, 0.04]. Exponent 1.002 [0.974, 1.031] vs 0.868 [0.841, 0.895], difference 0.134 [0.095, 0.173]. Alpha power above 1/f 0.970 vs 0.972, difference −0.002 [−0.056, 0.052]. Alpha-band power 0.356 vs 0.357, difference −0.001 [−0.025, 0.022]. Median age-group midpoint within 18–64: 29.5 vs 39.5.
- Income (India, H3/H4 covariates + income): IAF −0.081 [−0.162, 0.000] Hz per SD of income rank (n = 579), −0.044 [−0.105, 0.017] per income bin; exponent 0.038 [0.010, 0.067] per SD (n = 643), 0.025 [0.005, 0.046] per bin.
- Theta peak present: India 11.6% [9.4, 14.2], Tanzania 15.0% [12.7, 17.7].
- Eyes-closed blink rate: median 0.23 / 0.00 per min; > 5 per min in 6.0% / 4.9%.
- Under-18 Indian participants: not run (excluded upstream by src/metadata.py; the derived tables hold adults only).

## Correction after review (2026-12-09)
- An independent review of the draft found that `models.h2_absence` dropped participants without income from the whole Indian H2 model (n = 650). prereg §4.7 excludes them from the income estimate only. Fixed: the confirmatory model keeps them with a missing-income indicator (n = 671; 21 without income; the 22nd also lacks sex). The first-run version ("complete cases for income") and a version without the income term are reported as sensitivity rows in confirmatory.csv. Results: confirmatory OR 0.787 [0.622, 0.995], p = .0455, p_Holm = .27; complete cases 0.787 [0.622, 0.995]; no income term 0.788 [0.622, 0.999]. No decision changed. The first-run tables are in git at commit 58694a8.
- Other post-review numbers (all from `models.load()`, 2026-12-09):
  - H4 quality coefficient: India −0.053 [−0.081, −0.025]; Tanzania −0.050 [−0.077, −0.023] (model_tables.txt). Correlation of quality with exponent among good fits: −0.13 in both sites. The quality composite loads on share kept +0.87/+0.82, interpolated share −0.88/−0.84, log line noise −0.86/−0.81, EQ +0.40/+0.35, CQ +0.18/+0.27.
  - Raw 7–12 Hz peak slope on the H3 sample (alpha present, good fit; post hoc, HC3): India −0.114 [−0.173, −0.055] (n = 600); Tanzania −0.109 [−0.160, −0.057] (n = 676). The pre-registered raw slope over all usable recordings is −0.166 / −0.056.
  - Presence at the fixed 0.25 threshold across the other settings: India 80.3–96.0%, Tanzania 81.7–96.1% (spec_curve.csv).
  - Figure 2 examples: clear peak from Tanzania (fit error 0.069); weak peak from India (0.079); no peak from Tanzania (highest R², fit error 0.042).

## Deviations from the pre-registration
- None in the analysis. Cosmetic: figure layouts (fig5, fig6) changed after the run; src/exploratory.py written after the registration for the section 9 analyses, which the plan names but did not code.

---

# Number ledger for `paper/main.tex` (draft of 2026-11-25)

Every number in the draft, with its source. "Sim" = `notes/simulation_validation.md`, computed from `results/simulation/*.csv`. "CC" = `notes/citation_check.md` (verified quotes with URLs). Real-data outcome numbers are in the results sections above (run of 2026-12-08).

## Literature (Introduction, Data)
| Number or claim in the draft | Source |
|---|---|
| 402 adults, 48 settlements, Tamil Nadu, 14-channel Emotiv EPOC | Parameshwaran & Thiagarajan 2017 (v2, 2019), Methods/Results; CC item c |
| "largely undetected…" (quote); 20% no oscillation in any channel; 40% vs 93.3% above the noise level; "a very broad continuum…" (quote) | same; CC item c |
| Peaks located with the second derivative of the PSD | same, Methods; CC item c |
| 1,199 adults, rural Haryana; alpha peak in 71.3% of eyes-closed recordings; "above the background envelope" | Bhavnani et al. 2022, abstract, Table 3, Methods; CC item a. Note: the 71.3% is of N = 1,194 adult eyes-closed recordings |
| 61 of 63 healthy adults (97%) | Corcoran et al. 2018, abstract; CC item b (97% = 61/63 = 96.8%, our arithmetic) |
| IAF slower in older age | Klimesch 1999 (review); Cesnaite et al. 2023 abstract; Merkin et al. 2023 abstract; CC items e, f |
| Exponent lower (flatter) in older adults | Voytek et al. 2015 abstract; Donoghue et al. 2020 Results; CC item g |
| Merkin and Cesnaite: no age difference in adjusted alpha power; Tröndle: overestimated but still present | abstracts; CC items e, f |
| 7,933 participants; one headset model and protocol; non-specialist field researchers; 12 per country; 2 weeks of training | Vianney et al. 2025, abstract and Methods; CC item d |
| Emotiv FLEX 2 Gel, 16 of 32 electrodes, ear-clip reference; 3 min eyes closed, 3 min eyes open; paper states 256 Hz | Vianney et al. 2025, Methods; CC item d |
| Raw peak = maximum in 7–12 Hz; falls with age in both countries | Vianney et al. 2025, Methods/Results; CC item d |
| Written consent; ethics approvals in India and Tanzania | Vianney et al. 2025, Methods; CC item d |
| Dataset: v1.0.0, 4 Feb 2026, CC0, 2,000 participants, three conditions | OpenNeuro / DataCite; CC item h; `data/ds007358/dataset_description.json` |
| Multinational norms pool different recording systems (Li et al. 2022) | PROPOSAL.md states "nine countries, 12 devices"; these two counts were NOT re-verified, so the draft gives no counts. Verify before adding numbers |

## Sample and QC (Data, Methods)
| Number | Source |
|---|---|
| 1,000 / 1,000; adults 700 / 990; with O1+O2 694 / 832; usable 680 / 786; both conditions 670 / 752 | `results/participants_clean.csv`, `results/qc_summary.csv` (recomputed 2026-11-25) |
| 225 under 18, all Indian | `participants_clean.csv` (`age_group` "<18") |
| 60 excluded for < 60 s; 17 with no clean epoch | `qc_summary.csv` (ec, analysable, not usable: 14 + 46; `clean_sec` = 0: 3 + 14) |
| 128 Hz; 256 Hz for 7 Indian participants | `qc_summary.csv` (`sfreq`, usable ec) |
| India 10 layouts, 981 with the main one; Tanzania 136 layouts, 8–18 electrodes | `results/montage_census.csv` |
| 305 of 680 (45%) Indian and 151 of 786 (19%) Tanzanian usable participants aged 18–24; aged 65+: 1 and 62 | `qc_summary.csv` + `participants_clean.csv` (age groups of usable ec) |
| Income missing for 22 of 680; 436 of 658 in the two lowest of seven bins | same (usable Indian ec: `<1250` 140, `1250-3750` 296) |
| Median clean data 176 s / 166 s; median share of epochs kept 0.85 / 0.85 | `qc_summary.csv`, usable ec |
| CQ at maximum in 89% / 96% | `qc_summary.csv`, usable ec, `CQ_roi == 4` |
| Offset about 0.16 log10 lower with an uncorrected median | log10(ln 2) = −0.159 (property of the median of an exponential distribution) |

## Simulation (Methods 3.7, Results 4.1, Abstract, Discussion)
All from `results/simulation/exp_A.csv … exp_K.csv` via `summary.csv`; tables in Sim sections 2–6.
| Number | Source |
|---|---|
| Design: recordings per experiment (5,120; 800; 1,200; 720; 800; 1,600; 560; 480; 960; 960; 3,600) | `results/simulation/run.log`; exp_K has 36,000 fits = 3,600 recordings × 10 |
| False present 75 / 74 / 73 / 75% (30–180 s); range 65–88% over 16 cells | exp_A, true height 0; Sim section 2 |
| 83 / 78 / 74% in the independent set | exp_K, variant median, min height 0.1, threshold 2 |
| Detection table (heights 0.05–0.2) | exp_A; Sim section 2 |
| Median fit error 0.069 / 0.049 / 0.040 | exp_A and exp_K `fit_error` by length |
| 29 bins in 7–14 Hz | (14 − 7) / 0.25 + 1 |
| False peaks: median fitted height 0.13; 28% below 0.1 | exp_A, true height 0, detected |
| SG detector: 32 / 19 / 26% false; 98–99% at 0.2; 61–86% at 0.1 | exp_A |
| Rules table; chance-peak 95th percentiles 0.25 / 0.17 / 0.13 | exp_K; Sim section 3 |
| Exponent bias 0.014–0.028; SD 0.055 / 0.037 / 0.030 | exp_A; Sim section 4 |
| IAF errors (0.36 / 0.27 / 0.24 Hz at 0.3; 0.25 / 0.19 / 0.19 at 0.5; > 1 Hz rates) | exp_A; Sim section 4 |
| Height overestimate 0.02–0.08 | exp_A (`alpha_pw` − truth, heights 0.2–0.3, ≥ 60 s) |
| Cohort table; 1.1% false absent; 43% / 48% false present; income 0.72–1.55 with 20 of 400; adjusted p = 0.24 | `data/sim/cohort/results/recovery.csv` and `confirmatory.csv` (git-ignored; regenerate with `src/simulate.py cohort --root data/sim/cohort --n-per-site 400 --no-grid`, seed fixed) |
| R² < 0.90 in 94 / 58 / 4% for exponent 0.5 | exp_A |
| Noise floor: exponent −0.20 to −0.27 (40 Hz), −0.35 to −0.44 (25 Hz), about −0.6 (15 Hz), about −0.9 (8 Hz); 43% detection; false present 38 / 23 / 10 / 13% | exp_C |
| Low-pass: +0.22 (43 Hz), +0.78 (35 Hz) | exp_D |
| Window edges: 95% and 93% reported, about 30% wrong by > 1 Hz | exp_E |
| Intermittent alpha: 0.34 / 0.39 at 50%; 0.17 / 0.20 at 20% | exp_F (0.6 + `alpha_pw_bias`) |
| Artefacts: 10% fine; 30%: exponent −0.6 to −0.7, median R² 0.3 | exp_I |
| Line noise up to 200 µV: no effect | exp_B |
| Knee: exponent SD up to three times larger; 3–30 Hz: 91% false present | exp_J |

## Open points for the researcher
- The draft could not be compiled here (no LaTeX on this machine). Brace and environment counts are balanced; compile it once and fix any error.
- `[AUTHORS — TBD]` and `[AI-USE STATEMENT — TBD]` are placeholders. The text of the draft and all code were written by an AI assistant (Claude); the statement must say so. **Update 2026-12-09:** the author states that they drafted the manuscript; the AI-use statement and author contributions in `main.tex` now say so, on the author's instruction.
- After the real run (2026-12-08) the remaining `\TBD{}` markers are for the researcher: archive DOI, competing interests, funding, and whether the identifier prefix really marks the field researcher (data owners). Plus the author and AI-use placeholders.

## Added 2026-12-08: decisions and dress rehearsal

- The researcher accepted every recommendation of `notes/prereg_review.md` (instruction in the session of 2026-12-08: "Do as you have recommended"). Applied in `src/config.py` and `preregistration/prereg.md` (still DRAFT and uncommitted).
- New references: firth1993, peduzzi1996 (`notes/citation_check.md`, 2026-12-08).
- Dress rehearsal with the accepted settings (simulated, 150 per site, `SIM_ROOT=data/sim/study_v1 sh run_all.sh`; git-ignored, regenerate with that command): false "present" among no planted alpha 0% (both sites); false "absent" among planted alpha 6.4% (India) and 11.5% (Tanzania), of which peaks of true height ≥ 0.3: 1.0% and 1.9%; H3 slope −0.18 / −0.18 (planted −0.12, CIs include it); H4 −0.064 / −0.052 (planted −0.06); H5 −0.015 / 0.018 (planted 0). Source: `data/sim/study_v1/results/recovery.csv`. Not used in the paper so far.
