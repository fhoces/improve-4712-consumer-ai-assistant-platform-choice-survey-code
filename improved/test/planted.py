"""Plant each error of the frozen note (P1 to P6) in a copy of code/, run test/test_all.py on the copy, and require
that the tests fail. Each edit must match exactly once in the source.

    python3 test/planted.py [--out <file>]
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PLANTS = {
    "P1 education margin left out of the raking": [
        ("settings.py", 'RAKE_MARGINS = ["age_band", "edu_band"]', 'RAKE_MARGINS = ["age_band"]')],
    "P2 weights not normalized (expansion weights kept)": [
        ("estimate.py", "w = np.ones(len(d))", "w = np.full(len(d), 133000.0)"),
        ("estimate.py", "if S.NORMALIZE:", "if False:")],
    "P3 aware non-users kept in the base": [
        ("estimate.py", "return d[used == 1].copy()", "return d.copy()")],
    "P4 variance without the design effect (simple p(1-p)/n)": [
        ("estimate.py", "var = n / (n - 1) * (w ** 2 * (y - theta) ** 2).sum() / w.sum() ** 2",
         "var = theta * (1 - theta) / n")],
    "P5 rate surface fitted to the age gradient only": [
        ("targets.py", "r = r.mul(re_ / ((N * r).sum(0) / N.sum(0)), axis=1)", "pass"),
        ("targets.py", "if max(gap_a, gap_e) < S.RATE_TOL:", "if gap_a < S.RATE_TOL:")],
    "P6 a tie given to the first-listed platform": [
        ("estimate.py", "            for p in leaders:\n                y[p] = 1.0 / len(leaders)",
         "            y[leaders[0]] = 1.0")],
    # Added at the second check (29 December 2026): each of these passed tests T1 to T9 and is caught by T10 to T13.
    "P7 wrong merge key: weights joined to the Table 1 rows by sorted resp_id": [
        ("run_all.py", "    rows = []\n    for p in S.PLATFORMS:",
         "    rows = []\n    wq = pd.Series(w, index=sorted(d.resp_id)).reindex(d.resp_id).to_numpy()\n    for p in S.PLATFORMS:"),
        ("run_all.py", "th, se = hajek(w, y)", "th, se = hajek(wq, y)")],
    "P8 wrong band: the survey answer Associate degree put with bachelor's": [
        ("settings.py", '"Associate degree": "some_college",', '"Associate degree": "bachelors",')],
    "P9 wrong band: ACS SCHL 20 (associate's degree) put with bachelor's": [
        ("settings.py", '20: "some_college",', '20: "bachelors",')],
    "P10 wrong band: survey ages shifted by one year (29 goes to 30-49)": [
        ("estimate.py", 'd["age_band"] = d.age.astype(int).map(age_band)',
         'd["age_band"] = (d.age.astype(int) + 1).clip(upper=99).map(age_band)')],
    "P11 shares over all respondents (aware non-users counted as 0)": [
        ("run_all.py", "th, se = hajek(w, y)",
         "th, se = hajek(np.r_[w, np.ones(n_raw - n_users)], np.r_[np.asarray(y, float), np.zeros(n_raw - n_users)])")],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    lines, all_caught = [], True
    for name, edits in PLANTS.items():
        tmp = tempfile.mkdtemp(prefix="p4712-")
        code = os.path.join(tmp, "code")
        shutil.copytree(os.path.join(ROOT, "code"), code, ignore=shutil.ignore_patterns("__pycache__"))
        for fname, old, new in edits:
            p = os.path.join(code, fname)
            s = open(p).read()
            if s.count(old) != 1:
                sys.exit(f"{name}: edit target found {s.count(old)} times in {fname}")
            open(p, "w").write(s.replace(old, new))
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "test_all.py"), "--code", code],
                           capture_output=True, text=True)
        failed = [l.split("\t")[1] for l in r.stdout.splitlines() if l.startswith("FAIL")]
        crashed = r.returncode != 0 and not failed
        caught = r.returncode != 0
        all_caught &= caught
        why = ("failed: " + "; ".join(failed)) if failed else ("stopped: " + (r.stderr.strip().splitlines() or ["?"])[-1] if crashed else "")
        lines.append(f"{'CAUGHT' if caught else 'MISSED'}\t{name}\t{why}")
        shutil.rmtree(tmp)
    text = "\n".join(lines) + f"\n{sum(l.startswith('CAUGHT') for l in lines)} of {len(lines)} planted errors caught\n"
    if a.out:
        open(a.out, "w").write(text)
    print(text, end="")
    sys.exit(0 if all_caught else 1)


if __name__ == "__main__":
    main()
