# All settings in one place
import sys

# True when the app is started with:  python -m streamlit run app.py -- demo
# The demo uses made-up data from demo.py, and never the AI or my own files.
DEMO = "demo" in sys.argv[1:]
DEMO_DATABASE_FILE = "demo.db"

# AI models
SCORING_MODEL = "claude-haiku-5-5"
SEARCH_MODEL = "claude-haiku-5-5"
DRAFT_MODEL = "claude-sonnet-5-6"

# The file where all postings are stored
DATABASE_FILE = DEMO_DATABASE_FILE if DEMO else "internships.db"

# The student that the postings are compared with
PROFILE_FILE = "profile_example.txt" if DEMO else "profile.txt"

# The first one is given to every new posting
STATUSES = [
    "New",
    "Interested",
    "Applied",
    "Interview",
    "Offer",
    "Rejected",
    "Not interested",
]

# Marks that tell me to check something in a posting myself
TEXT_MISSING = "Text missing: paste it in"
TEXT_INCOMPLETE = "Text may be incomplete"
CHECK_DATES = "Check the dates"
POSSIBLE_DUPLICATE = "Possible duplicate"

# Deadlines this many days away or closer are highlighted
DEADLINE_WARNING_DAYS = 7

# How much each part counts in the total score. Together they make 1.
WEIGHTS = {
    "interest_fit": 0.40,
    "skill_fit": 0.35,
    "ease_of_entry": 0.25,
}

# ease_of_entry is shown as competition, which goes the other way around:
# 70 or more is Low competition, 40-69 is Medium, below 40 is High
LOW_COMPETITION_FROM = 70
MEDIUM_COMPETITION_FROM = 40

# US dollars per million tokens, from claude.com/pricing on 2026-12-29.
# If you change SCORING_MODEL or SEARCH_MODEL, make sure the new model is listed here.
# (Haiku costs more for prompts over 100,000 tokens, but a posting is far shorter.)
TOKEN_PRICES = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
    "claude-sonnet-5-6": {"input": 2.00, "output": 10.00},
}

# US dollars for one web search, from the same page ($10 for 1,000 searches)
SEARCH_PRICE = 0.01


# ---------- Finding new internships ----------

# Each line is one search. Edit them freely.
# Only the first MAX_SEARCHES_PER_RUN lines are used, so raise that if you add lines.
SEARCHES = [
    "kesäharjoittelu 2027 tekoäly automaatio",
    "summer trainee 2027 Finland applied AI automation",
    "kesäharjoittelu 2027 data digitalisaatio",
    "summer internship 2027 Finland data digitalization",
    "kesätyö 2027 toimitusketju logistiikka tuotanto",
    "summer trainee 2027 Finland operations supply chain",
]

# The job must be for this year
TARGET_YEAR = 2027

# Never searched or opened
BLOCKED_SITES = ["linkedin.com"]

# Limits for one run
MAX_SEARCHES_PER_RUN = 6
MAX_PAGES_PER_RUN = 10
MAX_NEW_POSTINGS_PER_RUN = 10

# A run stops before it goes over this many US dollars
MAX_COST_PER_RUN = 0.25

# A page with fewer characters than this has no real posting text on it
MIN_TEXT_LENGTH = 600
