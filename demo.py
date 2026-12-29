# Made-up postings and prepared answers for the demo mode.
#
# Start the demo with:  python -m streamlit run app.py -- demo
#
# In the demo, the functions at the end of this file answer instead of the AI and
# the web. Everything else is the real app: it checks the deadlines, calculates
# the totals and decides what to save or skip in the normal way.
# All companies are invented, and the links go to example.com.
import time
from datetime import date, timedelta
from config import CHECK_DATES, POSSIBLE_DUPLICATE, TARGET_YEAR, TEXT_MISSING

TODAY = date.today()
SUMMER = TARGET_YEAR


# ---------- Helpers for writing the postings ----------

def in_days(days):
    return TODAY + timedelta(days=days)


# January 31, 2027
def english(day):
    return f"{day:%B} {day.day}, {day.year}"


# 31.1.2027
def finnish(day):
    return f"{day.day}.{day.month}.{day.year}"


# The same kind of reply that the AI gives in scoring.py.
# Each score is given as (number, [reasons]).
def scores(company, role, city, interest, skill, ease, deadline=None, sentence=None,
           year_in_sentence=True, work_period=None):
    return {
        "company": company,
        "role": role,
        "city": city,
        "application_start": None,
        "work_period": work_period,
        "deadline_sentence": sentence,
        "deadline_day": deadline.day if deadline else None,
        "deadline_month": deadline.month if deadline else None,
        "deadline_year": deadline.year if deadline and year_in_sentence else None,
        "interest_fit": {"score": interest[0], "reasons": interest[1]},
        "skill_fit": {"score": skill[0], "reasons": skill[1]},
        "ease_of_entry": {"score": ease[0], "reasons": ease[1]},
    }


# The same kind of reply that the AI gives in inbox.py after reading a page
def page_facts(company, role, year_sentence=None, closed_sentence=None):
    return {
        "page_type": "one_job",
        "text_is_complete": True,
        "company": company,
        "role": role,
        "closed_sentence": closed_sentence,
        "job_type": "internship_or_summer_job",
        "job_type_sentence": None,
        "year_sentence": year_sentence,
        "deadline_sentence": None,
        "deadline_day": None,
        "deadline_month": None,
        "deadline_year": None,
    }


# ---------- The postings that are there from the start ----------

TYRSKYDATA = f"""AI and Automation Trainee, summer {SUMMER}
Tyrskydata Oy, Tampere

Tyrskydata helps small companies use their data. We are looking for a trainee to help our own office work run smoother with AI tools and simple automations.

What you will do
- Find slow steps in our daily work and suggest how to improve them
- Build small automations and AI assistants with the people who will use them
- Measure the results in Excel and present them to the team

What we hope for
- Studies in business, engineering or IT
- Good Excel skills. Basic Python is a plus.
- Curiosity and the courage to try things

We have two places. The work takes place from June to August {SUMMER}.
Send your application by {english(in_days(3))}.
"""

PAPERIKETTU = f"""Kesäharjoittelija, tuotannon kehitys, kesä {SUMMER}
Paperikettu Oy, Kuhmo

Paperikettu valmistaa kierrätyspahvista pakkauksia. Haemme harjoittelijaa kehittämään tuotannon raportointia ja työtapoja.

Tehtäväsi
- Keräät ja analysoit tuotannon tietoja Excelissä
- Kuvaat työvaiheita ja etsit niistä parannettavaa yhdessä työntekijöiden kanssa
- Teet selkeät ohjeet uusista toimintatavoista

Toivomme sinulta kaupallisen tai teknisen alan opintoja, hyvää Excelin hallintaa ja sujuvaa suomea.
Työ alkaa toukokuussa ja päättyy elokuussa {SUMMER}. Autamme asunnon löytämisessä.
Hakuaika päättyy {finnish(in_days(12))}.
"""

KUURAKETJU_PLANNING = f"""Supply Chain Trainee, summer {SUMMER}
Kuuraketju Logistics, Vantaa

Kuuraketju moves frozen food around the Nordic countries. As a trainee you will join our planning team for the summer.

Your tasks
- Follow deliveries and stock levels, and report changes
- Help plan routes for the busiest weeks
- Improve our planning sheets in Excel

You study logistics, business or engineering, and you are careful with numbers.
We take four trainees for June, July and August {SUMMER}.
Apply by {english(in_days(20))}.
"""

KUURAKETJU_WAREHOUSE = f"""Warehouse Data Intern, summer {SUMMER}
Kuuraketju Logistics, Lahti

Our Lahti warehouse collects a lot of data that nobody has time to study. Help us find out what it tells.

Your tasks
- Clean and combine data from three systems with Python or SQL
- Build a dashboard for the shift managers
- Show where goods wait the longest

We expect good Python skills and some experience with SQL.
There is one place, from May to August {SUMMER}.
Apply by {english(in_days(26))}.
"""

MANTYRINKI = f"""Kesätyö: data-analytiikka
Mäntyrinki Foods, Seinäjoki

Mäntyrinki Foods tekee välipaloja kotimaisista raaka-aineista. Etsimme kesätyöntekijää tutkimaan myynnin ja hävikin lukuja.

Tehtäväsi
- Yhdistät myynnin ja varaston tietoja Excelissä
- Etsit syitä ruokahävikille ja ehdotat parannuksia
- Esittelet tulokset tiimille joka toinen viikko

Arvostamme huolellisuutta ja kiinnostusta dataan. Aiempaa kokemusta ei tarvita.
Hae viimeistään {in_days(33).day}.{in_days(33).month}.
"""

LUMIRUUVI = f"""Sales Trainee, summer {SUMMER}
Lumiruuvi Oy, Helsinki

Lumiruuvi sells tools for winter maintenance. We are looking for energetic trainees for our phone sales team.

Your tasks
- Call customers and tell them about our products
- Book meetings for our sales managers
- Reach your weekly sales goals

All fields of study are welcome. You speak fluent Finnish and enjoy talking to people.
The work takes place from June to August {SUMMER}.
Apply by {english(in_days(9))}.
"""

ESIMERKKI = f"""Trainee, Finance Automation, summer {SUMMER}
Esimerkki Oy, Espoo

Join our finance team for the summer and help us replace manual work with automatic reports.

Your tasks
- Map how monthly reports are made today
- Automate parts of them with Power BI and Python
- Test the results together with the accountants

You are close to finishing your degree in finance, data or IT, and you have used Power BI before.
Applications closed on {english(in_days(-6))}.
"""

SAVED_DRAFT = """Dear Tyrskydata team,

I am a second-year business student in Tampere, and I am applying for your AI and Automation Trainee position.

What caught my attention is that you want to improve your own daily work first. That is what I enjoy most: finding the step where things get stuck and making it easier for the people who do it.

I use Excel regularly and know the basics of Python, so I can start with small automations and learn more along the way. [ADD: an example of something you have improved or automated]

I would be glad to tell you more in an interview.

Kind regards,
Matti
"""

# In the order they are added. "days_ago" is when the posting was found.
START_POSTINGS = [
    {"link": "https://example.com/jobs/1", "text": TYRSKYDATA, "status": "Interested", "days_ago": 5,
     "notes": "Ask in the application which AI tools they already use.", "draft": SAVED_DRAFT},
    {"link": "https://example.com/jobs/2", "text": PAPERIKETTU, "status": "Applied", "days_ago": 8,
     "notes": "Sent the application. They promised to answer in two weeks."},
    {"link": "https://example.com/jobs/3", "text": KUURAKETJU_PLANNING, "status": "Interview", "days_ago": 12,
     "notes": "Video interview next week. Prepare an example of an Excel sheet."},
    {"link": "https://example.com/jobs/4", "text": KUURAKETJU_WAREHOUSE, "status": "New", "days_ago": 1,
     "marks": POSSIBLE_DUPLICATE},
    {"link": "https://example.com/jobs/5", "text": MANTYRINKI, "status": "New", "days_ago": 1,
     "marks": CHECK_DATES},
    {"link": "https://example.com/jobs/6", "text": LUMIRUUVI, "status": "Not interested", "days_ago": 6},
    {"link": "https://example.com/jobs/7", "text": ESIMERKKI, "status": "Rejected", "days_ago": 30},
    {"link": "https://example.com/jobs/8", "text": "", "status": "New", "days_ago": 1,
     "role": f"Summer Trainee {SUMMER}, Digital Operations", "marks": TEXT_MISSING},
]

START_SKIPPED = [
    ("https://example.com/jobs/9", "Automation Specialist", "Permanent job: This is a permanent position."),
]


# ---------- Postings that "Find new internships" finds ----------

NOKIPANNU = f"""Automation Trainee, summer {SUMMER}
Nokipannu Robotics, Oulu

Nokipannu Robotics builds coffee robots for offices. We are looking for a trainee to help us test them and to improve how we handle customer feedback.

Your tasks
- Collect test results and find patterns in them
- Automate the weekly feedback report with Excel or Python
- Suggest improvements to our support process

We value a practical attitude. Students from all fields can apply, and basic Python helps. You will work next to our engineers and customer support, and you get to test your own ideas with real customers during the summer.
We have one place, from June to August {SUMMER}.
Apply by {english(in_days(24))}.
"""

LUMIRUUVI_REPORTS = f"""Kesäharjoittelija, raportointi, kesä {SUMMER}
Lumiruuvi Oy, Helsinki

Lumiruuvi myy työkaluja talvikunnossapitoon. Etsimme harjoittelijaa auttamaan myynnin raportoinnissa kesän ajaksi.

Tehtäväsi
- Päivität viikoittaiset myyntiraportit Excelissä
- Tarkistat asiakastietoja ja korjaat virheitä
- Autat myyntitiimiä muissa toimistotöissä

Hyvä Excelin hallinta on tärkeää. Arvostamme huolellisuutta ja sitä, että kysyt rohkeasti apua. Saat perehdytyksen työhön, ja oma ohjaaja auttaa sinua koko kesän ajan. Työskentelet toimistollamme Helsingissä, ja voit tehdä osan viikosta etänä. Työ kestää kesäkuusta elokuuhun {SUMMER}.
Hakuaika päättyy {finnish(in_days(17))}.
"""

CLOSED_PAGE = f"""Process Improvement Trainee, summer {SUMMER}
Paperikettu Oy, Kuhmo

This position is no longer open for applications.

Paperikettu makes packaging from recycled cardboard. We are looking for a trainee to help our production team find slow steps and make everyday work easier.

Your tasks
- Follow how orders move through production and find where they wait
- Collect suggestions from the people who do the work
- Test small improvements and measure the results in Excel
- Write clear instructions for the new ways of working

You study business or engineering, use Excel well and enjoy working with people. Fluent Finnish is needed, because our production team works in Finnish.
The work takes place from June to August {SUMMER}.
"""

OLD_PAGE = f"""Data Trainee
Tyrskydata Oy, Tampere

Tyrskydata helps small companies use their data. We are looking for a trainee to join our customer projects for the summer.

Your tasks
- Clean and combine data that our customers send us, and tell them about possible errors
- Build simple reports and present them to the customer
- Help us describe our own ways of working, so that new people learn them faster

You study business, engineering or IT and use Excel well. Basic Python is a plus, but you can also learn it with us. You get your own mentor, and the whole team is there to help.
The traineeship takes place from June to August {SUMMER - 1}.
"""

FOUND_JOBS = [
    {"link": "https://example.com/jobs/101", "title": "Automation Trainee | Nokipannu Robotics", "own_site": True},
    {"link": "https://example.com/jobs/102", "title": "Kesäharjoittelija, raportointi | Lumiruuvi", "own_site": True},
    {"link": "https://example.com/jobs/103", "title": f"Operations Trainee {SUMMER}", "own_site": False},
    {"link": "https://example.com/jobs/104", "title": "Process Improvement Trainee | Paperikettu", "own_site": False},
    {"link": "https://example.com/jobs/105", "title": "Data Trainee | Tyrskydata", "own_site": False},
    # Already saved, so the app doesn't open it
    {"link": "https://example.com/jobs/3?utm_source=jobboard", "title": "Supply Chain Trainee", "own_site": False},
]

# The text is None for a page that can't be read
PAGES = {
    "https://example.com/jobs/101": (
        NOKIPANNU,
        page_facts("Nokipannu Robotics", "Automation Trainee",
                   year_sentence=f"We have one place, from June to August {SUMMER}."),
    ),
    "https://example.com/jobs/102": (
        LUMIRUUVI_REPORTS,
        page_facts("Lumiruuvi Oy", "Kesäharjoittelija, raportointi",
                   year_sentence=f"Työ kestää kesäkuusta elokuuhun {SUMMER}."),
    ),
    "https://example.com/jobs/103": (None, page_facts(None, None)),
    "https://example.com/jobs/104": (
        CLOSED_PAGE,
        page_facts("Paperikettu Oy", "Process Improvement Trainee",
                   closed_sentence="This position is no longer open for applications."),
    ),
    "https://example.com/jobs/105": (
        OLD_PAGE,
        page_facts("Tyrskydata Oy", "Data Trainee",
                   year_sentence=f"The traineeship takes place from June to August {SUMMER - 1}."),
    ),
}


# ---------- The text that is ready in "Add a posting" ----------

SAMPLE_POSTING = f"""Summer Trainee {SUMMER}, Process Improvement
Example Oy, Tampere

Example Oy makes packaging machines. We are looking for a summer trainee to help our operations team find slow steps in daily work and improve them.

What you will do
- Map how orders move from sales to production and find where they wait
- Follow the results in Excel and present them to the team
- Write clear instructions for the new ways of working

You study business or engineering and use Excel well. Python is a plus.
The work takes place from May to August {SUMMER}.
Send your application by {english(in_days(15))}.
"""


# ---------- Prepared scores ----------

UNKNOWN_PLACES = "The posting doesn't say how many places there are."

SCORES = {
    TYRSKYDATA: scores(
        "Tyrskydata Oy", "AI and Automation Trainee", "Tampere",
        (90, ["The work is about finding slow steps and improving them, which is what you want to do.",
              "You would build things with the people who use them, not only make reports."]),
        (74, ["You use Excel regularly, which is the main tool here.",
              "Your basic Python is a plus in the posting.",
              "Your profile doesn't mention experience with building automations."]),
        (45, ["There are only two places.",
              "All of business, engineering and IT can apply, which widens the group.",
              "The employer is small and not widely known."]),
        in_days(3), f"Send your application by {english(in_days(3))}.",
        work_period=f"from June to August {SUMMER}"),
    PAPERIKETTU: scores(
        "Paperikettu Oy", "Kesäharjoittelija, tuotannon kehitys", "Kuhmo",
        (82, ["Improving work steps together with the workers matches your interest in process improvement.",
              "Part of the work is collecting data by hand, which may be repetitive."]),
        (78, ["Your business studies and regular use of Excel match the requirements.",
              "Your profile doesn't mention experience from production work."]),
        (76, ["The workplace is in a small town far from the big student cities.",
              "Fluent Finnish is required, which narrows the group.",
              UNKNOWN_PLACES]),
        in_days(12), f"Hakuaika päättyy {finnish(in_days(12))}.",
        work_period=f"Työ alkaa toukokuussa ja päättyy elokuussa {SUMMER}"),
    KUURAKETJU_PLANNING: scores(
        "Kuuraketju Logistics", "Supply Chain Trainee", "Vantaa",
        (68, ["Improving the planning sheets fits your interest in data and processes.",
              "Much of the work is following deliveries, with less room to improve things."]),
        (72, ["Business students are asked for, and Excel is the main tool.",
              "Your profile doesn't mention logistics studies."]),
        (52, ["Four places is more than usual for one team.",
              "The capital region has many students who can apply.",
              "The requirements are broad."]),
        in_days(20), f"Apply by {english(in_days(20))}.",
        work_period=f"June, July and August {SUMMER}"),
    KUURAKETJU_WAREHOUSE: scores(
        "Kuuraketju Logistics", "Warehouse Data Intern", "Lahti",
        (80, ["Finding out where goods wait is data analysis with a practical goal.",
              "The work is independent, and the results are used every day."]),
        (42, ["The posting expects good Python skills, and you know the basics.",
              "SQL is required, and your profile doesn't mention it."]),
        (58, ["SQL and good Python narrow the group of applicants.",
              "There is only one place."]),
        in_days(26), f"Apply by {english(in_days(26))}.",
        work_period=f"from May to August {SUMMER}"),
    MANTYRINKI: scores(
        "Mäntyrinki Foods", "Kesätyö: data-analytiikka", "Seinäjoki",
        (78, ["Studying the reasons for food waste combines data analysis and process improvement.",
              "You would present your findings to the team regularly."]),
        (80, ["Excel is the main tool, and you use it regularly.",
              "No earlier experience is needed."]),
        (55, ["No experience is required, so many people can apply.",
              "The location is outside the biggest student cities.",
              UNKNOWN_PLACES]),
        in_days(33), f"Hae viimeistään {in_days(33).day}.{in_days(33).month}.",
        year_in_sentence=False),
    LUMIRUUVI: scores(
        "Lumiruuvi Oy", "Sales Trainee", "Helsinki",
        (8, ["This is pure sales work, which you said you don't want.",
             "There is no data analysis or process improvement in the tasks."]),
        (55, ["All fields of study are welcome.",
              "Your profile doesn't mention experience in sales."]),
        (35, ["All fields of study can apply, so the group is large.",
              "Helsinki has many students looking for summer jobs.",
              UNKNOWN_PLACES]),
        in_days(9), f"Apply by {english(in_days(9))}.",
        work_period=f"from June to August {SUMMER}"),
    ESIMERKKI: scores(
        "Esimerkki Oy", "Trainee, Finance Automation", "Espoo",
        (75, ["Replacing manual reports with automatic ones is process improvement.",
              "The focus on accounting is narrower than what you are looking for."]),
        (38, ["The posting asks for students close to finishing their degree, and you are in your second year.",
              "Power BI is required, and your profile doesn't mention it."]),
        (38, ["The capital region has many finance and IT students.",
              UNKNOWN_PLACES]),
        in_days(-6), f"Applications closed on {english(in_days(-6))}."),
    NOKIPANNU: scores(
        "Nokipannu Robotics", "Automation Trainee", "Oulu",
        (86, ["Automating the feedback report and improving the support process match what you want.",
              "Finding patterns in test results is practical data analysis."]),
        (70, ["Excel or Python can be used, and you know both at some level.",
              "Your profile doesn't mention experience in testing products."]),
        (48, ["There is only one place.",
              "Students from all fields can apply.",
              "The employer is small, which may keep the number of applicants down."]),
        in_days(24), f"Apply by {english(in_days(24))}.",
        work_period=f"from June to August {SUMMER}"),
    LUMIRUUVI_REPORTS: scores(
        "Lumiruuvi Oy", "Kesäharjoittelija, raportointi", "Helsinki",
        (42, ["Reporting is close to data analysis, but the tasks are mostly routine updates.",
              "The posting doesn't mention improving how the work is done."]),
        (76, ["Good Excel skills are the main requirement, and you use Excel regularly."]),
        (44, ["The requirements are light, so many students can apply.",
              "Helsinki has many students looking for summer jobs.",
              UNKNOWN_PLACES]),
        in_days(17), f"Hakuaika päättyy {finnish(in_days(17))}.",
        work_period=f"kesäkuusta elokuuhun {SUMMER}"),
    SAMPLE_POSTING: scores(
        "Example Oy", f"Summer Trainee {SUMMER}, Process Improvement", "Tampere",
        (88, ["Mapping how orders move and finding where they wait is process improvement.",
              "You would follow the results with data."]),
        (77, ["Business students are asked for, and you use Excel regularly.",
              "Your basic Python is a plus.",
              "Your profile doesn't mention experience from operations."]),
        (50, [UNKNOWN_PLACES,
              "There is little to go on, so this estimate stays in the middle."]),
        in_days(15), f"Send your application by {english(in_days(15))}.",
        work_period=f"from May to August {SUMMER}"),
}


# ---------- These answer instead of the AI and the web ----------

# Returns None if there is no prepared answer for this text.
# Spaces and line breaks are ignored, because a browser may change them.
def scoring_reply(posting_text):
    for text, reply in SCORES.items():
        if text.split() == posting_text.split():
            return reply
    return None


# Every search finds the same jobs. The short waits make the progress visible.
def search_results():
    time.sleep(0.5)
    return FOUND_JOBS


def read_page(link):
    time.sleep(1)
    return PAGES[link]


def draft(posting_text, motivation):
    time.sleep(1)
    reply = scoring_reply(posting_text)
    if reply is None:
        return ""

    if "Tehtäväsi" in posting_text:
        return f"""Hei {reply['company']},

olen toisen vuoden liiketalouden opiskelija Tampereelta ja haen tehtävään: {reply['role']}.

{motivation}

Käytän Exceliä säännöllisesti ja osaan Pythonin perusteet. [LISÄÄ: esimerkki työstä tai projektista]

Kerron mielelläni lisää haastattelussa.

Ystävällisin terveisin
Matti
"""
    return f"""Dear {reply['company']} team,

I am a second-year business student in Tampere, and I am applying for the position {reply['role']}.

{motivation}

I use Excel regularly and know the basics of Python. [ADD: an example from your work or studies]

I would be glad to tell you more in an interview.

Kind regards,
Matti
"""
