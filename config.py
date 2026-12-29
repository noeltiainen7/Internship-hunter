# All settings in one place

# AI models
SCORING_MODEL = "claude-haiku-5-5"
DRAFT_MODEL = "claude-sonnet-5-6"

# The file where all postings are stored
DATABASE_FILE = "internships.db"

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
# If you change SCORING_MODEL, make sure the new model is listed here.
# (Haiku costs more for prompts over 100,000 tokens, but a posting is far shorter.)
TOKEN_PRICES = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
    "claude-sonnet-5-6": {"input": 2.00, "output": 10.00},
}
