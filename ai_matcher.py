import json
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

with open("profile.txt", encoding="utf-8") as f:
    profile = f.read()

with open("posting1.txt", encoding="utf-8") as f:
    posting = f.read()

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
- score: a whole number from 0 to 100
- reasons: a list of the 3 strongest reasons it fits
- concerns: a list of possible problems or missing requirements
- deadline: the application deadline, or null if not mentioned
"""

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=4000,
    messages=[
        {"role": "user", "content": prompt}

    ],
)

answer = ""
for block in message.content:
    if block.type == "text":
        answer = answer + block.text

answer = answer.replace("```json", "").replace("```", "")
result = json.loads(answer)

print(f"Score: {result['score']}/100")

print("Reasons:")
for reason in result["reasons"]:
    print("-", reason)

print("Concerns:")
for concern in result["concerns"]:
    print("-", concern)

print("Deadline:", result["deadline"])