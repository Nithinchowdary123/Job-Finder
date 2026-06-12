from __future__ import annotations
import anthropic
from config import ANTHROPIC_API_KEY, CANDIDATE_4YR, CANDIDATE_7YR
from resume_loader import load_resumes, pick_resume

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def _candidate_str(resume_set: str) -> str:
    return CANDIDATE_7YR if resume_set == "contract" else CANDIDATE_4YR


def score_jobs_batch(jobs: list[dict], resume_set: str = "4yr") -> list[dict]:
    """
    Add match_score (0-100) and best_resume to every job dict.
    Uses claude-haiku-4-5 in batches of 10.
    """
    resumes = load_resumes(resume_set)
    if not resumes:
        for job in jobs:
            job["match_score"] = 0
            job["best_resume"] = "No resumes found"
        return jobs

    # Assign best resume to each job first
    for job in jobs:
        fname, _ = pick_resume(job.get("title", ""), resumes)
        job["best_resume"] = fname

    # Group jobs by their assigned resume to batch efficiently
    groups: dict[str, list[int]] = {}
    for i, job in enumerate(jobs):
        groups.setdefault(job["best_resume"], []).append(i)

    for fname, indices in groups.items():
        resume_text = resumes.get(fname, "")[:2000]
        _score_group(jobs, indices, resume_text, resume_set)

    return jobs


def _score_group(jobs: list[dict], indices: list[int], resume_text: str, resume_set: str) -> None:
    """Score a batch of jobs (by index) against a given resume text."""
    BATCH = 10
    for start in range(0, len(indices), BATCH):
        batch_idx = indices[start: start + BATCH]
        _score_batch(jobs, batch_idx, resume_text, resume_set)


def _score_batch(jobs: list[dict], batch_idx: list[int], resume_text: str, resume_set: str) -> None:
    """Send one API call to score up to 10 jobs."""
    lines = []
    for n, i in enumerate(batch_idx, 1):
        j = jobs[i]
        desc = j.get("description", "")[:400]
        lines.append(
            f"{n}. Title: {j.get('title','?')} | Company: {j.get('company','?')} "
            f"| Location: {j.get('location','?')} | Type: {j.get('job_type','?')}\n"
            f"   Description: {desc}"
        )

    candidate = _candidate_str(resume_set)
    prompt = (
        f"Rate each job's fit for this candidate (0-100 integer).\n\n"
        f"CANDIDATE: {candidate}\n\n"
        f"RESUME (excerpt):\n{resume_text}\n\n"
        f"JOBS:\n" + "\n\n".join(lines) +
        "\n\nReply ONLY with lines like:\n1. 85\n2. 72\nOne integer score per job. Nothing else."
    )

    try:
        msg = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}],
        )
        for line in msg.content[0].text.strip().splitlines():
            line = line.strip()
            if not line or "." not in line:
                continue
            prefix, _, rest = line.partition(".")
            if not prefix.strip().isdigit():
                continue
            n = int(prefix.strip()) - 1
            if 0 <= n < len(batch_idx):
                digits = "".join(c for c in rest if c.isdigit())
                if digits:
                    jobs[batch_idx[n]]["match_score"] = min(100, max(0, int(digits[:3])))
    except Exception:
        pass  # leave match_score = 0 for this batch

    # Ensure all have a score
    for i in batch_idx:
        if "match_score" not in jobs[i]:
            jobs[i]["match_score"] = 0
