from __future__ import annotations
import os
import re
import fitz
from docx import Document
from config import RESUME_FOLDER_4YR, RESUME_FOLDER_7YR

_cache: dict[str, str] = {}  # key: absolute file path


def _folder_for(resume_set: str) -> str:
    return RESUME_FOLDER_7YR if resume_set == "contract" else RESUME_FOLDER_4YR


def _clean(raw: str) -> str:
    raw = re.sub(r"[•·▪▸►‣⁃◦–—]", "-", raw)
    raw = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\xa0]", " ", raw)
    lines = []
    for line in raw.splitlines():
        line = re.sub(r"[ \t]{2,}", " ", line).strip()
        if re.fullmatch(r"\d{1,3}", line):
            continue
        lines.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def load_resumes(resume_set: str = "4yr", force_reload: bool = False) -> dict[str, str]:
    """Load all PDFs/DOCXs from the appropriate resume folder. Returns {filename: cleaned_text}."""
    folder = _folder_for(resume_set)
    resumes: dict[str, str] = {}
    if not os.path.isdir(folder):
        return resumes

    for fname in sorted(os.listdir(folder)):
        fpath = os.path.join(folder, fname)
        if fname.startswith(".") or not os.path.isfile(fpath):
            continue
        if not (fname.endswith(".pdf") or fname.endswith(".docx")):
            continue

        if not force_reload and fpath in _cache:
            resumes[fname] = _cache[fpath]
            continue

        text = ""
        try:
            if fname.endswith(".pdf"):
                doc = fitz.open(fpath)
                text = "\n".join(p.get_text() for p in doc)
            elif fname.endswith(".docx"):
                doc = Document(fpath)
                text = "\n".join(p.text for p in doc.paragraphs)
        except Exception:
            pass

        if text:
            text = _clean(text)
            _cache[fpath] = text
            resumes[fname] = text

    return resumes


def list_resume_names(resume_set: str = "4yr") -> list[str]:
    """Return just the filenames of available resumes for the given set."""
    folder = _folder_for(resume_set)
    if not os.path.isdir(folder):
        return []
    return [
        f for f in sorted(os.listdir(folder))
        if (f.endswith(".pdf") or f.endswith(".docx")) and not f.startswith(".")
    ]


def pick_resume(job_title: str, resumes: dict[str, str]) -> tuple[str, str]:
    """
    Pick the best-matching resume for a job title.
    Returns (filename, text). Falls back to first available resume.
    """
    if not resumes:
        return "", ""

    title = job_title.lower()

    def score_resume(fname: str) -> int:
        f = fname.lower()
        s = 0
        if "agentforce" in title and "agentforce" in f:
            s += 10
        if "data cloud" in title and "data_cloud" in f:
            s += 10
        if ("admin" in title or "administrator" in title) and "admin" in f:
            s += 8
        if ("developer" in title or "engineer" in title) and "dev" in f:
            s += 5
        return s

    best = max(resumes.keys(), key=score_resume)
    return best, resumes[best]
