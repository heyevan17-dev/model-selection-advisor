#!/usr/bin/env python3
"""Build a fixed native WorkBuddy widget payload for the weekly overview.

The agent supplies structured content only. This script owns the HTML/CSS
fragment, validation, escaping and file naming. The agent then passes the
prebuilt ``title``/``widget_code``/``loading_messages`` payload unchanged to the host's
``show_widget`` tool, which is the only channel that renders inside the
WorkBuddy conversation.

Usage:
    python3 scripts/weekly_card.py --data <weekly-card-data.json>
    python3 scripts/weekly_card.py --data <file> --out-dir /tmp/x

Data shape (all prose values are plain text, never HTML):
{
  "date": "2026-12-28",
  "periodStart": "2026-12-21",
  "periodEnd": "2026-12-27",
  "headline": "一句话结论",
  "summary": "两三句说明",
  "releasesStatus": "confirmed|none|unverified",
  "releases": [
    {"name":"...", "date":"2026-12-22", "what":"...", "record":"...",
     "where":"...", "canTry":"..."}
  ],
  "categories": {
    "image": {"fit":"...", "try":"...", "cost":"..."},
    "video": "...",
    "data": "...", "writing": "...", "coding": "...", "longform": "..."
  },
  "tryList": [{"name":"...", "cost":"...", "why":"..."}],
  "sourceNote": "一句话核验说明，不要贴 URL 清单"
}
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "references" / "weekly-widget.template.html"
MAX_RELEASES = 8
MAX_TRIES = 3
MISSING = "未核到"

CATEGORIES = [
    ("image", "图", "图片模型", "看图、做图"),
    ("video", "视", "视频模型", "看视频、做视频"),
    ("data", "数", "数据分析", "做表、整理数据"),
    ("writing", "文", "写作 / 资料", "写东西、读长资料"),
    ("coding", "码", "编程", "写代码、改项目"),
    ("longform", "长", "长文", "啃很长的文件"),
]

# The old weekly layout was deliberately strict: no benchmark scores or rankings.
FORBIDDEN_TEXT = [
    (re.compile(r"%"), "不得出现百分比"),
    (re.compile(r"综合分|评分|排名|名次"), "不得出现评分或排名"),
    (re.compile(r"第\s*[一二三四五六七八九十0-9]+\s*名"), "不得出现名次"),
    (re.compile(r"\d+(?:\.\d+)?\s*分"), "不得出现分数"),
]


class CardDataError(ValueError):
    """A user-readable data/schema error (not a traceback for the agent)."""


def state_dir() -> Path:
    env = os.environ.get("MODEL_SELECTION_ADVISOR_STATE_DIR")
    return Path(env).expanduser() if env else Path.home() / ".workbuddy-ai" / "model-selection-advisor-state"


def _iso_date(value, field: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        raise CardDataError(f"{field} 必须是 YYYY-MM-DD")
    value = value.strip()
    try:
        dt.date.fromisoformat(value)
    except ValueError as exc:
        raise CardDataError(f"{field} 不是有效日期") from exc
    return value


def _text(value, field: str, default: str | None = None) -> str:
    if value is None and default is not None:
        return default
    if not isinstance(value, str) or not value.strip():
        raise CardDataError(f"缺少正文：{field}")
    return value.strip()


def _check_plain_text(value: str, field: str) -> None:
    for pattern, message in FORBIDDEN_TEXT:
        if pattern.search(value):
            raise CardDataError(f"{field}：{message}（周更固定格式要求）")


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _facts(rows: list[tuple[str, str]]) -> str:
    return "\n".join(
        f'      <div><b>{_esc(label)}</b><span>{_esc(value)}</span></div>' for label, value in rows if value
    )


def _release_card(item, index: int) -> str:
    if not isinstance(item, dict):
        raise CardDataError(f"releases[{index}] 必须是对象")
    name = _text(item.get("name"), f"releases[{index}].name")
    date = _iso_date(item.get("date"), f"releases[{index}].date")
    what = _text(item.get("what"), f"releases[{index}].what")
    record = _text(item.get("record"), f"releases[{index}].record", "")
    where = _text(item.get("where"), f"releases[{index}].where")
    can_try = _text(item.get("canTry"), f"releases[{index}].canTry")
    for field, value in (("name", name), ("what", what), ("record", record), ("where", where), ("canTry", can_try)):
        _check_plain_text(value, f"releases[{index}].{field}")
    rows = _facts([("记录", record), ("在哪用", where), ("能不能试", can_try)])
    block = (
        '        <article class="wu-card">\n'
        f'          <div class="top"><b>{_esc(name)}</b><span class="wu-date">{_esc(date)}</span></div>\n'
        f'          <p>{_esc(what)}</p>\n'
        '          <div class="wu-facts">\n'
        f"{rows}\n"
        "          </div>\n"
        "        </article>"
    )
    return block


def _category_card(key: str, icon: str, label: str, title: str, item) -> str:
    if not isinstance(item, dict):
        item = {}
    fit = _text(item.get("fit"), f"categories.{key}.fit", MISSING)
    try_value = _text(item.get("try"), f"categories.{key}.try", MISSING)
    cost = _text(item.get("cost"), f"categories.{key}.cost", MISSING)
    for field, value in (("fit", fit), ("try", try_value), ("cost", cost)):
        _check_plain_text(value, f"categories.{key}.{field}")
    return (
        '        <article class="wu-cat">'
        f'<div class="top"><span class="wu-ico">{_esc(icon)}</span><span>{_esc(label)}</span></div>'
        f"<h3>{_esc(title)}</h3><p>{_esc(fit)}</p>"
        f'<div class="wu-try">可以试：{_esc(try_value)}<span> · {_esc(cost)}</span></div>'
        "</article>"
    )


def _try_item(item, index: int) -> str:
    if not isinstance(item, dict):
        raise CardDataError(f"tryList[{index}] 必须是对象")
    name = _text(item.get("name"), f"tryList[{index}].name")
    cost = _text(item.get("cost"), f"tryList[{index}].cost", MISSING)
    why = _text(item.get("why"), f"tryList[{index}].why")
    for field, value in (("name", name), ("cost", cost), ("why", why)):
        _check_plain_text(value, f"tryList[{index}].{field}")
    return (
        f'        <div class="wu-item"><span class="no">{index + 1:02d}</span>'
        f"<div><b>{_esc(name)} · {_esc(cost)}</b><span>{_esc(why)}</span></div></div>"
    )


def build_widget_code(data: dict) -> str:
    if not isinstance(data, dict):
        raise CardDataError("数据文件顶层必须是 JSON 对象")
    try:
        template = TEMPLATE.read_text(encoding="utf-8")
    except OSError as exc:
        raise CardDataError(f"读不到周更固定模板：{TEMPLATE}") from exc

    date = _iso_date(data.get("date"), "date")
    start = _iso_date(data.get("periodStart"), "periodStart")
    end = _iso_date(data.get("periodEnd"), "periodEnd")
    if start > end:
        raise CardDataError("periodStart 不能晚于 periodEnd")

    headline = _text(data.get("headline"), "headline")
    summary = _text(data.get("summary"), "summary")
    source_note = _text(data.get("sourceNote"), "sourceNote")
    for field, value in (("headline", headline), ("summary", summary), ("sourceNote", source_note)):
        _check_plain_text(value, field)

    status = data.get("releasesStatus")
    if status not in {"confirmed", "none", "unverified"}:
        raise CardDataError("releasesStatus 只能是 confirmed / none / unverified")
    releases = data.get("releases", [])
    if not isinstance(releases, list):
        raise CardDataError("releases 必须是数组")
    if releases and status != "confirmed":
        raise CardDataError("有 releases 时 releasesStatus 必须是 confirmed")
    if status == "confirmed" and not releases:
        raise CardDataError("releasesStatus=confirmed 时需要至少一条 releases")

    release_blocks = []
    omitted = 0
    if status == "confirmed":
        for index, item in enumerate(releases):
            block = _release_card(item, index)
            if index < MAX_RELEASES:
                release_blocks.append(block)
            else:
                omitted += 1
        release_subtitle = f"{len(release_blocks)} 条已核实发布"
        if omitted:
            release_subtitle += f" · 另有 {omitted} 条未展开"
    elif status == "none":
        release_blocks.append('        <p class="wu-empty">本周暂无已核实的新发布。</p>')
        release_subtitle = "本周暂无已核实的新发布"
    else:
        release_blocks.append(
            '        <p class="wu-empty wu-warn">本周无法完整核验：来源失败或搜索未完成，不能当作“没有新发布”。</p>'
        )
        release_subtitle = "本周无法完整核验"

    categories = data.get("categories", {})
    if not isinstance(categories, dict):
        raise CardDataError("categories 必须是对象")
    category_blocks = [
        _category_card(key, icon, label, title, categories.get(key, {}))
        for key, icon, label, title in CATEGORIES
    ]

    tries = data.get("tryList", [])
    if not isinstance(tries, list):
        raise CardDataError("tryList 必须是数组")
    try_blocks = []
    for index, item in enumerate(tries[:MAX_TRIES]):
        try_blocks.append(_try_item(item, index))
    if not try_blocks:
        try_blocks.append('        <p class="wu-note">这周先不用折腾，保持现在的用法。</p>')

    week = dt.date.fromisoformat(date).isocalendar()
    replacements = {
        "{{SR_ONLY}}": _esc(headline),
        "{{WEEK_LABEL}}": _esc(f"{week.year}-W{week.week:02d} · {date}"),
        "{{PERIOD_LABEL}}": _esc(f"覆盖 {start} 至 {end}"),
        "{{HEADLINE}}": _esc(headline),
        "{{SUMMARY}}": _esc(summary),
        "{{RELEASE_SUBTITLE}}": _esc(release_subtitle),
        "{{RELEASES_HTML}}": "\n".join(release_blocks),
        "{{CATEGORIES_HTML}}": "\n".join(category_blocks),
        "{{TRIES_HTML}}": "\n".join(try_blocks),
        "{{FOOTNOTE}}": _esc(source_note + " · 0.00x 可能限时，以你客户端为准。"),
    }
    output = template
    for marker, value in replacements.items():
        output = output.replace(marker, value)
    if re.search(r"\{\{[A-Z_]+\}\}", output):
        raise CardDataError("模板仍有未替换的占位符")
    return output


def write_card(data_path: Path, out_dir: Path) -> dict:
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CardDataError(f"找不到数据文件：{data_path}") from exc
    except json.JSONDecodeError as exc:
        raise CardDataError(f"数据文件不是有效 JSON：{exc}") from exc

    widget_code = build_widget_code(data)
    date = data["date"].strip()
    out_dir.mkdir(parents=True, exist_ok=True)
    card_fragment = out_dir / f"weekly-card-{date}.html"
    card_fragment.write_text(widget_code, encoding="utf-8")
    payload = {
        "date": date,
        "title": f"每周模型速览_{date}",
        "loading_messages": "正在整理本周模型速览…",
        "widget_code": widget_code,
    }
    payload_file = out_dir / f"weekly-widget-{date}.json"
    payload_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    latest_payload = out_dir / "weekly-widget-latest.json"
    shutil.copyfile(payload_file, latest_payload)
    manifest = {
        "date": date,
        "title": payload["title"],
        "loading_messages": payload["loading_messages"],
        "widgetPayload": str(payload_file.resolve()),
        "widgetLatest": str(latest_payload.resolve()),
        "cardFragment": str(card_fragment.resolve()),
        "sourceData": str(data_path.resolve()),
        "generatedAt": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "widgetCodeSha256": hashlib.sha256(widget_code.encode("utf-8")).hexdigest(),
    }
    (out_dir / "latest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="weekly-card-content JSON file")
    parser.add_argument("--out-dir", default=None, help="override output directory (default: <stateDir>/weekly-cards)")
    args = parser.parse_args()
    try:
        result = write_card(Path(args.data), Path(args.out_dir).expanduser() if args.out_dir else state_dir() / "weekly-cards")
    except CardDataError as exc:
        print(f"WEEKLY_CARD_ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"WEEKLY_CARD_IO_ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
