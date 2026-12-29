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
