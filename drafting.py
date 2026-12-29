import demo
from config import DEMO, DRAFT_MODEL
from scoring import client, profile


def write_draft(posting, motivation):
    if DEMO:
        return demo.draft(posting, motivation)

    prompt = f"""Write a job application letter for this student.

<profile>
{profile}
</profile>

<posting>
{posting}
</posting>

The student's own words on why they want this job:
<motivation>
{motivation}
</motivation>

Rules:
- Write in the same language as the posting.
- Only use facts from the profile and motivation. Never invent experience, skills or numbers.
- If something important is missing, write [ADD: what is needed] instead of guessing.
- Build the letter around the student's motivation and keep their tone.
- Be specific and natural, with no cliches. Maximum 250 words.
- Reply with only the letter.
"""

    message = client.messages.create(
        model=DRAFT_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    draft = ""
    for block in message.content:
        if block.type == "text":
            draft = draft + block.text
    return draft