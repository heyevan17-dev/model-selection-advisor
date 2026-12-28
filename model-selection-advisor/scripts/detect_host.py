#!/usr/bin/env python3
"""Best-effort host detection from paths/env; prints one of workbuddy/workbuddy-code/unknown."""
import os, sys
parts = [os.getcwd(), os.path.expanduser("~"), os.path.abspath(__file__)]
for k, v in os.environ.items():
    if k.startswith(("WORKBUDDY", "CODEBUDDY", "CLAUDE")):
        parts.append(v)
s = " ".join(parts).lower()
if ".workbuddy" in s or "workbuddy" in s:
    print("workbuddy")
elif ".codebuddy" in s or "codebuddy" in s:
    print("workbuddy-code")
else:
    print("unknown")
