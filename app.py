"""
app.py
Job Fit Agent — Streamlit UI
Run with: streamlit run app.py
"""

import streamlit as st
from dotenv import load_dotenv

load_dotenv()  # must run BEFORE importing our own modules, since they read env vars at import time

from cv_parser import extract_text_from_pdf
from ai_analyzer import analyze_fit
from company_search import get_company_insight, build_people_search_links

st.set_page_config(page_title="Job Fit Agent", page_icon="🎯", layout="centered")

st.title("🎯 Job Fit Agent")
st.caption("Upload your CV, paste a job description, and get an honest fit analysis — free.")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("How it works")
    st.markdown(
        """
        1. Upload your CV (PDF)
        2. Paste the job description
        3. (Optional) Enter the company name for extra insight
        4. Click **Analyze**
        """
    )
    st.divider()
    st.caption("Powered by Gemini 1.5 Flash (free tier). No data is stored anywhere.")

# ---------------- Inputs ----------------
col1, col2 = st.columns(2)

with col1:
    cv_file = st.file_uploader("Upload your CV (PDF)", type=["pdf"])

with col2:
    company_name = st.text_input("Company name (optional, for insight + contact links)")

jd_text = st.text_area("Paste the Job Description here", height=250, placeholder="Paste the full job posting text...")

role_title = st.text_input("Role title (for search links)", placeholder="e.g. Backend Developer")

analyze_clicked = st.button("🚀 Analyze", type="primary", use_container_width=True)

# ---------------- Run analysis ----------------
if analyze_clicked:
    if not cv_file:
        st.error("Please upload your CV as a PDF.")
        st.stop()
    if not jd_text.strip():
        st.error("Please paste the job description.")
        st.stop()

    with st.spinner("Reading your CV..."):
        try:
            cv_text = extract_text_from_pdf(cv_file)
        except ValueError as e:
            st.error(str(e))
            st.stop()

    with st.spinner("Analyzing fit with AI..."):
        try:
            result = analyze_fit(cv_text, jd_text)
        except RuntimeError as e:
            st.error(str(e))
            st.stop()

    # ---------------- Results ----------------
    st.success("Analysis complete!")

    match_pct = result.get("match_percentage", 0)
    st.subheader(f"Match Score: {match_pct}%")
    st.progress(min(max(match_pct, 0), 100) / 100)

    st.markdown(f"**Suggested level:** {result.get('suggested_role_level', 'N/A')}")
    st.markdown(f"**Verdict:** {result.get('summary', '')}")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**✅ Matched skills**")
        matched = result.get("matched_skills", [])
        st.write(", ".join(matched) if matched else "None found")

    with col_b:
        st.markdown("**🔴 Missing skills**")
        missing = result.get("missing_skills", [])
        st.write(", ".join(missing) if missing else "None — great fit!")

    st.divider()
    st.markdown("**✉️ Suggested outreach message**")
    st.info(result.get("outreach_message", ""))

    # ---------------- Company insight + contact links ----------------
    if company_name.strip():
        st.divider()
        st.subheader(f"🏢 About {company_name}")
        with st.spinner("Fetching company insight..."):
            insight = get_company_insight(company_name)
        st.write(insight)

        st.subheader("👥 Find people to reach out to")
        st.caption("These are search links — no scraping, no fake emails. You do the reaching out yourself.")
        links = build_people_search_links(company_name, role_title or "")
        for label, url in links.items():
            st.markdown(f"- [{label}]({url})")