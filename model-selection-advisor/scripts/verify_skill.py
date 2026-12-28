#!/usr/bin/env python3
"""Checks for the v0.24 fixed-template card Skill and concise automation prompts."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_template(path: Path, markers: tuple[str, ...], host_theme: bool, errors: list[str]) -> None:
    if not path.exists():
        errors.append(f"missing {path}")
        return
    text = path.read_text(encoding="utf-8")
    if re.search(r"<!doctype\s+html|<html\b|<head\b|<body\b", text, re.I):
        errors.append(f"{path.name} must be an HTML fragment, not a document")
    if "<script" in text.lower() or re.search(r"https?://", text):
        errors.append(f"{path.name} must not include scripts or external URLs")
    if re.search(r"<form[\s>]|position\s*:\s*fixed|\b(?:localStorage|sessionStorage)\b", text, re.I):
        errors.append(f"{path.name} must not use forms, fixed positioning, or storage")
    if ".sr-only" not in text or "<h2 class=\"sr-only\">" not in text:
        errors.append(f"{path.name} missing accessible summary heading")
    if "{{" not in text:
        errors.append(f"{path.name} missing placeholders")
    for marker in markers:
        if marker not in text:
            errors.append(f"{path.name} missing {marker}")
    if host_theme:
        for marker in ("var(--font-sans)", "var(--card)", "var(--foreground)", "var(--status-info)"):
            if marker not in text:
                errors.append(f"{path.name} missing host theme variable: {marker}")
        if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", text):
            errors.append(f"{path.name} must not hardcode colors")


def check_rank(copy: Path, errors: list[str]) -> None:
    script = copy / "scripts/rank_workbuddy.py"
    outputs = []
    for _ in range(2):
        run = subprocess.run(
            [sys.executable, str(script), "--scene", "general", "--tier", "current"],
            capture_output=True,
            text=True,
            cwd=copy,
        )
        if run.returncode != 0:
            errors.append(f"rank_workbuddy.py failed: {run.stderr.strip()}")
            return
        outputs.append(run.stdout)
    if outputs[0] != outputs[1]:
        errors.append("rank_workbuddy.py output is not deterministic")
    data = json.loads(outputs[0])
    if data.get("candidateCount") != 28 or len(data.get("eligibleShortlist", [])) < 3:
        errors.append("rank shortlist metadata unexpected")


def check_automation_invocation(copy: Path, skill: str, errors: list[str]) -> None:
    phrase = "请使用 model-selection-advisor 技能"
    onboarding = (copy / "references/onboarding.md").read_text(encoding="utf-8")
    scheduling = (copy / "references/scheduling.md").read_text(encoding="utf-8")
    rules = (copy / "references/rules.md").read_text(encoding="utf-8")
    for name, text in (("SKILL.md", skill), ("onboarding.md", onboarding), ("scheduling.md", scheduling), ("rules.md", rules)):
        if phrase not in text:
            errors.append(f"{name} missing explicit automation Skill invocation: {phrase}")
    if "自动任务不会自动继承" not in skill or "用户可见 prompt" not in skill:
        errors.append("SKILL.md missing why automation must explicitly name the Skill")
    if "第一句必须点名" not in onboarding or "读回" not in onboarding:
        errors.append("onboarding.md missing first-sentence/read-back requirement")
    blocks = re.findall(r"```text\s*\n(.*?)```", scheduling, re.S)
    weekly_prompt = next((b for b in blocks if "每周模型速览" in b), "")
    if not weekly_prompt:
        errors.append("scheduling.md missing copy-paste weekly prompt")
    else:
        lines = [line.strip() for line in weekly_prompt.splitlines() if line.strip()]
        first = lines[0] if lines else ""
        if phrase not in first:
            errors.append("scheduling.md weekly prompt must begin by naming the Skill")
        if len(lines) != 3:
            errors.append(f"scheduling.md user-visible prompt should be 3 lines, got {len(lines)}")
        if len(weekly_prompt) > 400:
            errors.append(f"scheduling.md user-visible prompt too long ({len(weekly_prompt)} chars)")
        if "范围：" not in (lines[1] if len(lines) > 1 else ""):
            errors.append("scheduling.md user-visible prompt second line must give 范围")
        if "按技能里的周更流程" not in (lines[2] if len(lines) > 2 else ""):
            errors.append("scheduling.md user-visible prompt third line must refer to the Skill workflow")
        for banned in (
            "references/", "scripts/", ".py", ".md", ".html", "show_widget", "weekly_collect",
            "weekly-update", "skill", "技能目录", "状态目录", "/Users/", "~/. ", "snapshot",
            "releaseCandidates", "Changelog", "v3/config", "Credits", "show_widget",
        ):
            if banned.lower() in weekly_prompt.lower():
                errors.append(f"scheduling.md user-visible prompt contains internal detail: {banned}")


def main() -> int:
    errors: list[str] = []
    for rel in (
        "SKILL.md",
        "manifest.json",
        "references/weekly-pack.json",
        "references/rules.md",
        "references/response-examples.md",
        "references/scheduling.md",
        "references/card-protocol.md",
        "scripts/rank_workbuddy.py",
        "scripts/weekly_collect.py",
        "scripts/verify_skill.py",
    ):
        if not (HERE / rel).exists():
            errors.append(f"missing {rel}")

    skill = (HERE / "SKILL.md").read_text(encoding="utf-8")
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("packVersion") != "2026-W52" or manifest.get("version") != "0.24":
        errors.append("manifest metadata")
    if not (HERE / "references/last-seen.json").exists():
        errors.append("missing last-seen.json")
    if "Qwen4-Max" in skill or "GPT-6.3 Astra" in skill:
        errors.append("SKILL.md still hardcodes recommendation names; should read from pack only")
    if "name: model-selection-advisor" not in skill:
        errors.append("SKILL.md frontmatter name")
    if "references/weekly-pack.json" not in skill:
        errors.append("SKILL.md does not point to pack")
    for marker in (
        "references/card-protocol.md",
        "selection-card.widget.html",
        "comparison-card.widget.html",
        "weekly-update.widget.html",
        "show_widget",
        "跨机器推荐必须一致",
        "eligibleShortlist",
    ):
        if marker not in skill:
            errors.append(f"SKILL.md missing {marker}")
    if "widget_guidelines" not in skill:
        errors.append("SKILL.md missing current widget guidelines tool name")

    # The older paths generated or displayed cards outside the unified template flow.
    for rel in (
        "scripts/weekly_card.py",
        "references/weekly-card-data.example.json",
        "references/weekly-widget.template.html",
        "references/selection-card.html",
        "references/runtime-compatibility.md",
        "references/weekly-update-text.md",
        "references/examples",
    ):
        if (HERE / rel).exists():
            errors.append(f"obsolete card file must not ship: {rel}")
    for marker in (
        "weekly_card.py",
        "weekly-card-data.example.json",
        "weekly-widget.template.html",
        "runtime-compatibility.md",
        "selection-card.html",
        "生成完整的 `show_widget` 载荷",
    ):
        if marker in skill:
            errors.append(f"SKILL.md still mentions removed card path: {marker}")
        if marker in (HERE / "references/card-protocol.md").read_text(encoding="utf-8"):
            errors.append(f"card protocol still mentions removed card path: {marker}")

    check_template(
        HERE / "references/selection-card.widget.html",
        (
            "免费推荐榜",
            "会员推荐榜",
            "{{本轮首选模型}}",
            "{{免费候选1}}",
            "{{免费候选2}}",
            "{{免费候选3}}",
            "{{会员候选1}}",
            "{{会员候选2}}",
            "{{会员候选3}}",
            "{{步骤 1 标题}}",
            "{{本轮的一句结论 / 何时换}}",
        ),
        host_theme=False,
        errors=errors,
    )
    check_template(
        HERE / "references/comparison-card.widget.html",
        (
            "综合能力（同一套公开测试）",
            "{{A}} 比 {{B}} 强在哪",
            "{{A 分数}}",
            "{{A 花费/能不能选}}",
            "现在能选吗",
            "只有双方都有同项结果的才直接比",
        ),
        host_theme=False,
        errors=errors,
    )
    check_template(
        HERE / "references/weekly-update.widget.html",
        (
            "最近发布",
            "按类别看",
            "本周可以试试",
            "图片模型",
            "视频模型",
            "数据分析",
            "写作 / 资料",
            "编程",
            "长文",
            "{{本周标题，人话，不含分数}}",
            "{{它是什么、能帮人做什么，不写分数}}",
        ),
        host_theme=True,
        errors=errors,
    )

    check_rank(HERE, errors)
    check_automation_invocation(HERE, skill, errors)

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
