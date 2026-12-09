# bioRxiv submission checklist

Prepared 2026-12-09 by the AI assistant. The researcher submits; the agent does not.

bioRxiv's own submission pages refuse automated reading, so the requirements below
come from secondary guides and general knowledge of bioRxiv. **Check each item against
the live bioRxiv submission form before uploading.**

## What is ready

- `paper/main.pdf`: one self-contained PDF of about 0.26 MB. Build it with
  `cd paper && tectonic -X compile main.tex`. It contains:
  - the title, author block, abstract, keywords, body, embedded figures and tables,
    statements and references;
  - continuous line numbers;
  - a running head and page numbers.
  bioRxiv does not take LaTeX source. Upload the PDF.
- `paper/biorxiv_abstract.txt`: a plain-text abstract (no LaTeX) to paste into the form.
  It is about 2,430 characters. If the form has a lower limit, shorten it there
  and in main.tex in the same way.
- **Ethics statement:** gives the original study's consent and its two approval numbers.
  They were verified against Vianney et al. 2025 (see notes/citation_check.md).
- **Data and code availability, and software versions:** both are stated.

## The researcher must do before uploading

1. **Fill in every `[TBD: …]` and both placeholders.** No red text may remain in the PDF.
   Run `grep -n "TBD" paper/main.tex`; it should print nothing.
   - **Authors, affiliations, and the corresponding author with an e-mail address.**
     Every listed author must agree to posting.
   - **Author contributions:** use CRediT roles.
   - **Use of AI tools:** state what Claude did. It drafted the pre-registration, wrote
     and ran the code, made the figures and checked the references. Also state what the
     author did: drafted the manuscript and approved the work (author's statement,
     2026-12-09). bioRxiv (openRxiv) allows AI assistance, but named human authors must
     take responsibility. AI tools cannot be authors.
   - **Competing interests:** bioRxiv's form asks for these.
   - **Funding:** write "none" if there was none.
   - **Ethics:** say whether your institution required review of this secondary
     analysis.
   - **Participant-ID prefix (Methods):** confirm with the data owners whether it marks
     the field researcher, or correct the text.
   - **Archive DOI:** get it from Zenodo, linked to the GitHub repository.
2. **Remove the draft header comment** at the top of main.tex (optional; it is not
   visible in the PDF).
3. **Recompile, then read the whole PDF once.**

## Choices on the submission form

- **Server:** bioRxiv. This is a non-clinical secondary analysis of EEG from healthy
  adults, so medRxiv (clinical and health research) is not needed.
- **Subject area:** Neuroscience.
- **Article type:** New Results.
- **Licence:** choose one, e.g. CC BY 4.0, which allows the widest reuse. The licence
  cannot be made more restrictive after posting.
- **Pre-registration:** cite the registration commit and tag (65d86f8, `prereg-v1`) in
  the cover note, if the form offers one.
- **Supplementary files:** none are needed. The code, the derived tables and the
  simulation outputs are in the repository.
- **Journal:** if you plan to submit to a journal at the same time, check that it
  accepts preprints. Most neuroscience journals do.
