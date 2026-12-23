import json
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=8000,
    messages=[
        {"role": "user", "content": """Find 10 internships or trainee jobs in Finland for summer 2027
in operations, supply chain, digitalization or applied AI.
Search in both Finnish and English.
For each one give: company, role, city, deadline and link.
Only include postings you actually found, and never guess a link or deadline. Only include postings with a direct link to that specific job.
Skip search pages and general career pages.
Prefer the company's own site over copies on other sites."""}
    ],
    tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}],
)

answer = ""
for block in message.content:
    if block.type == "text":
        answer = answer + block.text

print(answer)