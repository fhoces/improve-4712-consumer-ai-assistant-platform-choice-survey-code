"""AI-user targets of section 3.2: Pew's adoption gradients by age and by education, the 2024 ACS PUMS adult
population N(a, e), a rate surface r(a, e) fitted by iterative proportional fitting, and equation (1):
pi_AI(x) proportional to sum over (a, e) of N(a, e) r(a, e) Pr(x | a, e), for x = age band and education band."""
import html
import os
import re
import sys

import numpy as np
import pandas as pd

import settings as S


def pew_rates(path):
    """Read Pew's rates from the saved page at run time (nothing typed here)."""
    t = open(path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\s+", " ", t).replace("\u2019", "'")

    def grab(pattern):
        m = re.search(pattern, t)
        if not m:
            sys.exit("Pew page: pattern not found: " + pattern)
        return float(m.group(1)) / 100

    age = {"18-29": grab(r"(\d+)% of adults under 30 say they have used it"),
           "30-49": grab(r"(\d+)% of adults ages 30 to 49 have used it"),
           "50-64": grab(r"(\d+)% of those 50 to 64 say the same"),
           "65+": grab(r"(\d+)% of those 65 and older report ever using ChatGPT")}
    edu = {"bachelors": grab(r"bachelor's degree only \((\d+)%\) or a postgraduate degree \(\d+%\) say they have used"),
           "postgrad": grab(r"bachelor's degree only \(\d+%\) or a postgraduate degree \((\d+)%\) say they have used"),
           "some_college": grab(r"some college experience \((\d+)%\)"),
           "hs_or_less": grab(r"high school degree or less education \((\d+)%\)")}
    overall = grab(r"Today, (\d+)% of U\.S\. adults say they have ever used ChatGPT")
    return age, edu, overall


def age_band(age):
    for name, lo, hi in S.AGE_BANDS:
        if lo <= age <= hi:
            return name
    return None


def acs_table(path):
    """N(a, e): adults by Pew age band and Pew education band."""
    d = pd.read_csv(path)
    d = d[d.age_lo >= S.ACS_MIN_AGE]
    if d.SCHL.eq(0).any() and d.loc[d.SCHL.eq(0), "persons"].sum() > 0:
        sys.exit("ACS file: adults with SCHL 0 (not applicable); check the request")
    d = d[d.SCHL > 0]
    bands = {}
    for name, lo, hi in S.AGE_BANDS:
        bands.update({(a_lo, a_hi): name for a_lo, a_hi in d[["age_lo", "age_hi"]].drop_duplicates().itertuples(index=False)
                      if lo <= a_lo and a_hi <= hi})
    d["age_band"] = [bands.get((a, b)) for a, b in zip(d.age_lo, d.age_hi)]
    if d.age_band.isna().any():
        sys.exit("ACS file: a fine age band does not nest in the age bands of settings.AGE_BANDS")
    d["edu_band"] = d.SCHL.map(S.SCHL_TO_EDU)
    N = d.pivot_table(index="age_band", columns="edu_band", values="persons", aggfunc="sum")
    return N.loc[[b[0] for b in S.AGE_BANDS], S.EDU_BANDS].astype(float)


def reconcile(N, age, edu, overall):
    Na, Ne = N.sum(1), N.sum(0)
    ra = pd.Series(age)[N.index]
    re_ = pd.Series(edu)[N.columns]
    mean_a = (Na * ra).sum() / Na.sum()
    mean_e = (Ne * re_).sum() / Ne.sum()
    if S.RECONCILE == "edu_to_age":
        re_ = re_ * mean_a / mean_e
    elif S.RECONCILE == "age_to_edu":
        ra = ra * mean_e / mean_a
    elif S.RECONCILE == "both_to_overall":
        ra, re_ = ra * overall / mean_a, re_ * overall / mean_e
    else:
        sys.exit("unknown RECONCILE " + S.RECONCILE)
    return ra, re_, mean_a, mean_e


def rate_surface(N, ra, re_):
    """Fit r(a, e) by iterative proportional fitting: the adult-weighted mean of r in each age band equals ra, and in each education band equals re_."""
    r = pd.DataFrame(1.0, index=N.index, columns=N.columns)
    for _ in range(S.RATE_MAX_PASSES):
        r = r.mul(ra / ((N * r).sum(1) / N.sum(1)), axis=0)
        r = r.mul(re_ / ((N * r).sum(0) / N.sum(0)), axis=1)
        gap_a = ((N * r).sum(1) / N.sum(1) - ra).abs().max()
        gap_e = ((N * r).sum(0) / N.sum(0) - re_).abs().max()
        if max(gap_a, gap_e) < S.RATE_TOL:
            return r
    sys.exit("rate surface did not converge")


def targets(inputs):
    N = acs_table(os.path.join(inputs, S.ACS_FILE))
    age, edu, overall = pew_rates(os.path.join(inputs, S.PEW_FILE))
    ra, re_, mean_a, mean_e = reconcile(N, age, edu, overall)
    r = rate_surface(N, ra, re_)
    users = N * r                                  # N(a, e) r(a, e)
    t_age = users.sum(1) / users.values.sum()      # equation (1), x = age band
    t_edu = users.sum(0) / users.values.sum()      # equation (1), x = education band
    info = {"N": N, "r": r, "ra": ra, "re": re_, "pew_age": age, "pew_edu": edu, "pew_overall": overall,
            "mean_age_rates": mean_a, "mean_edu_rates": mean_e}
    return {"age_band": t_age, "edu_band": t_edu}, info
