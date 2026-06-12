from __future__ import annotations
import re
import threading
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from typing import Any
import pandas as pd
from config import SEARCH_TERMS, LOCATION, SEARCH_HOURS, RESULTS_PER_ROLE, REGULAR_PLATFORMS, EXTENDED_PLATFORMS, SALESFORCE_TITLE_KEYWORDS, TITLE_EXCLUDE_FT, TITLE_EXCLUDE_CONTRACT

CALL_TIMEOUT = 25   # seconds per individual scrape_jobs call before giving up

_US_STATES = {
    "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA","HI","ID","IL","IN","IA",
    "KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
    "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT",
    "VA","WA","WV","WI","WY","DC",
}

def _is_us_or_remote(location: str) -> bool:
    """Return True if the job is US-based or has no location (remote/unspecified)."""
    if not location:
        return True
    loc = location.strip()
    if "United States" in loc or loc.endswith(", US"):
        return True
    # Match "City, ST" or "City, ST, US" patterns
    for part in [p.strip() for p in loc.split(",")]:
        if part.upper() in _US_STATES:
            return True
    return False

# Experience year ranges per mode
_EXP_RANGE = {
    "ft":       (2, 5),   # 2–5 yrs
    "contract": (5, 8),   # 5–8 yrs
}

def _extract_min_years(text: str) -> int | None:
    """Return the minimum years-of-experience requirement found in text, or None."""
    t = text.lower()
    patterns = [
        r'(\d+)\s*\+\s*years?',
        r'(\d+)\s*[-–]\s*\d+\s*years?',
        r'(\d+)\s*to\s*\d+\s*years?',
        r'minimum\s+(?:of\s+)?(\d+)\s*years?',
        r'at\s+least\s+(\d+)\s*years?',
        r'(\d+)\s*years?\s+(?:of\s+)?(?:relevant\s+)?experience',
    ]
    for pat in patterns:
        m = re.search(pat, t)
        if m:
            return int(m.group(1))
    return None

def _exp_ok(description: str, title: str, resume_set: str) -> bool:
    lo, hi = _EXP_RANGE.get(resume_set, (0, 99))
    years = _extract_min_years(description + " " + title)
    if years is None:
        return True
    return lo <= years <= hi


def _s(val) -> str:
    """Convert a pandas value to str, treating NaN/None/'nan' as empty string."""
    if val is None:
        return ""
    try:
        if pd.isna(val):
            return ""
    except (TypeError, ValueError):
        pass
    s = str(val).strip()
    return "" if s.lower() in ("nan", "none") else s


# ── Per-mode isolated state ───────────────────────────────────────────────────
# Each resume_set (ft / contract) gets its own state dict and lock.
# This means Chrome (FT) and Safari (Contract) can run simultaneously
# without ever touching each other's results, logs, or progress.

def _blank_state() -> dict[str, Any]:
    return {
        "running":    False,
        "mode":       "regular",
        "resume_set": "",
        "platforms":  {},
        "jobs":       [],
        "total":      0,
        "scoring":    False,
        "done":       False,
        "error":      "",
        "logs":       [],
    }

_states: dict[str, dict[str, Any]] = {
    "ft":       _blank_state(),
    "contract": _blank_state(),
}
_locks: dict[str, threading.Lock] = {
    "ft":       threading.Lock(),
    "contract": threading.Lock(),
}


def _st(resume_set: str) -> dict[str, Any]:
    """Return the state dict for the given mode."""
    return _states.get(resume_set, _states["ft"])

def _lk(resume_set: str) -> threading.Lock:
    return _locks.get(resume_set, _locks["ft"])


def _set(resume_set: str, key: str, val: Any) -> None:
    with _lk(resume_set):
        _st(resume_set)[key] = val


def _set_platform(resume_set: str, platform: str, status: str, count: int = 0, error: str = "") -> None:
    with _lk(resume_set):
        _st(resume_set)["platforms"][platform] = {"status": status, "count": count, "error": error}


def _log(resume_set: str, msg: str) -> None:
    with _lk(resume_set):
        logs = _st(resume_set)["logs"]
        logs.append(msg)
        if len(logs) > 200:
            _st(resume_set)["logs"] = logs[-200:]


def get_state(resume_set: str = "ft") -> dict:
    s = _st(resume_set)
    with _lk(resume_set):
        return {
            "running":   s["running"],
            "mode":      s["mode"],
            "platforms": dict(s["platforms"]),
            "total":     s["total"],
            "scoring":   s["scoring"],
            "done":      s["done"],
            "error":     s["error"],
            "logs":      list(s["logs"]),
        }


def get_jobs(resume_set: str = "ft") -> list[dict]:
    with _lk(resume_set):
        return list(_st(resume_set)["jobs"])


def reset_state(resume_set: str = "ft") -> None:
    """Clear state for one mode only — does not affect the other mode."""
    with _lk(resume_set):
        _states[resume_set] = _blank_state()


# ── Core search ───────────────────────────────────────────────────────────────

def _search_platform(platform: str, results_bag: list, seen_urls: set, bag_lock: threading.Lock, hours: int, resume_set: str) -> None:
    from jobspy2 import scrape_jobs

    _set_platform(resume_set, platform, "running")
    _log(resume_set, f"🔍 [{platform.upper()}] Starting search across {len(SEARCH_TERMS)} job categories…")
    platform_rows: list[dict] = []

    for i, term in enumerate(SEARCH_TERMS, 1):
        _log(resume_set, f"  [{platform.upper()}] ({i}/{len(SEARCH_TERMS)}) Searching: {term}…")
        try:
            with ThreadPoolExecutor(max_workers=1) as ex:
                future = ex.submit(scrape_jobs,
                    site_name=[platform],
                    search_term=term,
                    location=LOCATION,
                    results_wanted=RESULTS_PER_ROLE,
                    hours_old=hours,
                    country_indeed="USA",
                    verbose=0,
                )
                df = future.result(timeout=CALL_TIMEOUT)
            if df is not None and not df.empty:
                df["searched_role"] = term
                platform_rows.append(df)
                _log(resume_set, f"  [{platform.upper()}] ✓ '{term}' → {len(df)} results")
            else:
                _log(resume_set, f"  [{platform.upper()}] – '{term}' → no results")
        except FuturesTimeout:
            _log(resume_set, f"  [{platform.upper()}] ⏱ '{term}' → timed out after {CALL_TIMEOUT}s, skipping")
        except Exception as e:
            _log(resume_set, f"  [{platform.upper()}] ✗ '{term}' → error: {str(e)[:60]}")

    new_count = 0
    if platform_rows:
        combined = pd.concat(platform_rows, ignore_index=True)
        with bag_lock:
            for _, row in combined.iterrows():
                url = _s(row.get("job_url"))
                uid = url if url else f"{_s(row.get('title'))}|{_s(row.get('company'))}"
                if uid in seen_urls:
                    continue
                seen_urls.add(uid)
                try:
                    job = _normalise(row, platform)
                except Exception:
                    continue
                # Drop non-US jobs
                if not _is_us_or_remote(job["location"]):
                    continue
                title_lower = job["title"].lower()
                if not any(kw in title_lower for kw in SALESFORCE_TITLE_KEYWORDS):
                    continue
                exclude_kws = TITLE_EXCLUDE_CONTRACT if resume_set == "contract" else TITLE_EXCLUDE_FT
                if any(kw in title_lower for kw in exclude_kws):
                    continue
                if not _exp_ok(job["description"], job["title"], resume_set):
                    continue
                results_bag.append(job)
                new_count += 1

    _log(resume_set, f"✅ [{platform.upper()}] Done — {new_count} unique jobs found")
    _set_platform(resume_set, platform, "done", new_count)


def _normalise(row: Any, platform: str) -> dict:
    is_remote = row.get("is_remote", False)
    location  = _s(row.get("location"))
    desc      = _s(row.get("description")).lower()

    if is_remote or "remote" in location.lower():
        work_model = "Remote"
    elif "hybrid" in desc or "hybrid" in location.lower():
        work_model = "Hybrid"
    elif location:
        work_model = "Onsite"
    else:
        work_model = "Unknown"

    def _num(v):
        try:
            return None if (v is None or pd.isna(v)) else float(v)
        except (TypeError, ValueError):
            return None
    min_amt  = _num(row.get("min_amount"))
    max_amt  = _num(row.get("max_amount"))
    interval = _s(row.get("interval"))
    currency = _s(row.get("currency")) or "USD"
    interval_map = {"yearly": "yr", "monthly": "mo", "hourly": "hr", "weekly": "wk", "daily": "day"}
    interval_label = interval_map.get(interval.lower().split(".")[-1], interval or "yr")
    if min_amt and max_amt:
        salary = f"{currency} {int(min_amt):,} – {int(max_amt):,}/{interval_label}"
    elif min_amt:
        salary = f"{currency} {int(min_amt):,}+/{interval_label}"
    else:
        salary = ""

    jt_raw = row.get("job_type")
    try:
        jt_nan = jt_raw is None or pd.isna(jt_raw)
    except (TypeError, ValueError):
        jt_nan = False
    if jt_nan:
        job_type = ""
    elif isinstance(jt_raw, list):
        job_type = ", ".join(str(x).split(".")[-1].replace("_", " ").title() for x in jt_raw) if jt_raw else ""
    else:
        job_type = str(jt_raw).split(".")[-1].replace("_", " ").title() or ""

    dp = row.get("date_posted")
    try:
        date_posted = "" if (dp is None or pd.isna(dp)) else str(dp)
    except (TypeError, ValueError):
        date_posted = str(dp) if dp else ""

    return {
        "title":        _s(row.get("title")),
        "company":      _s(row.get("company")),
        "location":     location,
        "work_model":   work_model,
        "job_type":     job_type,
        "salary":       salary,
        "platform":     _s(row.get("site")) or platform,
        "url":          _s(row.get("job_url")),
        "description":  _s(row.get("description"))[:800],
        "date_posted":  date_posted,
        "searched_role": _s(row.get("searched_role")),
        "match_score":  0,
        "best_resume":  "",
    }


# ── Public API ────────────────────────────────────────────────────────────────

def start_search(mode: str = "regular", hours: int = SEARCH_HOURS, resume_set: str = "ft") -> None:
    """Launch search in background threads for the given mode only."""
    platforms = REGULAR_PLATFORMS if mode == "regular" else EXTENDED_PLATFORMS

    with _lk(resume_set):
        _states[resume_set].update({
            "running":    True,
            "mode":       mode,
            "resume_set": resume_set,
            "platforms":  {p: {"status": "pending", "count": 0, "error": ""} for p in platforms},
            "jobs":       [],
            "total":      0,
            "scoring":    False,
            "done":       False,
            "error":      "",
            "logs":       [f"🚀 Search started — mode: {mode}, last {hours}h, resumes: {resume_set}, platforms: {', '.join(platforms)}"],
        })

    def _run_all():
        results_bag: list[dict] = []
        seen_urls:   set[str]   = set()
        bag_lock = threading.Lock()

        threads = [
            threading.Thread(target=_search_platform, args=(p, results_bag, seen_urls, bag_lock, hours, resume_set), daemon=True)
            for p in platforms
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        with _lk(resume_set):
            _st(resume_set)["jobs"]    = results_bag
            _st(resume_set)["total"]   = len(results_bag)
            _st(resume_set)["running"] = False

        _log(resume_set, f"📊 All platforms done — {len(results_bag)} unique jobs collected")
        if results_bag:
            _set(resume_set, "scoring", True)
            _log(resume_set, f"🤖 AI scoring {len(results_bag)} jobs against your resumes…")
            try:
                from scorer import score_jobs_batch
                scored = score_jobs_batch(results_bag, resume_set)
                with _lk(resume_set):
                    _st(resume_set)["jobs"]  = scored
                    _st(resume_set)["total"] = len(scored)
                _log(resume_set, f"✅ Scoring complete — results ready!")
            except Exception as e:
                _set(resume_set, "error", f"Scoring failed: {e}")
                _log(resume_set, f"⚠️ Scoring error: {e}")
            _set(resume_set, "scoring", False)
        else:
            _log(resume_set, "⚠️ No jobs found — try adjusting search hours or switching to Google Jobs mode")

        _set(resume_set, "done", True)

    threading.Thread(target=_run_all, daemon=True).start()
