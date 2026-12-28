#!/usr/bin/env python3
"""Basic M4 skill-bundle checks: files, pack copy, frontmatter, active routes."""

import hashlib
import json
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
    if manifest.get("packVersion") != "2026-W52" or manifest.get("version") != "0.20":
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
    if "不得调用 `show_widget` 来画周更卡" not in skill:
        errors.append("SKILL.md missing no-show_widget rule for weekly cards")
    if "widget_guidelines" not in skill:
        errors.append("SKILL.md missing current widget guidelines tool name (daily cards)")
    for rel in (
        "scripts/weekly_card.py",
        "references/weekly-card.template.html",
        "references/weekly-card-data.example.json",
        "references/runtime-compatibility.md",
    ):
        if not (HERE / rel).exists():
            errors.append(f"missing {rel}")
    if (HERE / "references/weekly-update.widget.html").exists():
        errors.append("old model-drawn weekly widget must not ship")
    if (HERE / "references/weekly-update-text.md").exists():
        errors.append("all-text weekly experiment must not ship")
    card_template = HERE / "references/weekly-card.template.html"
    if card_template.exists():
        card_html = card_template.read_text(encoding="utf-8")
        for marker in ("WorkBuddy 每周模型速览", "最近发布", "按类别看", "本周可以试试"):
            if marker not in card_html:
                errors.append(f"weekly card template missing {marker}")
        if "{{HEADLINE}}" not in card_html:
            errors.append("weekly card placeholder missing")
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
