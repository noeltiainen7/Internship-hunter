import csv
import os
from scoring import score_posting

results = []

for filename in os.listdir("postings"):
    with open(f"postings/{filename}", encoding="utf-8") as f:
        posting = f.read()

    print("Scoring", filename)
    result = score_posting(posting)
    result["file"] = filename
    results.append(result)

results.sort(key=lambda r: r["score"], reverse=True)

print("\nRANKING")
for r in results:
    print(r["score"], "-", r["file"])

with open("ranking.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(["file", "score", "skill_fit", "interest_fit", "deadline", "reasons", "concerns"])
    for r in results:
        writer.writerow([
            r["file"],
            r["score"],
            r["skill_fit"],
            r["interest_fit"],
            r["deadline"],
            " | ".join(r["reasons"]),
            " | ".join(r["concerns"]),
        ])

print("Saved to ranking.csv")