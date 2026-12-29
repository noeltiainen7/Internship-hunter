import csv
import os
import streamlit as st
from scoring import score_posting
from drafting import write_draft

st.title("Internship Hunter")

posting = st.text_area("Paste a job posting", height=250)

if st.button("Score it"):
    if posting.strip() == "":
        st.warning("Paste a posting first.")
    else:
        with st.spinner("Scoring..."):
            st.session_state["result"] = score_posting(posting)
        st.session_state["posting"] = posting
        st.session_state["draft"] = ""

if "result" in st.session_state:
    result = st.session_state["result"]

    st.metric("Score", f"{result['score']}/100")
    st.write("Skill fit:", result["skill_fit"])
    st.write("Interest fit:", result["interest_fit"])

    st.subheader("Reasons")
    for reason in result["reasons"]:
        st.write("-", reason)

    st.subheader("Concerns")
    for concern in result["concerns"]:
        st.write("-", concern)

    st.header("Application draft")
    motivation = st.text_area("Why do you want this job?", height=120)

    if st.button("Write a draft"):
        if motivation.strip() == "":
            st.warning("Write a few sentences about your motivation first.")
        else:
            with st.spinner("Writing..."):
                st.session_state["draft"] = write_draft(st.session_state["posting"], motivation)

    if st.session_state["draft"] != "":
        st.text_area("Your draft", value=st.session_state["draft"], height=400)

if os.path.exists("ranking.csv"):
    st.header("My ranking")
    with open("ranking.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    st.dataframe(rows)