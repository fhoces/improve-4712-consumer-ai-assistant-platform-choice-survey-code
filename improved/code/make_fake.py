"""Made-up survey answers in the layout the paper describes (section 3.1), for tests only.

    python3 code/make_fake.py <folder> [seed]

Writes <folder>/survey.csv and <folder>/MADE-UP.txt. The answers are invented: no share computed from them means
anything. 1,999 users plus a small set of aware non-users (the paper gives no count; the number here is drawn).
Age groups have the sample sizes of the paper's Table 7 (a description of the sample, not a result). All other
probabilities are arbitrary and are not the paper's printed results.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S  # noqa: E402

# Sample sizes by age band, Table 7, column n (the analysis sample: 1,999 users).
TABLE7_AGE_GROUPS = [((18, 24), 265), ((25, 34), 621), ((35, 44), 559), ((45, 54), 319), ((55, 64), 163), ((65, 85), 72)]
EDU_CATS = list(S.SURVEY_EDU_TO_BAND)
INDUSTRIES = ["Information", "Professional, scientific, and technical services", "Finance and insurance",
              "Health care and social assistance", "Educational services", "Retail trade", "Manufacturing",
              "Arts, entertainment, and recreation", "Transportation and warehousing", "Other services", "Public administration"]


def make(folder, seed=11):
    rng = np.random.default_rng(seed)
    P = S.PLATFORMS
    # arbitrary platform propensities (made up)
    aware_p = rng.uniform(0.35, 0.99, len(P))
    use_given_aware = rng.uniform(0.15, 0.9, len(P))
    pull = rng.gamma(1.2, 1.0, len(P))          # how often a used platform is the one picked for a task
    task_p = rng.uniform(0.3, 0.9, len(S.TASKS))
    rows = []
    rid = 0

    def person(age, user):
        nonlocal rid
        rid += 1
        r = {"resp_id": f"R{rid:05d}", "age": age}
        young = age < 40
        ep = np.array([0.03, 0.18, 0.2, 0.1, 0.3, 0.14, 0.05]) if young else np.array([0.04, 0.24, 0.21, 0.11, 0.25, 0.11, 0.04])
        r["education"] = rng.choice(EDU_CATS, p=ep / ep.sum())
        r["sex"] = rng.choice(["Female", "Male", "Non-binary"], p=[0.5, 0.48, 0.02])
        r["region"] = rng.choice(["Northeast", "Midwest", "South", "West"], p=[0.18, 0.21, 0.38, 0.23])
        emp = rng.random() < (0.55 if age >= 65 else 0.78)
        r["employed"] = "yes" if emp else "no"
        r["industry"] = rng.choice(INDUSTRIES) if emp and rng.random() < 0.93 else ""
        aware = (rng.random(len(P)) < aware_p).astype(int)
        if user:
            used = aware * (rng.random(len(P)) < use_given_aware)
            if used.sum() == 0:                      # a screened user uses at least one assistant
                k = rng.choice(np.flatnonzero(aware)) if aware.any() else 0
                aware[k] = 1
                used[k] = 1
            used_other = int(rng.random() < 0.05)
        else:
            if aware.sum() == 0:
                aware[0] = 1
            used = np.zeros(len(P), int)
            used_other = 0
        for p, a, u in zip(P, aware, used):
            r["aware_" + p] = int(a)
            r["used_" + p] = int(u)
        r["used_other"] = used_other
        pool = [p for p, u in zip(P, used) if u] + ([S.OTHER] if used_other else [])
        fav = {p: pull[P.index(p)] if p in P else 0.2 for p in pool}
        for t, tp in zip(S.TASKS, task_p):
            done = user and rng.random() < tp
            r[f"task_{t}_done"] = int(done)
            if done:
                wts = np.array([fav[p] for p in pool]) + 1e-9
                r[f"task_{t}_primary"] = rng.choice(pool, p=wts / wts.sum())
                others = [p for p in pool if p != r[f"task_{t}_primary"]]
                r[f"task_{t}_secondary"] = rng.choice(others) if others and rng.random() < 0.6 else ""
            else:
                r[f"task_{t}_primary"] = ""
                r[f"task_{t}_secondary"] = ""
        return r

    for (lo, hi), n in TABLE7_AGE_GROUPS:
        for _ in range(n):
            rows.append(person(int(rng.integers(lo, hi + 1)), True))
    n_nonusers = int(rng.integers(20, 80))
    for _ in range(n_nonusers):
        rows.append(person(int(rng.integers(18, 80)), False))
    d = pd.DataFrame(rows)[S.SURVEY_COLUMNS]
    d = d.sample(frac=1, random_state=seed).reset_index(drop=True)   # panel order, not grouped by age
    os.makedirs(folder, exist_ok=True)
    d.to_csv(os.path.join(folder, "survey.csv"), index=False)
    with open(os.path.join(folder, "MADE-UP.txt"), "w") as f:
        f.write("survey.csv in this folder holds made-up answers (code/make_fake.py). No number computed from it means anything.\n")
    return d


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    make(sys.argv[1], int(sys.argv[2]) if len(sys.argv) == 3 else 11)
