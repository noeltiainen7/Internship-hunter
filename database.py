# Everything that reads or writes the database is in this file
import sqlite3
from contextlib import closing
from datetime import date
from config import DATABASE_FILE, STATUSES

# Columns that were added after Milestone 1
NEW_COLUMNS = {
    "application_start": "TEXT",
    "work_period": "TEXT",
    "deadline_sentence": "TEXT",
    "deadline_flag": "TEXT",
    "ease_of_entry": "INTEGER",
    "skill_reasons": "TEXT",
    "interest_reasons": "TEXT",
    "competition_reasons": "TEXT",
    # The names of the fields I have changed myself, such as "company,city"
    "edited_fields": "TEXT NOT NULL DEFAULT ''",
    # Things I should check, such as "Check the dates". One on each line.
    "marks": "TEXT NOT NULL DEFAULT ''",
}

# The AI always replaces these when it scores a posting
SCORE_FIELDS = [
    "score", "skill_fit", "interest_fit", "ease_of_entry",
    "skill_reasons", "interest_reasons", "competition_reasons",
]

# The AI fills these in, but never if I have changed them myself.
# The deadline works the same way, but it has its own rules below.
FACT_FIELDS = ["company", "role", "city", "application_start", "work_period"]


def connect():
    connection = sqlite3.connect(DATABASE_FILE)
    # Lets us write posting["company"] instead of posting[1]
    connection.row_factory = sqlite3.Row
    return connection


# Creates the table, or adds the new columns to an older one.
# Does nothing if everything is already there.
def create_table():
    with closing(connect()) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS postings (
                id INTEGER PRIMARY KEY,
                company TEXT,
                role TEXT,
                city TEXT,
                link TEXT,
                text TEXT NOT NULL,
                deadline TEXT,
                date_found TEXT NOT NULL,
                status TEXT NOT NULL,
                notes TEXT,
                score INTEGER,
                skill_fit INTEGER,
                interest_fit INTEGER,
                reasons TEXT,
                concerns TEXT,
                draft TEXT,
                source_file TEXT UNIQUE
            )
        """)

        existing = [row["name"] for row in connection.execute("PRAGMA table_info(postings)")]
        for column, column_type in NEW_COLUMNS.items():
            if column not in existing:
                connection.execute(f"ALTER TABLE postings ADD COLUMN {column} {column_type}")

        # Links that the inbox has read and skipped, so it doesn't pay for them again
        connection.execute("""
            CREATE TABLE IF NOT EXISTS skipped_links (
                link TEXT PRIMARY KEY,
                title TEXT,
                reason TEXT NOT NULL,
                date_skipped TEXT NOT NULL
            )
        """)
        connection.commit()


# Saves a new posting and returns its id.
# Example: add_posting(company="Example Oy", text="...")
def add_posting(**fields):
    fields.setdefault("status", STATUSES[0])
    fields.setdefault("date_found", date.today().isoformat())

    # The ? marks keep the values separate from the SQL command,
    # so nothing inside a posting can be run as a command
    columns = ", ".join(fields)
    marks = ", ".join("?" for field in fields)

    with closing(connect()) as connection:
        cursor = connection.execute(
            f"INSERT INTO postings ({columns}) VALUES ({marks})",
            list(fields.values()),
        )
        connection.commit()
        return cursor.lastrowid


# Changes only the fields that are given.
# Example: update_posting(3, status="Applied")
def update_posting(posting_id, **fields):
    changes = ", ".join(f"{column} = ?" for column in fields)

    with closing(connect()) as connection:
        connection.execute(
            f"UPDATE postings SET {changes} WHERE id = ?",
            list(fields.values()) + [posting_id],
        )
        connection.commit()


# Saves the details form and remembers which fields I changed
def save_my_changes(posting_id, deadline_is_correct, **fields):
    posting = get_posting(posting_id)
    edited = [name for name in posting["edited_fields"].split(",") if name != ""]

    for name in FACT_FIELDS + ["deadline"]:
        # "or None" makes an empty text and a missing value count as the same
        changed = (fields[name] or None) != (posting[name] or None)
        if changed and name not in edited:
            edited.append(name)
        if changed and name == "deadline":
            # The old sentence and flag were about the old date
            fields["deadline_sentence"] = None
            fields["deadline_flag"] = None

    if deadline_is_correct:
        fields["deadline_flag"] = None
        if "deadline" not in edited:
            edited.append("deadline")

    update_posting(posting_id, edited_fields=",".join(edited), **fields)


# Saves what the AI found, without touching the fields I have changed
def save_ai_result(posting_id, result):
    posting = get_posting(posting_id)
    edited = posting["edited_fields"].split(",")

    fields = {}
    for name in SCORE_FIELDS:
        fields[name] = result[name]

    for name in FACT_FIELDS:
        # If the AI found nothing, the old value stays
        if result[name] and name not in edited:
            fields[name] = result[name]

    if "deadline" not in edited:
        if result["deadline"]:
            fields["deadline"] = result["deadline"]
            fields["deadline_sentence"] = result["deadline_sentence"]
            fields["deadline_flag"] = result["deadline_flag"]
        elif posting["deadline"]:
            # Keep the deadline we have, but it is not confirmed by the text
            fields["deadline_flag"] = "check this"
        else:
            fields["deadline_flag"] = result["deadline_flag"]

    update_posting(posting_id, **fields)


def get_posting(posting_id):
    with closing(connect()) as connection:
        return connection.execute(
            "SELECT * FROM postings WHERE id = ?", [posting_id]
        ).fetchone()


def get_all_postings():
    with closing(connect()) as connection:
        return connection.execute("SELECT * FROM postings").fetchall()


def skip_link(link, title, reason):
    with closing(connect()) as connection:
        connection.execute(
            "INSERT OR REPLACE INTO skipped_links VALUES (?, ?, ?, ?)",
            [link, title, reason, date.today().isoformat()],
        )
        connection.commit()


def get_skipped_links():
    with closing(connect()) as connection:
        return connection.execute(
            "SELECT * FROM skipped_links ORDER BY date_skipped DESC"
        ).fetchall()


def clear_skipped_links():
    with closing(connect()) as connection:
        connection.execute("DELETE FROM skipped_links")
        connection.commit()


# True if this file from the postings folder has been imported before
def is_imported(filename):
    with closing(connect()) as connection:
        row = connection.execute(
            "SELECT id FROM postings WHERE source_file = ?", [filename]
        ).fetchone()
    return row is not None
