# Beyond "Spanish Available": U.S. K–12 School Registration Parity Dataset (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25312692.svg)](https://doi.org/10.5281/zenodo.25312692)
[![Interactive Explorer](https://img.shields.io/badge/Interactive%20Site-GitHub%20Pages-1F4E79)](https://devanwaltonai-blip.github.io/k12-registration-parity-dataset/)
[![Data License: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Code License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--4905--7976-A6CE39.svg)](https://orcid.org/0009-0009-4905-7976)

**Explore the interactive dataset, U.S. state map, and searchable 683-district table:**  
👉 **[https://devanwaltonai-blip.github.io/k12-registration-parity-dataset/](https://devanwaltonai-blip.github.io/k12-registration-parity-dataset/)**

---

## Overview

A school district can post a "Spanish Registration Packet" link on its website and still hand multilingual families a harder, older, or broken path into public school.

This repository publishes a **deterministic, zero-AI-coder parity audit** of **963 paired English and Spanish public school registration PDFs** from **683 U.S. school districts** across 49 states and the District of Columbia (collected December 2026 and linked to federal NCES 2025–26 LEA records), alongside supplemental audits of **75 school choice and transfer pairs** (adding Vermont for 50-state + D.C. coverage), **27 charter school enrollment pairs**, and **18 single-file unified bilingual PDFs**.

### Headline Findings (`N = 963` pairs · `683` districts)

| Front-Door Parity Check | English Packets | Spanish Packets | Within-District Gap (EN vs. ES) | Exact McNemar *p* |
|---|---:|---:|---:|---:|
| **Accurate screen-reader language tag** (`/Lang`) | 39.3% (378) | **5.3% (51)** | 336 vs. 9 (37.3×) | < .0001 |
| **Meets all 4 mechanical ADA/WCAG basics** | 16.1% (155) | **4.7% (45)** | 120 vs. 10 (12.0×) | < .0001 |
| **All pages in the family's language** | 96.3% (927) | **72.7% (700)** | 248 vs. 21 (11.8×) | < .0001 |
| **Digitally fillable on a computer** | 36.0% (347) | **30.3% (292)** | 80 vs. 25 (3.2×) | < .0001 |
| **Structured for screen readers** (`/StructTreeRoot`) | 70.0% (674) | **66.6% (641)** | 69 vs. 36 (1.9×) | = .002 |
| **Current school-year edition** (`n = 438` dated) | 98.9% (433) | **91.8% (402)** | 36 vs. 5 (7.2×) | < .0001 |

* **58.7% of districts (401 of 683)** had at least one objective Spanish-disadvantaging parity gap.
* **28.5% of Spanish PDFs (274 of 963)** were actively mislabeled as **English** in their screen-reader language tag—including **59.1%** of Microsoft Word–exported Spanish files.
* **27.2% of Spanish packets (262 of 963)** embedded at least one English-only page (`794` pages total); among affected packets, **89% (`232`)** left a signature or legal consent page in English and **72% (`189`)** left health/immunization forms in English.
* **The District-Scale Paradox:** Small districts (1–5 schools) showed the highest rate of embedded English pages (**32.5%** vs. **15.2%** in very large districts), whereas very large districts (41+ schools)—the group most likely to fall under the earlier ADA Title II web deadline (**April 26, 2027**, for districts serving 50,000 or more people; April 26, 2028 for smaller ones)—showed the highest rate of mislabeling Spanish files as English (**38.0%** vs. **26.9%** in small districts).
* **Robustness:** Every headline disparity persists at $p \le .004$ when restricted to one pair per district (`N = 683`) and still favors English after excluding New York (`N = 791`) or both New York and California (`N = 649`). In those two subsets every check in the table above holds at $p < .001$ except screen-reader structure ($p = .040$ and $p = .037$). The separate PDF file-date check is $p = .001$ and $p = .003$.

---

## Repository Contents

| Path | Description |
|---|---|
| `data/pair_parity_audit.csv` | Complete 963-pair deterministic audit table with NCES LEAIDs, source URLs, and SHA-256 hashes. |
| `data/embedded_english_pages_summary.csv` | Page-level audit of all 796 embedded English-only pages inside Spanish packets (no raw text redistributed). |
| `data/supplemental_gateways.csv` | Audit of 75 transfer/choice pairs, 27 charter pairs, and 18 unified bilingual PDFs. |
| `data/state_summary.csv` | State-level summary counts and parity rates across 49 states + D.C. |
| `data/district_size_summary.csv` | Parity breakdown across NCES operational school size tiers. |
| `data/authoring_tool_summary.csv` | Accessibility and `/Lang` breakdown by authoring software (Word, Adobe, Scanners, Chrome). |
| `data/statistical_robustness.csv` | Exact two-sided McNemar tests across full, 1-per-district, and state-exclusion subsets. |
| `data/leak_threshold_sensitivity.csv` | Sensitivity of embedded English-page prevalence across 70%–90% cutoffs. |
| `figures/` | Publication-ready monochrome SVG and high-resolution PNG figures (Figures 1–3). |
| `scripts/` | Native macOS Swift PDF inspector (`inspect_pdfs.swift`) and Python analysis/figure scripts. |
| `docs/` | Source for the interactive GitHub Pages explorer (`docs/index.html` + `docs/data/site_data.json`). |
| `CODEBOOK.md` & `DATASET_CARD.md` | Full variable documentation, collection scope, ethics, and limitations. |
| `verify.py` | Zero-dependency Python script verifying row counts, schemas, and headline statistics. |

## Quickstart

```bash
python3 verify.py
```

```python
import pandas as pd
df = pd.read_csv("data/pair_parity_audit.csv")
print("Pairs:", len(df), "Districts:", df["district_key"].nunique())
print("Spanish mislabeled English:", df["es_wrong_en_lang_tag"].mean())
print("Spanish packets with embedded English pages:", df["es_has_eng_leak"].mean())
```

## How to Cite

**APA 7th (Version 1.0.0):**  
Walton, D. (2026). *Beyond "Spanish Available": U.S. K–12 School Registration Parity Dataset* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25312693

**Concept DOI (always resolves to latest version):** [10.5281/zenodo.25312692](https://doi.org/10.5281/zenodo.25312692)

```bibtex
@dataset{walton2026registrationparity,
  author       = {Walton, Devan},
  title        = {Beyond "Spanish Available": U.S. K-12 School Registration Parity Dataset},
  year         = {2026},
  version      = {1.0.0},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25312693},
  url          = {https://doi.org/10.5281/zenodo.25312693}
}
```

ORCID: [0009-0009-4905-7976](https://orcid.org/0009-0009-4905-7976) · Affiliation: University at Albany

## Privacy, Copyright, and Scope
This archive is a convenience sample of publicly posted PDFs and does not capture login-gated online portals or in-person staff support. No copyrighted third-party school district PDFs or raw extracted texts are redistributed; source URLs and SHA-256 hashes are provided for verification only.
