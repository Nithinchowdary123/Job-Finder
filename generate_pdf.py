from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER

OUTPUT = "/Users/sreenithinsaimarupudi/Desktop/JobFinder_Presentation.pdf"

doc = SimpleDocTemplate(OUTPUT, pagesize=letter,
    leftMargin=0.8*inch, rightMargin=0.8*inch,
    topMargin=0.8*inch, bottomMargin=0.8*inch)

styles = getSampleStyleSheet()

title_style = ParagraphStyle("title", fontSize=22, fontName="Helvetica-Bold",
    textColor=colors.HexColor("#7c6bff"), spaceAfter=4, alignment=TA_CENTER)
subtitle_style = ParagraphStyle("subtitle", fontSize=11, fontName="Helvetica",
    textColor=colors.HexColor("#666680"), spaceAfter=20, alignment=TA_CENTER)
section_style = ParagraphStyle("section", fontSize=14, fontName="Helvetica-Bold",
    textColor=colors.HexColor("#7c6bff"), spaceBefore=18, spaceAfter=8)
q_style = ParagraphStyle("q", fontSize=11, fontName="Helvetica-Bold",
    textColor=colors.HexColor("#1a1a2e"), spaceBefore=12, spaceAfter=4)
a_style = ParagraphStyle("a", fontSize=10, fontName="Helvetica",
    textColor=colors.HexColor("#333350"), spaceAfter=6, leading=15)
table_header = ParagraphStyle("th", fontSize=10, fontName="Helvetica-Bold",
    textColor=colors.white)
table_cell = ParagraphStyle("td", fontSize=9, fontName="Helvetica",
    textColor=colors.HexColor("#1a1a2e"), leading=13)

story = []

# ── Title ──────────────────────────────────────────────────────────────────
story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("Job Finder — AI-Powered Salesforce Job Bot", title_style))
story.append(Paragraph("Built by Sree Nithin M  |  Fulshear, Texas  |  F1-OPT", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#7c6bff")))
story.append(Spacer(1, 0.15*inch))

# ── Files & Languages ─────────────────────────────────────────────────────
story.append(Paragraph("Files Created & Languages Used", section_style))

files_data = [
    ["File", "Language", "Role"],
    ["app.py", "Python + HTML/CSS/JS", "Flask server, full UI (single file), all API routes"],
    ["config.py", "Python", "All constants — API keys, paths, search terms, filters"],
    ["searcher.py", "Python", "Job scraping via jobspy2, per-mode isolated state, threading"],
    ["scorer.py", "Python", "Claude Haiku AI scoring — batches of 10 jobs per API call"],
    ["tracker.py", "Python", "SQLite CRUD + Excel sync for applied jobs"],
    ["resume_loader.py", "Python", "Loads PDFs/DOCXs from Desktop folders, caches in memory"],
    ["requirements.txt", "Text", "All Python dependencies"],
    ["run.sh", "Bash", "App startup script"],
    [".env", "Config", "Stores ANTHROPIC_API_KEY securely"],
]

col_widths = [1.3*inch, 1.6*inch, 4.1*inch]
table = Table(files_data, colWidths=col_widths)
table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#7c6bff")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,0), 10),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,1), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f4f3ff"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#c0b8ff")),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 6),
    ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ("LEFTPADDING", (0,0), (-1,-1), 8),
]))
story.append(table)
story.append(Spacer(1, 0.1*inch))

# Languages summary
story.append(Paragraph("Languages Summary", section_style))
lang_data = [
    ["Language", "Used For"],
    ["Python", "Backend server, scraping, AI scoring, database, file I/O"],
    ["JavaScript (Vanilla)", "All frontend logic — search, filters, modals, live updates"],
    ["HTML + CSS", "Single-file UI — layout, dark/light theme, badges, animations"],
    ["SQL (SQLite)", "Storing and querying applied jobs"],
    ["Bash", "App startup script (run.sh)"],
]
lang_table = Table(lang_data, colWidths=[2*inch, 5*inch])
lang_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#7c6bff")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,0), 10),
    ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE", (0,1), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f4f3ff"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#c0b8ff")),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 6),
    ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ("LEFTPADDING", (0,0), (-1,-1), 8),
]))
story.append(lang_table)

# ── Q&A ───────────────────────────────────────────────────────────────────
story.append(Paragraph("Top 10 Questions & Answers", section_style))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#c0b8ff")))

qas = [
    (
        "Q1. What is this application and what problem does it solve?",
        "Job Finder is an AI-powered web app that automates Salesforce job searching. Instead of manually browsing LinkedIn, Indeed, Glassdoor, and ZipRecruiter every day, it scrapes all four platforms simultaneously with one click, scores every job against your resume using Claude AI, and tracks which jobs you've applied to — saving hours of manual work daily."
    ),
    (
        "Q2. How does the AI scoring work?",
        "The app uses Claude Haiku (Anthropic's fastest AI model) to read each job description and compare it against your resume text. It scores the match from 0–100 based on skills, experience level, and role fit. Jobs are batched in groups of 10 per API call to keep costs low. The score helps you prioritize — apply to 80+ scores first."
    ),
    (
        "Q3. What is FT mode vs Contract mode?",
        "FT mode uses your 4-year resumes from ~/Desktop/4 and targets mid-level full-time roles (2–5 years experience). Contract mode uses your 7-year resumes from ~/Desktop/ 7 and targets senior/lead contract roles (5–8 years experience). Each mode has completely isolated search state, results, and applied jobs tracking — they never mix."
    ),
    (
        "Q4. Can you run both modes at the same time?",
        "Yes. Open two browser tabs (or Chrome + Safari) both pointing to localhost:8081. Set one to FT and one to Contract. Because each mode has its own server-side state (separate job lists, logs, progress tracking), they run fully in parallel without any interference."
    ),
    (
        "Q5. How does the resume auto-selection work?",
        "The app loads all PDF and DOCX resume files from the active mode's folder. For each job, it picks the best-matching resume based on keywords in the filename — e.g. a file with 'admin' in the name scores higher for Administrator roles, 'dev' for Developer roles, 'agentforce' for Agentforce roles. The best match is shown in the Resume column."
    ),
    (
        "Q6. How is applied job tracking implemented?",
        "When you click View on a job, a modal asks 'Did you apply?' Clicking Yes saves the job to a local SQLite database and also writes it to an Excel file on your Desktop. The Applied Today tab shows today's applications, and the Applied Jobs tab shows all-time. Both tabs are filtered by the active mode (FT or Contract) so they never mix."
    ),
    (
        "Q7. What is the Add Job by URL feature?",
        "You can paste any job posting URL into the URL bar above the results tabs and click Add Job. The app fetches the page, strips the HTML, and sends the text to Claude Haiku to extract the job title, company, location, job type, and description. The job is then scored against your resumes and pinned at the top of results with a 📌 marker."
    ),
    (
        "Q8. Why are only US jobs shown?",
        "After scraping, each job's location is checked against all 50 US state abbreviations and 'United States' patterns. Any job with a location from India, Canada, UK, Australia, or other countries is dropped before scoring. Jobs with no location (fully remote, unspecified) are kept since they're typically US-based remote roles."
    ),
    (
        "Q9. What technologies and tools were used to build this?",
        "Backend: Python with Flask (web server), jobspy2 (scraping), Anthropic SDK (AI scoring), SQLite (database), pandas (data processing), PyMuPDF + python-docx (resume reading), openpyxl (Excel export), requests (URL fetching). Frontend: Vanilla JavaScript, HTML5, CSS3 — all embedded in a single Python file. No React, no Node.js, no cloud services."
    ),
    (
        "Q10. How do you make sure job results don't mix between modes?",
        "Each mode (FT and Contract) has its own completely separate state dictionary on the server with its own lock, job list, logs, and progress tracking. When you switch modes in the browser, the previous mode's results are cleared immediately on both the frontend and server. The /progress, /results, and /reset API endpoints all require a resume_set parameter so each browser tab only ever reads and writes its own mode's data."
    ),
]

for i, (q, a) in enumerate(qas):
    story.append(Paragraph(q, q_style))
    story.append(Paragraph(a, a_style))
    if i < len(qas) - 1:
        story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#e0dcff")))

story.append(Spacer(1, 0.3*inch))
story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#7c6bff")))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Built with Python · Claude AI · Flask · jobspy2  |  Sree Nithin M", subtitle_style))

doc.build(story)
print(f"PDF saved to: {OUTPUT}")
