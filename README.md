# Job Finder — AI-Powered Salesforce Job Bot

Automatically searches LinkedIn, Indeed, and ZipRecruiter for Salesforce jobs, scores every listing against your resume using Claude AI, and tracks which jobs you've applied to — all in one web app.

---

## What It Does

- **One-click search** across LinkedIn, Indeed, and ZipRecruiter simultaneously
- **AI scoring** — Claude Haiku reads each job description and scores how well it matches your resume (0–100)
- **Two modes** — FT mode (full-time, 2–5 yrs experience) and Contract mode (contract, 5–8 yrs experience)
- **US jobs only** — automatically drops international listings
- **Applied jobs tracker** — marks jobs you've applied to, saves to SQLite + Excel
- **Add any job by URL** — paste a job link and the AI extracts and scores it instantly

---

## Requirements

- **Python 3.10 or higher** — [Download Python](https://www.python.org/downloads/)
- **An Anthropic API key** — [Get one free at console.anthropic.com](https://console.anthropic.com/)
- **Your resumes** as PDF or DOCX files

---

## Setup (Step by Step)

### 1. Download the code

Click the green **Code** button at the top of this page → **Download ZIP** → unzip it anywhere on your computer.

Or if you have Git installed:
```bash
git clone https://github.com/Nithinchowdary123/Job-Finder.git
cd Job-Finder
```

### 2. Install dependencies

Open your terminal, navigate to the folder, and run:
```bash
pip install -r requirements.txt
```

### 3. Add your API key

Create a file called `.env` in the same folder and add your Anthropic API key:
```
ANTHROPIC_API_KEY=your-key-here
```
Replace `your-key-here` with your actual key from [console.anthropic.com](https://console.anthropic.com/).

### 4. Add your resumes

Create two folders on your Desktop:
- **`Desktop/4`** — put your FT (full-time) resumes here (PDF or DOCX)
- **`Desktop/ 7`** — put your Contract resumes here (note the space before 7)

The app will automatically pick the best-matching resume for each job.

### 5. Start the app

```bash
bash run.sh
```

Then open your browser and go to: **http://localhost:8081**

---

## How to Use

### Searching for Jobs

1. Open http://localhost:8081 in your browser
2. Choose your mode at the top — **FT** (purple) for full-time or **Contract** (orange) for contract roles
3. Set how many hours back to search (default: 24h)
4. Click **Search** — results appear live as each platform finishes
5. Jobs are sorted highest score first — focus on 70+ scores

### Reading Results

| Column | What it means |
|--------|---------------|
| Score | 0–100 AI match score vs your resume |
| Title / Company | Job details — click to open the full listing |
| Location | City/State or Remote |
| Type | Full-time, Contract, etc. |
| Resume | Which of your resumes matched best |
| Applied | Green check if you've marked it applied |

### Marking a Job Applied

1. Click the **View** button on any job row
2. A popup asks "Did you apply?"
3. Click **Yes Applied** — it saves to your tracker and turns green
4. Click anywhere else to close without saving

### Adding a Job by URL

1. Paste any job posting URL into the bar above the results tabs
2. Click **Add Job**
3. The AI fetches and scores it — it appears pinned at the top with a 📌

### Viewing Applied Jobs

- **Applied Today** tab — jobs you marked applied today
- **Applied Jobs** tab — all-time applied jobs list
- Both tabs are separate for FT and Contract modes

### Adjusting the Score Filter

- Use the **−** and **+** buttons next to the score slider to step by 5
- Default is 40 — raise it to see only strong matches, lower it to see more options

---

## Running FT and Contract at the Same Time

Open two browser tabs (or use Chrome + Safari):
- Tab 1: set to **FT** mode
- Tab 2: set to **Contract** mode

Each mode runs completely independently — searches, results, and applied jobs never mix.

---

## Folder Structure

```
Job-Finder/
├── app.py            # Main web app (Flask server + full UI)
├── config.py         # Settings — search terms, platforms, filters
├── searcher.py       # Job scraping across platforms
├── scorer.py         # Claude AI scoring
├── tracker.py        # Applied jobs database
├── resume_loader.py  # Reads your PDF/DOCX resumes
├── requirements.txt  # Python packages needed
├── run.sh            # Start script
└── .env              # Your API key (you create this — never share it)
```

---

## Troubleshooting

**No jobs showing up?**
- Try increasing the search hours (e.g. 72h instead of 24h)
- Some platforms (Glassdoor, ZipRecruiter) can be unreliable — LinkedIn and Indeed work best

**"ANTHROPIC_API_KEY not found" error?**
- Make sure your `.env` file is in the Job-Finder folder and the key is correct

**Score shows 0 for all jobs?**
- Check your resume folder paths — make sure `Desktop/4` (FT) or `Desktop/ 7` (Contract) exists and has PDF/DOCX files

**App won't start?**
- Make sure Python 3.10+ is installed: `python3 --version`
- Make sure all packages installed: `pip install -r requirements.txt`

---

## Built With

- **Python + Flask** — backend server and web UI
- **jobspy2** — job scraping across multiple platforms
- **Claude Haiku (Anthropic)** — AI resume-to-job scoring
- **SQLite** — local database for applied jobs
- **Vanilla JavaScript / HTML / CSS** — frontend (no frameworks)

---

Built by **Sree Nithin M** | Fulshear, Texas | F1-OPT | 4+ years Salesforce experience
