from datetime import date
import streamlit as st
from config import (
    DEADLINE_WARNING_DAYS,
    LOW_COMPETITION_FROM,
    MAX_COST_PER_RUN,
    MAX_NEW_POSTINGS_PER_RUN,
    MEDIUM_COMPETITION_FROM,
    STATUSES,
    WEIGHTS,
)
from database import (
    add_posting,
    clear_skipped_links,
    create_table,
    get_all_postings,
    get_posting,
    get_skipped_links,
    save_ai_result,
    save_my_changes,
    update_posting,
)
from drafting import write_draft
from inbox import TEXT_INCOMPLETE, TEXT_MISSING, find_new_internships
from scoring import ScoringError, new_usage, score_posting


# ---------- Small helpers ----------

# Days until the deadline. Negative if it has passed, None if there isn't one.
def days_left(posting):
    if not posting["deadline"]:
        return None
    return (date.fromisoformat(posting["deadline"]) - date.today()).days


def deadline_text(posting):
    days = days_left(posting)
    if days is None:
        text = "No deadline"
    elif days < 0:
        text = f":gray[{posting['deadline']} (passed)]"
    elif days <= DEADLINE_WARNING_DAYS:
        text = f":red-background[**{posting['deadline']} ({days} days left)**]"
    else:
        text = posting["deadline"]

    if posting["deadline_flag"]:
        text = f"{text} :orange[({posting['deadline_flag']})]"
    return text


# Shown as a word, because it is only a rough estimate.
# A high ease_of_entry means Low competition.
def competition_text(posting):
    if posting["ease_of_entry"] is None:
        return "-"
    if posting["ease_of_entry"] >= LOW_COMPETITION_FROM:
        return "Low"
    if posting["ease_of_entry"] >= MEDIUM_COMPETITION_FROM:
        return "Medium"
    return "High"


def number_text(number):
    return "-" if number is None else str(number)


def usage_text(usage):
    return (
        f"Tokens: {usage['input']:,} in, {usage['output']:,} out. "
        f"Web searches: {usage['searches']}. "
        f"Estimated cost: {usage['cost']:.4f} US dollars."
    )


# The reasons are stored with one on each line
def show_reasons(reasons):
    for reason in (reasons or "").splitlines():
        st.write("-", reason)


# Highest score first, postings without a score last
def score_order(posting):
    if posting["score"] is None:
        return 1
    return -posting["score"]


# Closest deadline first, then passed deadlines, then postings without one
def deadline_order(posting):
    days = days_left(posting)
    if days is None:
        return (2, 0)
    if days < 0:
        return (1, -days)
    return (0, days)


# Streamlit runs this whole file again after every click. st.session_state
# is its memory between runs, and "open_id" is the posting that is open.
def open_posting(posting_id):
    st.session_state["open_id"] = posting_id
    st.session_state["confirm_draft"] = False
    st.rerun()


# ---------- Scoring ----------

# Scores the given postings and remembers what to tell about it afterwards
def run_scoring(postings):
    usage = new_usage()
    errors = []
    bar = st.progress(0.0)

    for number, posting in enumerate(postings):
        bar.progress(number / len(postings), text=f"Scoring {number + 1} of {len(postings)}...")
        try:
            result = score_posting(posting, usage)
            save_ai_result(posting["id"], result)
        except ScoringError as error:
            errors.append(f"{posting['company'] or 'New posting'} was not scored. {error}")

    st.session_state["last_run"] = {
        "scored": len(postings) - len(errors),
        "errors": errors,
        "usage": usage,
    }


# Shown once, right after a run
def show_last_run():
    run = st.session_state.pop("last_run", None)
    if run is None:
        return
    st.info(f"Postings scored: {run['scored']}. {usage_text(run['usage'])}")
    for error in run["errors"]:
        st.error(error)


# ---------- Finding new internships ----------

def show_inbox_button():
    if st.button("Find new internships", type="primary"):
        progress = st.empty()
        st.session_state["inbox_summary"] = find_new_internships(progress.info)
        st.rerun()
    st.caption(
        f"Saves at most {MAX_NEW_POSTINGS_PER_RUN} new postings and "
        f"costs at most about {MAX_COST_PER_RUN:.2f} US dollars. Takes a few minutes."
    )


# Stays on the page until it is closed or a new run is made
def show_inbox_summary():
    summary = st.session_state.get("inbox_summary")
    if summary is None:
        return

    with st.container(border=True):
        st.subheader("Last search")
        st.write(
            f"Found {summary['found']} links. "
            f"Already saved: {summary['already_saved']}. "
            f"Skipped in an earlier run: {summary['skipped_before']}. "
            f"Left for the next run: {summary['not_opened']}."
        )
        st.write(f"**Saved: {len(summary['saved'])}**")
        for name, link, marks in summary["saved"]:
            st.write("-", name, f":orange[({marks})]" if marks else "", link)
        st.write(f"**Skipped: {len(summary['skipped'])}**")
        for name, link, reason in summary["skipped"]:
            st.write("-", name, f"({reason})", link)
        for problem in summary["problems"]:
            st.warning(problem)
        st.caption(usage_text(summary["usage"]))
        if st.button("Close"):
            st.session_state["inbox_summary"] = None
            st.rerun()


def show_skipped_links():
    skipped = get_skipped_links()
    if not skipped:
        st.info("No skipped links.")
        return

    st.write("The search doesn't open these again. Clear the list to give them a new chance.")
    if st.button(f"Clear all {len(skipped)} skipped links"):
        clear_skipped_links()
        st.rerun()
    for row in skipped:
        st.write("-", row["title"], f"({row['reason']})", row["date_skipped"], row["link"])


# ---------- List view ----------

def show_list(sort_by, status_filter):
    show_inbox_button()
    show_inbox_summary()

    postings = get_all_postings()
    if not postings:
        st.info("No postings yet. Find new ones, or add one in the next tab.")
        return

    # Without a complete text there is nothing fair to score
    can_score = [
        p for p in postings
        if p["text"].strip() != "" and TEXT_INCOMPLETE not in p["marks"]
    ]
    if can_score and st.button(f"Rescore all {len(can_score)} postings"):
        run_scoring(can_score)
        st.rerun()

    if status_filter != "All":
        postings = [p for p in postings if p["status"] == status_filter]
    if not postings:
        st.info("No postings with this status.")
        return

    if sort_by == "Score":
        postings.sort(key=score_order)
    else:
        postings.sort(key=deadline_order)

    widths = [1, 1, 1, 1.5, 3, 4, 3, 2]
    titles = ["Total", "Interest", "Skill", "Competition", "Company", "Role", "Deadline", "Status"]
    for column, title in zip(st.columns(widths), titles):
        column.write(f"**{title}**")

    for posting in postings:
        total, interest, skill, competition, company, role, deadline, status = st.columns(widths)
        total.write(f"**{number_text(posting['score'])}**")
        interest.write(number_text(posting["interest_fit"]))
        skill.write(number_text(posting["skill_fit"]))
        competition.write(competition_text(posting))
        if company.button(posting["company"] or "(no company)", key=f"open_{posting['id']}"):
            open_posting(posting["id"])
        role.write(posting["role"] or "-")
        for mark in posting["marks"].splitlines():
            role.write(f":orange[{mark}]")
        deadline.write(deadline_text(posting))
        status.write(posting["status"])


# ---------- Add a posting ----------

def show_add_form():
    with st.form("add"):
        text = st.text_area("Paste the posting text. The AI fills in the rest.", height=300)
        submitted = st.form_submit_button("Add and score")

    if submitted:
        if text.strip() == "":
            st.warning("Paste the posting text first.")
        else:
            # Saved before scoring, so the text is safe even if the AI fails
            new_id = add_posting(text=text)
            run_scoring([get_posting(new_id)])
            open_posting(new_id)


# ---------- Detail view ----------

def show_scores(posting):
    st.subheader("Scores")

    if posting["text"].strip() == "":
        st.write("Paste the posting text under Details and save. Then you can score it.")
        return

    button_text = "Score it" if posting["score"] is None else "Rescore"
    if st.button(button_text):
        run_scoring([posting])
        st.rerun()

    if posting["score"] is None:
        st.write("Not scored yet.")
        return

    total, interest, skill, competition = st.columns(4)
    total.metric("Total", f"{posting['score']}/100")
    interest.metric("Interest fit", posting["interest_fit"])
    skill.metric("Skill fit", posting["skill_fit"])
    competition.metric("Competition (rough estimate)", competition_text(posting))

    if posting["ease_of_entry"] is None:
        st.caption("This is an older score without competition. Rescore to update it.")
    else:
        st.caption(
            f"Total = {WEIGHTS['interest_fit']:.0%} interest fit "
            f"+ {WEIGHTS['skill_fit']:.0%} skill fit "
            f"+ {WEIGHTS['ease_of_entry']:.0%} ease of entry "
            f"({posting['ease_of_entry']}/100, where 100 means very little competition)"
        )

    # Imported from V1 and never rescored
    if not posting["skill_reasons"]:
        st.write("**Reasons**")
        show_reasons(posting["reasons"])
        st.write("**Concerns**")
        show_reasons(posting["concerns"])
        return

    interest, skill, competition = st.columns(3)
    with interest:
        st.write("**Why this interest fit**")
        show_reasons(posting["interest_reasons"])
    with skill:
        st.write("**Why this skill fit**")
        show_reasons(posting["skill_reasons"])
    with competition:
        st.write("**Why this competition (rough estimate)**")
        show_reasons(posting["competition_reasons"])


# The deadline with the sentence it came from
def show_deadline(posting):
    st.write("Deadline:", deadline_text(posting))
    if posting["deadline_sentence"]:
        st.caption(f"From the posting: \"{posting['deadline_sentence']}\"")
    if posting["deadline_flag"] == "year assumed":
        st.warning("The posting gives no year, so the next upcoming date was used.")
    if posting["deadline_flag"] == "check this":
        st.warning("The deadline could not be confirmed from the posting text. Check it yourself.")


def show_details(posting):
    st.subheader("Details")

    # Nothing in a form is saved until its button is pressed
    with st.form("details"):
        status = st.selectbox("Status", STATUSES, index=STATUSES.index(posting["status"]))
        notes = st.text_area("Notes", value=posting["notes"] or "", height=120)
        company = st.text_input("Company", value=posting["company"] or "")
        role = st.text_input("Role", value=posting["role"] or "")
        city = st.text_input("City", value=posting["city"] or "")
        link = st.text_input("Link", value=posting["link"] or "")
        application_start = st.text_input(
            "Applications open", value=posting["application_start"] or ""
        )
        deadline = st.date_input("Deadline", value=posting["deadline"])
        deadline_is_correct = False
        if posting["deadline_flag"]:
            deadline_is_correct = st.checkbox("I have checked that this deadline is correct")
        work_period = st.text_input("Work period", value=posting["work_period"] or "")
        marks = posting["marks"].splitlines()
        if marks:
            marks = st.multiselect("Things to check (remove when done)", marks, default=marks)
        text = st.text_area("Full posting", value=posting["text"], height=400)
        submitted = st.form_submit_button("Save changes")

    if submitted:
        if text != posting["text"]:
            # New text was pasted in, so the marks about the text are done
            marks = [mark for mark in marks if mark not in (TEXT_MISSING, TEXT_INCOMPLETE)]

        if text.strip() == "" and posting["text"] != "":
            st.warning("The posting text can't be empty. Nothing was saved.")
        else:
            save_my_changes(
                posting["id"],
                deadline_is_correct,
                status=status,
                notes=notes,
                company=company.strip(),
                role=role.strip(),
                city=city.strip(),
                link=link.strip(),
                application_start=application_start.strip(),
                deadline=deadline.isoformat() if deadline else None,
                work_period=work_period.strip(),
                text=text,
                marks="\n".join(marks),
            )
            st.toast("Saved")
            st.rerun()


def create_draft(posting, motivation):
    with st.spinner("Writing..."):
        draft = write_draft(posting["text"], motivation)

    if draft.strip() == "":
        st.error("The AI returned an empty draft, so nothing was changed. Try again.")
    else:
        update_posting(posting["id"], draft=draft)
        st.rerun()


def show_draft(posting):
    st.subheader("Application draft")
    if posting["text"].strip() == "":
        st.write("A draft needs the posting text.")
        return
    motivation = st.text_area("Why do you want this job?", height=120)

    if st.button("Write a draft"):
        if motivation.strip() == "":
            st.warning("Write a few sentences about your motivation first.")
        elif posting["draft"]:
            st.session_state["confirm_draft"] = True
        else:
            create_draft(posting, motivation)

    if st.session_state["confirm_draft"]:
        st.warning("This posting already has a draft. Replace it with a new one?")
        yes, no = st.columns(2)
        if yes.button("Yes, replace it"):
            st.session_state["confirm_draft"] = False
            create_draft(posting, motivation)
        if no.button("No, keep the old one"):
            st.session_state["confirm_draft"] = False
            st.rerun()

    if posting["draft"]:
        edited = st.text_area("Your draft", value=posting["draft"], height=400)
        if st.button("Save draft"):
            if edited.strip() == "":
                st.warning("The draft is empty. Nothing was saved.")
            else:
                update_posting(posting["id"], draft=edited)
                st.toast("Draft saved")
                st.rerun()


def show_posting(posting):
    if st.button("Back to list"):
        open_posting(None)

    st.header(posting["company"] or "(no company)")
    st.write(posting["role"] or "No role", "|", posting["city"] or "No city")
    for mark in posting["marks"].splitlines():
        st.warning(mark)
    show_deadline(posting)
    st.write("Applications open:", posting["application_start"] or "-")
    st.write("Work period:", posting["work_period"] or "-")
    st.write("Found:", posting["date_found"])
    if posting["link"] and posting["link"].startswith(("http://", "https://")):
        st.link_button("Open the original posting", posting["link"])

    show_scores(posting)
    show_details(posting)
    show_draft(posting)


# ---------- The page itself ----------

st.set_page_config(page_title="Internship Hunter", layout="wide")
create_table()
st.session_state.setdefault("open_id", None)
st.session_state.setdefault("confirm_draft", False)

st.title("Internship Hunter")
show_last_run()

# Kept in the sidebar so the choices are remembered while a posting is open
sort_by = st.sidebar.selectbox("Sort by", ["Score", "Deadline"])
status_filter = st.sidebar.selectbox("Show status", ["All"] + STATUSES)

if st.session_state["open_id"] is None:
    list_tab, add_tab, skipped_tab = st.tabs(["My postings", "Add a posting", "Skipped links"])
    with list_tab:
        show_list(sort_by, status_filter)
    with add_tab:
        show_add_form()
    with skipped_tab:
        show_skipped_links()
else:
    show_posting(get_posting(st.session_state["open_id"]))
