#!/usr/bin/env python3
"""Offline integrity & headline-stat verification for k12-registration-parity-dataset."""
import csv
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

def load_csv(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    pairs = load_csv("data/pair_parity_audit.csv")
    leaks = load_csv("data/embedded_english_pages_summary.csv")
    supp = load_csv("data/supplemental_gateways.csv")
    states = load_csv("data/state_summary.csv")
    rob = load_csv("data/statistical_robustness.csv")

    assert len(pairs) == 963, f"Expected 963 pairs, got {len(pairs)}"
    districts = {r["district_key"] for r in pairs}
    assert len(districts) == 683, f"Expected 683 districts, got {len(districts)}"
    assert len(states) == 50, f"Expected 50 jurisdictions (49 states + DC), got {len(states)}"
    assert len(leaks) == 796, f"Expected 796 leak pages, got {len(leaks)}"
    assert len(supp) == 120, f"Expected 120 supplemental records, got {len(supp)}"

    es_wrong_en = sum(r["es_wrong_en_lang_tag"] == "1" for r in pairs)
    es_valid_es = sum(r["es_lang_cls"] == "es" for r in pairs)
    es_leak = sum(r["es_has_eng_leak"] == "1" for r in pairs)
    en_fill = sum(r["en_fillable"] == "1" for r in pairs)
    es_fill = sum(r["es_fillable"] == "1" for r in pairs)
    any_gap_pairs = sum(r["any_spanish_gap"] == "1" for r in pairs)
    any_gap_dist = len({r["district_key"] for r in pairs if r["any_spanish_gap"] == "1"})

    assert es_wrong_en == 274
    assert es_valid_es == 51
    assert es_leak == 262
    assert en_fill == 347 and es_fill == 292
    assert any_gap_pairs == 557 and any_gap_dist == 401

    with open(os.path.join(ROOT, "docs", "data", "site_data.json"), encoding="utf-8") as f:
        sd = json.load(f)
    assert len(sd["rows"]) == 963

    print("OK: All 963 pairs, 683 districts, 796 embedded English pages, 120 supplemental rows, and site_data.json verified.")
    print(f"    Districts with >=1 Spanish-disadvantaging gap: {any_gap_dist}/683 ({100*any_gap_dist/683:.1f}%)")
    print(f"    Spanish mislabeled /Lang=en: {es_wrong_en}/963 ({100*es_wrong_en/963:.1f}%) vs /Lang=es: {es_valid_es}/963 ({100*es_valid_es/963:.1f}%)")
    print(f"    Spanish packets with embedded English pages: {es_leak}/963 ({100*es_leak/963:.1f}%)")

if __name__ == "__main__":
    main()
