#!/usr/bin/env python3
"""Deterministic WorkBuddy candidate shortlist from the 19-model catalog.

Usage: rank_workbuddy.py [--scene general|analysis] [--tier current|upgrade] [--min-score N]
Never claims a model without a v5.1.1 score is bad: unscored models are listed separately.
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
cat = json.loads((ROOT / 'references/workbuddy-model-catalog-2026-12-25.json').read_text())
models = list(cat['models']) + list(cat.get('otherKnownCandidates', [])) + list(cat.get('gemini4Family', []))
for i,m in enumerate(cat['models']): m['edition']=m.get('edition','workbuddy-cn'); m['group']='official19'
for m in cat.get('otherKnownCandidates',[]): m['group']='other-known'
for m in cat.get('gemini4Family',[]): m['group']='gemini4'

def n(s):
    return s.get('qualityIndex', {}).get('score')
def mult(m):
    return m.get('creditsMultiplier')

p = argparse.ArgumentParser()
p.add_argument('--scene', choices=['general','analysis'], default='general')
p.add_argument('--tier', choices=['current','upgrade'], default='current')
p.add_argument('--min-score', type=float, default=None)
a = p.parse_args()
floor = 40 if a.scene == 'analysis' else 20
if a.min_score is not None:
    floor = max(floor, a.min_score)

all_n = len(models)
cn_n = sum(1 for m in models if m.get('group')=='official19')
scored = [m for m in models if n(m) is not None]
missing = sorted([m['name'] for m in models if n(m) is None])
has_mult = [m for m in models if mult(m) is not None]
eligible = [m for m in scored if mult(m) is not None and n(m) >= floor]
# current: free first, then low multiplier; ties: higher score first
# upgrade: by score first (show quality leaders); give value picks too
if a.tier == 'current':
    eligible.sort(key=lambda x: (mult(x), -(n(x) or 0), x['name']))
else:
    eligible.sort(key=lambda x: (-(n(x) or 0), mult(x) if mult(x) is not None else 99, x['name']))
top = eligible[:7]
# value pick = score per multiplier unit, paid only when tier=upgrade; use floor threshold already applied
def value(m):
    c = mult(m)
    return (n(m) or 0) / max(c, 0.01)
bylv = sorted([m for m in eligible if mult(m) is not None and mult(m) > 0], key=lambda x: (-value(x), x['name']))[:5]
out = {'scene': a.scene, 'tier': a.tier, 'qualityFloor': floor,
       'candidateCount': all_n, 'officialCnCount': cn_n, 'scored': len(scored), 'multiplierKnown': len(has_mult), 'eligibleCount': len(eligible), 'scoredButNoMultiplier': sorted([m['name'] for m in scored if mult(m) is None]),
       'unscored': missing,
       'eligibleShortlist': [{'name': m['name'], 'edition': m.get('edition'), 'group': m.get('group'), 'score': n(m), 'multiplier': mult(m), 'value': (round(value(m),1) if a.tier=='upgrade' and mult(m) and mult(m)>0 else None)} for m in top],
       'valueShortlist_paid_only': [{'name': m['name'], 'edition': m.get('edition'), 'score': n(m), 'multiplier': mult(m), 'score_per_x': round(value(m),1)} for m in bylv] if a.tier=='upgrade' else [],
       'note': 'Unscored models are not judged bad; excluded from ranking is not elimination.'}
print(json.dumps(out, ensure_ascii=False, indent=2))
