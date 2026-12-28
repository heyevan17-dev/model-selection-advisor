#!/usr/bin/env python3
"""Basic M4 skill-bundle checks: files, pack copy, frontmatter, active routes."""

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    errors = []
    for rel in (
        "SKILL.md",
        "manifest.json",
        "references/weekly-pack.json",
        "references/rules.md",
        "references/response-examples.md",
        "references/scheduling.md",
    ):
        if not (HERE / rel).exists():
            errors.append(f"missing {rel}")
    skill = (HERE / "SKILL.md").read_text(encoding="utf-8")
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("packVersion") != "2026-W52" or manifest.get("version") != "0.21":
        errors.append("manifest metadata")
    if not (HERE / "references/last-seen.json").exists():
        errors.append("missing last-seen.json")
    if "Qwen4-Max" in skill or "GPT-6.3 Astra" in skill:
        errors.append("SKILL.md still hardcodes recommendation names; should read from pack only")
    if "name: model-selection-advisor" not in skill:
        errors.append("SKILL.md frontmatter name")
    if "references/weekly-pack.json" not in skill:
        errors.append("SKILL.md does not point to pack")
    if "weekly_card.py" not in skill:
        errors.append("SKILL.md must require the deterministic weekly renderer")
    if "不得调用 `show_widget` 来画周更卡" in skill:
        errors.append("SKILL.md still forbids show_widget for the weekly card")
    for marker in ("widget_code", "weekly-widget-<date>.json", "原样"):
        if marker not in skill:
            errors.append(f"SKILL.md missing native weekly handoff rule: {marker}")
    if "widget_guidelines" not in skill:
        errors.append("SKILL.md missing current widget guidelines tool name (daily cards)")
    for rel in (
        "scripts/weekly_card.py",
        "references/weekly-widget.template.html",
        "references/weekly-card-data.example.json",
        "references/runtime-compatibility.md",
    ):
        if not (HERE / rel).exists():
            errors.append(f"missing {rel}")
    for rel in (
        "references/weekly-update.widget.html",
        "references/weekly-card.template.html",
    ):
        if (HERE / rel).exists():
            errors.append(f"obsolete weekly rendering file must not ship: {rel}")
    if (HERE / "references/weekly-update-text.md").exists():
        errors.append("all-text weekly experiment must not ship")
    card_template = HERE / "references/weekly-widget.template.html"
    if card_template.exists():
        card_html = card_template.read_text(encoding="utf-8")
        for marker in ("WorkBuddy 每周模型速览", "最近发布", "按类别看", "本周可以试试"):
            if marker not in card_html:
                errors.append(f"weekly card template missing {marker}")
        for marker in ("{{SR_ONLY}}", "{{HEADLINE}}", "{{RELEASES_HTML}}", "{{CATEGORIES_HTML}}", "{{TRIES_HTML}}"):
            if marker not in card_html:
                errors.append(f"weekly widget placeholder missing: {marker}")
        if re.search(r"<!doctype\s+html|<html\b|<head\b|<body\b", card_html, re.I):
            errors.append("weekly widget must be an HTML fragment, not a document")
        if "<script" in card_html.lower() or re.search(r"https?://", card_html):
            errors.append("weekly widget must not include scripts or external URLs")
        for marker in ("var(--font-sans)", "var(--card)", "var(--foreground)", "var(--status-info)"):
            if marker not in card_html:
                errors.append(f"weekly widget missing host theme variable: {marker}")
        if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|position:\s*fixed", card_html):
            errors.append("weekly widget must not hardcode colors or fixed positioning")
    renderer = (HERE / "scripts/weekly_card.py").read_text(encoding="utf-8")
    if "webbrowser" in renderer or "打开默认浏览器" in renderer:
        errors.append("weekly renderer must not open a browser")
    if "widget_code" not in renderer or "weekly-widget-" not in renderer:
        errors.append("weekly renderer must produce the prebuilt show_widget payload")
    pack = json.loads((HERE / "references/weekly-pack.json").read_text(encoding="utf-8"))
    if pack.get("packVersion") != "2026-W52" or pack.get("rulesetVersion") != "reco-rules-0.2":
        errors.append("pack metadata mismatch")
    src = ROOT / "data/2026-W52/weekly-pack.json"
    if src.exists() and sha(src) != sha(HERE / "references/weekly-pack.json"):
        errors.append("bundled weekly-pack differs from canonical M3 pack")
    active = [r for r in pack["routes"] if r["status"] == "active"]
    if len(active) != 5:
        errors.append(f"expected 5 active routes, got {len(active)}")
    if sum(1 for r in pack["routes"] if r.get("platformScope", "").startswith("platform:")) != 4:
        errors.append("expected 4 platform observing routes")
    print("OK skill:", HERE)
    print("pack:", pack["packVersion"], "rules:", pack["rulesetVersion"],
          "active:", len(active), "routes:", len(pack["routes"]))
    for e in errors:
        print("ERROR:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
