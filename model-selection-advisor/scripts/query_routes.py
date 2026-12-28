#!/usr/bin/env python3
"""List active/observing routes from the bundled weekly pack."""

import json
import sys
from pathlib import Path

pack = Path(__file__).resolve().parents[1] / "references" / "weekly-pack.json"
data = json.loads(pack.read_text(encoding="utf-8"))
region = sys.argv[1] if len(sys.argv) > 1 else None
for route in data["routes"]:
    if region and route.get("region") != region:
        continue
    primary = (route.get("primary") or {}).get("modelId")
    print(route["id"], route["status"], primary or "-")
