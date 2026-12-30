"""Run every alternative of the open switches on the made-up panel; report only that it runs and the size of the base
(no share of made-up answers is printed). python3 test/switches.py"""
import contextlib, io, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "code"))
import settings as S, run_all as R
ALTS = {"TIE_RULE": ["split", "none", "drop", "random"], "PRIMARY_RULE": ["plurality", "strict_majority"],
        "NO_TASK": ["none", "drop"], "RECONCILE": ["edu_to_age", "age_to_edu", "both_to_overall"]}
for k, vals in ALTS.items():
    keep = getattr(S, k)
    for v in vals:
        setattr(S, k, v)
        with contextlib.redirect_stdout(io.StringIO()):
            tab, w, d, Y, tg = R.main(os.path.join(HERE, "fake-inputs"), tempfile.mkdtemp())
        print(f"runs\t{k}={v}\tbase {len(d)}\tKish deff {len(w)*(w**2).sum()/w.sum()**2:.3f} (made-up answers)")
    setattr(S, k, keep)
