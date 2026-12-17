#!/usr/bin/env python3
"""
Exact paired statistical tests, robustness/sensitivity checks, authoring-tool mechanism analysis,
case profiles, and clean APA vector SVG figures for Parity Audit Branch 01.
Pure Python 3 standard library (zero external dependencies).
"""
import csv
import json
import math
import os
import re
from collections import Counter, defaultdict

DATA_DIR = "/Users/devanwalton/Desktop/Leadership Project/Registration data 17"
BRANCH_DIR = "/Users/devanwalton/Desktop/Leadership Project/Parity Audit Branch 01"
PAIR_CSV = os.path.join(BRANCH_DIR, "data", "pair_parity_audit.csv")
LEAK_CSV = os.path.join(BRANCH_DIR, "data", "spanish_packet_english_pages.csv")
FIG_DIR = os.path.join(BRANCH_DIR, "figures")
OUT_DIR = os.path.join(BRANCH_DIR, "data")


def exact_mcnemar_p(b, c):
    """Exact two-sided binomial sign test (McNemar exact) for discordant pairs b vs c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Sum binomial probabilities P(X <= k) for X ~ Binomial(n, 0.5)
    # Use log-space for large n to avoid overflow
    log_half = math.log(0.5)
    log_n_fact = math.lgamma(n + 1)
    tail = 0.0
    for i in range(k + 1):
        lp = log_n_fact - math.lgamma(i + 1) - math.lgamma(n - i + 1) + n * log_half
        tail += math.exp(lp)
    return min(1.0, 2.0 * tail)


def fmt_p(p):
    if p < 1e-10:
        return "< .0001"
    if p < 0.0001:
        return "< .0001"
    if p < 0.001:
        return "< .001"
    return f"= {p:.3f}"


def wilson_ci(k, n, z=1.95996):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def run_paired_battery(rows, label):
    n = len(rows)
    results = []

    def add_metric(name, en_k, es_k, en_only, es_only, denom=None):
        d = denom if denom is not None else n
        p = exact_mcnemar_p(en_only, es_only)
        ratio = (en_only / es_only) if es_only > 0 else float("inf")
        results.append({
            "subset": label,
            "metric": name,
            "n_assessed": d,
            "en_count": en_k,
            "en_pct": round(100 * en_k / d, 1) if d else 0.0,
            "es_count": es_k,
            "es_pct": round(100 * es_k / d, 1) if d else 0.0,
            "en_adv_pairs": en_only,
            "es_adv_pairs": es_only,
            "asymmetry_ratio": round(ratio, 2) if ratio != float("inf") else "inf",
            "mcnemar_p": p,
            "p_str": fmt_p(p),
        })

    # 1. Valid matching /Lang tag (en for EN, es for ES)
    en_lang_ok = [r["en_lang_cls"] == "en" for r in rows]
    es_lang_ok = [r["es_lang_cls"] == "es" for r in rows]
    add_metric(
        "Accurate PDF /Lang declaration (en vs es)",
        sum(en_lang_ok), sum(es_lang_ok),
        sum(a and not b for a, b in zip(en_lang_ok, es_lang_ok)),
        sum(b and not a for a, b in zip(en_lang_ok, es_lang_ok)),
    )

    # 2. Structural tagging (/StructTreeRoot)
    en_tag = [r["en_tagged"] == "1" for r in rows]
    es_tag = [r["es_tagged"] == "1" for r in rows]
    add_metric(
        "Structurally tagged PDF (/StructTreeRoot)",
        sum(en_tag), sum(es_tag),
        sum(a and not b for a, b in zip(en_tag, es_tag)),
        sum(b and not a for a, b in zip(en_tag, es_tag)),
    )

    # 3. Interactive fillable PDF widgets
    en_fill = [r["en_fillable"] == "1" for r in rows]
    es_fill = [r["es_fillable"] == "1" for r in rows]
    add_metric(
        "Digitally fillable PDF (interactive form fields)",
        sum(en_fill), sum(es_fill),
        sum(a and not b for a, b in zip(en_fill, es_fill)),
        sum(b and not a for a, b in zip(en_fill, es_fill)),
    )

    # 4. Composite 4-point WCAG mechanical readiness
    en_w4 = [int(r["en_wcag4"]) == 4 for r in rows]
    es_w4 = [int(r["es_wcag4"]) == 4 for r in rows]
    add_metric(
        "Passes all 4 mechanical ADA/WCAG checks",
        sum(en_w4), sum(es_w4),
        sum(a and not b for a, b in zip(en_w4, es_w4)),
        sum(b and not a for a, b in zip(en_w4, es_w4)),
    )

    # 5. Strictly higher WCAG4 score (ordinal sign test)
    en_hi = sum(1 for r in rows if int(r["en_wcag4"]) > int(r["es_wcag4"]))
    es_hi = sum(1 for r in rows if int(r["es_wcag4"]) > int(r["en_wcag4"]))
    add_metric(
        "Strictly higher 4-point WCAG readiness score",
        en_hi, es_hi, en_hi, es_hi,
    )

    # 6. No embedded other-language page (opposite-language leakage)
    en_clean = [int(r["en_span_pages"]) == 0 for r in rows]
    es_clean = [int(r["es_eng_pages"]) == 0 for r in rows]
    add_metric(
        "Free of embedded opposite-language pages",
        sum(en_clean), sum(es_clean),
        sum(a and not b for a, b in zip(en_clean, es_clean)),
        sum(b and not a for a, b in zip(en_clean, es_clean)),
    )

    # 7. Newer PDF metadata year (among pairs with both readable)
    my_rows = [r for r in rows if r["meta_yr_diff_en_minus_es"] != ""]
    en_newer_my = sum(1 for r in my_rows if int(r["meta_yr_diff_en_minus_es"]) > 0)
    es_newer_my = sum(1 for r in my_rows if int(r["meta_yr_diff_en_minus_es"]) < 0)
    add_metric(
        "Newer PDF creation/mod year (edition currency)",
        en_newer_my, es_newer_my, en_newer_my, es_newer_my, denom=len(my_rows),
    )

    # 8. Newer in-text school year (among pairs with both readable)
    sy_rows = [r for r in rows if r["sy_diff_en_minus_es"] != ""]
    en_newer_sy = sum(1 for r in sy_rows if int(r["sy_diff_en_minus_es"]) > 0)
    es_newer_sy = sum(1 for r in sy_rows if int(r["sy_diff_en_minus_es"]) < 0)
    add_metric(
        "Newer in-text school year (edition currency)",
        en_newer_sy, es_newer_sy, en_newer_sy, es_newer_sy, denom=len(sy_rows),
    )

    return results


def language_leak_sensitivity():
    """Check stability of embedded English-only page prevalence across strictness thresholds."""
    from audit_parity import EN_WORDS, ES_WORDS
    jsonl_path = os.path.join(DATA_DIR, "Registration pairs.jsonl")
    records = []
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            page_stats = []
            for p in obj.get("es", {}).get("pages", []):
                tokens = re.findall(r"[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ]+", (p.get("text") or "").lower())
                eh = sum(1 for t in tokens if t in EN_WORDS)
                sh = sum(1 for t in tokens if t in ES_WORDS)
                page_stats.append((len(tokens), eh, sh))
            records.append(page_stats)

    out = []
    for min_tok, min_en, ratio_thr in [
        (30, 6, 0.70),
        (30, 8, 0.78),
        (40, 10, 0.85),
        (50, 12, 0.90),
    ]:
        pkt_hits = 0
        pg_hits = 0
        for pstats in records:
            has_es = any(nt >= 30 and sh >= 8 and (sh / (eh + sh)) >= 0.70 for nt, eh, sh in pstats if (eh + sh) > 0)
            eng_p = sum(1 for nt, eh, sh in pstats if nt >= min_tok and eh >= min_en and (eh + sh) > 0 and (eh / (eh + sh)) >= ratio_thr)
            if eng_p > 0 and has_es:
                pkt_hits += 1
                pg_hits += eng_p
        out.append({
            "min_tokens": min_tok,
            "min_en_hits": min_en,
            "min_en_ratio": ratio_thr,
            "spanish_packets_affected": pkt_hits,
            "pct_of_963": round(100 * pkt_hits / len(records), 1),
            "english_pages_found": pg_hits,
        })
    return out


import xml.sax.saxutils as saxutils


def xml_esc(s):
    return saxutils.escape(str(s))


def make_svg_fig1(rows):
    """Figure 1: Four-Layer Parity Gap across 963 U.S. School District Registration Pairs."""
    n = len(rows)
    sy_rows = [r for r in rows if r["sy_diff_en_minus_es"] != ""]
    metrics = [
        ("Accurate PDF /Lang Tag\n(WCAG 3.1.1)",
         100 * sum(r["en_lang_cls"] == "en" for r in rows) / n,
         100 * sum(r["es_lang_cls"] == "es" for r in rows) / n,
         "37.3:1 discordant (28.5% ES mislabeled EN, p < .0001)"),
        ("Passes All 4 Mechanical\nADA/WCAG Checks",
         100 * sum(int(r["en_wcag4"]) == 4 for r in rows) / n,
         100 * sum(int(r["es_wcag4"]) == 4 for r in rows) / n,
         "3.4× higher in EN (12.0:1 discordant, p < .0001)"),
        ("Digitally Fillable PDF\n(Interactive Form Fields)",
         100 * sum(r["en_fillable"] == "1" for r in rows) / n,
         100 * sum(r["es_fillable"] == "1" for r in rows) / n,
         "3.2:1 discordant (80 EN-only vs. 25 ES-only, p < .0001)"),
        ("Structurally Tagged PDF\n(WCAG 1.3.1 Navigation)",
         100 * sum(r["en_tagged"] == "1" for r in rows) / n,
         100 * sum(r["es_tagged"] == "1" for r in rows) / n,
         "1.9:1 discordant (69 EN-only vs. 36 ES-only, p = .002)"),
        ("Free of Embedded Opposite-\nLanguage Pages",
         100 * sum(int(r["en_span_pages"]) == 0 for r in rows) / n,
         100 * sum(int(r["es_eng_pages"]) == 0 for r in rows) / n,
         "27.3% of ES packets embed EN pages (p < .0001)"),
        ("Current In-Text School Year\n(Among 438 Dated Pairs)",
         100 * sum(int(r["sy_diff_en_minus_es"]) >= 0 for r in sy_rows) / len(sy_rows),
         100 * sum(int(r["sy_diff_en_minus_es"]) <= 0 for r in sy_rows) / len(sy_rows),
         "ES stale 7.2× more often (36 vs. 5, p < .0001)"),
    ]

    W, H = 1040, 560
    left, right, top = 225, 355, 95
    bar_area = W - left - right
    row_h = 70

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>',
        'text { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; fill: #1b242c; }',
        '.title { font-size: 16.5px; font-weight: 700; }',
        '.sub { font-size: 12px; fill: #4a5968; }',
        '.label { font-size: 12px; font-weight: 600; }',
        '.val { font-size: 11px; font-weight: 600; }',
        '.note { font-size: 11px; fill: #334155; }',
        '.foot { font-size: 10.5px; fill: #5a6875; }',
        '</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="34" class="title">Paired Technical, Accessibility, Language, and Edition Parity Across 963 U.S. School Registration Packets</text>',
        '<text x="28" y="54" class="sub">Deterministic audit of paired English and Spanish PDFs from 683 public school districts (49 states + DC). Exact McNemar p-values shown.</text>',
        f'<rect x="{left}" y="68" width="14" height="10" fill="#1d4e89" rx="2"/>',
        f'<text x="{left+20}" y="77" class="val">English Packet</text>',
        f'<rect x="{left+125}" y="68" width="14" height="10" fill="#d96b27" rx="2"/>',
        f'<text x="{left+145}" y="77" class="val">Spanish Packet</text>',
    ]

    for pct in [0, 25, 50, 75, 100]:
        x = left + bar_area * (pct / 100.0)
        svg.append(f'<line x1="{x:.1f}" y1="{top-8}" x2="{x:.1f}" y2="{top + len(metrics)*row_h - 12}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{x:.1f}" y="{top + len(metrics)*row_h + 4}" text-anchor="middle" class="foot">{pct}%</text>')

    for idx, (lbl, en_v, es_v, note) in enumerate(metrics):
        y0 = top + idx * row_h
        lines = lbl.split("\n")
        for li, ln in enumerate(lines):
            svg.append(f'<text x="{left-12}" y="{y0 + 18 + li*15}" text-anchor="end" class="label">{xml_esc(ln)}</text>')
        w_en = bar_area * (en_v / 100.0)
        w_es = bar_area * (es_v / 100.0)
        svg.append(f'<rect x="{left}" y="{y0+6}" width="{w_en:.1f}" height="17" fill="#1d4e89" rx="2"/>')
        svg.append(f'<text x="{left+w_en+6:.1f}" y="{y0+19}" class="val" fill="#1d4e89">{en_v:.1f}%</text>')
        svg.append(f'<rect x="{left}" y="{y0+27}" width="{w_es:.1f}" height="17" fill="#d96b27" rx="2"/>')
        svg.append(f'<text x="{left+w_es+6:.1f}" y="{y0+40}" class="val" fill="#b85314">{es_v:.1f}%</text>')
        svg.append(f'<text x="{left + bar_area + 54}" y="{y0+29}" class="note">{xml_esc(note)}</text>')

    svg.append(f'<text x="28" y="{H-14}" class="foot">Note. Zero AI coders used. All indicators extracted deterministically from archived PDF binaries and text layers. All gaps persist at p &lt; .01 restricted to 1 pair/district (n = 683).</text>')
    svg.append('</svg>')
    with open(os.path.join(FIG_DIR, "Figure 1 - Four-Layer Parity Gap.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def make_svg_fig2(rows):
    """Figure 2: Two Different Failures by District Scale (Small vs Very Large)."""
    tiers = [
        ("small (1-5 schools)", "Small\n(1–5 schools)"),
        ("medium (6-15 schools)", "Medium\n(6–15 schools)"),
        ("large (16-40 schools)", "Large\n(16–40 schools)"),
        ("very_large (41+ schools)", "Very Large\n(41+ schools)"),
    ]
    pts = []
    for key, lbl in tiers:
        grp = [r for r in rows if r["size_tier"] == key]
        gn = len(grp)
        leak = 100 * sum(r["es_has_eng_leak"] == "1" for r in grp) / gn
        wrong_lang = 100 * sum(r["es_wrong_en_lang_tag"] == "1" for r in grp) / gn
        pts.append((lbl, gn, leak, wrong_lang))

    W, H = 860, 440
    left, right, top, bottom = 85, 65, 92, 95
    pw, ph = W - left - right, H - top - bottom

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>',
        'text { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; fill: #1b242c; }',
        '.title { font-size: 16.5px; font-weight: 700; }',
        '.sub { font-size: 12px; fill: #4a5968; }',
        '.ax { font-size: 11.5px; font-weight: 600; }',
        '.val { font-size: 12px; font-weight: 700; }',
        '.foot { font-size: 10.5px; fill: #5a6875; }',
        '</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="34" class="title">Two Distinct Inclusion Failures Across District Scale (n = 907 Pairs with NCES School Counts)</text>',
        '<text x="28" y="54" class="sub">Small districts show the highest rate of embedded English-only pages; very large districts show the highest rate of English /Lang mislabeling.</text>',
        f'<line x1="{left}" y1="74" x2="{left+22}" y2="74" stroke="#c0392b" stroke-width="3"/>',
        f'<circle cx="{left+11}" cy="74" r="4" fill="#c0392b"/>',
        f'<text x="{left+30}" y="78" class="ax">Embedded English-Only Pages in Spanish Packet</text>',
        f'<line x1="{left+345}" y1="74" x2="{left+367}" y2="74" stroke="#1d4e89" stroke-width="3"/>',
        f'<circle cx="{left+356}" cy="74" r="4" fill="#1d4e89"/>',
        f'<text x="{left+375}" y="78" class="ax">Spanish PDF Mislabeled /Lang = English (ADA Title II Defect)</text>',
    ]

    max_y = 45.0
    for yv in [0, 10, 20, 30, 40]:
        y = top + ph * (1 - yv / max_y)
        svg.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+pw}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" class="foot">{yv}%</text>')

    xs = [left + pw * (i + 0.5) / len(pts) for i in range(len(pts))]

    # Draw polylines
    p_leak = " ".join(f"{xs[i]:.1f},{top + ph*(1 - pts[i][2]/max_y):.1f}" for i in range(len(pts)))
    p_lang = " ".join(f"{xs[i]:.1f},{top + ph*(1 - pts[i][3]/max_y):.1f}" for i in range(len(pts)))
    svg.append(f'<polyline fill="none" stroke="#c0392b" stroke-width="3" points="{p_leak}"/>')
    svg.append(f'<polyline fill="none" stroke="#1d4e89" stroke-width="3" points="{p_lang}"/>')

    for i, (lbl, gn, leak, wl) in enumerate(pts):
        x = xs[i]
        y_leak = top + ph * (1 - leak / max_y)
        y_wl = top + ph * (1 - wl / max_y)
        svg.append(f'<circle cx="{x:.1f}" cy="{y_leak:.1f}" r="5.5" fill="#c0392b" stroke="#fff" stroke-width="1.5"/>')
        svg.append(f'<circle cx="{x:.1f}" cy="{y_wl:.1f}" r="5.5" fill="#1d4e89" stroke="#fff" stroke-width="1.5"/>')
        # Avoid label overlap
        off_leak = -12 if leak >= wl else 18
        off_wl = -12 if wl > leak else 18
        svg.append(f'<text x="{x:.1f}" y="{y_leak + off_leak:.1f}" text-anchor="middle" class="val" fill="#c0392b">{leak:.1f}%</text>')
        svg.append(f'<text x="{x:.1f}" y="{y_wl + off_wl:.1f}" text-anchor="middle" class="val" fill="#1d4e89">{wl:.1f}%</text>')
        for li, ln in enumerate(lbl.split("\n")):
            svg.append(f'<text x="{x:.1f}" y="{top+ph+22+li*15}" text-anchor="middle" class="ax">{ln}</text>')
        svg.append(f'<text x="{x:.1f}" y="{top+ph+52}" text-anchor="middle" class="foot">(n = {gn})</text>')

    svg.append(f'<text x="28" y="{H-14}" class="foot">Note. Excludes 56 pairs lacking NCES operational school counts. Very large districts generally face the earlier DOJ ADA Title II WCAG 2.1 AA compliance deadline (April 26, 2027).</text>')
    svg.append('</svg>')
    with open(os.path.join(FIG_DIR, "Figure 2 - Scale Paradox by District Size.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def make_svg_fig3(rows):
    """Figure 3: Civil-Rights & Legal Topics on Embedded English-Only Pages Inside Spanish Packets."""
    topic_labels = [
        ("signature_attestation", "Parent Signature / Legal Certification"),
        ("health_immunization", "Health, Immunization & Medical Forms"),
        ("medicaid_billing", "Medicaid Billing Consent"),
        ("records_ferpa", "FERPA / Student Records Release"),
        ("housing_mckinney", "McKinney-Vento / Temporary Housing"),
        ("language_hls", "Home Language Survey / Interpreter"),
        ("media_directory", "Media, Directory & Device Agreements"),
        ("meal_free_reduced", "Free / Reduced-Price Meal Forms"),
    ]
    counts = Counter()
    for r in rows:
        if r["es_has_eng_leak"] == "1" and r["es_leak_topics"]:
            for t in r["es_leak_topics"].split("|"):
                counts[t] += 1

    data = [(lbl, counts[k]) for k, lbl in topic_labels]
    W, H = 860, 440
    left, right, top = 275, 110, 82
    bw = W - left - right
    row_h = 38
    max_v = 250.0

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>',
        'text { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; fill: #1b242c; }',
        '.title { font-size: 16.5px; font-weight: 700; }',
        '.sub { font-size: 12px; fill: #4a5968; }',
        '.lbl { font-size: 12px; font-weight: 600; }',
        '.val { font-size: 11.5px; font-weight: 700; fill: #8c2d19; }',
        '.foot { font-size: 10.5px; fill: #5a6875; }',
        '</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="34" class="title">Civil-Rights &amp; Consent Domains on Untranslated English Pages Inside "Spanish" Packets</text>',
        '<text x="28" y="54" class="sub">Number of Spanish registration packets (out of 262 packets with embedded English-only pages; N = 963 total) matching each domain.</text>',
    ]

    for xv in [0, 50, 100, 150, 200, 250]:
        x = left + bw * (xv / max_v)
        svg.append(f'<line x1="{x:.1f}" y1="{top-6}" x2="{x:.1f}" y2="{top+len(data)*row_h-6}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{x:.1f}" y="{top+len(data)*row_h+10}" text-anchor="middle" class="foot">{xv}</text>')

    for i, (lbl, cnt) in enumerate(data):
        y = top + i * row_h
        w = bw * (cnt / max_v)
        pct_all = 100 * cnt / len(rows)
        svg.append(f'<text x="{left-12}" y="{y+18}" text-anchor="end" class="lbl">{xml_esc(lbl)}</text>')
        svg.append(f'<rect x="{left}" y="{y+4}" width="{w:.1f}" height="21" fill="#c0392b" opacity="0.88" rx="2"/>')
        svg.append(f'<text x="{left+w+8:.1f}" y="{y+19}" class="val">{cnt} packets ({pct_all:.1f}%)</text>')

    svg.append(f'<text x="28" y="{H-14}" class="foot">Note. Deterministic regex match on English-dominant pages (&gt;=30 words, &gt;=78% EN function words) inside packets with Spanish pages. Packets may match multiple domains.</text>')
    svg.append('</svg>')
    with open(os.path.join(FIG_DIR, "Figure 3 - Embedded English Gatekeeper Pages.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def main():
    with open(PAIR_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # Build deterministic 1-pair-per-district subset (sorted by record ID for exact reproducibility)
    by_dist = defaultdict(list)
    for r in rows:
        by_dist[r["district_key"]].append(r)
    one_per_dist = [sorted(v, key=lambda x: x["record"])[0] for k, v in sorted(by_dist.items())]
    no_ny = [r for r in rows if r["state"] != "NY"]
    no_ny_ca = [r for r in rows if r["state"] not in ("NY", "CA")]

    all_tests = []
    for subset, lbl in [
        (rows, f"Full sample (N={len(rows)} pairs)"),
        (one_per_dist, f"1 pair per district (N={len(one_per_dist)} districts)"),
        (no_ny, f"Excluding NY (N={len(no_ny)} pairs)"),
        (no_ny_ca, f"Excluding NY & CA (N={len(no_ny_ca)} pairs)"),
    ]:
        all_tests.extend(run_paired_battery(subset, lbl))

    with open(os.path.join(OUT_DIR, "statistical_robustness.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(all_tests[0].keys()))
        w.writeheader()
        w.writerows(all_tests)

    print("=== EXACT PAIRED MCNEMAR TESTS & ROBUSTNESS ===\n")
    for t in all_tests:
        if t["subset"].startswith("Full") or t["subset"].startswith("1 pair"):
            print(f"[{t['subset'][:18]:18s}] {t['metric']:46s} | EN={t['en_pct']:5.1f}% ES={t['es_pct']:5.1f}% | Disc={t['en_adv_pairs']:3d} vs {t['es_adv_pairs']:3d} (ratio {str(t['asymmetry_ratio']):>5s}) | p {t['p_str']}")

    print("\n--- Excluding NY & Excluding NY+CA headline check ---")
    for t in all_tests:
        if t["subset"].startswith("Excluding"):
            if any(k in t["metric"] for k in ["/Lang", "fillable", "all 4", "opposite-language", "in-text school"]):
                print(f"[{t['subset'][:22]:22s}] {t['metric']:42s} | EN={t['en_pct']:5.1f}% ES={t['es_pct']:5.1f}% | p {t['p_str']}")

    # Authoring tool mechanism for /Lang = en mislabeling on Spanish PDFs
    print("\n=== AUTHORING TOOL MECHANISM: WHY SPANISH PDFs GET MISLABELED /Lang = en ===")
    by_tool = defaultdict(list)
    for r in rows:
        by_tool[r["es_tool"]].append(r)
    tool_rows = []
    for tool, grp in sorted(by_tool.items(), key=lambda kv: -len(kv[1])):
        gn = len(grp)
        en_lbl = sum(r["es_lang_cls"] == "en" for r in grp)
        es_lbl = sum(r["es_lang_cls"] == "es" for r in grp)
        miss = sum(r["es_lang_cls"] == "missing" for r in grp)
        tag = sum(r["es_tagged"] == "1" for r in grp)
        fill = sum(r["es_fillable"] == "1" for r in grp)
        print(f"  {tool:16s} (n={gn:3d}): /Lang=en {100*en_lbl/gn:5.1f}% | /Lang=es {100*es_lbl/gn:5.1f}% | missing {100*miss/gn:5.1f}% | tagged {100*tag/gn:5.1f}% | fillable {100*fill/gn:5.1f}%")
        tool_rows.append(dict(es_tool=tool, n=gn, lang_en=en_lbl, lang_en_pct=round(100*en_lbl/gn, 1), lang_es=es_lbl, lang_es_pct=round(100*es_lbl/gn, 1), lang_missing=miss, tagged=tag, fillable=fill))
    with open(os.path.join(OUT_DIR, "authoring_tool_mechanism.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(tool_rows[0].keys()))
        w.writeheader()
        w.writerows(tool_rows)

    # Top 10 states breakdown
    print("\n=== TOP 10 STATES BREAKDOWN ===")
    by_st = defaultdict(list)
    for r in rows:
        by_st[r["state"]].append(r)
    st_rows = []
    for st, grp in sorted(by_st.items(), key=lambda kv: -len(kv[1]))[:12]:
        gn = len(grp)
        w_en = sum(r["es_wrong_en_lang_tag"] == "1" for r in grp)
        leak = sum(r["es_has_eng_leak"] == "1" for r in grp)
        ef = sum(r["en_fillable"] == "1" for r in grp)
        sf = sum(r["es_fillable"] == "1" for r in grp)
        w4e = sum(int(r["en_wcag4"]) == 4 for r in grp)
        w4s = sum(int(r["es_wcag4"]) == 4 for r in grp)
        print(f"  {st} (n={gn:3d}): ES_/Lang=en {100*w_en/gn:4.1f}% | ES_eng_leak {100*leak/gn:4.1f}% | Fill EN/ES {100*ef/gn:4.1f}%/{100*sf/gn:4.1f}% | WCAG4 EN/ES {100*w4e/gn:4.1f}%/{100*w4s/gn:4.1f}%")
        st_rows.append(dict(state=st, n=gn, es_wrong_en_pct=round(100*w_en/gn, 1), es_eng_leak_pct=round(100*leak/gn, 1), en_fill_pct=round(100*ef/gn, 1), es_fill_pct=round(100*sf/gn, 1), en_wcag4_pct=round(100*w4e/gn, 1), es_wcag4_pct=round(100*w4s/gn, 1)))
    with open(os.path.join(OUT_DIR, "top_states_parity.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(st_rows[0].keys()))
        w.writeheader()
        w.writerows(st_rows)

    # District-level "any defect" summary across all 683 unique districts
    any_es_defect_dist = 0
    for dk, grp in by_dist.items():
        if any(r["es_wrong_en_lang_tag"] == "1" or r["es_has_eng_leak"] == "1" or (r["en_fillable"] == "1" and r["es_fillable"] == "0") or (r["sy_diff_en_minus_es"] != "" and int(r["sy_diff_en_minus_es"]) > 0) for r in grp):
            any_es_defect_dist += 1
    any_es_defect_pair = sum(1 for r in rows if r["es_wrong_en_lang_tag"] == "1" or r["es_has_eng_leak"] == "1" or (r["en_fillable"] == "1" and r["es_fillable"] == "0") or (r["sy_diff_en_minus_es"] != "" and int(r["sy_diff_en_minus_es"]) > 0))
    print(f"\n=== COMPOSITE ANY-PARITY-DEFECT REACH ===")
    print(f"  Pairs with >=1 objective Spanish-disadvantaging defect (wrong /Lang=en, embedded EN page, EN-fillable/ES-flat, or stale ES school year): {any_es_defect_pair}/{len(rows)} ({100*any_es_defect_pair/len(rows):.1f}%)")
    print(f"  Unique districts with >=1 such defect: {any_es_defect_dist}/{len(by_dist)} ({100*any_es_defect_dist/len(by_dist):.1f}%)")

    # Language-leakage threshold sensitivity
    import sys
    sys.path.insert(0, os.path.join(BRANCH_DIR, "scripts"))
    sens = language_leak_sensitivity()
    print("\n=== LANGUAGE LEAKAGE THRESHOLD SENSITIVITY ===")
    for s in sens:
        print(f"  min_tok={s['min_tokens']:2d}, min_en={s['min_en_hits']:2d}, ratio>={s['min_en_ratio']:.2f} -> {s['spanish_packets_affected']}/963 ({s['pct_of_963']}%) packets, {s['english_pages_found']} pages")
    with open(os.path.join(OUT_DIR, "leak_sensitivity.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sens[0].keys()))
        w.writeheader()
        w.writerows(sens)

    # Pull 8 crisp verifiable case exemplars across all four failure modes
    with open(LEAK_CSV, encoding="utf-8") as f:
        leaks = list(csv.DictReader(f))
    print("\n=== VERIFIABLE ILLUSTRATIVE EXEMPLARS (FOR 5-MINUTE AUTHOR SPOT-CHECK) ===")
    # 1. McKinney-Vento embedded EN page
    mv = [l for l in leaks if "housing_mckinney" in l["topics"] and float(l["en_ratio"]) >= 0.90][:3]
    print("  McKinney-Vento EN page inside ES packet:")
    for x in mv:
        print(f"    {x['record']} ({x['state']}, p.{x['page_num']}/{x['es_pages']}, en_ratio={x['en_ratio']}): {x['snippet'][:140]}")
    # 2. Medicaid consent embedded EN page
    mc = [l for l in leaks if "medicaid_billing" in l["topics"] and float(l["en_ratio"]) >= 0.90][:3]
    print("  Medicaid Consent EN page inside ES packet:")
    for x in mc:
        print(f"    {x['record']} ({x['state']}, p.{x['page_num']}/{x['es_pages']}, en_ratio={x['en_ratio']}): {x['snippet'][:140]}")
    # 3. FERPA/Records embedded EN page
    fr = [l for l in leaks if "records_ferpa" in l["topics"] and float(l["en_ratio"]) >= 0.90][:3]
    print("  FERPA/Records EN page inside ES packet:")
    for x in fr:
        print(f"    {x['record']} ({x['state']}, p.{x['page_num']}/{x['es_pages']}, en_ratio={x['en_ratio']}): {x['snippet'][:140]}")
    # 4. Severe school-year lag (>=3 yrs)
    stale = sorted([r for r in rows if r["sy_diff_en_minus_es"] != "" and int(r["sy_diff_en_minus_es"]) >= 2], key=lambda x: -int(x["sy_diff_en_minus_es"]))[:4]
    print("  Severe School-Year Drift (EN newer than ES):")
    for x in stale:
        print(f"    {x['record']} ({x['state']}, {x['size_tier']}): EN={x['en_max_sy']}-{int(x['en_max_sy'])+1} vs ES={x['es_max_sy']}-{int(x['es_max_sy'])+1} (lag={x['sy_diff_en_minus_es']} yrs)")
    # 5. Fillable EN vs flat ES + wrong /Lang=en in very large district
    combo = [r for r in rows if r["size_tier"] == "very_large (41+ schools)" and r["en_fillable"] == "1" and r["es_fillable"] == "0" and r["es_wrong_en_lang_tag"] == "1"][:4]
    print("  Compound Technical Defect in Very Large Districts (EN fillable + ES flat + ES /Lang=en):")
    for x in combo:
        print(f"    {x['record']} ({x['state']}, {x['op_schools']} schools): EN widgets={x['en_widgets']} vs ES widgets=0, ES /Lang={x['es_lang_raw']}")

    # Generate SVGs
    make_svg_fig1(rows)
    make_svg_fig2(rows)
    make_svg_fig3(rows)
    print("\nSaved 3 SVG figures to:", FIG_DIR)


if __name__ == "__main__":
    main()
