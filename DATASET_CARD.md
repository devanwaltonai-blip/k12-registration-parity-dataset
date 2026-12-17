# Dataset Card: U.S. K–12 School Registration Parity Dataset (2026)

## Summary
This dataset provides a deterministic, zero-AI-coder audit of **963 paired English and Spanish student registration packets** collected in December 2026 from **683 U.S. public school districts** across 49 states and the District of Columbia, linked to federal NCES 2025–26 district directory records (`907` pairs matched to operational school counts). It also includes supplemental audits of **75 transfer and school choice pairs** (adding Vermont for 50-state + D.C. coverage), **27 charter school enrollment pairs**, and **18 single-file unified bilingual PDFs**.

## Key Empirical Observations
1. **Widespread within-district disparity:** **58.7% of districts (401 of 683)**—and **57.8% of pairs (557 of 963)**—exhibit at least one objective Spanish-disadvantaging parity gap. Every paired check favors English at exact McNemar $p \le .002$ (and $p \le .004$ when restricted to one pair per district).
2. **Screen-reader language mislabeling (ADA Title II defect):** Only **5.3% (51/963)** of Spanish packets declare Spanish (`/Lang = es*`), whereas **28.5% (274/963)** are actively mislabeled as **English** (`/Lang = en*`). Among the 378 districts that properly labeled their English PDF as English, **62.7% (237)** left the Spanish copy mislabeled as English.
3. **Untranslated civil-rights & legal gatekeeper pages:** **27.2% (262/963)** of Spanish packets contain at least one embedded English-only page (`794` pages total; stable at `25.4%–28.1%` across cutoffs). Of those 262 affected packets, **89% (`232`)** leave a parent signature or legal consent page in English, **72% (`189`)** leave health/immunization forms in English, **27% (`72`)** leave Medicaid billing consent, **19% (`51`)** leave FERPA records releases, **10% (`26`)** leave McKinney-Vento temporary housing forms, and **10% (`25`)** leave home language surveys in English.
4. **Digital fillability & edition lag:** English PDFs are digitally fillable **36.0% vs. 30.3%** (`80` EN-only fillable vs. `25` ES-only, `3.2:1`). Among 438 dated pairs, Spanish packets cite an outdated school year **7.2× more often** (`36` vs. `5`), lagging up to 4 years behind English.
5. **The district-scale paradox:** Small districts (1–5 schools, `n = 357`) show the highest rate of embedded English-only pages (**32.5%** vs. **15.2%** in very large districts), whereas very large districts (41+ schools, `n = 92`)—the group most likely to fall under the earlier ADA Title II WCAG 2.1 AA deadline (**April 26, 2027**, for districts serving 50,000 or more people; April 26, 2028 for smaller ones)—show the highest rate of mislabeling Spanish PDFs as English (**38.0%** vs. **26.9%** in small districts).
6. **Workflow mechanism:** Among 357 Spanish PDFs exported from **Microsoft Office**, **59.1%** inherit `/Lang = en` (only `3.4%` declare Spanish) because staff overwrite English templates without changing document language settings.

## Collection, Provenance & Limitations
- **Convenience sample:** Captures publicly downloadable district PDFs posted online as of December 2026; does not represent login-gated enrollment portals (e.g., PowerSchool, Infinite Campus), paper-only office intake, or bilingual front-desk assistance.
- **Conservative linguistic lower bound:** Page-level language detection flags whole English-only pages embedded in Spanish packets; it does not evaluate subtle semantic translation errors or single untranslated lines on mostly Spanish pages.
- **No copyrighted PDF redistribution:** Raw third-party district PDFs and raw extracted text passages are intentionally excluded. Source URLs and SHA-256 hashes preserve full provenance.
- **No AI coders:** Every measurement in this release is deterministically computed from PDF binaries and transparent function-word/regex rules.

## Maintainer
Devan Walton (University at Albany) · ORCID: [0009-0009-4905-7976](https://orcid.org/0009-0009-4905-7976)
