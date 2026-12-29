# Everything that reads or writes the database is in this file
import sqlite3
from contextlib import closing
from datetime import date
from config import DATABASE_FILE, STATUSES


def connect():
    connection = sqlite3.connect(DATABASE_FILE)
    # Lets us write posting["company"] instead of posting[1]
    connection.row_factory = sqlite3.Row
    return connection


# Does nothing if the table already exists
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
        connection.commit()


# Saves a new posting and returns its id.
# Example: add_posting(company="Yara", text="...")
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


def get_posting(posting_id):
    with closing(connect()) as connection:
        return connection.execute(
            "SELECT * FROM postings WHERE id = ?", [posting_id]
        ).fetchone()


def get_all_postings():
    with closing(connect()) as connection:
        return connection.execute("SELECT * FROM postings").fetchall()


# True if this file from the postings folder has been imported before
def is_imported(filename):
    with closing(connect()) as connection:
        row = connection.execute(
            "SELECT id FROM postings WHERE source_file = ?", [filename]
        ).fetchone()
    return row is not None
