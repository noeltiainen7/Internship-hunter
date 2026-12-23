import csv
import os
import streamlit as st
from scoring import score_posting

st.title("Internship Hunter")

posting = st.text_area("Paste a job posting", height=250)

if st.button("Score it"):
    if posting.strip() == "":
        st.warning("Paste a posting first.")
    else:
        with st.spinner("Scoring..."):
            result = score_posting(posting)

        st.metric("Score", f"{result['score']}/100")
        st.write("Skill fit:", result["skill_fit"])
        st.write("Interest fit:", result["interest_fit"])

        st.subheader("Reasons")
        for reason in result["reasons"]:
            st.write("-", reason)

        st.subheader("Concerns")
        for concern in result["concerns"]:
            st.write("-", concern)

if os.path.exists("ranking.csv"):
    st.header("My ranking")
    with open("ranking.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    st.dataframe(rows)