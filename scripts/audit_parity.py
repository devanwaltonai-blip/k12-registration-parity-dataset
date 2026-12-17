#!/usr/bin/env python3
"""
Deterministic, Zero-AI Parity Audit of U.S. K-12 English-Spanish Registration Packets.
Branch: Parity Audit Branch 01 (isolated from all prior AI-coded revisions).
"""
import csv
import json
import os
import re
import statistics
from collections import Counter, defaultdict

DATA_DIR = "/Users/devanwalton/Desktop/Leadership Project/Registration data 17"
BRANCH_DIR = "/Users/devanwalton/Desktop/Leadership Project/Parity Audit Branch 01"
PDF_META_CSV = os.path.join(BRANCH_DIR, "data", "pdf_metadata.csv")
OUT_DIR = os.path.join(BRANCH_DIR, "data")

# Transparent, unambiguous high-frequency function & form words for deterministic page-level language detection
EN_WORDS = {
    "the", "and", "of", "to", "for", "is", "are", "with", "that", "this",
    "please", "student", "parent", "guardian", "school", "signature", "date",
    "address", "phone", "form", "information", "required", "if", "not",
    "you", "your", "will", "may", "must", "have", "has", "from", "by",
    "check", "complete", "return", "office", "records", "release", "consent",
    "grade", "birth", "home", "language", "housing", "health", "medical",
    "emergency", "contact", "district", "education", "below", "above", "all",
    "any", "only", "been", "was", "were", "does", "do", "can", "should"
}
ES_WORDS = {
    "el", "la", "los", "las", "de", "del", "y", "en", "para", "por", "con",
    "que", "su", "sus", "favor", "estudiante", "alumno", "alumna", "padre",
    "madre", "tutor", "escuela", "firma", "fecha", "nombre", "dirección",
    "direccion", "teléfono", "telefono", "formulario", "información",
    "informacion", "requerido", "si", "sí", "usted", "debe", "tiene",
    "página", "pagina", "vivienda", "idioma", "grado", "nacimiento", "hogar",
    "salud", "médico", "medico", "emergencia", "contacto", "distrito",
    "educación", "educacion", "siguiente", "todos", "todas", "solo", "sólo",
    "puede", "esta", "este", "estos", "estas", "como", "cómo", "donde",
    "dónde", "cuando", "cuándo", "son", "está", "esta", "uno", "una",
    "registro", "inscripción", "inscripcion", "solicitud", "permiso", "expediente"
}

TOPIC_PATTERNS = {
    "signature_attestation": re.compile(r"\b(signature|sign here|i certify|i attest|i authorize|parent/guardian signature|signed)\b", re.I),
    "records_ferpa": re.compile(r"\b(records?\s+request|request\s+for\s+(student\s+)?records|release\s+of\s+(student\s+)?(records|information)|ferpa|transcript|cumulative\s+(file|folder|record))\b", re.I),
    "housing_mckinney": re.compile(r"\b(mckinney[\s\-]*vento|homeless|doubled[\s\-]*up|temporary\s+housing|nighttime\s+residence|shelter|motel|unaccompanied\s+youth|residency\s+(questionnaire|affidavit|verification))\b", re.I),
    "health_immunization": re.compile(r"\b(immunization|vaccin|tuberculosis|physical\s+exam|health\s+(history|form|inventory|record)|medication|allerg|dental|vision\s+screening|asthma)\b", re.I),
    "medicaid_billing": re.compile(r"\b(medicaid|iep\s+services|public\s+benefits|reimbursement|consent\s+to\s+bill)\b", re.I),
    "language_hls": re.compile(r"\b(home\s+language\s+survey|primary\s+language|language\s+spoken|interpreter|translation|preferred\s+language|english\s+learner)\b", re.I),
    "media_directory": re.compile(r"\b(directory\s+information|media\s+release|photograph|opt[\s\-]*out|acceptable\s+use|technology\s+agreement|chromebook|device\s+agreement)\b", re.I),
    "meal_free_reduced": re.compile(r"\b(free\s+(and|or)\s+reduced|school\s+meals?|lunch\s+application|household\s+income|snap|tanf)\b", re.I),
}

SCHOOL_YEAR_RX = re.compile(r"\b(20[0-2]\d)\s*[-–/]\s*(?:20)?([0-2]\d)\b")
PDF_DATE_RX = re.compile(r"D:(\d{4})")


def parse_pdf_year(s):
    if not s:
        return None
    m = PDF_DATE_RX.search(s)
    if m:
        yr = int(m.group(1))
        if 1995 <= yr <= 2027:
            return yr
    m2 = re.search(r"\b(199\d|20[0-2]\d)\b", s)
    if m2:
        yr = int(m2.group(1))
        if 1995 <= yr <= 2027:
            return yr
    return None


def extract_school_years(pages):
    years = set()
    for p in pages:
        txt = p.get("text", "") or ""
        for m in SCHOOL_YEAR_RX.finditer(txt):
            y1 = int(m.group(1))
            y2_short = int(m.group(2))
            y2 = 2000 + y2_short
            if y2 == y1 + 1 and 2005 <= y1 <= 2026:
                years.add(y1)
    return sorted(years)


def classify_lang_tag(tag):
    t = (tag or "").strip().lower()
    if not t:
        return "missing"
    if t == "es" or t.startswith("es-") or t.startswith("es_") or "span" in t:
        return "es"
    if t == "en" or t.startswith("en-") or t.startswith("en_") or "engl" in t:
        return "en"
    return f"other:{t}"


def classify_producer(creator, producer):
    s = f"{creator} {producer}".lower()
    if not s.strip():
        return "unknown"
    if any(k in s for k in ["ricoh", "xerox", "canon", "konica", "kyocera", "hp scan", "epson", "brother", "fujitsu", "scanner", "scan", "sharp", "toshiba", "lexmark", "paperstream", "kofax", "abbyy"]):
        return "scanner_copier"
    if any(k in s for k in ["word", "microsoft", "office", "powerpoint", "publisher", "excel"]):
        return "ms_office"
    if any(k in s for k in ["indesign", "illustrator", "acrobat", "adobe", "pdf library", "livecycle"]):
        return "adobe"
    if any(k in s for k in ["skia", "chromium", "chrome", "google", "docs"]):
        return "google_chrome"
    if any(k in s for k in ["quartz", "macos", "mac os", "pages", "preview"]):
        return "apple_quartz"
    if any(k in s for k in ["canva", "foxit", "nitro", "pdfsharp", "itext", "pypdf", "reportlab", "wkhtml", "libreoffice", "writer", "ghostscript", "pdftk", "smallpdf", "ilovepdf", "kamihq", "docusign", "formstack", "pdffiller"]):
        return "other_pdf_tool"
    return "other"


def classify_page_language(text):
    tokens = re.findall(r"[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ]+", (text or "").lower())
    n_tok = len(tokens)
    en_hits = sum(1 for t in tokens if t in EN_WORDS)
    es_hits = sum(1 for t in tokens if t in ES_WORDS)
    total_hits = en_hits + es_hits
    if n_tok < 30 or total_hits < 6:
        return "sparse", n_tok, en_hits, es_hits, 0.0
    en_ratio = en_hits / total_hits
    if en_ratio >= 0.78 and en_hits >= 8:
        return "english_dominant", n_tok, en_hits, es_hits, en_ratio
    if en_ratio <= 0.22 and es_hits >= 8:
        return "spanish_dominant", n_tok, en_hits, es_hits, en_ratio
    return "mixed_bilingual", n_tok, en_hits, es_hits, en_ratio


def load_pdf_meta():
    meta = {}
    with open(PDF_META_CSV, encoding="utf-8", errors="replace") as f:
        cleaned = (line.replace("\x00", "") for line in f)
        for r in csv.DictReader(cleaned):
            meta[r["file_name"]] = r
    return meta


def load_districts():
    d = {}
    with open(os.path.join(DATA_DIR, "Districts.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d[r["district_key"]] = r
    return d


def load_jsonl_pages():
    pages_by_rec = {}
    with open(os.path.join(DATA_DIR, "Registration pairs.jsonl"), encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            pages_by_rec[obj["record"]] = obj
    return pages_by_rec


def school_size_tier(op_schools):
    try:
        n = int(op_schools)
    except (ValueError, TypeError):
        return "unknown"
    if n <= 5:
        return "small (1-5 schools)"
    if n <= 15:
        return "medium (6-15 schools)"
    if n <= 40:
        return "large (16-40 schools)"
    return "very_large (41+ schools)"


def main():
    meta = load_pdf_meta()
    districts = load_districts()
    jsonl = load_jsonl_pages()

    with open(os.path.join(DATA_DIR, "Both PDFs saved.csv"), encoding="utf-8-sig") as f:
        main_rows = list(csv.DictReader(f))

    pair_records = []
    leak_pages = []

    for r in main_rows:
        rec = r["record"]
        en_fn = os.path.basename(r["en_pdf"])
        es_fn = os.path.basename(r["es_pdf"])
        em = meta.get(en_fn, {})
        sm = meta.get(es_fn, {})
        dist = districts.get(r["district_key"], {})

        en_pages = int(r["en_pages"])
        es_pages = int(r["es_pages"])
        en_txt_pg = int(r["en_pages_with_text"])
        es_txt_pg = int(r["es_pages_with_text"])
        en_supp = int(r["en_supplemented_pages"])
        es_supp = int(r["es_supplemented_pages"])

        en_tagged = int(em.get("has_struct_tree", 0) or 0)
        es_tagged = int(sm.get("has_struct_tree", 0) or 0)
        en_marked = int(em.get("is_marked", 0) or 0)
        es_marked = int(sm.get("is_marked", 0) or 0)

        en_lang_raw = em.get("lang_tag", "")
        es_lang_raw = sm.get("lang_tag", "")
        en_lang_cls = classify_lang_tag(en_lang_raw)
        es_lang_cls = classify_lang_tag(es_lang_raw)

        en_title = int(em.get("has_title", 0) or 0)
        es_title = int(sm.get("has_title", 0) or 0)

        en_widgets = int(em.get("widget_count", 0) or 0)
        es_widgets = int(sm.get("widget_count", 0) or 0)
        en_fillable = 1 if en_widgets > 0 else 0
        es_fillable = 1 if es_widgets > 0 else 0

        en_create_yr = parse_pdf_year(em.get("creation_date", ""))
        es_create_yr = parse_pdf_year(sm.get("creation_date", ""))
        en_mod_yr = parse_pdf_year(em.get("mod_date", ""))
        es_mod_yr = parse_pdf_year(sm.get("mod_date", ""))
        en_meta_yr = en_mod_yr or en_create_yr
        es_meta_yr = es_mod_yr or es_create_yr

        en_tool = classify_producer(em.get("creator", ""), em.get("producer", ""))
        es_tool = classify_producer(sm.get("creator", ""), sm.get("producer", ""))

        # WCAG mechanical readiness (0-4):
        # 1. All pages have selectable text (supplemented == 0 and pages_with_text == pages)
        # 2. Structurally tagged (has_struct_tree == 1)
        # 3. Accurate matching /Lang tag (en for EN, es for ES)
        # 4. Document title present
        en_all_text = 1 if (en_supp == 0 and en_txt_pg == en_pages) else 0
        es_all_text = 1 if (es_supp == 0 and es_txt_pg == es_pages) else 0
        en_lang_ok = 1 if en_lang_cls == "en" else 0
        es_lang_ok = 1 if es_lang_cls == "es" else 0
        en_wcag4 = en_all_text + en_tagged + en_lang_ok + en_title
        es_wcag4 = es_all_text + es_tagged + es_lang_ok + es_title

        # Text-based school years & deterministic page language leakage
        j = jsonl.get(rec, {})
        en_jpages = j.get("en", {}).get("pages", [])
        es_jpages = j.get("es", {}).get("pages", [])

        en_sy = extract_school_years(en_jpages)
        es_sy = extract_school_years(es_jpages)
        en_max_sy = max(en_sy) if en_sy else None
        es_max_sy = max(es_sy) if es_sy else None

        es_eng_pages = 0
        es_span_pages = 0
        es_mixed_pages = 0
        es_sparse_pages = 0
        es_leak_topics = Counter()

        for p in es_jpages:
            cls, ntok, eh, sh, er = classify_page_language(p.get("text", ""))
            if cls == "english_dominant":
                es_eng_pages += 1
                txt = p.get("text", "") or ""
                matched_topics = [t for t, rx in TOPIC_PATTERNS.items() if rx.search(txt)]
                for t in matched_topics:
                    es_leak_topics[t] += 1
                snippet = " ".join(txt.split())[:220]
                leak_pages.append({
                    "record": rec,
                    "district": r["district"],
                    "state": r["state"],
                    "es_pages": es_pages,
                    "page_num": p.get("page"),
                    "method": p.get("method"),
                    "tokens": ntok,
                    "en_hits": eh,
                    "es_hits": sh,
                    "en_ratio": round(er, 3),
                    "topics": "|".join(matched_topics),
                    "snippet": snippet,
                })
            elif cls == "spanish_dominant":
                es_span_pages += 1
            elif cls == "mixed_bilingual":
                es_mixed_pages += 1
            else:
                es_sparse_pages += 1

        # Sanity check on EN packets (how many Spanish-dominant pages appear inside EN packets?)
        en_span_pages = 0
        for p in en_jpages:
            cls, *_ = classify_page_language(p.get("text", ""))
            if cls == "spanish_dominant":
                en_span_pages += 1

        pair_records.append({
            "record": rec,
            "district": r["district"],
            "state": r["state"],
            "district_key": r["district_key"],
            "leaid": dist.get("LEAID", ""),
            "op_schools": dist.get("OPERATIONAL_SCHOOLS", ""),
            "size_tier": school_size_tier(dist.get("OPERATIONAL_SCHOOLS", "")),
            "en_pages": en_pages,
            "es_pages": es_pages,
            "page_diff_es_minus_en": es_pages - en_pages,
            "en_all_text": en_all_text,
            "es_all_text": es_all_text,
            "en_pure_scan": 1 if en_txt_pg == 0 else 0,
            "es_pure_scan": 1 if es_txt_pg == 0 else 0,
            "en_tagged": en_tagged,
            "es_tagged": es_tagged,
            "en_marked": en_marked,
            "es_marked": es_marked,
            "en_lang_raw": en_lang_raw,
            "es_lang_raw": es_lang_raw,
            "en_lang_cls": en_lang_cls,
            "es_lang_cls": es_lang_cls,
            "es_wrong_en_lang_tag": 1 if es_lang_cls == "en" else 0,
            "en_title": en_title,
            "es_title": es_title,
            "en_fillable": en_fillable,
            "es_fillable": es_fillable,
            "en_widgets": en_widgets,
            "es_widgets": es_widgets,
            "en_meta_yr": en_meta_yr or "",
            "es_meta_yr": es_meta_yr or "",
            "meta_yr_diff_en_minus_es": (en_meta_yr - es_meta_yr) if (en_meta_yr and es_meta_yr) else "",
            "en_max_sy": en_max_sy or "",
            "es_max_sy": es_max_sy or "",
            "sy_diff_en_minus_es": (en_max_sy - es_max_sy) if (en_max_sy and es_max_sy) else "",
            "en_wcag4": en_wcag4,
            "es_wcag4": es_wcag4,
            "wcag4_gap_en_minus_es": en_wcag4 - es_wcag4,
            "en_tool": en_tool,
            "es_tool": es_tool,
            "es_eng_pages": es_eng_pages,
            "es_span_pages": es_span_pages,
            "es_mixed_pages": es_mixed_pages,
            "es_has_eng_leak": 1 if (es_eng_pages > 0 and es_span_pages > 0) else 0,
            "es_all_eng_suspected": 1 if (es_eng_pages > 0 and es_span_pages == 0 and es_mixed_pages == 0) else 0,
            "en_span_pages": en_span_pages,
            "es_leak_topics": "|".join(sorted(es_leak_topics.keys())),
        })

    # Write pair-level audit CSV
    pair_out = os.path.join(OUT_DIR, "pair_parity_audit.csv")
    with open(pair_out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pair_records[0].keys()))
        w.writeheader()
        w.writerows(pair_records)

    leak_out = os.path.join(OUT_DIR, "spanish_packet_english_pages.csv")
    if leak_pages:
        with open(leak_out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(leak_pages[0].keys()))
            w.writeheader()
            w.writerows(leak_pages)

    # Also audit Transfer & Choice (75), Charter (27), and Bilingual Originals (18)
    extra_summary = {}
    for label, fname, cols in [
        ("transfer_choice", "Transfer and choice.csv", ("en_pdf", "es_pdf")),
        ("charter", "Charter supplement.csv", ("en_pdf", "es_pdf")),
    ]:
        with open(os.path.join(DATA_DIR, fname), encoding="utf-8-sig") as f:
            erows = list(csv.DictReader(f))
        n = len(erows)
        en_tag = sum(int(meta.get(os.path.basename(r[cols[0]]), {}).get("has_struct_tree", 0) or 0) for r in erows)
        es_tag = sum(int(meta.get(os.path.basename(r[cols[1]]), {}).get("has_struct_tree", 0) or 0) for r in erows)
        en_fill = sum(1 for r in erows if int(meta.get(os.path.basename(r[cols[0]]), {}).get("widget_count", 0) or 0) > 0)
        es_fill = sum(1 for r in erows if int(meta.get(os.path.basename(r[cols[1]]), {}).get("widget_count", 0) or 0) > 0)
        es_wrong_en = sum(1 for r in erows if classify_lang_tag(meta.get(os.path.basename(r[cols[1]]), {}).get("lang_tag", "")) == "en")
        es_lang_es = sum(1 for r in erows if classify_lang_tag(meta.get(os.path.basename(r[cols[1]]), {}).get("lang_tag", "")) == "es")
        extra_summary[label] = dict(n=n, en_tag=en_tag, es_tag=es_tag, en_fill=en_fill, es_fill=es_fill, es_wrong_en=es_wrong_en, es_lang_es=es_lang_es)

    with open(os.path.join(DATA_DIR, "Bilingual originals.csv"), encoding="utf-8-sig") as f:
        brows = list(csv.DictReader(f))
    b_tag = sum(int(meta.get(os.path.basename(r["pdf"]), {}).get("has_struct_tree", 0) or 0) for r in brows)
    b_fill = sum(1 for r in brows if int(meta.get(os.path.basename(r["pdf"]), {}).get("widget_count", 0) or 0) > 0)
    b_langs = Counter(classify_lang_tag(meta.get(os.path.basename(r["pdf"]), {}).get("lang_tag", "")) for r in brows)
    extra_summary["bilingual_originals"] = dict(n=len(brows), tagged=b_tag, fillable=b_fill, langs=dict(b_langs))

    # Print rich summary report
    N = len(pair_records)
    print(f"=== DETERMINISTIC PARITY AUDIT SUMMARY (N = {N} registration pairs, {len(set(r['district_key'] for r in pair_records))} districts) ===\n")

    def pct(k, denom=N):
        return f"{k}/{denom} ({100*k/denom:.1f}%)"

    # 1. PDF Language Tag (/Lang)
    en_l = Counter(r["en_lang_cls"] for r in pair_records)
    es_l = Counter(r["es_lang_cls"] for r in pair_records)
    print("1. PDF /Lang METADATA TAG (WCAG 3.1.1 / Screen-Reader Language Declaration):")
    print("   EN packets:", dict(en_l))
    print("   ES packets:", dict(es_l))
    en_ok_es_wrong = sum(1 for r in pair_records if r["en_lang_cls"] == "en" and r["es_lang_cls"] == "en")
    en_ok_es_miss = sum(1 for r in pair_records if r["en_lang_cls"] == "en" and r["es_lang_cls"] == "missing")
    en_ok_es_ok = sum(1 for r in pair_records if r["en_lang_cls"] == "en" and r["es_lang_cls"] == "es")
    print(f"   When EN has valid en tag ({en_l['en']} pairs): ES mislabeled as EN={en_ok_es_wrong}, ES missing={en_ok_es_miss}, ES valid es={en_ok_es_ok}")
    print(f"   ES packets with WRONG /Lang=en* tag overall: {pct(es_l['en'])}")
    print(f"   ES packets with VALID /Lang=es* tag overall: {pct(es_l['es'])}")

    # 2. Structural Tagging (/StructTreeRoot)
    en_t = sum(r["en_tagged"] for r in pair_records)
    es_t = sum(r["es_tagged"] for r in pair_records)
    en_only_t = sum(1 for r in pair_records if r["en_tagged"] == 1 and r["es_tagged"] == 0)
    es_only_t = sum(1 for r in pair_records if r["en_tagged"] == 0 and r["es_tagged"] == 1)
    print("\n2. STRUCTURAL TAGGING (/StructTreeRoot - WCAG 1.3.1 Screen-Reader Navigation):")
    print(f"   EN tagged: {pct(en_t)} | ES tagged: {pct(es_t)}")
    print(f"   Asymmetric: EN-tagged/ES-untagged = {en_only_t} vs ES-tagged/EN-untagged = {es_only_t}")

    # 3. Interactive Fillability (AcroForm Widgets)
    en_f = sum(r["en_fillable"] for r in pair_records)
    es_f = sum(r["es_fillable"] for r in pair_records)
    en_only_f = sum(1 for r in pair_records if r["en_fillable"] == 1 and r["es_fillable"] == 0)
    es_only_f = sum(1 for r in pair_records if r["en_fillable"] == 0 and r["es_fillable"] == 1)
    both_f = [r for r in pair_records if r["en_fillable"] == 1 and r["es_fillable"] == 1]
    es_fewer_w = sum(1 for r in both_f if r["es_widgets"] < r["en_widgets"])
    en_fewer_w = sum(1 for r in both_f if r["en_widgets"] < r["es_widgets"])
    print("\n3. INTERACTIVE DIGITAL FILLABILITY (PDF Widget Fields):")
    print(f"   EN fillable: {pct(en_f)} | ES fillable: {pct(es_f)}")
    print(f"   Asymmetric: EN-fillable/ES-flat = {en_only_f} vs ES-fillable/EN-flat = {es_only_f}")
    print(f"   Both fillable ({len(both_f)}): ES fewer fields={es_fewer_w}, EN fewer fields={en_fewer_w}, equal={len(both_f)-es_fewer_w-en_fewer_w}")

    # 4. Composite WCAG 4-point Mechanical Readiness
    en_pass4 = sum(1 for r in pair_records if r["en_wcag4"] == 4)
    es_pass4 = sum(1 for r in pair_records if r["es_wcag4"] == 4)
    en_better4 = sum(1 for r in pair_records if r["en_wcag4"] > r["es_wcag4"])
    es_better4 = sum(1 for r in pair_records if r["es_wcag4"] > r["en_wcag4"])
    print("\n4. COMPOSITE 4-POINT MECHANICAL ADA/WCAG READINESS (All-Text + Tagged + Matching /Lang + Title):")
    print(f"   Pass all 4 checks: EN = {pct(en_pass4)} vs ES = {pct(es_pass4)}")
    print(f"   Mean score (0-4):  EN = {statistics.mean(r['en_wcag4'] for r in pair_records):.2f} vs ES = {statistics.mean(r['es_wcag4'] for r in pair_records):.2f}")
    print(f"   Within-pair direction: EN higher = {pct(en_better4)} | ES higher = {pct(es_better4)} | Equal = {pct(N - en_better4 - es_better4)}")

    # 5. Version / Edition Drift (Metadata Years + In-Text School Years)
    both_my = [r for r in pair_records if r["meta_yr_diff_en_minus_es"] != ""]
    es_older_my = sum(1 for r in both_my if r["meta_yr_diff_en_minus_es"] > 0)
    en_older_my = sum(1 for r in both_my if r["meta_yr_diff_en_minus_es"] < 0)
    es_older_my2 = sum(1 for r in both_my if r["meta_yr_diff_en_minus_es"] >= 2)
    en_older_my2 = sum(1 for r in both_my if r["meta_yr_diff_en_minus_es"] <= -2)

    both_sy = [r for r in pair_records if r["sy_diff_en_minus_es"] != ""]
    es_older_sy = sum(1 for r in both_sy if r["sy_diff_en_minus_es"] > 0)
    en_older_sy = sum(1 for r in both_sy if r["sy_diff_en_minus_es"] < 0)
    es_older_sy2 = sum(1 for r in both_sy if r["sy_diff_en_minus_es"] >= 2)
    en_older_sy2 = sum(1 for r in both_sy if r["sy_diff_en_minus_es"] <= -2)
    print("\n5. EDITION / MAINTENANCE DRIFT:")
    print(f"   PDF Mod/Create Year readable in both ({len(both_my)} pairs): ES older={pct(es_older_my, len(both_my))} (>=2yr: {es_older_my2}), EN older={pct(en_older_my, len(both_my))} (>=2yr: {en_older_my2})")
    print(f"   In-text School Year readable in both ({len(both_sy)} pairs): ES older={pct(es_older_sy, len(both_sy))} (>=2yr: {es_older_sy2}), EN older={pct(en_older_sy, len(both_sy))} (>=2yr: {en_older_sy2})")

    # 6. Deterministic Language Leakage (English-dominant pages inside Spanish packets)
    has_leak = sum(r["es_has_eng_leak"] for r in pair_records)
    all_eng = sum(r["es_all_eng_suspected"] for r in pair_records)
    any_eng_in_es = sum(1 for r in pair_records if r["es_eng_pages"] > 0)
    any_span_in_en = sum(1 for r in pair_records if r["en_span_pages"] > 0)
    topic_counts = Counter()
    for lp in leak_pages:
        if lp["topics"]:
            for t in lp["topics"].split("|"):
                topic_counts[t] += 1
    pair_topic_counts = Counter()
    for r in pair_records:
        if r["es_has_eng_leak"] and r["es_leak_topics"]:
            for t in r["es_leak_topics"].split("|"):
                pair_topic_counts[t] += 1
    print("\n6. DETERMINISTIC LANGUAGE LEAKAGE (English-dominant pages embedded in Spanish packets, >=30 words, >=78% EN function words):")
    print(f"   Spanish packets with >=1 embedded English-only page (while also having Spanish pages): {pct(has_leak)}")
    print(f"   Spanish packets appearing wholly English (suspected broken link/misfile): {pct(all_eng)}")
    print(f"   Any English-dominant page in Spanish packet: {pct(any_eng_in_es)} ({len(leak_pages)} total pages)")
    print(f"   Baseline check — Spanish-dominant pages inside English packets: {pct(any_span_in_en)}")
    print(f"   Topics on embedded English-only pages (by packet count): {dict(pair_topic_counts.most_common())}")
    print(f"   Topics on embedded English-only pages (by page count):   {dict(topic_counts.most_common())}")

    # 7. Authoring Tools
    print("\n7. AUTHORING TOOL / PRODUCER (EN vs ES):")
    print("   EN tools:", dict(Counter(r["en_tool"] for r in pair_records).most_common()))
    print("   ES tools:", dict(Counter(r["es_tool"] for r in pair_records).most_common()))

    # 8. By District Size Tier (NCES OPERATIONAL_SCHOOLS)
    print("\n8. BY DISTRICT SIZE TIER (NCES Operational Schools):")
    by_tier = defaultdict(list)
    for r in pair_records:
        by_tier[r["size_tier"]].append(r)
    for tier in ["small (1-5 schools)", "medium (6-15 schools)", "large (16-40 schools)", "very_large (41+ schools)", "unknown"]:
        grp = by_tier[tier]
        if not grp:
            continue
        gn = len(grp)
        print(f"   {tier:25s} (n={gn:3d}): ES_wrong_EN_lang={100*sum(x['es_wrong_en_lang_tag'] for x in grp)/gn:4.1f}% | EN_fill={100*sum(x['en_fillable'] for x in grp)/gn:4.1f}% vs ES_fill={100*sum(x['es_fillable'] for x in grp)/gn:4.1f}% | ES_eng_leak={100*sum(x['es_has_eng_leak'] for x in grp)/gn:4.1f}% | WCAG4 EN={100*sum(x['en_wcag4']==4 for x in grp)/gn:4.1f}% vs ES={100*sum(x['es_wcag4']==4 for x in grp)/gn:4.1f}%")

    # 9. Transfer/Choice, Charter, and Bilingual Originals
    print("\n9. SUPPLEMENTAL SETS (Transfer/Choice, Charter, Bilingual Originals):")
    for k, v in extra_summary.items():
        print(f"   {k}: {v}")

    # Save summary JSON
    with open(os.path.join(OUT_DIR, "summary_stats.json"), "w", encoding="utf-8") as f:
        json.dump(extra_summary, f, indent=2)


if __name__ == "__main__":
    main()
