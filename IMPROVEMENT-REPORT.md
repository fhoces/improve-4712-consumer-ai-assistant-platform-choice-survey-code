# Improvement report: Platform Choice, Trust, and Privacy in the Consumer AI Assistant Market

| | |
|---|---|
| Study | Platform Choice, Trust, and Privacy in the Consumer AI Assistant Market |
| Authors | Jennifer Zou, 2026 |
| Version used | arXiv version 1, 16 July 2026, https://arxiv.org/abs/2607.15134v1 |
| Census score before | 2 of 6: method described in detail: the survey of 1,999 US adults, its weights raked to census and survey targets and the weighted shares with their variance are stated step by step; no code, survey answers or result files are published |
| Census score after | 3 of 6: code for the chain from survey answers to Table 1, written from the paper, with the weighting targets built from public Census and Pew files; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.76 dollars at API list prices: 2.64 for the searches, the code and its checks and 3.12 for the second check and this repository |

## 1. Summary
The author published no code, survey answers or result files, and the full report sits behind a contact form of the author's employer. This repository adds Python code, written from the paper, for the chain from the survey answers to Table 1 (awareness, past-month use and primary platform, weighted, with 95 percent intervals), including the weighting targets, which it builds from the 2024 ACS microdata and the Pew rates the paper cites. It has run on the public target inputs and on made-up answers only, so it reproduces no published number; with the survey answers it would test the main result (ChatGPT the primary assistant of 58.2 percent of users, Table 1) directly.

## 2. What the authors published
The paper (arXiv version 1) with its tables and appendix. Searched on 29 December 2026: GitHub repositories (two searches by title and topic, none), DataCite by title and author (no package), the arXiv page (version 1 only, no ancillary files, no code or data link). The census had found the same on 25 and 26 December 2026, together with the paper's LaTeX source (no data), the author's web pages and the company page that offers the full report behind a contact form. That form was not filled in. OSF and Harvard Dataverse could not be searched (refused, 25 December 2026).

## 3. What was improved
`code/` holds the whole chain.
Targets (section 3.2 of the paper). The code reads Pew's rates of use by age and by education from the saved Pew page at run time, takes the 2024 ACS adult population by age band and education band from the Census Bureau API, fits an adoption rate for each age and education cell by iterative proportional fitting so that the population-weighted rates reproduce both Pew gradients, and computes the AI-user composition by age and by education with equation (1) of the paper. These targets come from public files and are in `out/targets.txt`.
Survey side (sections 3.1 to 3.3). From one row per respondent, the code drops aware non-users, assigns each user a primary platform from the per-task primary choices of the six task categories, rakes the weights to the age and education targets (the paper's default weight for user-level estimates), scales them to mean 1, reports the Kish design effect, and computes the weighted shares of Table 1 with the paper's linearization variance (its formula 2) and 95 percent half-widths.
`code/make_fake.py` writes made-up answers in the layout the paper describes (1,999 users with the age-group sizes of Table 7, a drawn number of aware non-users, blanks for task categories not completed). No share computed from them is reported anywhere: they mean nothing.

## 4. How it was checked
All checks are in `out/checks.txt`, run on 29 December 2026 by the builder and again at the second check.
- 17 tests pass: Pew rates read from the page equal those the page prints; the fitted rates reproduce both Pew gradients (largest gap below 1e-12); the targets sum to 1; formula (2) on a hand-worked example with unequal weights; the primary platform of five hand-made respondents (ties, no task, a blank answer); on the made-up panel, the raked weights hit both targets (gap below 1e-10), the weights have mean 1, the base holds exactly the 1,999 users and no aware non-user, and the weighted means and formula (2) equal a plain loop written apart. Four tests added at the second check work apart from the code under test: the age and education bands against the definitions of Pew and the ACS codebook; the targets of equation (1) by hand from the ACS file and Pew's rates; the written weights, joined to the answers by respondent id, against those targets; and every cell of Table 1 by hand from the files.
- Eleven planted errors, each made in a copy of the code, all fail the tests: the education margin left out of the raking, weights not normalized, aware non-users kept in the base, the variance without the design effect (simple p(1-p)/n), the rate surface fitted to the age gradient only, a tie given to the first-listed platform; and, planted at the second check, weights joined to the answers by the wrong key, associate's degrees put with bachelor's in the survey or in the ACS file, ages shifted by one year, and shares taken over all respondents. The last five passed the first 13 tests.
- Every alternative of every switch runs. A run from a clean copy gives identical files.
- A second check by a new agent wrote its own version of the targets, the raking and the primary shares from the paper and the frozen note, before reading this code, and got the same values on the made-up answers. It fixed one error in an alternative switch: with a strict majority and the tie rule "drop", users with no majority platform were dropped instead of kept without a primary. The default result does not move.
Two findings on the public inputs. The choice of how to reconcile the two Pew gradients (they imply 33.6 and 33.7 percent of adults) does not change the targets, because a common factor cancels in equation (1). The multiplicative fit gives one cell a rate above 1 (1.10 for postgraduates aged 18 to 29); the paper does not say how it handles this, and the code keeps the fit as described. The cell rate does not reach the targets: for an age or education band, equation (1) needs only the band's adults times its Pew rate, so any surface whose margins reproduce the two Pew gradients gives the same targets, whatever its cell values.

## 5. What it does not do
It does not reproduce any number of the paper: the survey answers are not public. It does not build the industry-augmented weight (it uses the Real-Time Population Survey sector rates, not printed, and it is not the weight of the main result), the income and employment variant of the appendix, or the choice experiment behind the 11.20 dollars a month to avoid human review (the price levels shown to respondents are not printed). It does not know the question wording, the number recruited, or how many aware non-users were dropped.

## 6. Choices the paper does not state
Each is a named switch in `code/settings.py`; the full list with places in the paper is `out/choices.tsv`.
- Age bands of the targets and the raking: Pew's (18-29, 30-49, 50-64, 65+), since the rates are fitted to Pew's gradients.
- Education bands: Pew's four, with associate's degrees under some college.
- Pew measure: having ever used ChatGPT, the measure of the page the paper cites.
- Primary platform: the platform named for the most completed task categories (alternative: more than half). The paper's footnote says a majority of tasks; but Table 1's primary shares add to 98.2 percent, so nearly every user has a primary platform, which a strict majority would give only if few users split their tasks evenly.
- A user with two or more platforms tied for most tasks: credit split equally (alternatives: no primary, dropped, one drawn at random). This rule is not in the paper and may be in the full report.
- A user who completed no task category: kept, with no primary (alternative: dropped).
- Weights scaled to mean 1, no trimming; how the two Pew gradients are reconciled (no effect, see section 4).

## 7. How to get the data
- Survey answers: held by the author; not public. The code expects `survey.csv`, one row per respondent, with the columns listed in `code/settings.py`.
- 2024 ACS 1-year PUMS tabulation: Census Bureau API, public; `code/fetch_acs.py` makes eight requests; a free API key, if set in the environment variable CENSUS_API_KEY, is read at run time and never stored.
- Pew Research Center, 25 June 2025, the page on the share of US adults who have used ChatGPT: public; save the page from a browser as `inputs/pew-2025-06-25.html`.
The repository holds the small ACS tabulation (`inputs/acs2024_pums_age_by_schl.csv`, public domain, with its request in `inputs/SOURCES.tsv`) and no survey answers.

## 8. How to run it
Python 3.11 with numpy 1.26 and pandas 2.2.
From the folder `improved/`, with the Pew page saved in `inputs/` (the ACS tabulation is there already; `python3 code/fetch_acs.py inputs` requests it again):
`python3 code/run_all.py inputs`. Without `survey.csv` the run writes `out/targets.txt` and stops with a message; with the survey answers in `inputs/survey.csv` it writes Table 1, the weights and a summary to `out/`.
Tests: `python3 code/make_fake.py test/fake-inputs`, copy the two public files of `inputs/` into `test/fake-inputs/`, then `python3 test/test_all.py`, `python3 test/planted.py`, `python3 test/switches.py`, `python3 test/diagnostics.py`.

## 9. Files
`code/`: settings (every switch), the ACS request, the targets, the survey steps, the one-command run, the made-up panel generator. `test/`: the tests, the planted errors, the switch runs, the diagnostics. `out/`: `targets.txt` (from public files), `checks.txt`, `choices.tsv`. `inputs/`: `SOURCES.tsv` and the ACS tabulation. `log/frozen.txt`: the note written before any run, with the match rule and every choice.
