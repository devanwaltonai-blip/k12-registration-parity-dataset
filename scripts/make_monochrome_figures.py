#!/usr/bin/env python3
"""
Generate 3 pared-down, monochrome, Schwartz/Greeno-inspired APA SVG figures.
High data-ink ratio: generous whitespace, direct labeling, zero boxed prose callouts,
and clear visual geometry that lets the contrast convey the insight immediately.
"""
import csv
import os
import xml.sax.saxutils as saxutils
from collections import Counter

BRANCH_DIR = "/Users/devanwalton/Desktop/Leadership Project/Parity Audit Branch 01"
PAIR_CSV = os.path.join(BRANCH_DIR, "data", "pair_parity_audit.csv")
FIG_DIR = os.path.join(BRANCH_DIR, "figures")


def esc(s):
    return saxutils.escape(str(s))


def make_fig1_dumbbell(rows):
    """Figure 1: Pared-down paired dumbbell plot. Every gap pulls cleanly in one direction."""
    n = len(rows)
    sy_rows = [r for r in rows if r["sy_diff_en_minus_es"] != ""]
    items = [
        ("Screen-reader language tag",
         100 * sum(r["es_lang_cls"] == "es" for r in rows) / n,
         100 * sum(r["en_lang_cls"] == "en" for r in rows) / n),
        ("All 4 accessibility basics",
         100 * sum(int(r["es_wcag4"]) == 4 for r in rows) / n,
         100 * sum(int(r["en_wcag4"]) == 4 for r in rows) / n),
        ("Fillable on a computer",
         100 * sum(r["es_fillable"] == "1" for r in rows) / n,
         100 * sum(r["en_fillable"] == "1" for r in rows) / n),
        ("All pages in target language",
         100 * sum(int(r["es_eng_pages"]) == 0 for r in rows) / n,
         100 * sum(int(r["en_span_pages"]) == 0 for r in rows) / n),
        ("Current school-year edition",
         100 * sum(int(r["sy_diff_en_minus_es"]) <= 0 for r in sy_rows) / len(sy_rows),
         100 * sum(int(r["sy_diff_en_minus_es"]) >= 0 for r in sy_rows) / len(sy_rows)),
    ]

    W, H = 760, 320
    left, right, top = 225, 55, 58
    pw = W - left - right
    row_h = 46

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>',
        'text { font-family: Arial, "Helvetica Neue", Helvetica, sans-serif; fill: #1a1a1a; }',
        '.lbl { font-size: 13px; fill: #1a1a1a; }',
        '.val_es { font-size: 11.5px; fill: #595959; }',
        '.val_en { font-size: 11.5px; font-weight: 700; fill: #111111; }',
        '.ax { font-size: 11px; fill: #666666; }',
        '.leg { font-size: 12px; fill: #1a1a1a; }',
        '</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        # Minimal inline key aligned cleanly above plot
        f'<circle cx="{left+8}" cy="24" r="5.5" fill="#ffffff" stroke="#404040" stroke-width="2"/>',
        f'<text x="{left+20}" y="28" class="leg">Spanish packet</text>',
        f'<circle cx="{left+142}" cy="24" r="5.5" fill="#111111"/>',
        f'<text x="{left+154}" y="28" class="leg" font-weight="700">English packet</text>',
    ]

    # Subtle vertical reference grid + clean x-axis baseline
    y_bot = top + (len(items) - 1) * row_h + 26
    for pct in [0, 25, 50, 75, 100]:
        x = left + pw * (pct / 100.0)
        svg.append(f'<line x1="{x:.1f}" y1="{top-14}" x2="{x:.1f}" y2="{y_bot}" stroke="#ededed" stroke-width="1"/>')
        svg.append(f'<text x="{x:.1f}" y="{y_bot+18}" text-anchor="middle" class="ax">{pct}%</text>')
    svg.append(f'<line x1="{left}" y1="{y_bot}" x2="{left+pw}" y2="{y_bot}" stroke="#b3b3b3" stroke-width="1"/>')

    for i, (lbl, es_v, en_v) in enumerate(items):
        y = top + i * row_h
        x_es = left + pw * (es_v / 100.0)
        x_en = left + pw * (en_v / 100.0)

        svg.append(f'<text x="{left-16}" y="{y+4}" text-anchor="end" class="lbl">{esc(lbl)}</text>')
        # Connecting gap bar (shows magnitude of within-district drop immediately)
        svg.append(f'<line x1="{x_es:.1f}" y1="{y}" x2="{x_en:.1f}" y2="{y}" stroke="#262626" stroke-width="2.6"/>')
        # Spanish open circle, English filled black circle
        svg.append(f'<circle cx="{x_es:.1f}" cy="{y}" r="5.8" fill="#ffffff" stroke="#404040" stroke-width="2.2"/>')
        svg.append(f'<circle cx="{x_en:.1f}" cy="{y}" r="5.8" fill="#111111"/>')

        # Crisp direct values outside the endpoints
        # Handle close dots cleanly (always put ES left of x_es and EN right of x_en)
        if x_es < left + 28:
            svg.append(f'<text x="{x_es:.1f}" y="{y+20}" text-anchor="middle" class="val_es">{es_v:.0f}%</text>')
        else:
            svg.append(f'<text x="{x_es-11:.1f}" y="{y+4}" text-anchor="end" class="val_es">{es_v:.0f}%</text>')

        if x_en > left + pw - 24:
            svg.append(f'<text x="{x_en:.1f}" y="{y-12}" text-anchor="middle" class="val_en">{en_v:.0f}%</text>')
        else:
            svg.append(f'<text x="{x_en+11:.1f}" y="{y+4}" text-anchor="start" class="val_en">{en_v:.0f}%</text>')

    svg.append('</svg>')
    with open(os.path.join(FIG_DIR, "Mono Figure 1 - Parity Gap.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def make_fig2_twopart(rows):
    """Figure 2: Clean side-by-side two-panel monochrome layout (Schwartz/Greeno style).
    Panel A: Single vertical stacked bar of all 963 Spanish packets (27% vs 73%).
    Panel B: Independent share (% of those 262 packets) leaving each high-stakes form in English.
    Zero diagonals, zero zoom cones, shared top/bottom baselines."""
    counts = Counter()
    for r in rows:
        if r["es_has_eng_leak"] == "1" and r["es_leak_topics"]:
            for t in r["es_leak_topics"].split("|"):
                counts[t] += 1

    domains = [
        ("signature_attestation", "Signature or legal consent", "#141414"),
        ("health_immunization", "Health or immunization", "#141414"),
        ("medicaid_billing", "Medicaid billing consent", "#636363"),
        ("records_ferpa", "Student records (FERPA)", "#636363"),
        ("housing_mckinney", "Temporary housing (McKinney-Vento)", "#636363"),
        ("language_hls", "Home language survey", "#636363"),
    ]

    W, H = 760, 295
    y_top, y_bot = 52, 248
    bar_total_h = y_bot - y_top  # 196px

    # Panel A stacked bar geometry
    a_x, a_w = 28, 52
    h_leak = bar_total_h * (262.0 / 963.0)
    h_clean = bar_total_h - h_leak

    # Panel B horizontal bar geometry
    b_lbl_x = 446
    b_left = 458
    b_pw = 224  # 0% to 100%

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>',
        'text { font-family: Arial, "Helvetica Neue", Helvetica, sans-serif; fill: #1a1a1a; }',
        '.panel { font-size: 12.5px; font-weight: 700; fill: #1a1a1a; }',
        '.lbl { font-size: 12px; fill: #1a1a1a; }',
        '.val { font-size: 11.5px; font-weight: 700; fill: #1a1a1a; }',
        '.sub { font-size: 11px; fill: #595959; }',
        '.ax { font-size: 11px; fill: #666666; }',
        '</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',

        # Panel A header & vertical stacked bar
        f'<text x="20" y="26" class="panel">A. All 963 Spanish packets</text>',
        f'<rect x="{a_x}" y="{y_top}" width="{a_w}" height="{h_clean:.1f}" fill="#e8e8e8" stroke="#b8b8b8" stroke-width="0.9"/>',
        f'<rect x="{a_x}" y="{y_top+h_clean:.1f}" width="{a_w}" height="{h_leak:.1f}" fill="#1a1a1a"/>',

        # Panel A direct labels beside the two segments
        f'<text x="{a_x+a_w+12}" y="{y_top + h_clean/2 - 6:.1f}" class="val" fill="#4d4d4d">73%</text>',
        f'<text x="{a_x+a_w+12}" y="{y_top + h_clean/2 + 9:.1f}" class="sub">all Spanish</text>',
        f'<text x="{a_x+a_w+12}" y="{y_top + h_clean/2 + 23:.1f}" class="sub">(701 packets)</text>',

        f'<text x="{a_x+a_w+12}" y="{y_top + h_clean + h_leak/2 - 6:.1f}" class="val">27%</text>',
        f'<text x="{a_x+a_w+12}" y="{y_top + h_clean + h_leak/2 + 9:.1f}" class="lbl">include English</text>',
        f'<text x="{a_x+a_w+12}" y="{y_top + h_clean + h_leak/2 + 23:.1f}" class="sub">(262 packets)</text>',

        # Clean vertical hairline separator between panels
        f'<line x1="210" y1="14" x2="210" y2="274" stroke="#e2e2e2" stroke-width="1"/>',

        # Panel B header
        f'<text x="232" y="26" class="panel">B. Share of those 262 packets leaving each form in English</text>',
    ]

    # Panel B subtle vertical grid & bottom baseline aligned with Panel A
    for pct in [0, 25, 50, 75, 100]:
        x = b_left + b_pw * (pct / 100.0)
        svg.append(f'<line x1="{x:.1f}" y1="{y_top}" x2="{x:.1f}" y2="{y_bot}" stroke="#efefef" stroke-width="1"/>')
        if pct in (0, 50, 100):
            svg.append(f'<text x="{x:.1f}" y="{y_bot+18}" text-anchor="middle" class="ax">{pct}%</text>')
    svg.append(f'<line x1="{b_left}" y1="{y_bot}" x2="{b_left+b_pw}" y2="{y_bot}" stroke="#999999" stroke-width="1"/>')

    row_h = 31.5
    start_y = y_top + 6
    for i, (k, lbl, col) in enumerate(domains):
        cnt = counts[k]
        pct = 100.0 * cnt / 262.0
        y = start_y + i * row_h
        w = b_pw * (pct / 100.0)
        svg.append(f'<text x="{b_lbl_x}" y="{y+14}" text-anchor="end" class="lbl">{esc(lbl)}</text>')
        svg.append(f'<rect x="{b_left}" y="{y+2}" width="{w:.1f}" height="16" fill="{col}"/>')
        svg.append(f'<text x="{b_left+w+7:.1f}" y="{y+14}" class="val">{int(pct + 0.5)}%</text>')
        svg.append(f'<text x="{b_left+w+37:.1f}" y="{y+14}" class="sub">({cnt})</text>')

    svg.append('</svg>')
    with open(os.path.join(FIG_DIR, "Mono Figure 2 - Embedded English Pages.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def make_fig3_crossover(rows):
    """Figure 3: Pure Schwartz/Greeno crossover plot — direct end-of-line labels, zero boxes."""
    tiers = [
        ("small (1-5 schools)", "Small", "1–5"),
        ("medium (6-15 schools)", "Medium", "6–15"),
        ("large (16-40 schools)", "Large", "16–40"),
        ("very_large (41+ schools)", "Very large", "41+"),
    ]
    pts = []
    for key, t1, t2 in tiers:
        grp = [r for r in rows if r["size_tier"] == key]
        gn = len(grp)
        leak = 100 * sum(r["es_has_eng_leak"] == "1" for r in grp) / gn
        wl = 100 * sum(r["es_wrong_en_lang_tag"] == "1" for r in grp) / gn
        pts.append((t1, t2, gn, leak, wl))

    W, H = 760, 320
    left, right, top, bottom = 65, 210, 34, 68
    pw, ph = W - left - right, H - top - bottom
    max_y = 45.0

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>',
        'text { font-family: Arial, "Helvetica Neue", Helvetica, sans-serif; fill: #1a1a1a; }',
        '.val { font-size: 12px; font-weight: 700; fill: #111111; }',
        '.val2 { font-size: 12px; fill: #595959; }',
        '.end1 { font-size: 12.5px; font-weight: 700; fill: #111111; }',
        '.end2 { font-size: 12.5px; fill: #4d4d4d; }',
        '.ax { font-size: 12px; font-weight: 700; fill: #1a1a1a; }',
        '.sub { font-size: 11px; fill: #666666; }',
        '</style>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]

    for yv in [0, 10, 20, 30, 40]:
        y = top + ph * (1 - yv / max_y)
        col = "#b3b3b3" if yv == 0 else "#ededed"
        svg.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+pw}" y2="{y:.1f}" stroke="{col}" stroke-width="1"/>')
        svg.append(f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" class="sub">{yv}%</text>')

    xs = [left + pw * (i + 0.35) / (len(pts) - 0.3) for i in range(len(pts))]

    p_leak = " ".join(f"{xs[i]:.1f},{top + ph*(1 - pts[i][3]/max_y):.1f}" for i in range(len(pts)))
    p_wl = " ".join(f"{xs[i]:.1f},{top + ph*(1 - pts[i][4]/max_y):.1f}" for i in range(len(pts)))

    svg.append(f'<polyline fill="none" stroke="#666666" stroke-width="2.4" stroke-dasharray="6,4" points="{p_leak}"/>')
    svg.append(f'<polyline fill="none" stroke="#111111" stroke-width="2.8" points="{p_wl}"/>')

    for i, (t1, t2, gn, leak, wl) in enumerate(pts):
        x = xs[i]
        y_leak = top + ph * (1 - leak / max_y)
        y_wl = top + ph * (1 - wl / max_y)

        svg.append(f'<circle cx="{x:.1f}" cy="{y_leak:.1f}" r="5" fill="#ffffff" stroke="#525252" stroke-width="2.2"/>')
        svg.append(f'<circle cx="{x:.1f}" cy="{y_wl:.1f}" r="5" fill="#111111"/>')

        if i == 0:
            svg.append(f'<text x="{x:.1f}" y="{y_leak-11:.1f}" text-anchor="middle" class="val2">{int(leak + 0.5)}%</text>')
            svg.append(f'<text x="{x:.1f}" y="{y_wl+20:.1f}" text-anchor="middle" class="val">{int(wl + 0.5)}%</text>')
        else:
            svg.append(f'<text x="{x:.1f}" y="{y_wl-11:.1f}" text-anchor="middle" class="val">{int(wl + 0.5)}%</text>')
            svg.append(f'<text x="{x:.1f}" y="{y_leak+20:.1f}" text-anchor="middle" class="val2">{int(leak + 0.5)}%</text>')

        svg.append(f'<text x="{x:.1f}" y="{top+ph+22}" text-anchor="middle" class="ax">{t1}</text>')
        svg.append(f'<text x="{x:.1f}" y="{top+ph+37}" text-anchor="middle" class="sub">{t2} schools</text>')

    # Direct end-of-line labels (no separate legend needed!)
    y_wl_end = top + ph * (1 - pts[3][4] / max_y)
    y_lk_end = top + ph * (1 - pts[3][3] / max_y)
    lx = xs[3] + 16
    svg.append(f'<text x="{lx:.1f}" y="{y_wl_end-2:.1f}" class="end1">Mislabeled "English"</text>')
    svg.append(f'<text x="{lx:.1f}" y="{y_wl_end+14:.1f}" class="sub">for screen readers</text>')

    svg.append(f'<text x="{lx:.1f}" y="{y_lk_end-2:.1f}" class="end2">Includes English pages</text>')
    svg.append(f'<text x="{lx:.1f}" y="{y_lk_end+14:.1f}" class="sub">inside Spanish packet</text>')

    svg.append(f'<text x="{left + pw/2:.1f}" y="{H-8}" text-anchor="middle" class="sub">District size (NCES operational schools)</text>')
    svg.append('</svg>')
    with open(os.path.join(FIG_DIR, "Mono Figure 3 - Scale Paradox.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(svg))


def main():
    with open(PAIR_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    make_fig1_dumbbell(rows)
    make_fig2_twopart(rows)
    make_fig3_crossover(rows)
    print("Generated 3 pared-down Schwartz/Greeno monochrome figures.")


if __name__ == "__main__":
    main()
