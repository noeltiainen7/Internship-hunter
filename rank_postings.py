import csv
import json
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

with open("profile.txt", encoding="utf-8") as f:
    profile = f.read()


def score_posting(posting):
    prompt = f"""You are helping a student find a suitable internship.

Here is the student's profile:
<profile>
{profile}
</profile>

Here is the internship posting:
<posting>
{posting}
</posting>

Judge how well the posting fits the student. Be honest and critical.

Reply with only a JSON object with these fields:
- skill_fit: 0 to 100, how well the student meets the requirements
- interest_fit: 0 to 100, how well the work matches what the student wants
- reasons: a list of the 3 strongest reasons it fits
- concerns: a list of possible problems or missing requirements
- deadline: the application deadline, or null if not mentioned"""

    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    answer = ""
    for block in message.content:
        if block.type == "text":
            answer = answer + block.text

    answer = answer.replace("```json", "").replace("```", "")
    return json.loads(answer)


results = []

for filename in os.listdir("postings"):
    with open(f"postings/{filename}", encoding="utf-8") as f:
        posting = f.read()

    print("Scoring", filename)
    result = score_posting(posting)
    result["score"] = round((result["skill_fit"] + result["interest_fit"]) / 2)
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