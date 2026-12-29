from datetime import date
import streamlit as st
from config import DEADLINE_WARNING_DAYS, STATUSES
from database import (
    add_posting,
    create_table,
    get_all_postings,
    get_posting,
    update_posting,
)
from drafting import write_draft
from scoring import score_posting


# ---------- Small helpers ----------

# Days until the deadline. Negative if it has passed, None if there isn't one.
def days_left(posting):
    if not posting["deadline"]:
        return None
    return (date.fromisoformat(posting["deadline"]) - date.today()).days


def deadline_text(posting):
    days = days_left(posting)
    if days is None:
        return "No deadline"
    if days < 0:
        return f":gray[{posting['deadline']} (passed)]"
    if days <= DEADLINE_WARNING_DAYS:
        return f":red-background[**{posting['deadline']} ({days} days left)**]"
    return posting["deadline"]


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


# ---------- List view ----------

def show_list(sort_by, status_filter):
    postings = get_all_postings()
    if not postings:
        st.info("No postings yet. Run import_postings.py or add one in the other tab.")
        return

    if status_filter != "All":
        postings = [p for p in postings if p["status"] == status_filter]
    if not postings:
        st.info("No postings with this status.")
        return

    if sort_by == "Score":
        postings.sort(key=score_order)
    else:
        postings.sort(key=deadline_order)

    widths = [1, 3, 4, 3, 2]
    titles = ["Score", "Company", "Role", "Deadline", "Status"]
    for column, title in zip(st.columns(widths), titles):
        column.write(f"**{title}**")

    for posting in postings:
        score, company, role, deadline, status = st.columns(widths)
        score.write("-" if posting["score"] is None else str(posting["score"]))
        if company.button(posting["company"] or "(no company)", key=f"open_{posting['id']}"):
            open_posting(posting["id"])
        role.write(posting["role"] or "-")
        deadline.write(deadline_text(posting))
        status.write(posting["status"])


# ---------- Add a posting ----------

def show_add_form():
    with st.form("add"):
        text = st.text_area("Posting text (required)", height=250)
        company = st.text_input("Company")
        role = st.text_input("Role")
        city = st.text_input("City")
        link = st.text_input("Link")
        deadline = st.date_input("Deadline", value=None)
        submitted = st.form_submit_button("Add posting")

    if submitted:
        if text.strip() == "":
            st.warning("Paste the posting text first.")
        else:
            new_id = add_posting(
                text=text,
                company=company.strip(),
                role=role.strip(),
                city=city.strip(),
                link=link.strip(),
                deadline=deadline.isoformat() if deadline else None,
            )
            open_posting(new_id)


# ---------- Detail view ----------

def show_scores(posting):
    st.subheader("Scores")

    if posting["score"] is None:
        st.write("Not scored yet.")
        if st.button("Score it"):
            with st.spinner("Scoring..."):
                result = score_posting(posting["text"])
            update_posting(
                posting["id"],
                score=result["score"],
                skill_fit=result["skill_fit"],
                interest_fit=result["interest_fit"],
                reasons="\n".join(result["reasons"]),
                concerns="\n".join(result["concerns"]),
            )
            st.rerun()
        return

    total, skill, interest = st.columns(3)
    total.metric("Score", f"{posting['score']}/100")
    skill.metric("Skill fit", posting["skill_fit"])
    interest.metric("Interest fit", posting["interest_fit"])

    st.write("**Reasons**")
    for reason in (posting["reasons"] or "").splitlines():
        st.write("-", reason)

    st.write("**Concerns**")
    for concern in (posting["concerns"] or "").splitlines():
        st.write("-", concern)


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
        deadline = st.date_input("Deadline", value=posting["deadline"])
        text = st.text_area("Full posting", value=posting["text"], height=400)
        submitted = st.form_submit_button("Save changes")

    if submitted:
        if text.strip() == "":
            st.warning("The posting text can't be empty. Nothing was saved.")
        else:
            update_posting(
                posting["id"],
                status=status,
                notes=notes,
                company=company.strip(),
                role=role.strip(),
                city=city.strip(),
                link=link.strip(),
                deadline=deadline.isoformat() if deadline else None,
                text=text,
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
    st.write("Deadline:", deadline_text(posting))
    st.write("Found:", posting["date_found"])
    if posting["link"] and posting["link"].startswith(("http://", "https://")):
        st.link_button("Open the original posting", posting["link"])

    show_scores(posting)
    show_details(posting)
    show_draft(posting)


# ---------- The page itself ----------

create_table()
st.session_state.setdefault("open_id", None)
st.session_state.setdefault("confirm_draft", False)

st.title("Internship Hunter")

# Kept in the sidebar so the choices are remembered while a posting is open
sort_by = st.sidebar.selectbox("Sort by", ["Score", "Deadline"])
status_filter = st.sidebar.selectbox("Show status", ["All"] + STATUSES)

if st.session_state["open_id"] is None:
    list_tab, add_tab = st.tabs(["My postings", "Add a posting"])
    with list_tab:
        show_list(sort_by, status_filter)
    with add_tab:
        show_add_form()
else:
    show_posting(get_posting(st.session_state["open_id"]))
