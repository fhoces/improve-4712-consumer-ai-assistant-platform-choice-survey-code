"""Survey side: analysis base, primary platform, raked weights, Hajek means and formula (2)."""
import sys

import numpy as np
import pandas as pd

import settings as S
from targets import age_band


def read_survey(path):
    d = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
    missing = [c for c in S.SURVEY_COLUMNS if c not in d.columns]
    if missing:
        sys.exit("survey file lacks columns: " + ", ".join(missing))
    for c in ["age"] + [c for c in d.columns if c.startswith(("aware_", "used_")) or c.endswith("_done")]:
        d[c] = pd.to_numeric(d[c])
    return d


def analysis_base(d):
    """C10: respondents with past-month use of at least one assistant; aware non-users dropped."""
    used = d[["used_" + p for p in S.PLATFORMS] + ["used_other"]].fillna(0).max(axis=1)
    return d[used == 1].copy()


def add_bands(d):
    if d.age.isna().any() or d.education.isna().any():
        if S.MISSING_DEMOG == "stop":
            sys.exit("blank age or education in the survey file (settings.MISSING_DEMOG = 'stop')")
    d["age_band"] = d.age.astype(int).map(age_band)
    d["edu_band"] = d.education.map(S.SURVEY_EDU_TO_BAND)
    if d.age_band.isna().any() or d.edu_band.isna().any():
        sys.exit("an age or education answer outside the bands of settings.py")
    return d


def primary_platform(d):
    """C11 to C13. Returns a frame of y_i for each platform (and "other"), and the rows kept in the base."""
    names = S.PLATFORMS + [S.OTHER]
    rng = np.random.default_rng(S.TIE_SEED)
    rows, keep = [], []
    for _, row in d.iterrows():
        picks = [row[f"task_{t}_primary"] for t in S.TASKS
                 if row[f"task_{t}_done"] == 1 and isinstance(row[f"task_{t}_primary"], str)]
        y = dict.fromkeys(names, 0.0)
        if not picks:
            if S.NO_TASK == "drop":
                keep.append(False); rows.append(y); continue
            keep.append(True); rows.append(y); continue
        counts = pd.Series(picks).value_counts()
        top = counts.max()
        leaders = sorted(counts[counts == top].index)
        if S.PRIMARY_RULE == "strict_majority" and top <= len(picks) / 2:
            leaders = []                    # no platform handles more than half
        if len(leaders) == 1:
            y[leaders[0]] = 1.0
        elif S.TIE_RULE == "split" and leaders:
            for p in leaders:
                y[p] = 1.0 / len(leaders)
        elif S.TIE_RULE == "random" and leaders:
            y[rng.choice(leaders)] = 1.0
        elif S.TIE_RULE == "drop" and leaders:   # second check 29 Dec 2026: was dropping no-majority users too
            keep.append(False); rows.append(y); continue
        # TIE_RULE "none" (or no leader under a strict majority): kept with 0 everywhere
        keep.append(True); rows.append(y)
    Y = pd.DataFrame(rows, index=d.index)
    return Y[keep], d[keep]


def rake(d, targets):
    """C8: iterative proportional fitting of the weights to each margin in settings.RAKE_MARGINS."""
    w = np.ones(len(d))
    for _ in range(S.RAKE_MAX_PASSES):
        for m in S.RAKE_MARGINS:
            t = targets[m]
            cur = pd.Series(w, index=d.index).groupby(d[m]).sum() / w.sum()
            if set(cur.index) - set(t.index) or (t[t > 0].index.difference(cur.index)).size:
                sys.exit(f"margin {m}: a band of the targets is empty in the survey, or the reverse")
            w = w * d[m].map(t / cur).to_numpy()
        gap = max((pd.Series(w, index=d.index).groupby(d[m]).sum() / w.sum() - targets[m]).abs().max()
                  for m in S.RAKE_MARGINS)
        if gap < S.RAKE_TOL:
            break
    else:
        sys.exit("raking did not converge")
    if S.NORMALIZE:
        w = w * len(w) / w.sum()
    return w


def kish_deff(w):
    return len(w) * (w ** 2).sum() / w.sum() ** 2


def hajek(w, y):
    """Point estimate and formula (2): n/(n-1) * sum w^2 (y - theta)^2 / (sum w)^2."""
    w, y = np.asarray(w, float), np.asarray(y, float)
    n = len(w)
    theta = (w * y).sum() / w.sum()
    var = n / (n - 1) * (w ** 2 * (y - theta) ** 2).sum() / w.sum() ** 2
    return theta, np.sqrt(var)
