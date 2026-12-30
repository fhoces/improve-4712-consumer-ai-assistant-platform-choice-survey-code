# Improvement of "Platform Choice, Trust, and Privacy in the Consumer AI Assistant Market" (Zou, 2026)

arXiv 2607.15134, version 1, July 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the chain from the survey answers to Table 1 (awareness, past-month use and primary platform, weighted, with 95
percent intervals), including the weighting targets built from public Census and Pew files. It was tested on made-up answers only and has never
run on the author's survey. Everything is in `improved/`. It holds none of the author's materials and no survey answers.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2607.15134v1. The author published no code, survey answers or result files. Section 2 of the report
  lists the places searched.
- **Survey answers** (Prolific panel, June 2026, 1,999 users of AI assistants): held by the author, not public.
- **2024 ACS 1-year PUMS** (public domain): Census Bureau API, https://api.census.gov/data/2024/acs/acs1/pums. The weighted tabulation used here
  is in `improved/inputs/acs2024_pums_age_by_schl.csv`; `improved/code/fetch_acs.py` requests it again (eight requests, written in
  `improved/inputs/SOURCES.tsv`; a free API key can be set in the environment variable CENSUS_API_KEY).
- **Pew Research Center, 25 June 2025**, the short read on the share of US adults who have used ChatGPT (the paper's reference "Pew Research
  Center (2025)"): https://www.pewresearch.org/short-reads/2025/06/25/34-of-us-adults-have-used-chatgpt-about-double-the-share-in-2023/.
  Save the page from a browser as `improved/inputs/pew-2025-06-25.html`. The code reads the rates by age and by education from it at run time.

## Running

Python 3.11 with numpy and pandas. From `improved/`, with the Pew page saved in `inputs/`:

    python3 code/run_all.py inputs        # targets from public files; Table 1 when inputs/survey.csv holds the survey answers

Tests on made-up answers (no number from them means anything, and none is reported):

    python3 code/make_fake.py test/fake-inputs
    cp inputs/acs2024_pums_age_by_schl.csv inputs/pew-2025-06-25.html test/fake-inputs/
    python3 test/test_all.py && python3 test/planted.py && python3 test/switches.py && python3 test/diagnostics.py

Every choice the paper leaves open is a named switch in `improved/code/settings.py`, listed with its place in the paper in
`improved/out/choices.tsv`.
