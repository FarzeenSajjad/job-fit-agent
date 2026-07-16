"""
company_search.py
Optional module:
1) Gets a 1-2 line "what's going on at this company" insight using Tavily web search (free tier).
2) Builds safe, ToS-friendly search links to find people at the company (no scraping, no fake emails).
"""

import os
import requests
from urllib.parse import quote_plus

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_URL = "https://api.tavily.com/search"


def get_company_insight(company_name: str) -> str:
    """
    Returns a short string with recent news/context about the company.
    Returns a friendly message if Tavily isn't configured or the call fails.
    """
    if not TAVILY_API_KEY:
        return "Company insight is off (no TAVILY_API_KEY set). This step is optional."

    try:
        resp = requests.post(
            TAVILY_URL,
            json={
                "api_key": TAVILY_API_KEY,
                "query": f"{company_name} company recent news hiring growth",
                "max_results": 3,
                "search_depth": "basic",
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if not results:
            return f"No recent news found for {company_name}."

        snippets = [r.get("content", "")[:200] for r in results[:2]]
        return " | ".join(s for s in snippets if s)

    except Exception as e:
        return f"Could not fetch company insight ({e})."


def build_people_search_links(company_name: str, role_title: str) -> dict:
    """
    Builds pre-filled search URLs to help the user manually find and connect with
    relevant people at the company. No scraping, no fake data — just smart search links.
    """
    company_q = quote_plus(company_name)
    role_q = quote_plus(role_title)

    linkedin_url = (
        f"https://www.linkedin.com/search/results/people/"
        f"?keywords={company_q}%20{role_q}"
    )
    google_recruiter_url = (
        f"https://www.google.com/search?q=site:linkedin.com/in+"
        f"{company_q}+recruiter+OR+%22talent+acquisition%22"
    )
    google_team_url = (
        f"https://www.google.com/search?q=site:linkedin.com/in+"
        f"{company_q}+{role_q}"
    )

    return {
        "LinkedIn people search (role at company)": linkedin_url,
        "Google: find recruiters at company": google_recruiter_url,
        "Google: find people in this exact role/team": google_team_url,
    }
