import json
import anthropic
from dotenv import load_dotenv
from config import SCORING_MODEL

load_dotenv()
client = anthropic.Anthropic()

# Reads profile.txt
with open("profile.txt", encoding="utf-8") as f:
    profile = f.read()


# Scores one posting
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
- deadline: the application deadline, or null if not mentioned
"""

    message = client.messages.create(
        model=SCORING_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    answer = ""
    for block in message.content:
        if block.type == "text":
            answer = answer + block.text

    answer = answer.replace("```json", "").replace("```", "")
    result = json.loads(answer)
    result["score"] = round((result["skill_fit"] + result["interest_fit"]) / 2)
    return result