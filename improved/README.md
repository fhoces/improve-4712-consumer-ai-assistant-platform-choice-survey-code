# Code written from the paper, Zou (2026), "Platform Choice, Trust, and Privacy in the Consumer AI Assistant Market"

The report, with what was done, how it was checked and how to run it: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/`: `settings.py` (every switch), `fetch_acs.py` (the ACS request), `targets.py` (Pew rates, ACS adults, rate surface, equation (1)),
  `estimate.py` (users, primary platform, raking, formula (2)), `run_all.py` (one command), `make_fake.py` (made-up answers for tests).
- `test/`: the tests, the planted errors, the switch runs, the diagnostics.
- `inputs/`: `SOURCES.tsv` and the ACS tabulation. The Pew page and the survey answers are not here.
- `out/`: the targets from public files, the checks and the choices.
- `log/frozen.txt`: the note written before any run.
