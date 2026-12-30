"""One command for the whole chain.

    python3 code/run_all.py <inputs folder> [<output folder>]

The inputs folder holds the Pew page (pew-2025-06-25.html), the ACS tabulation (acs2024_pums_age_by_schl.csv, from
code/fetch_acs.py) and the survey answers (survey.csv, private: not published by the author). Without survey.csv the
targets are computed and the run stops with a message. A file MADE-UP.txt beside survey.csv marks made-up answers:
every survey output is then labelled as meaningless.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S  # noqa: E402
from targets import targets  # noqa: E402
from estimate import read_survey, analysis_base, add_bands, primary_platform, rake, kish_deff, hajek  # noqa: E402


def main(inputs, out):
    for f in (S.PEW_FILE, S.ACS_FILE):
        if not os.path.exists(os.path.join(inputs, f)):
            sys.exit(f"missing input {f} in {inputs} (see inputs/SOURCES.tsv)")
    os.makedirs(out, exist_ok=True)
    tg, info = targets(inputs)
    with open(os.path.join(out, "targets.txt"), "w") as f:
        f.write("AI-user targets of section 3.2 (public inputs: ACS 2024 PUMS, Pew 2025)\n")
        f.write(f"Pew overall {info['pew_overall']:.2f}; population-weighted mean of the age rates {info['mean_age_rates']:.4f}, "
                f"of the education rates {info['mean_edu_rates']:.4f}; RECONCILE = {S.RECONCILE}\n\n")
        f.write("N(a, e), adults (ACS 2024 PUMS, PWGTP)\n" + info["N"].round(0).astype(int).to_string() + "\n\n")
        f.write("r(a, e), fitted adoption surface\n" + info["r"].round(4).to_string() + "\n\n")
        f.write("pi_AI(age band)\n" + tg["age_band"].round(4).to_string() + "\n\n")
        f.write("pi_AI(education band)\n" + tg["edu_band"].round(4).to_string() + "\n")
    print("targets written:", os.path.join(out, "targets.txt"))

    survey = os.path.join(inputs, "survey.csv")
    if not os.path.exists(survey):
        sys.exit("survey.csv missing: the survey answers are private (not published by the author). Targets only.")
    madeup = os.path.exists(os.path.join(inputs, "MADE-UP.txt"))
    label = "MADE-UP ANSWERS: these numbers mean nothing" if madeup else "survey answers"

    d = read_survey(survey)
    n_raw = len(d)
    d = add_bands(analysis_base(d))
    n_users = len(d)
    Y, d = primary_platform(d)
    w = rake(d, tg)
    # Table 1: aware, used in the past month and primary, weighted percent with 95 percent half-widths (formula 2).
    rows = []
    for p in S.PLATFORMS:
        row = [p]
        for y in (d["aware_" + p].fillna(0), d["used_" + p].fillna(0), Y[p]):
            th, se = hajek(w, y)
            row += [100 * th, 100 * S.Z * se]
        rows.append(row)
    tab = pd.DataFrame(rows, columns=["platform", "aware_pct", "aware_hw95", "used_pct", "used_hw95",
                                      "primary_pct", "primary_hw95"])
    prefix = "MADEUP-" if madeup else ""
    tab.round(2).to_csv(os.path.join(out, prefix + "table1.csv"), index=False)
    pd.DataFrame({"resp_id": d.resp_id, "age_band": d.age_band, "edu_band": d.edu_band, "weight": w}).to_csv(
        os.path.join(out, prefix + "weights.csv"), index=False)
    with open(os.path.join(out, prefix + "summary.txt"), "w") as f:
        f.write(f"{label}\nrows read {n_raw}; users in the base {n_users}; base after the primary rule {len(d)}\n"
                f"Kish design effect {kish_deff(w):.3f}; effective n {len(w) / kish_deff(w):.0f}; mean weight {w.mean():.6f}\n"
                f"switches: PRIMARY_RULE={S.PRIMARY_RULE} TIE_RULE={S.TIE_RULE} NO_TASK={S.NO_TASK} RECONCILE={S.RECONCILE}\n")
    print(label, "- written:", prefix + "table1.csv,", prefix + "weights.csv,", prefix + "summary.txt")
    return tab, w, d, Y, tg


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"))
