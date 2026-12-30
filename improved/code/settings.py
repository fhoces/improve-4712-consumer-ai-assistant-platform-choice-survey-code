"""Every choice the paper leaves open, as a named switch with its place in the paper.
Paper: Zou (2026), "Platform Choice, Trust, and Privacy in the Consumer AI Assistant Market", arXiv 2607.15134 v1.
The defaults are those of the frozen note (choices C1 to C15)."""

# Platforms of Table 1, in its order, plus "other" for any platform outside the eight.
PLATFORMS = ["chatgpt", "gemini", "claude", "copilot", "meta_ai", "grok", "perplexity", "deepseek"]
OTHER = "other"

# The six task categories (section 1, section 6, Figure 2).
TASKS = ["informational", "coding", "work_study", "creative", "personal_advice", "companionship"]

# C1. Age bands of the targets and of the raking: Pew's (section 3.2 fits r(a, e) to Pew's gradients by age).
AGE_BANDS = [("18-29", 18, 29), ("30-49", 30, 49), ("50-64", 50, 64), ("65+", 65, 200)]

# C2. Education bands: Pew's four. ACS SCHL codes and the survey's answer categories mapped to them.
EDU_BANDS = ["hs_or_less", "some_college", "bachelors", "postgrad"]
SCHL_TO_EDU = {**{c: "hs_or_less" for c in range(1, 18)},
               18: "some_college", 19: "some_college", 20: "some_college",
               21: "bachelors", 22: "postgrad", 23: "postgrad", 24: "postgrad"}
SURVEY_EDU_TO_BAND = {
    "Less than high school": "hs_or_less",
    "High school graduate or GED": "hs_or_less",
    "Some college, no degree": "some_college",
    "Associate degree": "some_college",
    "Bachelor's degree": "bachelors",
    "Master's degree": "postgrad",
    "Professional or doctorate degree": "postgrad",
}

# C3. Pew measure: "ever used ChatGPT", the page the paper cites as Pew Research Center (2025).
PEW_FILE = "pew-2025-06-25.html"

# C4. Seed and tolerance of the iterative proportional fitting of the rate surface r(a, e) (section 3.2).
RATE_SEED = "constant"
RATE_TOL = 1e-12
RATE_MAX_PASSES = 10000

# C5. How the two Pew gradients are made to imply one total: "edu_to_age", "age_to_edu", "both_to_overall".
RECONCILE = "edu_to_age"

# C6. ACS universe: all persons 18 and older, group quarters included.
ACS_FILE = "acs2024_pums_age_by_schl.csv"
ACS_MIN_AGE = 18

# C8. Raking of the survey weights to the age and education targets (section 3.2, default weight).
RAKE_MARGINS = ["age_band", "edu_band"]
RAKE_TOL = 1e-10
RAKE_MAX_PASSES = 1000
TRIM = None  # the paper states no trimming

# C9. Weights scaled to mean 1.
NORMALIZE = True

# C10. Analysis base: users with past-month use of at least one assistant; aware non-users dropped (section 3.1).
BASE = "users_only"

# C11. Primary platform from the per-task primary choices (footnotes 1 and 2): "plurality" or "strict_majority".
PRIMARY_RULE = "plurality"

# C12. A user with no single platform that handles most tasks (not stated): "split", "none", "drop", "random".
TIE_RULE = "split"
TIE_SEED = 4712

# C13. A user who completed no task category: "none" (kept, no primary) or "drop".
NO_TASK = "none"

# C14. A blank age or education: "stop".
MISSING_DEMOG = "stop"

# C15. Normal critical value for the 95 percent half-widths (section 3.3).
Z = 1.96

# Columns the survey file must hold (one row per respondent).
SURVEY_COLUMNS = (["resp_id", "age", "education", "sex", "region", "employed", "industry"]
                  + ["aware_" + p for p in PLATFORMS] + ["used_" + p for p in PLATFORMS] + ["used_other"]
                  + [f"task_{t}_{k}" for t in TASKS for k in ("done", "primary", "secondary")])
