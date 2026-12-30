"""Fetch N(a, e): the 2024 ACS 1-year PUMS adult population by fine age band and
educational attainment (SCHL), as a weighted tabulation from the Census Bureau API.

Paper, section 3.2: N(a, e) is the adult population of the 2024 ACS PUMS in each age
band and education band. The bands are applied later, in code/targets.py, so that the
band choice stays a switch.

Usage: python3 code/fetch_acs.py <inputs folder>
A Census API key is read at run time from the environment variable CENSUS_API_KEY or,
if that is empty, from ~/.config/census/key. The key is never printed or written.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://api.census.gov/data/2024/acs/acs1/pums"
QUERY = "tabulate=weight(PWGTP)&col+SCHL&AGEP={lo}:{hi}"
# Fine age bands whose break points hold both the Pew bands (18-29, 30-49, 50-64, 65+)
# and the bands of the paper's Table 7 (18-24, 25-34, 35-44, 45-54, 55-64, 65+).
# The API refuses AGEP as a tabulation dimension, so one request per fine band.
FINE_BANDS = [(18, 24), (25, 29), (30, 34), (35, 44), (45, 49), (50, 54), (55, 64), (65, 99)]


def read_key():
    k = os.environ.get("CENSUS_API_KEY", "").strip()
    if not k:
        p = os.path.expanduser("~/.config/census/key")
        if os.path.exists(p):
            k = open(p).read().strip()
    return k


def get(query, key):
    url = BASE + "?" + query + ("&key=" + urllib.parse.quote(key) if key else "")
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            body = r.read()
    except Exception as e:  # mask the key in any message
        msg = str(e).replace(key, "KEY") if key else str(e)
        sys.exit("Census API request failed: " + msg)
    if body.lstrip()[:1] not in (b"[", b"{"):
        sys.exit("Census API did not return JSON (missing or refused key?)")
    return json.loads(body)


def main(inputs):
    key = read_key()
    rows = []
    for lo, hi in FINE_BANDS:
        q = QUERY.format(lo=lo, hi=hi)
        js = get(q, key)
        heads, counts = js[0], js[1]
        for h, c in zip(heads, counts):
            rows.append((lo, hi, int(h["SCHL"]), int(c)))
        print("got", BASE + "?" + q)
    out = os.path.join(inputs, "acs2024_pums_age_by_schl.csv")
    with open(out, "w") as f:
        f.write("age_lo,age_hi,SCHL,persons\n")
        for r in sorted(rows):
            f.write("%d,%d,%d,%d\n" % r)
    print("wrote", out, len(rows), "rows")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
