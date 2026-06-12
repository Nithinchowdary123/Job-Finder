from __future__ import annotations
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# ========== API ==========
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ========== PATHS ==========
RESUME_FOLDER_4YR = os.path.expanduser("~/Desktop/4")
RESUME_FOLDER_7YR = os.path.expanduser("~/Desktop/ 7")
RESUME_FOLDER     = RESUME_FOLDER_4YR   # default alias — do not remove
DB_PATH           = os.path.join(os.path.dirname(__file__), "job_finder.db")
TRACKER_EXCEL     = os.path.expanduser("~/Desktop/Job_Finder_Applied_Tracker.xlsx")

# ========== CANDIDATE PROFILES ==========
CANDIDATE_4YR = (
    "Sree Nithin M | Fulshear, Texas | F1-OPT | Work authorized: Yes | "
    "Needs sponsorship: No | 4+ years Salesforce experience"
)
CANDIDATE_7YR = (
    "Sree Nithin M | Fulshear, Texas | F1-OPT | Work authorized: Yes | "
    "Needs sponsorship: No | 7+ years Salesforce experience"
)

# ========== SEARCH ==========
SEARCH_HOURS        = 24
RESULTS_PER_ROLE    = 30
LOCATION            = "United States"

# Broader search terms — each matches multiple related titles
SEARCH_TERMS = [
    "Salesforce Developer",
    "Salesforce Administrator",
    "Salesforce Marketing Cloud",
    "Agentforce Developer",
    "Salesforce Business Analyst",
    "Salesforce Consultant",
    "Salesforce Product Owner",
    "Salesforce QA Engineer",
    "Salesforce Engineer",
    "Salesforce Service Cloud",
    "Salesforce Platform",
]

# All target role titles (for display + filtering reference)
TARGET_ROLES = [
    "Salesforce Developer",
    "Salesforce Service Cloud Developer",
    "Salesforce Administrator",
    "Salesforce Adoption Administrator",
    "Senior Salesforce Developer",
    "Senior Salesforce Administrator",
    "Salesforce Marketing Cloud Administrator",
    "Salesforce Marketing Cloud Developer",
    "Salesforce Product Owner",
    "Salesforce Business Analyst",
    "Salesforce Engineer",
    "Salesforce Lightning Developer",
    "Salesforce Consultant",
    "Agentforce Developer",
    "Salesforce Platform Administrator",
    "Salesforce QA",
    "Salesforce Service Cloud Administrator",
]

REGULAR_PLATFORMS = ["linkedin", "indeed", "glassdoor", "zip_recruiter"]
# Google Jobs scraping is broken in jobspy2 — "extended" mode adds zip_recruiter on top of regular
EXTENDED_PLATFORMS = ["linkedin", "indeed", "glassdoor", "zip_recruiter"]

PORT = 8081

# Job must contain at least one of these keywords in title to be kept
SALESFORCE_TITLE_KEYWORDS = {
    "salesforce", "sfdc", "agentforce", "mulesoft", "pardot",
    "service cloud", "marketing cloud", "sales cloud", "experience cloud",
    "data cloud", "vlocity", "omnistudio",
}

# FT mode (4yr): exclude senior/lead and above
TITLE_EXCLUDE_FT = {"senior", "lead", "architect", "director", "vp ", "vice president", "principal", "manager"}
# Contract mode (7yr): allow senior/lead, only exclude director and above
TITLE_EXCLUDE_CONTRACT = {"architect", "director", "vp ", "vice president", "principal", "manager"}
