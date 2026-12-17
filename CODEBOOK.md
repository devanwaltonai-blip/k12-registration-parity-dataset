# Codebook

## `data/pair_parity_audit.csv` (963 rows — 1 row per paired English–Spanish registration packet)

| Column | Type | Definition |
|---|---|---|
| `record` | string | Stable unique archive identifier for the English–Spanish packet pair. |
| `district` | string | Public school district name. |
| `state` | string | Two-letter U.S. state or D.C. postal code. |
| `district_key` | string | Normalized `STATE-domain` key identifying unique districts (`683` unique). |
| `leaid` | string | 7-digit NCES Common Core of Data (2025–26) Local Education Agency ID (blank if unmatched). |
| `op_schools` | integer | Operational schools reported in NCES CCD 2025–26 (blank if unmatched). |
| `size_tier` | string | NCES district size tier: `small (1-5 schools)`, `medium (6-15 schools)`, `large (16-40 schools)`, `very_large (41+ schools)`, or `unknown`. |
| `en_pages`, `es_pages` | integer | Total PDF page counts of the English and Spanish packets. |
| `page_diff_es_minus_en` | integer | `es_pages - en_pages`. |
| `en_all_text`, `es_all_text` | 0/1 | `1` if every page has embedded selectable PDF text without needing OCR supplementation. |
| `en_pure_scan`, `es_pure_scan` | 0/1 | `1` if the PDF has zero selectable text pages (pure flat image scan). |
| `en_tagged`, `es_tagged` | 0/1 | `1` if PDF catalog contains `/StructTreeRoot` (WCAG 1.3.1 reading structure). |
| `en_marked`, `es_marked` | 0/1 | `1` if PDF catalog `/MarkInfo` -> `/Marked` is true. |
| `en_lang_raw`, `es_lang_raw` | string | Raw PDF catalog `/Lang` metadata string (blank if omitted). |
| `en_lang_cls`, `es_lang_cls` | string | Normalized `/Lang` class: `en`, `es`, `missing`, or `other:<tag>`. |
| `es_wrong_en_lang_tag` | 0/1 | `1` if the Spanish packet declares `/Lang = en*` (screen-reader mislabeling). |
| `en_title`, `es_title` | 0/1 | `1` if PDF Info dictionary contains a non-empty `/Title`. |
| `en_fillable`, `es_fillable` | 0/1 | `1` if PDF contains at least one interactive `/AcroForm` widget annotation. |
| `en_widgets`, `es_widgets` | integer | Count of interactive form field widget annotations across all pages. |
| `en_meta_yr`, `es_meta_yr` | integer | Year parsed from PDF Info `ModDate` (fallback `CreationDate`), blank if unreadable. |
| `meta_yr_diff_en_minus_es` | integer | `en_meta_yr - es_meta_yr` (positive means Spanish file timestamp is older). |
| `en_max_sy`, `es_max_sy` | integer | Starting year of newest school-year range (e.g., `2025` for `2025-26`) found in text. |
| `sy_diff_en_minus_es` | integer | `en_max_sy - es_max_sy` (positive means Spanish printed school year is older). |
| `en_wcag4`, `es_wcag4` | 0–4 | Composite mechanical ADA/WCAG score: sum of `all_text`, `tagged`, accurate matching `/Lang`, and `title`. |
| `wcag4_gap_en_minus_es` | integer | `en_wcag4 - es_wcag4`. |
| `en_tool`, `es_tool` | string | Authoring software group parsed from PDF `/Creator` and `/Producer` (`ms_office`, `adobe`, `scanner_copier`, `google_chrome`, `apple_quartz`, `other_pdf_tool`, `other`, `unknown`). |
| `es_eng_pages` | integer | Number of English-dominant pages (`>=30` words, `>=8` EN indicators, `>=78%` EN ratio) inside the Spanish PDF. |
| `es_span_pages` | integer | Number of Spanish-dominant pages inside the Spanish PDF. |
| `es_mixed_pages` | integer | Number of mixed/bilingual pages inside the Spanish PDF. |
| `es_has_eng_leak` | 0/1 | `1` if Spanish PDF contains both Spanish-dominant pages (`>=1`) and English-dominant pages (`>=1`). |
| `en_span_pages` | integer | Baseline count of Spanish-dominant pages inside the English PDF. |
| `es_leak_topics` | string | Pipe-delimited civil-rights/enrollment domains matched strictly on embedded English-only pages inside the Spanish PDF. |
| `any_spanish_gap` | 0/1 | `1` if pair exhibits `es_wrong_en_lang_tag == 1`, `es_has_eng_leak == 1`, `en_fillable == 1 & es_fillable == 0`, or `sy_diff_en_minus_es > 0`. |
| `scope`, `listing_url`, `en_source_url`, `es_source_url`, `en_sha256`, `es_sha256` | string | Document scope, public district source links observed in December 2026, and SHA-256 hashes of the archived PDF binaries. |

## Other CSV Files in `data/`
- `embedded_english_pages_summary.csv`: 796 page-level observations of English-dominant pages found inside Spanish registration packets (no raw copyrighted text redistributed).
- `supplemental_gateways.csv`: 120 supplemental records covering `transfer_choice` (75), `charter` (27), and `bilingual_original` (18).
- `state_summary.csv`: Aggregated parity counts and rates across all 49 states + D.C. in the main registration sample.
- `district_size_summary.csv`: Aggregated parity rates by NCES operational school size tier.
- `authoring_tool_summary.csv`: Breakdown of `/Lang` mislabeling, tagging, and fillability by PDF authoring software.
- `statistical_robustness.csv`: Exact two-sided McNemar binomial tests across full sample (`N = 963`), one pair per district (`N = 683`), excluding NY (`N = 791`), and excluding NY & CA (`N = 649`).
- `leak_threshold_sensitivity.csv`: Sensitivity of embedded English-page rates across four cutoffs (`70%` to `90%` EN function-word share).
