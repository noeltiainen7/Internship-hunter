# Copies the V1 postings and their scores into the database.
# Safe to run again: files that are already imported are skipped.
import csv
import os
from datetime import date, datetime
from database import add_posting, create_table, is_imported

# The only ways of writing a date that we accept
DATE_FORMATS = [
    "%Y-%m-%d",        # 2027-01-31
    "%d.%m.%Y",        # 31.1.2027
    "%d.%m.%Y %H:%M",  # 31.01.2027 23:59
    "%B %d, %Y",       # February 14, 2027
]


# Turns a date into the form 2027-01-31, or returns None if it can't be read
def read_deadline(text):
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), date_format).date().isoformat()
        except ValueError:
            pass  # not this format, try the next one
    return None


create_table()

# Read the V1 scores, so they can be looked up by filename
scores = {}
if os.path.exists("ranking.csv"):
    with open("ranking.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            scores[row["file"]] = row

imported = 0
skipped = 0
no_score = []
no_deadline = []
unreadable_deadline = []

for filename in sorted(os.listdir("postings")):
    if not filename.endswith(".txt"):
        continue

    if is_imported(filename):
        skipped = skipped + 1
        continue

    path = f"postings/{filename}"
    with open(path, encoding="utf-8") as f:
        text = f.read()

    # "example company.txt" becomes "Example Company"
    company = filename.removesuffix(".txt").title()

    # The day the file was last saved
    date_found = date.fromtimestamp(os.path.getmtime(path)).isoformat()

    fields = {
        "company": company,
        "text": text,
        "date_found": date_found,
        "source_file": filename,
    }

    if filename in scores:
        row = scores[filename]
        fields["score"] = int(row["score"])
        fields["skill_fit"] = int(row["skill_fit"])
        fields["interest_fit"] = int(row["interest_fit"])
        # V1 put " | " between the reasons. Here each one gets its own line.
        fields["reasons"] = row["reasons"].replace(" | ", "\n")
        fields["concerns"] = row["concerns"].replace(" | ", "\n")

        fields["deadline"] = read_deadline(row["deadline"])
        if row["deadline"].strip() == "":
            no_deadline.append(company)
        elif fields["deadline"] is None:
            unreadable_deadline.append(f"{company} ({row['deadline']})")
    else:
        no_score.append(company)

    add_posting(**fields)
    imported = imported + 1
    print("Imported", company, "- deadline:", fields.get("deadline") or "empty")

print(f"\nImported: {imported}, already in the database: {skipped}")
if no_score:
    print("Not in ranking.csv, so no score or deadline:", ", ".join(no_score))
if no_deadline:
    print("No deadline in ranking.csv:", ", ".join(no_deadline))
if unreadable_deadline:
    print("Deadline could not be read, left empty:", ", ".join(unreadable_deadline))
