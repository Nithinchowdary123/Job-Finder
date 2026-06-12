from __future__ import annotations
import json
import os
from flask import Flask, request, make_response

import tracker
import searcher
from resume_loader import list_resume_names
from config import PORT

app = Flask(__name__)
app.config["SECRET_KEY"] = "jobfinder2024"

# Initialise DB on startup
tracker.init_db()

# ── HTML ──────────────────────────────────────────────────────────────────────

HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Finder — Sree Nithin</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@400;500;600&display=swap');
:root{
  --bg:#080810;--surface:#0f0f1a;--surface2:#161625;
  --border:#1e1e35;--border2:#2a2a45;--text:#e2e2f0;
  --muted:#9090b0;--accent:#7c6bff;--accent2:#a78bfa;
  --green:#34d399;--orange:#fb923c;--red:#f87171;--blue:#60a5fa;--yellow:#fbbf24;
}
[data-theme="light"]{
  --bg:#dcdaf0;--surface:#ffffff;--surface2:#ededf8;
  --border:#b8b6d8;--border2:#9e9cc8;--text:#08081e;--muted:#3a3a60;
  --accent:#4a38e0;--accent2:#5b4de8;
  --green:#057a50;--orange:#b45309;--red:#b91c1c;--blue:#1d4ed8;--yellow:#b45309;
}
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:'DM Sans',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;}

/* ── Header ── */
header{
  background:rgba(15,15,26,0.92);backdrop-filter:blur(20px);
  border-bottom:1px solid var(--border);padding:0 28px;height:60px;
  display:flex;align-items:center;justify-content:space-between;
  position:sticky;top:0;z-index:200;
}
[data-theme="light"] header{background:rgba(255,255,255,0.92);}
.logo{display:flex;align-items:center;gap:10px;}
.logo-mark{width:34px;height:34px;background:linear-gradient(135deg,#7c6bff,#a78bfa);
  border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:16px;}
.logo h1{font-family:'Space Mono',monospace;font-size:14px;font-weight:700;}
.logo p{font-size:10px;color:var(--muted);}
.hright{display:flex;align-items:center;gap:10px;}
.tbtn{width:34px;height:34px;background:var(--surface2);border:1px solid var(--border2);
  border-radius:9px;cursor:pointer;font-size:15px;display:flex;align-items:center;justify-content:center;}

/* ── Resume mode toggle (header) ── */
.rmode-wrap{display:flex;background:var(--surface2);border:1px solid var(--border2);
  border-radius:10px;overflow:hidden;gap:0;}
.rmode-btn{padding:7px 20px;border:none;background:transparent;color:var(--muted);
  font-size:12px;font-weight:700;cursor:pointer;font-family:'Space Mono',monospace;transition:.2s;letter-spacing:.5px;}
.rmode-btn.active.ft{background:#7c6bff;color:#fff;}
.rmode-btn.active.contract{background:#fb923c;color:#fff;}

/* ── Main layout ── */
.main{padding:22px 28px;max-width:1600px;margin:0 auto;}

/* ── Search bar (top) ── */
.search-bar{
  display:flex;align-items:center;gap:10px;margin-bottom:18px;
  background:var(--surface);border:1px solid var(--border);
  border-radius:14px;padding:12px 16px;
}
.search-bar input{
  flex:1;background:transparent;border:none;outline:none;
  color:var(--text);font-size:14px;font-family:'DM Sans',sans-serif;
}
.search-bar input::placeholder{color:var(--muted);}
.sico-search{font-size:16px;color:var(--muted);}

/* ── Mode + Search section ── */
.controls{display:flex;align-items:center;gap:12px;margin-bottom:18px;flex-wrap:wrap;}
.mode-toggle{display:flex;background:var(--surface2);border:1px solid var(--border2);
  border-radius:10px;overflow:hidden;}
.mode-btn{padding:8px 18px;border:none;background:transparent;color:var(--muted);
  font-size:12px;font-weight:600;cursor:pointer;font-family:'DM Sans',sans-serif;transition:.2s;}
.mode-btn.active{background:var(--accent);color:#fff;}
.btn{padding:10px 22px;border-radius:10px;border:none;cursor:pointer;
  font-size:13px;font-weight:600;font-family:'DM Sans',sans-serif;
  display:flex;align-items:center;gap:7px;transition:all .2s;}
.btn:hover{transform:translateY(-1px);opacity:.9;}
.btn:disabled{opacity:.4;cursor:not-allowed;transform:none;}
.btn-primary{background:linear-gradient(135deg,#7c6bff,#a78bfa);color:#fff;}
.btn-danger{background:#f87171;color:#fff;}
.result-count{font-size:12px;color:var(--muted);font-family:'Space Mono',monospace;margin-left:auto;}

/* ── Progress platform cards ── */
.progress-row{display:flex;gap:10px;margin-bottom:18px;flex-wrap:wrap;}
.plat-card{
  background:var(--surface);border:1px solid var(--border);
  border-radius:12px;padding:12px 16px;min-width:160px;
  display:flex;align-items:center;gap:10px;
}
.plat-icon{font-size:20px;}
.plat-name{font-size:12px;font-weight:600;}
.plat-count{font-size:11px;color:var(--muted);font-family:'Space Mono',monospace;}
.plat-status{margin-left:auto;font-size:11px;font-weight:600;}
.status-pending{color:var(--muted);}
.status-running{color:var(--yellow);}
.status-done{color:var(--green);}
.spin{display:inline-block;animation:spin 1s linear infinite;}
@keyframes spin{to{transform:rotate(360deg);}}
.scoring-bar{
  background:var(--surface);border:1px solid var(--border);
  border-radius:12px;padding:12px 16px;margin-bottom:18px;
  display:flex;align-items:center;gap:10px;display:none;
}
.scoring-bar.show{display:flex;}

/* ── Filters ── */
.filters{
  background:var(--surface);border:1px solid var(--border);
  border-radius:14px;padding:14px 18px;margin-bottom:18px;
  display:flex;flex-wrap:wrap;gap:20px;align-items:flex-start;
}
.filter-group{display:flex;flex-direction:column;gap:6px;}
.filter-label{font-size:10px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.6px;}
.check-row{display:flex;gap:10px;flex-wrap:wrap;}
.check-item{display:flex;align-items:center;gap:5px;font-size:12px;cursor:pointer;}
.check-item input{cursor:pointer;accent-color:var(--accent);}
.filter-input{
  background:var(--surface2);border:1px solid var(--border2);
  border-radius:8px;padding:6px 10px;font-size:12px;color:var(--text);
  font-family:'DM Sans',sans-serif;outline:none;width:140px;
}
.filter-input:focus{border-color:var(--accent);}
.score-row{display:flex;align-items:center;gap:6px;}
.score-row input[type=range]{accent-color:var(--accent);width:100px;}
.score-val{font-size:11px;font-family:'Space Mono',monospace;color:var(--accent2);min-width:32px;}
.score-step-btn{width:22px;height:22px;border-radius:6px;border:1px solid var(--border2);
  background:var(--surface2);color:var(--text);font-size:14px;font-weight:700;
  cursor:pointer;display:flex;align-items:center;justify-content:center;line-height:1;
  font-family:'DM Sans',sans-serif;transition:.15s;}
.score-step-btn:hover{border-color:var(--accent);color:var(--accent);}
.url-bar{
  display:flex;align-items:center;gap:10px;margin-bottom:14px;
  background:var(--surface);border:1px solid var(--border);
  border-radius:12px;padding:10px 14px;
}
.url-bar input{
  flex:1;background:transparent;border:none;outline:none;
  color:var(--text);font-size:13px;font-family:'DM Sans',sans-serif;
}
.url-bar input::placeholder{color:var(--muted);}
.url-fetch-btn{padding:7px 16px;border-radius:8px;border:none;background:var(--accent);
  color:#fff;font-size:12px;font-weight:600;cursor:pointer;font-family:'DM Sans',sans-serif;
  white-space:nowrap;transition:.2s;}
.url-fetch-btn:hover{opacity:.85;}
.url-fetch-btn:disabled{opacity:.4;cursor:not-allowed;}
.row-pinned td{background:rgba(124,107,255,.07);border-left:3px solid var(--accent);}
[data-theme="light"] .row-pinned td{background:rgba(74,56,224,.06);}
.filter-actions{display:flex;gap:6px;margin-left:auto;align-self:flex-end;}
.filter-action-btn{
  font-size:11px;font-weight:600;cursor:pointer;font-family:'DM Sans',sans-serif;
  padding:5px 10px;border-radius:7px;border:1px solid var(--border2);
  background:var(--surface2);color:var(--text);transition:.15s;
}
.filter-action-btn:hover{border-color:var(--accent);color:var(--accent);}
.filter-action-btn.deselect{border-color:var(--red);color:var(--red);}
.filter-action-btn.deselect:hover{background:rgba(248,113,113,.1);}

/* ── Live log box ── */
.logbox-wrap{
  background:var(--surface);border:1px solid var(--border);
  border-radius:14px;margin-bottom:18px;overflow:hidden;display:none;
}
.logbox-wrap.show{display:block;}
.logbox-head{
  padding:10px 16px;border-bottom:1px solid var(--border);
  display:flex;align-items:center;justify-content:space-between;
}
.logbox-title{font-size:12px;font-weight:600;display:flex;align-items:center;gap:6px;}
.logbox{
  background:#04040c;padding:12px 14px;height:200px;overflow-y:auto;
  font-family:'Space Mono',monospace;font-size:11px;line-height:1.9;
}
[data-theme="light"] .logbox{background:#f8f8ff;border-top:1px solid var(--border);}
.log-line{color:#6060a0;}
.log-line.ok{color:#34d399;}
[data-theme="light"] .log-line.ok{color:#057a50;}
.log-line.start{color:#a78bfa;}
[data-theme="light"] .log-line.start{color:#4a38e0;}
.log-line.warn{color:#fbbf24;}
[data-theme="light"] .log-line.warn{color:#b45309;}
.log-line.err{color:#f87171;}
[data-theme="light"] .log-line.err{color:#b91c1c;}
.log-toggle{font-size:11px;color:var(--muted);background:none;border:none;cursor:pointer;}

/* ── Tabs ── */
.tabs{display:flex;gap:2px;margin-bottom:16px;}
.tab-btn{padding:8px 20px;border:none;background:transparent;color:var(--muted);
  font-size:12px;font-weight:600;cursor:pointer;font-family:'DM Sans',sans-serif;
  border-bottom:2px solid transparent;transition:.2s;}
.tab-btn.active{color:var(--accent);border-bottom-color:var(--accent);}

/* ── Results table ── */
.table-wrap{overflow-x:auto;border-radius:14px;border:1px solid var(--border);}
table{width:100%;border-collapse:collapse;font-size:11.5px;}
th{padding:10px 12px;text-align:left;color:var(--muted);font-size:10px;font-weight:600;
  text-transform:uppercase;letter-spacing:.6px;border-bottom:1px solid var(--border);
  background:var(--surface);position:sticky;top:0;white-space:nowrap;cursor:pointer;user-select:none;}
th:hover{color:var(--text);}
th .sort-arrow{margin-left:4px;opacity:.4;}
th.sorted .sort-arrow{opacity:1;color:var(--accent);}
td{padding:10px 12px;border-bottom:1px solid var(--border);vertical-align:middle;}
tr:last-child td{border-bottom:none;}
tr:hover td{background:var(--surface2);}
.td-title{max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:500;}
.td-company{max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
.td-loc{max-width:140px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11px;color:var(--muted);}
.empty-row td{padding:40px;text-align:center;color:var(--muted);font-size:13px;}
.row-dimmed{opacity:0.25;transition:opacity .15s;}
.row-dimmed:hover{opacity:0.6;}

/* ── Badges ── */
.badge{display:inline-flex;align-items:center;padding:2px 8px;border-radius:20px;
  font-size:10px;font-weight:700;font-family:'Space Mono',monospace;white-space:nowrap;}
.b-remote{background:rgba(52,211,153,.18);color:#34d399;}
.b-hybrid{background:rgba(251,146,60,.18);color:#fb923c;}
.b-onsite{background:rgba(96,165,250,.18);color:#60a5fa;}
.b-unknown{background:rgba(160,160,200,.18);color:#a0a0c8;}
.b-ft{background:rgba(124,107,255,.18);color:#a78bfa;}
.b-ct{background:rgba(251,191,36,.18);color:#fbbf24;}
[data-theme="light"] .b-remote{background:#d1fae5;color:#065f46;}
[data-theme="light"] .b-hybrid{background:#ffedd5;color:#7c2d12;}
[data-theme="light"] .b-onsite{background:#dbeafe;color:#1e3a8a;}
[data-theme="light"] .b-unknown{background:#e5e7eb;color:#374151;}
[data-theme="light"] .b-ft{background:#ede9fe;color:#3b0764;}
[data-theme="light"] .b-ct{background:#fef3c7;color:#78350f;}

/* ── Score badge ── */
.score-badge{display:inline-flex;align-items:center;justify-content:center;
  width:38px;height:22px;border-radius:6px;font-size:11px;font-weight:700;
  font-family:'Space Mono',monospace;}
.score-hi{background:rgba(52,211,153,.2);color:#34d399;}
.score-mid{background:rgba(251,191,36,.2);color:#fbbf24;}
.score-lo{background:rgba(248,113,113,.2);color:#f87171;}
[data-theme="light"] .score-hi{background:#d1fae5;color:#065f46;}
[data-theme="light"] .score-mid{background:#fef3c7;color:#78350f;}
[data-theme="light"] .score-lo{background:#fee2e2;color:#991b1b;}

/* ── Link button ── */
.link-btn{
  padding:5px 12px;border-radius:7px;background:var(--accent);color:#fff;
  font-size:11px;font-weight:600;border:none;cursor:pointer;
  font-family:'DM Sans',sans-serif;white-space:nowrap;
}
.link-btn.applied{background:var(--surface2);color:var(--green);border:1px solid var(--green);}
.link-btn.viewed{background:var(--surface2);color:var(--muted);border:1px solid var(--border2);}

/* ── Modal ── */
.overlay{position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:500;
  display:flex;align-items:center;justify-content:center;display:none;}
.overlay.show{display:flex;}
.modal{background:var(--surface);border:1px solid var(--border2);border-radius:18px;
  padding:28px;max-width:420px;width:90%;animation:pop .2s ease;}
@keyframes pop{from{transform:scale(.92);opacity:0}to{transform:scale(1);opacity:1}}
.modal h3{font-size:15px;font-weight:700;margin-bottom:6px;}
.modal p{font-size:12px;color:var(--muted);margin-bottom:20px;line-height:1.6;}
.modal-btns{display:flex;gap:10px;}
.modal-btns button{flex:1;padding:11px;border-radius:10px;border:none;cursor:pointer;
  font-size:13px;font-weight:600;font-family:'DM Sans',sans-serif;}
.btn-yes{background:var(--green);color:#000;}
.btn-no{background:var(--surface2);color:var(--text);border:1px solid var(--border2);}
</style>
</head>
<body>

<!-- Header -->
<header>
  <div class="logo">
    <div class="logo-mark">🔍</div>
    <div>
      <h1>JOB_FINDER</h1>
      <p>Sree Nithin M · Salesforce Roles · Last 24h</p>
    </div>
  </div>
  <div class="hright">
    <div class="rmode-wrap">
      <button class="rmode-btn ft active" id="modeFT" onclick="setResumeSet('ft')">FT</button>
      <button class="rmode-btn contract" id="modeContract" onclick="setResumeSet('contract')">Contract</button>
    </div>
    <span id="resumeCount" style="font-size:11px;color:var(--muted);"></span>
    <button class="tbtn" onclick="hardRefresh()" title="Clear results and start fresh" style="font-size:11px;width:auto;padding:0 10px;gap:5px;">🗑 New Search</button>
    <button class="tbtn" onclick="toggleTheme()" title="Toggle theme"><span id="tIco">☀️</span></button>
  </div>
</header>

<div class="main">

  <!-- Global search bar -->
  <div class="search-bar">
    <span class="sico-search">🔍</span>
    <input type="text" id="globalSearch" placeholder="Search jobs by title, company, or location…" oninput="applyFilters()">
  </div>

  <!-- Controls -->
  <div class="controls">
    <div class="mode-toggle">
      <button class="mode-btn active" id="modeRegular" onclick="setMode('regular')">⚡ Fast (LinkedIn + Indeed + Glassdoor + ZipRecruiter)</button>
      <button class="mode-btn" id="modeGoogle" onclick="setMode('google')">🔁 Extended (same 4 boards, deeper search)</button>
    </div>
    <div class="mode-toggle" style="gap:4px;">
      <button class="mode-btn active" id="hours24" onclick="setHours(24)">Today</button>
      <button class="mode-btn" id="hours48" onclick="setHours(48)">2 Days</button>
      <button class="mode-btn" id="hours72" onclick="setHours(72)">3 Days</button>
      <button class="mode-btn" id="hours96" onclick="setHours(96)">4 Days</button>
      <button class="mode-btn" id="hours120" onclick="setHours(120)">This Week</button>
    </div>
    <button class="btn btn-primary" id="searchBtn" onclick="startSearch()">🚀 Search Jobs</button>
    <button class="btn btn-danger" id="stopBtn" onclick="stopSearch()" style="display:none">⏹ Stop</button>
    <span class="result-count" id="resultCount"></span>
  </div>

  <!-- Platform progress cards -->
  <div class="progress-row" id="progressRow" style="display:none"></div>

  <!-- Live log box -->
  <div class="logbox-wrap" id="logboxWrap">
    <div class="logbox-head">
      <div class="logbox-title"><span class="spin" id="logSpin">⟳</span> Live Search Logs</div>
      <button class="log-toggle" onclick="toggleLog()">collapse ▲</button>
    </div>
    <div class="logbox" id="logBox"></div>
  </div>

  <!-- Filters -->
  <div class="filters">
    <div class="filter-group">
      <div class="filter-label">Work Model</div>
      <div class="check-row">
        <label class="check-item"><input type="checkbox" id="fRemote" checked onchange="applyFilters()"> Remote</label>
        <label class="check-item"><input type="checkbox" id="fHybrid" checked onchange="applyFilters()"> Hybrid</label>
        <label class="check-item"><input type="checkbox" id="fOnsite" checked onchange="applyFilters()"> Onsite</label>
        <label class="check-item" title="Jobs where the platform didn't specify Remote/Hybrid/Onsite"><input type="checkbox" id="fUnknown" checked onchange="applyFilters()"> Not Specified</label>
      </div>
    </div>
    <div class="filter-group">
      <div class="filter-label">Job Type</div>
      <div class="check-row">
        <label class="check-item"><input type="checkbox" id="fFulltime" checked onchange="applyFilters()"> Full-time</label>
        <label class="check-item"><input type="checkbox" id="fContract" checked onchange="applyFilters()"> Contract</label>
        <label class="check-item"><input type="checkbox" id="fOther" checked onchange="applyFilters()"> Other</label>
      </div>
    </div>
    <div class="filter-group">
      <div class="filter-label">Platform</div>
      <div class="check-row" id="platformChecks">
        <label class="check-item"><input type="checkbox" class="plat-check" value="linkedin" checked onchange="applyFilters()"> LinkedIn</label>
        <label class="check-item"><input type="checkbox" class="plat-check" value="indeed" checked onchange="applyFilters()"> Indeed</label>
        <label class="check-item"><input type="checkbox" class="plat-check" value="glassdoor" checked onchange="applyFilters()"> Glassdoor</label>
        <label class="check-item"><input type="checkbox" class="plat-check" value="zip_recruiter" checked onchange="applyFilters()"> ZipRecruiter</label>
        <label class="check-item"><input type="checkbox" class="plat-check" value="google" checked onchange="applyFilters()"> Google Jobs</label>
      </div>
    </div>
    <div class="filter-group">
      <div class="filter-label">Location</div>
      <input type="text" class="filter-input" id="fLocation" placeholder="e.g. Texas, Remote" oninput="applyFilters()">
    </div>
    <div class="filter-group">
      <div class="filter-label">Min Score</div>
      <div class="score-row">
        <button class="score-step-btn" onclick="stepScore(-5)">−</button>
        <input type="range" id="fScore" min="0" max="100" value="40" oninput="updateScoreLabel();applyFilters()">
        <button class="score-step-btn" onclick="stepScore(5)">+</button>
        <span class="score-val" id="scoreVal">40+</span>
      </div>
    </div>
    <div class="filter-actions">
      <button class="filter-action-btn" onclick="selectAll()">☑ Select All</button>
      <button class="filter-action-btn deselect" onclick="deselectAll()">☐ Deselect All</button>
    </div>
  </div>

  <!-- Add Job by URL -->
  <div class="url-bar">
    <span style="font-size:13px;">📎</span>
    <input type="text" id="urlInput" placeholder="Paste a job URL here to add it to results…" onkeydown="if(event.key==='Enter') fetchJobByUrl()">
    <button class="url-fetch-btn" id="urlFetchBtn" onclick="fetchJobByUrl()">Add Job</button>
    <span id="urlFetchStatus" style="font-size:11px;color:var(--muted);"></span>
  </div>

  <!-- Tabs -->
  <div class="tabs">
    <button class="tab-btn active" id="tabResults" onclick="switchTab('results')">📋 Job Results <span id="tabResultsBadge"></span></button>
    <button class="tab-btn" id="tabToday" onclick="switchTab('today')">📅 Applied Today <span id="tabTodayBadge"></span></button>
    <button class="tab-btn" id="tabApplied" onclick="switchTab('applied')">✅ Applied Jobs <span id="tabAppliedBadge"></span></button>
  </div>

  <!-- Results table -->
  <div id="panelResults">
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th onclick="sortBy('match_score')" id="thScore">Score <span class="sort-arrow">↕</span></th>
            <th onclick="sortBy('title')" id="thTitle">Title <span class="sort-arrow">↕</span></th>
            <th onclick="sortBy('company')" id="thCompany">Company <span class="sort-arrow">↕</span></th>
            <th>Location</th>
            <th onclick="sortBy('work_model')" id="thModel">Model <span class="sort-arrow">↕</span></th>
            <th onclick="sortBy('job_type')" id="thType">Type <span class="sort-arrow">↕</span></th>
            <th>Salary</th>
            <th>Resume</th>
            <th onclick="sortBy('platform')" id="thPlat">Platform <span class="sort-arrow">↕</span></th>
            <th onclick="sortBy('date_posted')" id="thDate">Posted <span class="sort-arrow">↕</span></th>
            <th>Link</th>
          </tr>
        </thead>
        <tbody id="resultsBody">
          <tr class="empty-row"><td colspan="11">Run a search to find jobs 🚀</td></tr>
        </tbody>
      </table>
    </div>
  </div>

  <!-- Applied jobs panel -->
  <div id="panelApplied" style="display:none">
    <div class="search-bar" style="margin-bottom:14px;">
      <span class="sico-search">🔍</span>
      <input type="text" id="appliedSearch" placeholder="Search applied jobs…" oninput="renderApplied()">
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Score</th><th>Title</th><th>Company</th><th>Location</th>
            <th>Model</th><th>Type</th><th>Salary</th><th>Platform</th>
            <th>Applied Date</th><th>Link</th>
          </tr>
        </thead>
        <tbody id="appliedBody">
          <tr class="empty-row"><td colspan="10">No applied jobs yet</td></tr>
        </tbody>
      </table>
    </div>
  </div>

  <!-- Applied Today panel -->
  <div id="panelToday" style="display:none">
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Score</th><th>Title</th><th>Company</th><th>Location</th>
            <th>Model</th><th>Type</th><th>Salary</th><th>Platform</th>
            <th>Applied Date</th><th>Link</th>
          </tr>
        </thead>
        <tbody id="todayBody">
          <tr class="empty-row"><td colspan="10">No jobs applied today yet</td></tr>
        </tbody>
      </table>
    </div>
  </div>

</div><!-- /main -->

<!-- "Did you apply?" modal -->
<div class="overlay" id="applyOverlay" onclick="confirmApply(false)">
  <div class="modal" onclick="event.stopPropagation()">
    <h3>Did you apply? 📨</h3>
    <p id="applyModalText">Opening job listing…</p>
    <div class="modal-btns">
      <button class="btn-yes" onclick="event.stopPropagation(); confirmApply(true)">✅ Yes, I Applied!</button>
      <button class="btn-no" onclick="confirmApply(false)">Not yet</button>
    </div>
  </div>
</div>

<script>
// ── State ──────────────────────────────────────────────────────────────────
let allJobs = [];
let appliedJobs = [];
let pendingJob = null;
let currentTab = 'results';
let sortCol = 'match_score';
let sortDir = -1;  // -1 = desc, 1 = asc
let searchMode = 'regular';
let searchHours = 24;
let resumeSet = localStorage.getItem('resumeSet') || 'ft';
let pollTimer = null;

// ── Init ──────────────────────────────────────────────────────────────────
function applyAutoTheme(){
  const h = new Date().getHours();
  const isDay = h >= 7 && h < 20;
  document.documentElement.setAttribute('data-theme', isDay ? 'light' : 'dark');
  document.getElementById('tIco').textContent = isDay ? '🌙' : '☀️';
}

window.onload = function(){
  applyAutoTheme();
  updateScoreLabel();
  // Restore resume mode toggle state
  document.getElementById('modeFT').classList.toggle('active', resumeSet==='ft');
  document.getElementById('modeContract').classList.toggle('active', resumeSet==='contract');
  if(resumeSet === 'contract'){
    document.getElementById('fFulltime').checked = false;
    document.getElementById('fOther').checked = true;
    document.getElementById('fContract').checked = true;
  }
  loadResumes();
  loadApplied();
  // Restore any jobs still in server memory from a previous search
  fetch('/results?resume_set=' + resumeSet).then(r=>r.json()).then(d=>{
    if(d.jobs && d.jobs.length){
      allJobs = d.jobs;
      applyFilters();
      document.getElementById('progressRow').style.display = 'none';
    }
  });
};

function loadResumes(){
  fetch('/resumes?resume_set=' + resumeSet).then(r=>r.json()).then(d=>{
    const label = resumeSet === 'contract' ? 'Contract' : 'FT';
    document.getElementById('resumeCount').textContent = d.resumes.length + ' resumes · ' + label;
  });
}

// ── Theme ──────────────────────────────────────────────────────────────────
function toggleTheme(){
  const h = document.documentElement;
  const dark = h.getAttribute('data-theme') === 'dark';
  h.setAttribute('data-theme', dark ? 'light' : 'dark');
  document.getElementById('tIco').textContent = dark ? '🌙' : '☀️';
}

// ── Mode ──────────────────────────────────────────────────────────────────
function setMode(m){
  searchMode = m;
  document.getElementById('modeRegular').classList.toggle('active', m === 'regular');
  document.getElementById('modeGoogle').classList.toggle('active', m === 'google');
}

function setHours(h){
  searchHours = h;
  [24,48,72,96,120].forEach(v=>{
    document.getElementById('hours'+v).classList.toggle('active', v===h);
  });
}

function setResumeSet(s){
  if(resumeSet === s) return;  // no change
  resumeSet = s;
  localStorage.setItem('resumeSet', s);
  document.getElementById('modeFT').classList.toggle('active', s==='ft');
  document.getElementById('modeContract').classList.toggle('active', s==='contract');
  // Contract mode: show only contract jobs automatically
  if(s === 'contract'){
    document.getElementById('fFulltime').checked = false;
    document.getElementById('fOther').checked = true;
    document.getElementById('fContract').checked = true;
  } else {
    document.getElementById('fFulltime').checked = true;
    document.getElementById('fOther').checked = true;
    document.getElementById('fContract').checked = true;
  }
  // Clear results so old mode's jobs never mix with new mode
  allJobs = [];
  document.getElementById('resultsBody').innerHTML = '<tr class="empty-row"><td colspan="11">Switched to ' + (s==='contract'?'Contract':'FT') + ' mode — run a new search 🚀</td></tr>';
  document.getElementById('resultCount').textContent = '';
  document.getElementById('tabResultsBadge').textContent = '';
  document.getElementById('progressRow').style.display = 'none';
  fetch('/reset', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({resume_set: s})});  // clear this mode's server state only
  applyFilters();
  loadResumes();
  loadApplied();
}

// ── Search ──────────────────────────────────────────────────────────────────
let logCollapsed = false;
let lastLogCount = 0;

function startSearch(){
  document.getElementById('searchBtn').disabled = true;
  document.getElementById('stopBtn').style.display = 'flex';
  document.getElementById('progressRow').style.display = 'flex';
  document.getElementById('logboxWrap').classList.add('show');
  document.getElementById('logBox').innerHTML = '';
  document.getElementById('logSpin').style.animation = 'spin 1s linear infinite';
  document.getElementById('resultsBody').innerHTML = '<tr class="empty-row"><td colspan="11">Searching…</td></tr>';
  allJobs = [];
  lastLogCount = 0;

  fetch('/search', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({mode: searchMode, hours: searchHours, resume_set: resumeSet})
  });

  pollTimer = setInterval(pollProgress, 1200);
}

function stopSearch(){
  clearInterval(pollTimer);
  document.getElementById('searchBtn').disabled = false;
  document.getElementById('stopBtn').style.display = 'none';
  document.getElementById('logSpin').style.animation = 'none';
}

function toggleLog(){
  logCollapsed = !logCollapsed;
  const box = document.getElementById('logBox');
  const btn = document.querySelector('.log-toggle');
  box.style.display = logCollapsed ? 'none' : '';
  btn.textContent = logCollapsed ? 'expand ▼' : 'collapse ▲';
}

function pollProgress(){
  fetch('/progress?resume_set=' + resumeSet).then(r=>r.json()).then(d=>{
    renderProgress(d);
    renderLogs(d.logs || []);
    if(d.done){
      clearInterval(pollTimer);
      document.getElementById('searchBtn').disabled = false;
      document.getElementById('stopBtn').style.display = 'none';
      document.getElementById('logSpin').style.animation = 'none';
      loadResults();
    }
  });
}

function renderLogs(logs){
  if(logs.length === lastLogCount) return;
  const box = document.getElementById('logBox');
  const newLogs = logs.slice(lastLogCount);
  lastLogCount = logs.length;
  newLogs.forEach(msg => {
    const div = document.createElement('div');
    let cls = 'log-line';
    if(msg.startsWith('✅') || msg.includes('Done') || msg.includes('complete')) cls += ' ok';
    else if(msg.startsWith('🚀') || msg.startsWith('🤖') || msg.startsWith('📊')) cls += ' start';
    else if(msg.startsWith('⚠️')) cls += ' warn';
    else if(msg.includes('✗') || msg.includes('error')) cls += ' err';
    div.className = cls;
    const t = new Date().toLocaleTimeString('en',{hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false});
    div.textContent = '[' + t + '] ' + msg;
    box.appendChild(div);
  });
  if(!logCollapsed) box.scrollTop = box.scrollHeight;
}

function renderProgress(d){
  const row = document.getElementById('progressRow');
  const icons = {linkedin:'🔵',indeed:'🟣',glassdoor:'🟢',zip_recruiter:'🟠',google:'🔴'};
  const names = {linkedin:'LinkedIn',indeed:'Indeed',glassdoor:'Glassdoor',zip_recruiter:'ZipRecruiter',google:'Google Jobs'};
  let html = '';
  for(const [p, info] of Object.entries(d.platforms)){
    const ico = icons[p] || '⚪';
    const name = names[p] || p;
    let statusHtml = '';
    if(info.status === 'pending') statusHtml = '<span class="plat-status status-pending">Waiting</span>';
    else if(info.status === 'running') statusHtml = '<span class="plat-status status-running"><span class="spin">⟳</span> Running</span>';
    else statusHtml = `<span class="plat-status status-done">✓ ${info.count}</span>`;
    html += `<div class="plat-card">
      <span class="plat-icon">${ico}</span>
      <div><div class="plat-name">${name}</div><div class="plat-count">${info.status==='done'?info.count+' found':''}</div></div>
      ${statusHtml}
    </div>`;
  }
  if(d.scoring){
    html += `<div class="plat-card" style="border-color:var(--accent)">
      <span class="plat-icon">🤖</span>
      <div><div class="plat-name">AI Scoring</div><div class="plat-count">${d.total} jobs</div></div>
      <span class="plat-status status-running"><span class="spin">⟳</span> Scoring</span>
    </div>`;
  }
  row.innerHTML = html;
}

function loadResults(){
  fetch('/results?resume_set=' + resumeSet).then(r=>r.json()).then(d=>{
    allJobs = d.jobs || [];
    applyFilters();
    document.getElementById('progressRow').style.display = 'none';
  });
}

// ── Filters ──────────────────────────────────────────────────────────────────
function jobMatches(j, q, fRemote, fHybrid, fOnsite, fUnknown, fFT, fCT, fOther, fLoc, fScore, activePlats){
  if(q && !( (j.title||'').toLowerCase().includes(q) ||
             (j.company||'').toLowerCase().includes(q) ||
             (j.location||'').toLowerCase().includes(q) )) return false;
  const m = (j.work_model||'Unknown');
  if(m==='Remote'  && !fRemote)  return false;
  if(m==='Hybrid'  && !fHybrid)  return false;
  if(m==='Onsite'  && !fOnsite)  return false;
  if(m==='Unknown' && !fUnknown) return false;
  const jt = (j.job_type||'').toLowerCase();
  const isFT = jt.includes('full');
  const isCT = jt.includes('contract') || jt.includes('temp') || jt.includes('part');
  if(isFT && !fFT) return false;
  if(isCT && !fCT) return false;
  if(!isFT && !isCT && !fOther) return false;
  if(fLoc && !(j.location||'').toLowerCase().includes(fLoc)) return false;
  if((j.match_score||0) < fScore) return false;
  if(!activePlats.has(j.platform)) return false;
  return true;
}

function applyFilters(){
  const q = document.getElementById('globalSearch').value.toLowerCase();
  const fRemote  = document.getElementById('fRemote').checked;
  const fHybrid  = document.getElementById('fHybrid').checked;
  const fOnsite  = document.getElementById('fOnsite').checked;
  const fUnknown = document.getElementById('fUnknown').checked;
  const fFT      = document.getElementById('fFulltime').checked;
  const fCT      = document.getElementById('fContract').checked;
  const fOther   = document.getElementById('fOther').checked;
  const fLoc     = document.getElementById('fLocation').value.toLowerCase();
  const fScore   = parseInt(document.getElementById('fScore').value);
  const platChecks = [...document.querySelectorAll('.plat-check')];
  const activePlats = new Set(platChecks.filter(c=>c.checked).map(c=>c.value));

  // Tag every job as matched or dimmed — never hide
  const matchedUrls = new Set();
  allJobs.forEach(j=>{
    if(jobMatches(j, q, fRemote, fHybrid, fOnsite, fUnknown, fFT, fCT, fOther, fLoc, fScore, activePlats))
      matchedUrls.add(j.url||j.title+'|'+j.company);
  });

  // Sort: matched jobs first (by sortCol), then dimmed jobs after
  const sorted = [...allJobs].sort((a,b)=>{
    const aM = matchedUrls.has(a.url||a.title+'|'+a.company);
    const bM = matchedUrls.has(b.url||b.title+'|'+b.company);
    if(aM !== bM) return aM ? -1 : 1;
    let va = a[sortCol]||'', vb = b[sortCol]||'';
    if(typeof va === 'number' && typeof vb === 'number') return sortDir*(va-vb);
    return sortDir * String(va).localeCompare(String(vb));
  });

  const matchCount = matchedUrls.size;
  document.getElementById('resultCount').textContent =
    matchCount + ' highlighted / ' + allJobs.length + ' total jobs';
  document.getElementById('tabResultsBadge').textContent = allJobs.length ? `(${allJobs.length})` : '';
  renderTable(sorted, matchedUrls);
}

const ALL_CHECKS = ['fRemote','fHybrid','fOnsite','fUnknown','fFulltime','fContract','fOther'];

function selectAll(){
  document.getElementById('globalSearch').value = '';
  ALL_CHECKS.forEach(id => document.getElementById(id).checked = true);
  document.querySelectorAll('.plat-check').forEach(c => c.checked = true);
  document.getElementById('fLocation').value = '';
  document.getElementById('fScore').value = 40;
  document.getElementById('scoreVal').textContent = '40+';
  applyFilters();
}

function deselectAll(){
  ALL_CHECKS.forEach(id => document.getElementById(id).checked = false);
  document.querySelectorAll('.plat-check').forEach(c => c.checked = false);
  applyFilters();
}

// ── URL Job Fetch ──────────────────────────────────────────────────────────────
function fetchJobByUrl(){
  const url = document.getElementById('urlInput').value.trim();
  if(!url) return;
  const btn = document.getElementById('urlFetchBtn');
  const status = document.getElementById('urlFetchStatus');
  btn.disabled = true;
  btn.textContent = '⏳ Fetching…';
  status.textContent = 'Fetching job details…';
  fetch('/fetch_job', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({url, resume_set: resumeSet})
  }).then(r=>r.json()).then(d=>{
    if(d.error){
      status.textContent = '⚠️ ' + d.error;
    } else {
      d.job.pinned = true;
      allJobs = allJobs.filter(j => !j.pinned || j.url !== d.job.url);
      allJobs.unshift(d.job);
      applyFilters();
      document.getElementById('urlInput').value = '';
      status.textContent = '✅ Job added at the top!';
      setTimeout(()=>{ status.textContent = ''; }, 3000);
    }
    btn.disabled = false;
    btn.textContent = 'Add Job';
  }).catch(()=>{
    status.textContent = '⚠️ Failed — try again';
    btn.disabled = false;
    btn.textContent = 'Add Job';
  });
}

function stepScore(delta){
  const el = document.getElementById('fScore');
  el.value = Math.min(100, Math.max(0, parseInt(el.value) + delta));
  updateScoreLabel();
  applyFilters();
}

function updateScoreLabel(){
  document.getElementById('scoreVal').textContent = document.getElementById('fScore').value + '+';
}

// ── Sort ──────────────────────────────────────────────────────────────────
function sortBy(col){
  if(sortCol === col) sortDir *= -1;
  else { sortCol = col; sortDir = -1; }
  // Update header arrows
  document.querySelectorAll('th[id^="th"]').forEach(th=>{
    th.classList.remove('sorted');
    const arrow = th.querySelector('.sort-arrow');
    if(arrow) arrow.textContent = '↕';
  });
  const thMap = {match_score:'thScore',title:'thTitle',company:'thCompany',
    work_model:'thModel',job_type:'thType',platform:'thPlat',date_posted:'thDate'};
  const thId = thMap[col];
  if(thId){
    const th = document.getElementById(thId);
    th.classList.add('sorted');
    th.querySelector('.sort-arrow').textContent = sortDir === -1 ? '↓' : '↑';
  }
  applyFilters();
}

// ── Render tables ──────────────────────────────────────────────────────────────
function scoreBadge(n){
  const cls = n >= 75 ? 'score-hi' : n >= 50 ? 'score-mid' : 'score-lo';
  return `<span class="score-badge ${cls}">${n}</span>`;
}
function modelBadge(m){
  const map = {Remote:'b-remote',Hybrid:'b-hybrid',Onsite:'b-onsite',Unknown:'b-unknown'};
  const label = m === 'Unknown' ? 'Not Specified' : m;
  return `<span class="badge ${map[m]||'b-unknown'}">${label}</span>`;
}
function typeBadge(t){
  const lc = (t||'').toLowerCase();
  const cls = lc.includes('contract')||lc.includes('temp') ? 'b-ct' : 'b-ft';
  return `<span class="badge ${cls}">${t||'Full-time'}</span>`;
}
function platLabel(p){
  const map={linkedin:'LinkedIn',indeed:'Indeed',glassdoor:'Glassdoor',zip_recruiter:'ZipRecruiter',google:'Google'};
  return map[p]||p;
}

const appliedUrls = new Set();
// Persist viewedUrls in localStorage so it survives page refresh
const viewedUrls = new Set(JSON.parse(localStorage.getItem('viewedUrls')||'[]'));

function renderTable(jobs, matchedUrls){
  const tbody = document.getElementById('resultsBody');
  // Pinned jobs always show at top regardless of mode/filters
  const pinned = jobs.filter(j => j.pinned);
  const rest = resumeSet === 'contract'
    ? jobs.filter(j => !j.pinned && matchedUrls.has(j.url||j.title+'|'+j.company))
    : jobs.filter(j => !j.pinned);
  const displayJobs = [...pinned, ...rest];
  if(!displayJobs.length){
    tbody.innerHTML = '<tr class="empty-row"><td colspan="11">No jobs yet</td></tr>';
    return;
  }
  tbody.innerHTML = displayJobs.map((j)=>{
    const isApplied = appliedUrls.has(j.url);
    const isViewed = !isApplied && viewedUrls.has(j.url);
    const btnCls = isApplied ? 'link-btn applied' : isViewed ? 'link-btn viewed' : 'link-btn';
    const btnTxt = isApplied ? '✓ Applied' : isViewed ? '👁 Viewed' : '↗ View';
    const resumeShort = (j.best_resume||'').replace(/\.(pdf|docx)$/i,'').substring(0,18);
    const key = j.url||j.title+'|'+j.company;
    const dimmed = !j.pinned && matchedUrls && !matchedUrls.has(key) ? ' class="row-dimmed"' : '';
    const pinnedCls = j.pinned ? ' class="row-pinned"' : dimmed;
    const titlePrefix = j.pinned ? '📌 ' : '';
    return `<tr${pinnedCls}>
      <td>${scoreBadge(j.match_score||0)}</td>
      <td class="td-title" title="${esc(j.title)}">${titlePrefix}${esc(j.title)}</td>
      <td class="td-company" title="${esc(j.company)}">${esc(j.company)}</td>
      <td class="td-loc" title="${esc(j.location)}">${esc(j.location)||'—'}</td>
      <td>${modelBadge(j.work_model||'Unknown')}</td>
      <td>${typeBadge(j.job_type)}</td>
      <td style="font-size:10px;color:var(--muted);white-space:nowrap">${esc(j.salary)||'—'}</td>
      <td style="font-size:10px;color:var(--muted);max-width:110px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${esc(j.best_resume)}">${esc(resumeShort)}</td>
      <td style="font-size:10px">${platLabel(j.platform)}</td>
      <td style="font-size:10px;color:var(--muted)">${esc(j.date_posted)||'—'}</td>
      <td><button class="${btnCls}" onclick='openJob(${JSON.stringify(j)})'>${btnTxt}</button></td>
    </tr>`;
  }).join('');
}

function renderApplied(){
  const q = (document.getElementById('appliedSearch').value||'').toLowerCase();
  const filtered = appliedJobs.filter(j=>
    !q || (j.title||'').toLowerCase().includes(q) ||
    (j.company||'').toLowerCase().includes(q) ||
    (j.location||'').toLowerCase().includes(q)
  );
  const tbody = document.getElementById('appliedBody');
  if(!filtered.length){
    tbody.innerHTML = '<tr class="empty-row"><td colspan="10">No applied jobs yet</td></tr>';
    return;
  }
  tbody.innerHTML = filtered.map(j=>`<tr>
    <td>${scoreBadge(j.match_score||0)}</td>
    <td class="td-title" title="${esc(j.title)}">${esc(j.title)}</td>
    <td class="td-company">${esc(j.company)}</td>
    <td class="td-loc">${esc(j.location)||'—'}</td>
    <td>${modelBadge(j.work_model||'Unknown')}</td>
    <td>${typeBadge(j.job_type)}</td>
    <td style="font-size:10px;color:var(--muted)">${esc(j.salary)||'—'}</td>
    <td style="font-size:10px">${platLabel(j.platform)}</td>
    <td style="font-size:10px;color:var(--muted)">${esc(j.applied_date)||'—'}</td>
    <td>${j.url ? `<a href="${esc(j.url)}" target="_blank" class="link-btn applied" style="display:inline-block;text-decoration:none">✓ Applied</a>` : '—'}</td>
  </tr>`).join('');
}

function esc(s){
  return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── Apply modal ──────────────────────────────────────────────────────────────
function openJob(job){
  if(job.url){
    window.open(job.url, '_blank');
    // If already applied, just open — no modal
    if(appliedUrls.has(job.url)) return;
    viewedUrls.add(job.url);
    localStorage.setItem('viewedUrls', JSON.stringify([...viewedUrls]));
  }
  pendingJob = job;
  document.getElementById('applyModalText').textContent =
    `"${job.title}" at ${job.company} — did you apply?`;
  document.getElementById('applyOverlay').classList.add('show');
}

function confirmApply(yes){
  document.getElementById('applyOverlay').classList.remove('show');
  const job = pendingJob;
  pendingJob = null;
  if(yes && job){
    fetch('/applied', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({...job, resume_set: resumeSet})
    }).then(r=>r.json()).then(()=>{
      if(job.url) appliedUrls.add(job.url);
      loadApplied();
      applyFilters();
    });
  } else {
    applyFilters(); // re-render so "👁 Viewed" shows immediately on "Not yet"
  }
}

function hardRefresh(){
  localStorage.removeItem('viewedUrls');
  fetch('/reset', {method:'POST'}).then(()=>{ location.reload(); });  // hard refresh resets both modes
}

// Close modal on overlay click

// ── Applied jobs ──────────────────────────────────────────────────────────────
function loadApplied(){
  // Fetch all applied URLs (any mode) so the ✓ Applied button shows correctly in results
  fetch('/applied').then(r=>r.json()).then(d=>{
    appliedUrls.clear();
    (d.jobs||[]).forEach(j=>{ if(j.url) appliedUrls.add(j.url); });
  });
  // Fetch mode-specific jobs for the tabs
  fetch('/applied?resume_set=' + resumeSet).then(r=>r.json()).then(d=>{
    appliedJobs = d.jobs || [];
    document.getElementById('tabAppliedBadge').textContent = appliedJobs.length ? `(${appliedJobs.length})` : '';
    const today = new Date().toISOString().slice(0,10);
    const todayJobs = appliedJobs.filter(j=>(j.applied_date||'').startsWith(today));
    document.getElementById('tabTodayBadge').textContent = todayJobs.length ? `(${todayJobs.length})` : '';
    renderApplied();
    renderAppliedToday();
  });
}

function renderAppliedToday(){
  const today = new Date().toISOString().slice(0,10);
  const jobs = appliedJobs.filter(j=>(j.applied_date||'').startsWith(today));
  const tbody = document.getElementById('todayBody');
  if(!jobs.length){
    tbody.innerHTML = '<tr class="empty-row"><td colspan="10">No jobs applied today yet</td></tr>';
    return;
  }
  tbody.innerHTML = jobs.map(j=>`<tr>
    <td>${scoreBadge(j.match_score||0)}</td>
    <td class="td-title" title="${esc(j.title)}">${esc(j.title)}</td>
    <td class="td-company">${esc(j.company)}</td>
    <td class="td-loc">${esc(j.location)||'—'}</td>
    <td>${modelBadge(j.work_model||'Unknown')}</td>
    <td>${typeBadge(j.job_type)}</td>
    <td style="font-size:10px;color:var(--muted)">${esc(j.salary)||'—'}</td>
    <td style="font-size:10px">${platLabel(j.platform)}</td>
    <td style="font-size:10px;color:var(--muted)">${esc(j.applied_date)||'—'}</td>
    <td>${j.url ? `<a href="${esc(j.url)}" target="_blank" class="link-btn applied" style="display:inline-block;text-decoration:none">✓ Applied</a>` : '—'}</td>
  </tr>`).join('');
}

// ── Tabs ──────────────────────────────────────────────────────────────────
function switchTab(tab){
  currentTab = tab;
  document.getElementById('tabResults').classList.toggle('active', tab==='results');
  document.getElementById('tabApplied').classList.toggle('active', tab==='applied');
  document.getElementById('tabToday').classList.toggle('active', tab==='today');
  document.getElementById('panelResults').style.display = tab==='results' ? '' : 'none';
  document.getElementById('panelApplied').style.display = tab==='applied' ? '' : 'none';
  document.getElementById('panelToday').style.display = tab==='today' ? '' : 'none';
  if(tab==='applied' || tab==='today') loadApplied();
}
</script>
</body>
</html>"""


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    resp = make_response(HTML)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    return resp


@app.route("/search", methods=["POST"])
def search():
    data = request.get_json(silent=True) or {}
    mode = data.get("mode", "regular")
    hours = int(data.get("hours", 24))
    resume_set = data.get("resume_set", "ft")
    if not searcher.get_state(resume_set)["running"]:
        searcher.start_search(mode, hours, resume_set)
    return json.dumps({"status": "started"}), 200, {"Content-Type": "application/json"}


@app.route("/progress")
def progress():
    resume_set = request.args.get("resume_set", "ft")
    return json.dumps(searcher.get_state(resume_set)), 200, {"Content-Type": "application/json"}


@app.route("/results")
def results():
    resume_set = request.args.get("resume_set", "ft")
    jobs = searcher.get_jobs(resume_set)
    return json.dumps({"jobs": jobs}), 200, {"Content-Type": "application/json"}


@app.route("/applied", methods=["GET", "POST"])
def applied():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        resume_set = data.pop("resume_set", "ft")
        saved = tracker.save_applied(data, resume_set)
        return json.dumps({"status": "saved" if saved else "already_exists"}), 200, {"Content-Type": "application/json"}
    else:
        resume_set = request.args.get("resume_set") or None
        jobs = tracker.get_applied(resume_set)
        return json.dumps({"jobs": jobs}), 200, {"Content-Type": "application/json"}


@app.route("/reset", methods=["POST"])
def reset():
    data = request.get_json(silent=True) or {}
    resume_set = data.get("resume_set") or request.args.get("resume_set")
    if resume_set:
        searcher.reset_state(resume_set)
    else:
        searcher.reset_state("ft")
        searcher.reset_state("contract")
    return json.dumps({"status": "reset"}), 200, {"Content-Type": "application/json"}


@app.route("/fetch_job", methods=["POST"])
def fetch_job():
    import re as _re
    import requests as _req
    from anthropic import Anthropic
    from config import ANTHROPIC_API_KEY
    from scorer import score_jobs_batch

    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()
    resume_set = data.get("resume_set", "ft")

    if not url:
        return json.dumps({"error": "No URL provided"}), 400, {"Content-Type": "application/json"}

    # Fetch the page
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
        resp = _req.get(url, headers=headers, timeout=12, allow_redirects=True)
        raw_text = resp.text
    except Exception as e:
        return json.dumps({"error": f"Could not fetch URL: {str(e)[:80]}"}), 200, {"Content-Type": "application/json"}

    # Strip HTML tags and collapse whitespace
    clean = _re.sub(r"<[^>]+>", " ", raw_text)
    clean = _re.sub(r"\s+", " ", clean).strip()[:4000]

    # Use Claude Haiku to extract job fields
    try:
        client = Anthropic(api_key=ANTHROPIC_API_KEY)
        msg = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=600,
            messages=[{"role": "user", "content": f"""Extract job details from this job posting text and return ONLY a JSON object with these exact keys:
title, company, location, work_model (one of: Remote/Hybrid/Onsite/Unknown), job_type (e.g. Full-time/Contract/Part-time), salary (empty string if not found), description (first 400 chars of job description).

Job posting text:
{clean}

Return only valid JSON, no explanation."""}]
        )
        import re as _re2
        raw = msg.content[0].text.strip()
        # Strip markdown code fences if present
        raw = _re2.sub(r"^```(?:json)?\s*", "", raw, flags=_re2.MULTILINE)
        raw = _re2.sub(r"```\s*$", "", raw, flags=_re2.MULTILINE).strip()
        # Extract first JSON object in case there's surrounding text
        m = _re2.search(r"\{.*\}", raw, _re2.DOTALL)
        raw = m.group(0) if m else raw
        job = json.loads(raw)
    except Exception as e:
        return json.dumps({"error": f"Could not parse job: {str(e)[:80]}"}), 200, {"Content-Type": "application/json"}

    # Fill required fields
    job.update({
        "url": url,
        "platform": "manual",
        "date_posted": "",
        "searched_role": "Manual",
        "match_score": 0,
        "best_resume": "",
    })

    # Score against resumes
    try:
        scored = score_jobs_batch([job], resume_set)
        job = scored[0]
    except Exception:
        pass

    return json.dumps({"job": job}), 200, {"Content-Type": "application/json"}


@app.route("/resumes")
def resumes():
    resume_set = request.args.get("resume_set", "ft")
    names = list_resume_names(resume_set)
    return json.dumps({"resumes": names}), 200, {"Content-Type": "application/json"}


if __name__ == "__main__":
    print(f"Starting Job Finder UI at http://127.0.0.1:{PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)
