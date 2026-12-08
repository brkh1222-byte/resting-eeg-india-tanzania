# Pre-registration: Is Alpha Really Missing?

**Registered 2026-12-08.** Drafted by an AI assistant (Claude) under the researcher's direction on 2026-11-22 and revised on 2026-12-08 to include the researcher's decisions on the review in `notes/prereg_review.md` (all recommendations accepted). On 2026-12-08 the researcher instructed the assistant to remove the draft mark, commit, push and tag this version. After this commit the file is never edited; changes go in dated amendments in `preregistration/amendments/`.

- **Title:** Periodic and aperiodic resting EEG across age and income in adults from India and Tanzania: a pre-registered reanalysis of OpenNeuro ds007358
- **Author:** [AUTHORS — TBD]. The text of this document and the analysis code were drafted by an AI assistant (Claude, Anthropic) under the researcher's direction; the researcher accepted the decisions it records and authorised its registration.
- **Data:** OpenNeuro ds007358 v1.0.0, CC0, doi:10.18112/openneuro.ds007358.v1.0.0
- **Code:** this repository; analysis settings in `src/config.py` (must match this document)
- **Registration:** this file is committed, pushed to the public GitHub repository and tagged `prereg-v1` before `run_all.sh` is started on the real data. The tag's commit hash is quoted in the paper.

## 1. What we knew and saw before writing this

- **Published results on these data:** Vianney et al. (2025, *eNeuro*) report raw alpha peak frequency (7–12 Hz, no 1/f model) by age group in both countries.
- **Related studies:** Parameshwaran & Thiagarajan (2017, bioRxiv) and Bhavnani et al. (2022) report alpha detection rates in Indian samples.
- **Known but not read:** Thiagarajan et al. (2026), "Building scalable neuroimaging programs across diverse human environments", *Nature Neuroscience* 29:767–771, doi:10.1038/s41593-026-02215-1, by the dataset's authors. It is behind a paywall and has no public abstract. We have not seen whether it reports results on these recordings.
- **Metadata inspected:** `participants.tsv` and all eyes-closed `channels.tsv` files. Montage census: India has 10 electrode layouts, one of which covers 981 of 1,000 participants; Tanzania has 136 layouts.
- **Raw signal inspected:** one EDF file, opened only to check units and the ranges of the quality channels.
- **Code tests:** the analysis code was tested on simulated spectra, simulated recordings and simulated participant tables only.
- **Simulation study (before this file was committed):** 11 experiments on simulated recordings with known ground truth (`notes/simulation_validation.md`). Its findings shaped the presence rule (section 6), the fit-quality rule (section 4.5), the H2b outcome (section 3) and the null calibration (section 8.5).
- **Quality-control tables computed (2026-11-22, before this file was committed):** `src/preprocess.py` was run on all 3,052 eyes-closed and eyes-open recordings of the 1,526 analysable adults. It produces only time-domain quality measures (recording length, epochs kept, clean seconds, EQ/CQ, interpolated share, blink rate, broadband O1/O2 standard deviation). We saw these summaries:
  - usable eyes-closed recordings: India 680 of 694, Tanzania 786 of 832. Of the exclusions, 3 Indian and 14 Tanzanian recordings have no clean epoch at all, and 11 and 32 have some but fewer than 60 s;
  - participants usable in both conditions (for V1): India 670, Tanzania 752;
  - CQ at O1/O2 is at its maximum (4) in 89% (India) and 96% (Tanzania) of usable recordings;
  - 7 Indian participants were recorded at 256 Hz; all other recordings are 128 Hz;
  - median eyes-open blink rate among usable eyes-open recordings is 4.5 (India) and 5.3 (Tanzania) per minute.
- **Sampling rate and headset:** the public files are at 128 Hz, although the source paper states that the data were downsampled to 256 Hz and describes a 16-electrode Emotiv FLEX 2 Gel montage, while most Indian files have a 14-channel EPOC-style layout. The reason is unknown and is a question for the data owners. We therefore do not assume identical hardware across sites.
- **Not yet done:** no power spectrum, specparam fit or outcome variable has been computed from the real data. The pipeline scripts refuse to compute spectra until this file is committed (`src/prereg_guard.py`).

## 2. Research questions

1. **Primary:** Once the aperiodic (1/f) background is modelled, how often is an eyes-closed occipital alpha peak present in adults from India and Tanzania? Where it is missing, is this explained by recording quality? Is alpha power related to income?
2. **Secondary:** Within each country, how do individual alpha frequency (IAF), alpha power above the background, and the aperiodic exponent change with age?

## 3. Hypotheses (confirmatory)

| # | Hypothesis | Test and decision rule |
|---|---|---|
| H1 | An eyes-closed alpha peak (definition in section 6) is present in more than 80% of usable recordings, in each site | Wilson 95% CI lower bound > 0.80; the one-sided exact binomial test vs 0.80 enters the Holm family |
| H2a | Better data quality predicts fewer missing peaks, in each site | Firth-penalised logistic regression; quality odds ratio < 1 with two-sided p < .05 |
| H2b | In India, income has no meaningful association with alpha power once quality is controlled | Outcome: 1/f-removed log10 power averaged over 7–14 Hz (z-scored within site), all usable recordings with an acceptable fit (section 4.5), whether or not a peak is detected. The 90% CI of the income slope (SD of band power per SD of within-site income rank) lies within ±0.10 SD per SD of income rank (TOST, α = .05) |
| H3 | IAF decreases with age, in each site | Age slope < 0, one-sided p < .025 |
| H4 | The aperiodic exponent decreases with age, in each site | Age slope < 0, one-sided p < .025 |
| H5 | Alpha power above the 1/f background shows no meaningful change with age, in each site | 90% CI of the standardised age slope lies within ±0.10 SD per decade (TOST, α = .05) |
| V1 | (Validity check, not in the Holm family) Alpha is stronger eyes-closed than eyes-open | Share of participants with log10(EC/EO) > 0; Wilson 95% CI lower bound > 0.80 |

- **Income:** tested in India only, because Tanzanian income is almost entirely one bin ("<1000") or missing. Between-site differences are exploratory and descriptive (section 9).
- **Why H2b uses band power:** an equivalence test on the odds ratio for a missing peak cannot succeed with this sample even if the true effect is exactly zero. With 658 Indian participants in the model, the chance that its 90% CI fits inside 0.80–1.25 is about 0% if 10% of peaks are missing and about 54% if 30% are (`notes/prereg_review.md`, item A2). The odds ratio of income for a missing peak is still estimated in the H2 model and reported with its 90% CI, without a pass/fail rule.
- **H5 may fail for a substantive reason:** studies disagree on whether aperiodic-adjusted alpha power changes with age (no change: Merkin et al., 2023; Cesnaite et al., 2023; a smaller but still present decline: Tröndle et al., 2023).

## 4. Sample and exclusions

1. **Participants:** all participants in ds007358 v1.0.0 who meet all of:
   - an adult age group (18–20 to 85+; the stray label "21" counts as 21–24);
   - an eyes-closed recording that contains both O1 and O2;
   - at least 60 s of clean eyes-closed data after epoch rejection (section 5);
   - O1 and O2 not flat (SD ≥ 1 µV after filtering).
2. **Expected numbers:** 694 Indian and 832 Tanzanian adults meet the first two rules (from metadata); 680 and 786 meet all four (QC tables).
3. **Eyes-open data:** an eyes-open recording is used for V1 only. It must contain O1 and O2 and meet the same 60 s and flatness rules. V1 therefore uses participants usable in both conditions (India 670, Tanzania 752).
4. **Excluded groups:** participants under 18 (225, all Indian) and those with no age group are excluded from all confirmatory analyses.
5. **Named exclusion categories** (reported by site in `results/exclusions.csv` and figure 1): processing error; flat O1/O2; no clean epoch at all; some clean epochs but fewer than 60 s.
6. **Fit quality:**
   - H1, H2 and V1 use all usable recordings regardless of fit quality, so that poor fits cannot be quietly removed from the "absent" group. A failed specparam fit counts as "no peak" in H1, H2 and the robustness grid, and is listed in `results/fit_failures.csv`.
   - H2b and H3–H5 use fits with a mean absolute fit error ≤ 0.10 log10 power. (In simulation the 99th percentile of this error for clean data is 0.08 at 60 s and 0.05 at 180 s, so the ceiling flags only genuinely poor fits.)
   - We do not use an R² floor for the confirmatory tests, because R² depends on the exponent: a well-fitted flat spectrum has little variance to explain. In simulation, perfectly fitted spectra with exponent 0.5 fall below R² = 0.90 in 94% of 60 s recordings, while spectra with exponent ≥ 1.5 never do. An R² floor would therefore select on the H4 outcome. R² ≥ 0.90 is kept as a named robustness version (section 8.7).
   - The number of fits above the error ceiling, and below R² = 0.90, is reported by site.
7. **Missing values:**
   - sex missing → excluded from every model, since all models include sex. In India this affects 9 usable participants, so H1 has n = 680 and the models have n ≤ 671;
   - income missing → excluded from H2b and from the income estimate in the H2 model only (22 usable Indian participants).

## 5. Preprocessing (MNE-Python 1.10.1)

1. **Channels:** keep EEG channels only, and store the Emotiv quality channels (CQ_, EQ_) separately. The firmware counters `FwBufferSize` and `FwClockTime` are not electrodes and are dropped.
2. **Sampling rate:** recordings are analysed at their native rate (128 Hz; 256 Hz for 7 Indian participants). With 4 s epochs the frequency resolution is 0.25 Hz at both rates, and the 2–40 Hz fit range is below both Nyquist frequencies. A sensitivity analysis repeats H1 and H3–H5 without the 256 Hz participants.
3. **Filter:** band-pass 1–45 Hz (FIR, firwin).
4. **Epochs:** 4 s long, 50% overlap.
5. **Epoch rejection:** reject an epoch if (a) it contains any interpolated or saturated sample (Emotiv flags), or (b) its log-variance on O1 or O2 is a within-person robust z-score above 3. Rule (a) is conservative: when flags are spread evenly through a recording it can reject every epoch, even though only 2–34% of samples are flagged. Such recordings are reported as the named category "no clean epoch at all".
6. **Quality metrics:**
   - mean EQ and CQ at O1/O2
   - share of epochs kept
   - share of interpolated samples
   - 50 Hz line-noise ratio: Welch power at 48–52 Hz divided by power at 40–45 Hz, on unfiltered O1/O2 over the whole recording (including rejected epochs)
   - frontal blink rate: peaks > 75 µV in a 1–8 Hz band, at least 0.3 s apart, on the first available of AF3, AF4, Fp1, Fp2
7. **Quality composite:** the first principal component of z-scored EQ_roi, CQ_roi, share of epochs kept, interpolated share and log line-noise ratio. It is computed within each site and signed so that higher means better quality. A missing component value is replaced by the site mean. CQ is at its maximum in 89–96% of recordings and therefore carries little information.

## 6. Spectra and outcome definitions

- **Spectrum:** for each accepted epoch, a Hann-windowed periodogram (resolution 0.25 Hz); then the median across epochs. The primary region averages the O1 and O2 spectra (linear power). The median is not bias-corrected, so offsets are about 0.16 log10 lower than mean-Welch offsets and are not comparable with them. Exponents and peak heights are unaffected.
- **specparam (fooof 1.1.1) primary settings:**
  - fit range 2–40 Hz
  - aperiodic mode "fixed"
  - peak width limits 1–8 Hz
  - maximum 6 peaks
  - minimum peak height 0.1 log10 power (applied by the algorithm while it searches for peaks)
  - peak threshold 2 SD
- **Alpha present:** the tallest fitted peak with centre frequency in 7–14 Hz (both ends included) has a **fitted height of at least 0.25** log10 power above the aperiodic fit.
  - *Why:* the drafted rule ("any peak returned in 7–14 Hz") said "present" in 73–83% of simulated 128 Hz recordings with no alpha, at every length from 30 to 180 s, because of the random scatter of a 0.25 Hz-resolution spectrum from 1–3 minutes of data. With the 0.25 fitted-height rule, false "present" was 4% at 60 s and about 0% at 120–180 s, and peaks with a true height of 0.3 or more were detected in 98–100% of recordings (`notes/simulation_validation.md`).
  - *What it means:* "present" means a sustained alpha peak about twice the background power or more (10^0.25 ≈ 1.8). Peaks of true height 0.1–0.2 cannot be separated from chance with this much data at any threshold, so weaker alpha is below the resolution of the data, not "absent".
  - *Intermittent alpha:* the median across epochs lowers the fitted height of alpha that is present only part of the time (simulation: true 0.6 on 50% of the time gives a fitted height of 0.34). "Present" therefore refers to alpha that is sustained over the recording. Mean-Welch spectra are a robustness version (section 8.8).
  - The drafted "any returned peak" rate is reported descriptively for comparison with earlier studies.
- **IAF, alpha power, alpha bandwidth:** centre frequency, fitted height above the aperiodic fit, and width of the tallest peak, for recordings where alpha is present. We report how many IAF estimates fall within 0.5 Hz of either edge of the window, where simulation shows the frequency is less accurate.
- **Alpha-band power (no peak required):** the mean of the 1/f-removed log10 spectrum over 7–14 Hz, defined for every fitted recording. It is the H2b outcome and the companion to H5 (section 8.9).
- **Exponent and offset:** taken from the aperiodic fit. Exponents are comparable within this dataset but not with laboratory values: in simulation, broadband sensor noise flattened the fitted exponent by 0.2–0.9, and a low-pass filter inside the fit range steepened it by 0.2–0.8. Neither is known for this headset.
- **Reactivity:**
  - log10(EC/EO) = the mean of the 1/f-removed spectrum within IAF ± 2 Hz, eyes closed minus eyes open, with each condition fitted separately;
  - the IAF used is the eyes-closed one;
  - if there is no eyes-closed peak, the window is centred on 10.5 Hz.
- **Age:** age-group midpoint in years (19, 22.5, 29.5, 39.5, 49.5, 59.5, 69.5, 79.5, 87), centred and divided by 10, so slopes are per decade.
- **Income:** within-site rank of the income bin, computed over the 694 analysable Indian adults and then z-scored. 436 of the 658 Indian participants in the model are in the two lowest bins, so the rank behaves almost like a three-level variable. The ordinal bin index (0–6) is an exploratory alternative.
- **Researcher:** the letters of the subject ID, assumed to identify the field researcher. Groups with fewer than 10 analysable people are merged into "other".
- **Montage family (Tanzania):** the two most common montages among analysable participants (Ta1, Ta2), plus "other". The third most common Tanzanian montage has no O1/O2.

## 7. Statistical models (statsmodels 0.14.5), fitted separately per site

| Test | Model |
|---|---|
| H1 | Proportion present; Wilson CI; one-sided exact binomial test vs 0.80 |
| H2a | Logistic, Firth's penalised likelihood: absent ~ quality + age + sex + researcher [+ montage family in Tanzania] [+ income rank in India]. The ordinary maximum-likelihood fit is reported as a sensitivity analysis |
| H2b | OLS with HC3 SEs, India: z-scored alpha-band power ~ income rank (z) + age + sex + quality + researcher, all usable recordings with fit error ≤ 0.10 |
| H3 | OLS with HC3 SEs: IAF ~ age + sex + quality + researcher [+ montage family], participants with alpha present and fit error ≤ 0.10 |
| H4 | Same model with the exponent, all participants with fit error ≤ 0.10. The quality coefficient is reported |
| H5 | Same model with z-scored alpha power (within site), participants with alpha present and fit error ≤ 0.10; TOST on the age slope |
| V1 | Proportion with log10(EC/EO) > 0; Wilson CI |

- **Researcher effects:** researcher is a fixed effect because there are too few clusters for random effects: in the usable sample, 6 groups plus a small "other" group (7 people) in India, and 13 groups in Tanzania.
- **Why Firth for H2:** with few missing peaks and 8–17 covariates, the ordinary logistic fit is fragile and fails completely under separation (for example, a researcher group with no missing peaks). Firth's estimates stay finite.
- **Fallback for H2 when events are few:** if the smaller outcome class (missing or present peaks) has fewer than 10 cases per model parameter (intercept excluded) in the full model, the confirmatory H2 model drops the researcher term. The researcher term stays in every other model. Both H2 models are always reported, and the one not used for the decision is labelled a sensitivity analysis.
- **A model that cannot be estimated:** a confirmatory model that cannot be fitted stays in the Holm family with p = 1 and is reported as "not supported: model not estimable".
- **Multiplicity:** Holm correction across the 11 confirmatory tests: H1 ×2, H2a ×2, H2b ×1, H3 ×2, H4 ×2, H5 ×2. The p-value entering the family is:
  - H1, H3, H4: twice the one-sided p (so that it is judged against .05; for H1 the exact one-sided binomial p);
  - H2a: the two-sided p;
  - H2b, H5: the TOST p (the larger of the two one-sided p-values).
  
  A hypothesis is supported only if **its own decision rule (section 3) holds and its Holm-adjusted p is below .05**. V1 is outside the family.
- **Selection in H5:** H5 is conditional on a detected peak. With the 0.25 presence rule, people with weak alpha drop out of H5, and if weak alpha is more common in older people the slope is biased towards zero. This is a limitation; the alpha-band power companion (section 8.9) does not condition on a peak.

## 8. Robustness (pre-specified, reported in full)

1. **Specification curve:** every combination of
   - region: O1+O2 average; O1/O2/P7/P8 average where available; any posterior channel (present if any posterior channel has a peak meeting the rule; IAF and power from the channel with the tallest such peak; exponent = mean over channels; fit error = maximum over channels). The last version has several chances to find a peak and therefore a higher false-positive rate by construction;
   - fit range: 2–40, 1–40, 3–30 Hz. The 1–40 Hz version includes the edge of the 1 Hz high-pass filter, so its lowest bins are attenuated;
   - aperiodic mode: fixed, knee;
   - minimum fitted height for "present": 0.15, 0.20, 0.25, 0.30, 0.35, 0.40 log10 power (the search settings stay as in section 6);
   - fit-error ceiling: 0.10, 0.15, none. Without a ceiling every recording is kept and failed fits count as "no peak", as in H1.
   
   That gives 324 versions per site. Report the presence rate and the IAF and exponent age slopes across all of them. The version matching H1 is "O1+O2, 2–40 Hz, fixed, 0.25, no ceiling".
2. **Leave-one-researcher-out** refits of H1, H3 and H4.
3. **Raw peak pick** (tallest point in 7–12 Hz of the raw spectrum, as in Vianney et al.) versus specparam IAF.
4. **Second detector:** a Savitzky-Golay peak detector adapted from the restingIAF approach (Corcoran et al., 2018; our implementation in `src/fit_specparam.py::sg_detect`). Report Cohen's κ with specparam. In simulation this detector says "present" in 19–32% of recordings with no alpha; this rate is reported next to κ.
5. **Null calibration:** the false "present" rate of the presence rule actually used, on aperiodic-only data. Primary version (time domain): for 500 participants drawn per site, a recording with that participant's exponent, offset and number of clean seconds but no alpha is synthesised at 128 Hz and sent through the whole pipeline (filter, epochs, median Welch, fit). The drafted spectrum-domain version (white noise in log power, with SD equal to the observed fit error) is also reported. It understates the noise, since the fit error is a mean absolute error (about 0.8 × the SD) and a median periodogram does not produce white noise in log power.
6. **Quality adjustment:** H2b and H3–H5 repeated without the quality covariate. (H2a cannot be run without quality.)
7. **Named sensitivity versions of H3–H5:**
   - fit quality R² ≥ 0.90 instead of the fit-error ceiling (the drafted rule);
   - without age groups that have fewer than 10 usable people at a site (from the QC tables: India 65–74, 1 person; Tanzania 85+, 1 person), since single people at the extremes have high leverage on a linear age slope;
   - H4 with the exponent from a 3–30 Hz fit (O1+O2, fixed mode), which avoids most of the range where filters and sensor noise change the exponent.
8. **Mean-Welch spectra:** presence rate under the mean across epochs instead of the median, with κ against the primary rule.
9. **Alpha-band power without a detected peak:** the H5 model with the alpha-band power outcome (section 6), all participants with an acceptable fit.
10. **256 Hz participants:** H1 and H3–H5 without the 7 Indian participants recorded at 256 Hz (section 5.2).
11. **Descriptive comparison:** presence under the drafted rule (any returned peak in 7–14 Hz).

## 9. Exploratory analyses (labelled as such)

- Between-site comparison for ages 18–64, descriptive only, with CIs and no p-values.
- Income vs IAF and exponent (India); the ordinal income bin index as an alternative to the rank.
- Under-18 Indian participants (descriptive).
- Theta peaks.
- Blink rate as an eyes-closed compliance check.

## 10. Interpretation and framing

- **Site differences:** described as differences in environment, recording context (montage, operators, setting, season) and data quality, never as innate or racial traits.
- **"Absent" alpha:** a recording without a peak that meets the presence rule is described as having no detectable sustained alpha peak at this resolution, not as lacking alpha.
- **Figure 2:** the example fits are extremes (largest peak, smallest peak, best-fitting recording without a peak), and the caption says so.

## 11. Deviations

Any change after commit is recorded as a dated amendment file with the reason, and listed in the paper.
