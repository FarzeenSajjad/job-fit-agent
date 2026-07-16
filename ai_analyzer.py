"""
ai_analyzer.py
Sends CV text + Job Description to Gemini and gets back a structured fit analysis.
"""

import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

MODEL_NAME = "gemini-flash-latest"  # auto-updating alias to Google's current default Flash model

ANALYSIS_PROMPT_TEMPLATE = """You are a strict, honest career advisor AI. Compare the CANDIDATE CV below
against the JOB DESCRIPTION below. Be realistic, not flattering.

Return ONLY valid JSON (no markdown, no code fences, no extra text) with EXACTLY these keys:

{{
  "match_percentage": <integer 0-100>,
  "matched_skills": [<list of skills/keywords from the CV that match the JD>],
  "missing_skills": [<list of important skills/keywords the JD wants but the CV lacks>],
  "summary": "<2-3 sentence honest verdict on whether this candidate should apply>",
  "suggested_role_level": "<e.g. Intern / Junior / Mid / Senior — based on CV experience vs JD requirements>",
  "outreach_message": "<a short, polite 3-sentence message the candidate could send to someone at the company asking for advice/referral, NOT begging for a job>"
}}

CANDIDATE CV:
{cv_text}

JOB DESCRIPTION:
{jd_text}
"""


def _clean_json_response(raw_text: str) -> dict:
    """Gemini sometimes wraps JSON in ```json fences — strip those before parsing."""
    cleaned = re.sub(r"^```json|^```|```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)


def analyze_fit(cv_text: str, jd_text: str) -> dict:
    """
    Calls Gemini to compare CV vs JD.
    Returns a dict matching the schema in ANALYSIS_PROMPT_TEMPLATE.
    Raises RuntimeError with a friendly message on failure.
    """
    # Reload .env and re-read the key fresh every call — avoids stale values from
    # Streamlit's hot-reload not re-running module-level code on save.
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "your_gemini_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing or still set to the placeholder. Open your .env file, "
            "make sure it says GEMINI_API_KEY=<your real key> with no quotes/spaces, save it, "
            "then fully stop Streamlit (Ctrl+C in the terminal) and run 'streamlit run app.py' again. "
            "Get a free key at https://aistudio.google.com/app/apikey"
        )

    genai.configure(api_key=api_key)

    prompt = ANALYSIS_PROMPT_TEMPLATE.format(cv_text=cv_text[:12000], jd_text=jd_text[:6000])
    # (truncated to stay well within free-tier token limits)

    model = genai.GenerativeModel(MODEL_NAME)

    try:
        response = model.generate_content(
            prompt,
            generation_config={"temperature": 0.3, "max_output_tokens": 4096},
        )
    except Exception as e:
        raise RuntimeError(f"Gemini API call failed: {e}")

    if not response.text:
        raise RuntimeError("Gemini returned an empty response. Try again.")

    finish_reason = response.candidates[0].finish_reason if response.candidates else None
    if str(finish_reason) not in ("1", "STOP", "FinishReason.STOP"):
        raise RuntimeError(
            f"Gemini's response was cut off before finishing (reason: {finish_reason}). "
            "Try again, or shorten the CV/job description text."
        )

    try:
        return _clean_json_response(response.text)
    except json.JSONDecodeError:
        raise RuntimeError(
            "Could not parse Gemini's response as JSON. Raw response:\n\n" + response.text
        )