from __future__ import annotations
import os
import sqlite3
from datetime import datetime
import openpyxl
from config import DB_PATH, TRACKER_EXCEL


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applied_jobs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT,
            company      TEXT,
            location     TEXT,
            work_model   TEXT,
            job_type     TEXT,
            salary       TEXT,
            platform     TEXT,
            url          TEXT UNIQUE,
            match_score  INTEGER DEFAULT 0,
            best_resume  TEXT,
            applied_date TEXT,
            notes        TEXT DEFAULT '',
            resume_set   TEXT DEFAULT 'ft'
        )
    """)
    # Migration for existing DBs that don't have resume_set column yet
    try:
        conn.execute("ALTER TABLE applied_jobs ADD COLUMN resume_set TEXT DEFAULT 'ft'")
    except Exception:
        pass
    conn.commit()
    conn.close()


def save_applied(job: dict, resume_set: str = "ft") -> bool:
    """Save a job as applied. Returns True if newly saved, False if already exists."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.execute("""
            INSERT OR IGNORE INTO applied_jobs
            (title, company, location, work_model, job_type, salary,
             platform, url, match_score, best_resume, applied_date, resume_set)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("work_model", ""),
            job.get("job_type", ""),
            str(job.get("salary", "")),
            job.get("platform", ""),
            job.get("url", ""),
            int(job.get("match_score", 0)),
            job.get("best_resume", ""),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            resume_set,
        ))
        saved = cur.rowcount > 0
        conn.commit()
        if saved:
            _sync_excel(conn)
        return saved
    except Exception:
        return False
    finally:
        conn.close()


def get_applied(resume_set: str | None = None) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    if resume_set:
        rows = conn.execute(
            "SELECT * FROM applied_jobs WHERE resume_set = ? ORDER BY applied_date DESC",
            (resume_set,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM applied_jobs ORDER BY applied_date DESC"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def is_applied(url: str) -> bool:
    if not url:
        return False
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT 1 FROM applied_jobs WHERE url = ?", (url,)
    ).fetchone()
    conn.close()
    return row is not None


def _sync_excel(conn: sqlite3.Connection) -> None:
    """Write all applied jobs to the Desktop Excel file."""
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM applied_jobs ORDER BY applied_date DESC"
        ).fetchall()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Applied Jobs"
        headers = [
            "ID", "Title", "Company", "Location", "Work Model", "Job Type",
            "Salary", "Platform", "URL", "Match Score", "Best Resume", "Applied Date", "Notes",
        ]
        ws.append(headers)
        for r in rows:
            ws.append([
                r["id"], r["title"], r["company"], r["location"],
                r["work_model"], r["job_type"], r["salary"], r["platform"],
                r["url"], r["match_score"], r["best_resume"], r["applied_date"], r["notes"],
            ])
        wb.save(TRACKER_EXCEL)
    except Exception:
        pass
