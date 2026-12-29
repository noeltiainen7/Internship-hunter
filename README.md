# Internship Hunter
![The list of postings in the demo, with made-up companies](screenshot.png)
A Python app that finds internships, reads the postings and ranks them by how well they fit me, using the Claude API. I make the decisions, and the app does the searching, copying and tracking.

## Try the demo
The demo has made-up companies, a made-up student and prepared answers. It needs no API key, uses no AI and costs nothing.
```
pip install -r requirements.txt
python -m streamlit run app.py -- demo
```

## Why I built it
I am looking for a summer internship for 2027 and started thinking about how I could make the process faster, better suited to my own requirements, and a bit more fun as well. Building this also gave me real experience in solving everyday problems with the help of AI, which is becoming more valuable every day.

## What it does
- **Finds internships.** One button searches the web in Finnish and English, reads the pages and saves the ones that fit.
- **Scores them.** Each posting gets three scores with short reasons, and a total.
- **Tracks them.** I see statuses, notes and deadlines in one list. Deadlines within 7 days are highlighted.
- **Drafts applications.** I write why I want the job, and the app writes a first draft for me to edit.

![One posting in the demo, with its deadline and scores](screenshot_details.png)

## How it works
1. **Search.** The AI does the searches listed in `config.py` and picks the links that look like one internship.
2. **Read.** The app opens each new link. It skips closed jobs, permanent jobs, jobs for another year and jobs I already have, and remembers why.
3. **Score.** The AI compares the posting with my profile and picks out facts such as the city and the deadline.
4. **Calculate.** Python counts the total: 40% interest fit, 35% skill fit and 25% ease of entry (how little competition there probably is).
5. **Save.** Everything goes into a SQLite database on my own computer.

| File | What it does |
|---|---|
| `app.py` | The page you see |
| `inbox.py` | Finds and reads new postings |
| `scoring.py` | Scores a posting and checks the deadline |
| `drafting.py` | Writes an application draft |
| `database.py` | Reads and writes the database |
| `config.py` | All settings: models, searches, weights and limits |
| `demo.py` | The made-up postings and answers for the demo |
| `import_postings.py` | Moves my V1 postings into the database |
| `matcher.py` | My very first version, kept for the story below |

## How it avoids mistakes
AI makes mistakes, so the app checks what it can:
- **Deadlines need proof.** The AI must copy the sentence that has the deadline. Python checks that the sentence is really in the posting and that the date matches it. If not, the deadline is marked "check this".
- **Only real links.** A link is used only if the search really returned it.
- **My edits stay.** The AI never overwrites a company, role, city, date or work period that I have changed myself.
- **Unclear things are marked, not guessed.** Examples are "Check the dates" and "Text missing: paste it in".
- **Costs are limited.** A search run is built to stop before it goes over 0.25 US dollars, and the app shows the estimated cost of searching and scoring.
- **My profile stays out of the web search.** The part that reads web pages never gets my profile.

## From keywords to AI
My first version (`matcher.py`) counted shared keywords. It couldn't understand meaning, match Finnish with English, or explain its scores, so I switched to an LLM.

## How I built it
I planned V2, wrote the requirements ([SPEC.md](SPEC.md)), made the decisions and tested it. Claude Code wrote most of the V2 code. V1 was built step by step with Claude's guidance.

## Testing it

### V1: my scores against the AI's
I scored the postings myself and compared my scores with the AI's (0-100).

| Test | Average gap |
|---|---|
| First version, 5 postings | 14.0 |
| After the fix, same 5 postings | 8.4 |
| After the fix, 3 new postings | 14.3 |

The first version scored whether I *could* do a job, while I scored whether I *wanted* it. I split the score into skill fit and interest fit. That helped on the postings I tuned it on, but the gap was larger on new ones. The tool is useful for deciding what to read first, not as an exact score.

### V2: does competition measure something of its own?
V2 first had a score called "chance", for how likely I was to get the job. It mostly copied skill fit, so I replaced it with ease of entry. That is judged only from the posting and the employer, without my profile.

To check it, I scored the same 8 postings again with a made-up student from a different field:

| Score | What happened when the student changed |
|---|---|
| Skill fit | Changed a lot, for example from 8 to 70 on one posting |
| Ease of entry | Stayed within 5 points on every posting |

So ease of entry no longer depends on who is applying. That doesn't show that it is right about the real competition.

**V2's scores haven't been compared with my own ratings yet.** The table above is from V1, so it says nothing about how good V2's scores are.

## What I learned

I started this project with almost no coding skills and only a vague idea of how APIs work. I learned by building it one step at a time:

- **Python by building.** I began with a simple keyword matcher to learn the basics, such as lists, loops, functions and reading files. The AI version was then built on top of the same ideas.
- **How AI models and APIs work in practice.** I learned how to send a request, get structured data back and use it in my own code. My program also crashed once because the model's reply started with a "thinking" block instead of the answer, which taught me to read error messages and not to assume what a reply looks like.
- **AI makes mistakes, so its output has to be checked.** The search returned a job that didn't exist, and the AI once assumed that I wouldn't need to relocate just because I'm Finnish.
- **A clear problem makes improving a process much easier.** My scores and the AI's didn't match at first, because it judged whether I *could* do a job and I judged whether I *wanted* it. Once I saw that, the fix was simple.
- **Defining the work is only half of it.** The other half is fine-tuning the small things you don't think of at first. Adding a few lines about my interests to my profile and splitting the score in two changed the ranking more than anything else.

## Limitations
- V2's scores haven't been compared with my own ratings, and V1 was tested on only 8 postings.
- Scores change by several points between runs, so the app helps me decide what to read first. It isn't an exact score.
- Competition is a rough estimate. All 8 test postings got 30-45 out of 100, so it hardly changes the ranking yet.
- The automatic search has been tried only in small runs, with fewer than ten real pages. Skipping has been tested only with made-up pages.
- Some pages can't be read, for example ones that need JavaScript. I paste those in myself.
- The same job can be saved twice if two sites write the company's name differently.
- LinkedIn is left out on purpose, to respect its terms.

## Next step
Learning my taste: I will rate postings myself, and the app will use my ratings as examples when it scores new ones. It will also show whether the gap between my ratings and the AI's gets smaller.

## Run it with your own data
You need an API key from the [Claude Console](https://platform.claude.com), and using it costs money.
```
pip install -r requirements.txt
```
1. Add your key to a `.env` file: `ANTHROPIC_API_KEY=your-key`
2. Copy `profile_example.txt` to `profile.txt` and edit it
3. Edit the searches in `config.py` if you are looking for something else
4. Run `python -m streamlit run app.py`

The key, the profile and the database stay out of GitHub, because they are listed in `.gitignore`.
