#!/usr/bin/env python3
"""Weekly live-source collector for model-selection-advisor.

Fetches the fixed WorkBuddy official pages every run, extracts the current model list
and changelog metadata, stores a timestamped snapshot, and reports model-list diffs.
It deliberately does NOT treat the old weekly-pack's changes=[] as evidence of no news.
"""
import argparse, datetime, hashlib, html, json, os, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def state_dir():
    """Per-user state lives OUTSIDE the skill install dir (survives skill upgrades)."""
    env = os.environ.get("MODEL_SELECTION_ADVISOR_STATE_DIR")
    return Path(env).expanduser() if env else Path.home() / ".workbuddy-ai" / "model-selection-advisor-state"

STATE_DIR = state_dir()
SNAP_DIR = STATE_DIR / "weekly-snapshots"
CATALOG = ROOT / "references" / "workbuddy-model-catalog-2026-12-25.json"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/138 Safari/537.36"

SOURCES = {
    "workbuddy-model-docs": "https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Model",
    "workbuddy-changelog": "https://www.codebuddy.cn/docs/workbuddy/Changelog",
    "workbuddy-pricing": "https://www.workbuddy.cn/pricing",
    "workbuddy-credits": "https://www.codebuddy.cn/docs/workbuddy/Credits",
    "workbuddy-v3-config": "https://copilot.tencent.com/v3/config",
}


def fetch(url: str, timeout: int = 30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        return r.status, raw.decode("utf-8", "ignore")


def digest(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8", "ignore")).hexdigest()


def plain(raw: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", raw)).split())


def parse_model_page(raw: str):
    """Return model names/descriptions from the table whose header is 模型名称."""
    i = raw.find("<th>模型名称</th>")
    if i < 0:
        i = raw.find("模型名称")
    if i < 0:
        raise ValueError("model table heading not found")
    start = raw.rfind("<table", 0, i)
    end = raw.find("</table>", i)
    if start < 0 or end < 0:
        raise ValueError("model table not found")
    table = raw[start:end]
    models = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) >= 2:
            name = plain(tds[0]).strip()
            desc = plain(tds[1]).strip()
            if name:
                models.append({"name": name, "description": desc})
    if not models:
        raise ValueError("model table empty")
    m = re.search(r'VPLastUpdated[^>]*>.*?<time[^>]*datetime="([^"]+)"', raw, re.S)
    if not m:
        m = re.search(r'<time[^>]*datetime="([^"]+)"', raw, re.S)
    return models, (m.group(1) if m else None)


def parse_changelog(raw: str):
    txt = plain(raw)
    found = []
    for m in re.finditer(r"(\d+\.\d+(?:\.\d+)?)\s*版本发布.*?（(\d{4}-\d{2}-\d{2})）", txt):
        v, d = m.group(1), m.group(2)
        if not any(x["version"] == v for x in found):
            found.append({"version": v, "date": d, "modelMentioned": ("模型" in txt[m.end():m.end()+1600])})
    return found[:8]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat())
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    date = a.date
    out = Path(a.out) if a.out else SNAP_DIR / (date + ".json")
    out.parent.mkdir(parents=True, exist_ok=True); STATE_DIR.mkdir(parents=True, exist_ok=True)

    sources, errors = {}, []
    for sid, url in SOURCES.items():
        try:
            status, raw = fetch(url)
            rec = {"url": url, "status": "ok", "http": status, "fetchedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "sha256": digest(raw), "bytes": len(raw.encode())}
            if sid == "workbuddy-model-docs":
                models, last = parse_model_page(raw)
                rec["models"] = [m["name"] for m in models]
                rec["descriptions"] = {m["name"]: m["description"] for m in models}
                rec["lastUpdated"] = last
                sources["modelList"] = rec
            elif sid == "workbuddy-changelog":
                rec["recent"] = parse_changelog(raw)
                rec["entryCount"] = len(rec["recent"])
                sources["changelog"] = rec
            elif sid == "workbuddy-pricing":
                rec["note"] = "public pricing HTML fetched; schema not parsed in v1"
                sources["pricing"] = rec
            elif sid == "workbuddy-credits":
                rec["note"] = "credits explainer HTML fetched; schema not parsed in v1"
                sources["credits"] = rec
            elif sid == "workbuddy-v3-config":
                try:
                    j = json.loads(raw)
                    ms = (((j.get("data") or {}).get("models")) or [])
                    rec["modelCount"] = len(ms)
                    rec["status"] = "ok" if ms else "auth_required"
                    rec["note"] = "client catalog requires a logged-in host; null models => auth_required (not an error to hide)"
                    if ms:
                        rec["models"] = [{"id": x.get("id"), "name": x.get("name"), "credits": x.get("credits"), "supportsImages": x.get("supportsImages"), "supportsToolCall": x.get("supportsToolCall")} for x in ms]
                        sources["clientConfig"] = rec
                    else:
                        sources["clientConfig"] = rec
                except Exception as e:
                    rec["status"] = "parse_error"
                    rec["error"] = str(e)
                    sources["clientConfig"] = rec
        except Exception as e:
            errors.append({"id": sid, "url": url, "error": str(e)[:500]})

    # Compare with the previous snapshot, or the current official list for the first run.
    prev = None
    files = sorted(SNAP_DIR.glob("*.json"), reverse=True) if SNAP_DIR.exists() else []
    for f in files:
        if f.name.startswith("."): continue
        try:
            j = json.loads(f.read_text())
            if j.get("date") and j["date"] < date and j.get("officialModels"):
                prev = j; break
        except Exception: pass
    cur = None
    try:
        cur = json.loads(CATALOG.read_text())
    except Exception: pass
    old = prev.get("officialModels") if prev else (cur.get("officialCnModelList") if cur else None)
    new = sources.get("modelList", {}).get("models", [])
    added = sorted(set(new) - set(old)) if old is not None else []
    removed = sorted(set(old) - set(new)) if old is not None else []
    snap = {
        "schemaVersion": "weekly-source-snapshot/1",
        "date": date,
        "week": "2026-W" + str(datetime.date.fromisoformat(date).isocalendar().week),
        "timezone": "Asia/Shanghai",
        "window": {"note": "weekly run covers the period since previous snapshot; see previous date file"},
        "sources": sources,
        "errors": errors,
        "officialModels": new,
        "previousOfficialModels": old,
        "modelListChanged": (set(new) != set(old)) if old is not None else None,
        "addedOfficialModels": added,
        "removedOfficialModels": removed,
        "changelogRecent": sources.get("changelog", {}).get("recent", []),
        "releaseCandidates": [],
        "releaseCandidateNote": "Fill only from official provider announcement/search evidence; not inferred from old weekly-pack changes.",
        "collectionStatus": "complete" if sources.get("modelList") and sources.get("changelog") else "partial",
        "important": "Old weekly-pack changes=[] must NOT be read as no new releases. It is an unpublished/old ledger, not a source.",
    }
    out.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"out": str(out), "stateDir": str(STATE_DIR), "date": date, "officialModels": len(new), "added": added, "removed": removed,
                      "changelogLatest": snap["changelogRecent"][:2], "errors": errors}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
