# Internship Hunter
![Internship Hunter scoring a made-up posting for a made-up student](screenshot.png)
A Python tool that finds internships and ranks them by how well they fit me, using the Claude API.

## Why I built it
I am looking for a summer internship for 2027 and started thinking about how I could make the process faster, better suited to my own requirements, and a bit more fun as well. Building this also gave me real experience in solving everyday problems with the help of AI, which is becoming more valuable every day.
## How it works
1. `find_postings.py` searches the web for open internships
2. I check the links and save the good postings as text files
3. `rank_postings.py` scores each one for skills and interest, and saves the ranking to a CSV file

## From keywords to AI
My first version (`matcher.py`) counted shared keywords. It couldn't understand meaning, match Finnish with English, or explain its scores, so I switched to an LLM.

## Testing it
I scored the postings myself and compared my scores with the AI's (0-100).

| Test | Average gap |
|---|---|
| First version, 5 postings | 14.0 |
| After the fix, same 5 postings | 8.4 |
| After the fix, 3 new postings | 14.3 |

The first version scored whether I *could* do a job, while I scored whether I *wanted* it. I split the score into skill fit and interest fit. That helped on the postings I tuned it on, but the gap was larger on new ones. The tool is useful for deciding what to read first, not as an exact score.

## What I learned

I started this project with almost no coding skills and only a vague idea of how APIs work. I learned by building it one step at a time:

- **Python by building.** I began with a simple keyword matcher to learn the basics, such as lists, loops, functions and reading files. The AI version was then built on top of the same ideas.
- **How AI models and APIs work in practice.** I learned how to send a request, get structured data back and use it in my own code. My program also crashed once because the model's reply started with a "thinking" block instead of the answer, which taught me to read error messages and not to assume what a reply looks like.
- **AI makes mistakes, so its output has to be checked.** The search returned a job that didn't exist, and the AI once assumed that I wouldn't need to relocate just because I'm Finnish.
- **A clear problem makes improving a process much easier.** My scores and the AI's didn't match at first, because it judged whether I *could* do a job and I judged whether I *wanted* it. Once I saw that, the fix was simple.
- **Defining the work is only half of it.** The other half is fine-tuning the small things you don't think of at first. Adding a few lines about my interests to my profile and splitting the score in two changed the ranking more than anything else.

## Limitations
- Tested on only 8 postings
- Scores change by several points between runs
- The search can return jobs that don't exist, so links are checked by hand

## Run it yourself
```
pip install -r requirements.txt
```
1. Add your key to a `.env` file: `ANTHROPIC_API_KEY=your-key`
2. Copy `profile_example.txt` to `profile.txt` and edit it
3. Save job postings as `.txt` files in a folder called `postings`
4. Run `python rank_postings.py`