"""Diagnostics on the public inputs only (no survey answers): RECONCILE alternatives and rates above 1.
python3 test/diagnostics.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "code"))
import settings as S, targets as T
base, info = T.targets(os.path.join(ROOT, "inputs"))
for v in ["age_to_edu", "both_to_overall"]:
    S.RECONCILE = v
    tg, _ = T.targets(os.path.join(ROOT, "inputs"))
    gap = max(float((tg[m] - base[m]).abs().max()) for m in tg)
    print(f"{'PASS' if gap < 1e-9 else 'NOTE'}\tD1 RECONCILE={v} leaves the targets unchanged\tlargest gap {gap:.1e} against edu_to_age")
r = info["r"]
over = [(a, e, round(float(r.loc[a, e]), 4)) for a in r.index for e in r.columns if r.loc[a, e] > 1]
print(f"NOTE\tD2 cells of r(a,e) above 1 (multiplicative fit of the frozen method)\t{over if over else 'none'}")
