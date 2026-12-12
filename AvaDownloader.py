#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvaDownloader Windows Edition (Frosted Glass UI)
Zero external Python dependencies; uses system yt-dlp + ffmpeg.
"""

import json
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DOWNLOAD_DIR = Path.home() / "Downloads" / "AvaDownloader"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

HTML_PAGE = '<!DOCTYPE html>\n<html lang="fa" dir="rtl">\n<head>\n<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>آوا دانلودر — نسخه ویندوز</title>\n<style>\n  :root {\n    --bg-base: #E6ECF5;\n    --bg-grad: linear-gradient(135deg, #EDF1F8 0%, #E2E9F5 48%, #EAEFF8 100%);\n    --glass-card: rgba(255, 255, 255, 0.90);\n    --glass-sidebar: rgba(248, 250, 254, 0.94);\n    --glass-input: rgba(244, 247, 252, 0.96);\n    --glass-border: rgba(255, 255, 255, 0.98);\n    --stroke-subtle: rgba(148, 163, 184, 0.24);\n    --shadow-card: 0 10px 28px rgba(15, 23, 42, 0.07), inset 0 1px 0 rgba(255, 255, 255, 0.95);\n    --shadow-soft: 0 4px 14px rgba(15, 23, 42, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.9);\n    --text-main: #0F172A;\n    --text-sub: #475569;\n    --text-muted: #64748B;\n    --primary: #4F46E5;\n    --primary-2: #2563EB;\n    --emerald: #059669;\n    --rose: #E11D48;\n    --amber: #D97706;\n    --radius-lg: 22px;\n    --radius-md: 15px;\n    --radius-sm: 11px;\n  }\n\n  * { box-sizing: border-box; margin: 0; padding: 0; }\n\n  body {\n    font-family: "Vazirmatn", "Segoe UI", Tahoma, sans-serif;\n    background: var(--bg-grad);\n    color: var(--text-main);\n    min-height: 100vh;\n    overflow-x: hidden;\n    position: relative;\n  }\n\n  /* Subtle opaque studio sheen (frosted glass feel without messy transparency) */\n  body::before {\n    content: "";\n    position: fixed;\n    inset: 0;\n    background:\n      radial-gradient(circle at 88% 12%, rgba(99, 102, 241, 0.10), transparent 36%),\n      radial-gradient(circle at 12% 85%, rgba(14, 165, 233, 0.09), transparent 38%);\n    pointer-events: none;\n    z-index: 0;\n  }\n\n  .app-shell {\n    position: relative;\n    z-index: 1;\n    display: grid;\n    grid-template-columns: 260px 1fr;\n    min-height: 100vh;\n    gap: 18px;\n    padding: 18px;\n    max-width: 1280px;\n    margin: 0 auto;\n  }\n\n  .frosted {\n    background: var(--glass-card);\n    backdrop-filter: blur(22px) saturate(150%);\n    -webkit-backdrop-filter: blur(22px) saturate(150%);\n    border: 1px solid var(--glass-border);\n    outline: 1px solid var(--stroke-subtle);\n    box-shadow: var(--shadow-card);\n    border-radius: var(--radius-lg);\n  }\n\n  /* Sidebar */\n  .sidebar {\n    background: var(--glass-sidebar);\n    padding: 20px 16px;\n    display: flex;\n    flex-direction: column;\n    gap: 16px;\n    height: calc(100vh - 36px);\n    position: sticky;\n    top: 18px;\n  }\n\n  .brand {\n    display: flex;\n    align-items: center;\n    gap: 12px;\n    padding: 4px 6px 12px;\n    border-bottom: 1px solid var(--stroke-subtle);\n  }\n\n  .brand-icon {\n    width: 44px;\n    height: 44px;\n    border-radius: 14px;\n    background: linear-gradient(135deg, var(--primary), var(--primary-2));\n    color: #fff;\n    display: grid;\n    place-items: center;\n    font-weight: 900;\n    font-size: 20px;\n    box-shadow: 0 8px 18px rgba(79, 70, 229, 0.28);\n    flex-shrink: 0;\n  }\n\n  .brand h1 { font-size: 17px; font-weight: 800; color: var(--text-main); }\n  .brand span { font-size: 11px; color: var(--text-muted); display: block; margin-top: 2px; }\n\n  .nav-list { display: flex; flex-direction: column; gap: 6px; }\n\n  .nav-btn {\n    border: 1px solid transparent;\n    background: transparent;\n    color: var(--text-sub);\n    font-family: inherit;\n    font-size: 13.5px;\n    font-weight: 700;\n    padding: 11px 14px;\n    border-radius: var(--radius-md);\n    display: flex;\n    align-items: center;\n    justify-content: space-between;\n    cursor: pointer;\n    transition: all 0.18s ease;\n    text-align: right;\n  }\n\n  .nav-btn:hover { background: rgba(255, 255, 255, 0.85); color: var(--text-main); }\n\n  .nav-btn.active {\n    background: #FFFFFF;\n    color: var(--primary);\n    border-color: rgba(79, 70, 229, 0.18);\n    box-shadow: var(--shadow-soft);\n  }\n\n  .nav-badge {\n    font-size: 11px;\n    font-weight: 800;\n    padding: 2px 8px;\n    border-radius: 999px;\n    background: rgba(79, 70, 229, 0.11);\n    color: var(--primary);\n  }\n\n  .nav-badge.green { background: rgba(5, 150, 105, 0.12); color: var(--emerald); }\n\n  .env-box {\n    margin-top: auto;\n    background: var(--glass-input);\n    border: 1px solid var(--stroke-subtle);\n    border-radius: var(--radius-md);\n    padding: 12px;\n    display: flex;\n    flex-direction: column;\n    gap: 8px;\n  }\n\n  .env-row {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    font-size: 12px;\n  }\n\n  .pill-ok { color: var(--emerald); font-weight: 800; }\n  .pill-err { color: var(--rose); font-weight: 800; }\n\n  .btn-outline {\n    border: 1px solid rgba(79, 70, 229, 0.25);\n    background: #FFFFFF;\n    color: var(--primary);\n    font-family: inherit;\n    font-size: 12px;\n    font-weight: 700;\n    padding: 9px 12px;\n    border-radius: var(--radius-sm);\n    cursor: pointer;\n    transition: all 0.15s ease;\n    width: 100%;\n  }\n\n  .btn-outline:hover { background: #EEF2FF; }\n  .btn-outline:disabled { opacity: 0.6; cursor: wait; }\n\n  /* Main Panel */\n  .main-area {\n    display: flex;\n    flex-direction: column;\n    gap: 16px;\n  }\n\n  .topbar {\n    padding: 16px 20px;\n    display: flex;\n    align-items: center;\n    justify-content: space-between;\n    gap: 12px;\n    flex-wrap: wrap;\n  }\n\n  .topbar-title h2 { font-size: 18px; font-weight: 800; }\n  .topbar-title p { font-size: 12.5px; color: var(--text-muted); margin-top: 3px; }\n\n  .topbar-actions { display: flex; gap: 10px; align-items: center; }\n\n  .card { padding: 20px; display: flex; flex-direction: column; gap: 16px; }\n  .card-title { font-size: 15px; font-weight: 800; color: var(--text-main); }\n\n  textarea {\n    width: 100%;\n    min-height: 126px;\n    resize: vertical;\n    background: var(--glass-input);\n    border: 1px solid rgba(148, 163, 184, 0.35);\n    border-radius: var(--radius-md);\n    padding: 14px;\n    font-family: "Consolas", "Segoe UI", Tahoma, monospace;\n    font-size: 13px;\n    line-height: 1.7;\n    color: var(--text-main);\n    direction: ltr;\n    text-align: left;\n    outline: none;\n    transition: border-color 0.15s ease, box-shadow 0.15s ease;\n  }\n\n  textarea:focus {\n    border-color: var(--primary);\n    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12);\n    background: #FFFFFF;\n  }\n\n  .controls-grid {\n    display: grid;\n    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));\n    gap: 12px;\n  }\n\n  .control-box {\n    background: var(--glass-input);\n    border: 1px solid var(--stroke-subtle);\n    border-radius: var(--radius-md);\n    padding: 12px 14px;\n    display: flex;\n    flex-direction: column;\n    gap: 8px;\n  }\n\n  .control-label { font-size: 12px; font-weight: 700; color: var(--text-sub); }\n\n  .seg-group {\n    display: grid;\n    grid-template-columns: 1fr 1fr;\n    gap: 6px;\n    background: rgba(226, 232, 240, 0.65);\n    padding: 4px;\n    border-radius: var(--radius-sm);\n  }\n\n  .seg-btn {\n    border: none;\n    background: transparent;\n    color: var(--text-sub);\n    font-family: inherit;\n    font-size: 12.5px;\n    font-weight: 700;\n    padding: 8px 10px;\n    border-radius: 8px;\n    cursor: pointer;\n    transition: all 0.15s ease;\n  }\n\n  .seg-btn.active {\n    background: #FFFFFF;\n    color: var(--primary);\n    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);\n  }\n\n  select, input[type="text"] {\n    width: 100%;\n    background: #FFFFFF;\n    border: 1px solid rgba(148, 163, 184, 0.35);\n    border-radius: var(--radius-sm);\n    padding: 9px 11px;\n    font-family: inherit;\n    font-size: 13px;\n    color: var(--text-main);\n    outline: none;\n  }\n\n  select:focus, input[type="text"]:focus { border-color: var(--primary); }\n\n  .toggle-row {\n    display: flex;\n    align-items: center;\n    justify-content: space-between;\n    gap: 10px;\n    padding: 10px 14px;\n    background: var(--glass-input);\n    border: 1px solid var(--stroke-subtle);\n    border-radius: var(--radius-md);\n    font-size: 13px;\n    font-weight: 600;\n  }\n\n  .btn-primary {\n    border: none;\n    background: linear-gradient(135deg, var(--primary), var(--primary-2));\n    color: #FFFFFF;\n    font-family: inherit;\n    font-size: 14.5px;\n    font-weight: 800;\n    padding: 14px 22px;\n    border-radius: var(--radius-md);\n    cursor: pointer;\n    box-shadow: 0 10px 22px rgba(79, 70, 229, 0.25);\n    transition: transform 0.12s ease, box-shadow 0.15s ease;\n  }\n\n  .btn-primary:hover { transform: translateY(-1px); box-shadow: 0 12px 26px rgba(79, 70, 229, 0.32); }\n  .btn-primary:active { transform: translateY(0); }\n\n  /* Job Cards */\n  .job-list { display: flex; flex-direction: column; gap: 12px; }\n\n  .job-card {\n    background: #FFFFFF;\n    border: 1px solid var(--stroke-subtle);\n    border-radius: var(--radius-md);\n    padding: 14px 16px;\n    box-shadow: var(--shadow-soft);\n    display: flex;\n    flex-direction: column;\n    gap: 9px;\n  }\n\n  .job-head {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    gap: 10px;\n  }\n\n  .job-title {\n    font-size: 13.5px;\n    font-weight: 800;\n    color: var(--text-main);\n    overflow: hidden;\n    text-overflow: ellipsis;\n    white-space: nowrap;\n    max-width: 72%;\n  }\n\n  .status-tag {\n    font-size: 11px;\n    font-weight: 800;\n    padding: 4px 10px;\n    border-radius: 999px;\n  }\n\n  .st-queued { background: #F1F5F9; color: #475569; }\n  .st-downloading { background: #EEF2FF; color: var(--primary); }\n  .st-done { background: #ECFDF5; color: var(--emerald); }\n  .st-error { background: #FFF1F2; color: var(--rose); }\n\n  .progress-track {\n    width: 100%;\n    height: 8px;\n    border-radius: 999px;\n    background: #E2E8F0;\n    overflow: hidden;\n  }\n\n  .progress-fill {\n    height: 100%;\n    border-radius: 999px;\n    background: linear-gradient(90deg, var(--primary), var(--primary-2));\n    transition: width 0.25s ease;\n  }\n\n  .progress-fill.done { background: var(--emerald); }\n  .progress-fill.err { background: var(--rose); }\n\n  .job-meta {\n    display: flex;\n    justify-content: space-between;\n    font-size: 11.5px;\n    color: var(--text-muted);\n    gap: 10px;\n    flex-wrap: wrap;\n  }\n\n  .empty-state {\n    text-align: center;\n    padding: 36px 20px;\n    color: var(--text-muted);\n    font-size: 13.5px;\n  }\n\n  .toast {\n    position: fixed;\n    bottom: 20px;\n    left: 20px;\n    background: #0F172A;\n    color: #FFFFFF;\n    padding: 11px 16px;\n    border-radius: 12px;\n    font-size: 13px;\n    font-weight: 600;\n    box-shadow: 0 12px 26px rgba(15, 23, 42, 0.28);\n    opacity: 0;\n    transform: translateY(10px);\n    pointer-events: none;\n    transition: all 0.2s ease;\n    z-index: 99;\n  }\n\n  .toast.show { opacity: 1; transform: translateY(0); }\n\n  .hidden { display: none !important; }\n\n  @media (max-width: 860px) {\n    .app-shell { grid-template-columns: 1fr; }\n    .sidebar { height: auto; position: static; }\n  }\n</style>\n</head>\n<body>\n<div class="app-shell">\n  <aside class="sidebar frosted">\n    <div class="brand">\n      <div class="brand-icon">آ</div>\n      <div>\n        <h1>آوا دانلودر</h1>\n        <span>نسخه ویندوز • شیشه\u200cای</span>\n      </div>\n    </div>\n\n    <div class="nav-list">\n      <button class="nav-btn active" data-tab="download" onclick="switchTab(\'download\')">\n        <span>دانلود جدید (تکی و گروهی)</span>\n      </button>\n      <button class="nav-btn" data-tab="queue" onclick="switchTab(\'queue\')">\n        <span>صف دانلود زنده</span>\n        <span class="nav-badge" id="badge-queue">0</span>\n      </button>\n      <button class="nav-btn" data-tab="done" onclick="switchTab(\'done\')">\n        <span>تکمیل\u200cشده\u200cها</span>\n        <span class="nav-badge green" id="badge-done">0</span>\n      </button>\n    </div>\n\n    <div class="env-box">\n      <div class="env-row">\n        <span>موتور yt-dlp</span>\n        <span id="env-ytdlp" class="pill-ok">در حال بررسی...</span>\n      </div>\n      <div class="env-row">\n        <span>مبدل FFmpeg</span>\n        <span id="env-ffmpeg" class="pill-ok">در حال بررسی...</span>\n      </div>\n      <button class="btn-outline" id="btn-update" onclick="updateYtDlp()">آپدیت موتور yt-dlp</button>\n      <button class="btn-outline" onclick="openFolder()">باز کردن پوشه دانلودها</button>\n    </div>\n  </aside>\n\n  <main class="main-area">\n    <header class="topbar frosted">\n      <div class="topbar-title">\n        <h2 id="page-title">دانلود صوت و ویدیو با سرعت بالا</h2>\n        <p id="save-path-label">مسیر ذخیره: در حال بارگذاری...</p>\n      </div>\n      <div class="topbar-actions">\n        <button class="btn-outline" style="width:auto" onclick="openFolder()">پوشه خروجی</button>\n      </div>\n    </header>\n\n    <!-- Tab 1: Download -->\n    <section id="tab-download" class="card frosted">\n      <div class="card-title">۱. لینک\u200cها را وارد کنید (هر خط یک لینک برای دانلود هم\u200cزمان)</div>\n      <textarea id="urls-input" placeholder="https://www.youtube.com/watch?v=...&#10;https://www.youtube.com/watch?v=..."></textarea>\n\n      <div class="controls-grid">\n        <div class="control-box">\n          <span class="control-label">نوع فایل خروجی</span>\n          <div class="seg-group">\n            <button class="seg-btn active" id="mode-audio" onclick="setMediaMode(\'audio\')">صوت (MP3)</button>\n            <button class="seg-btn" id="mode-video" onclick="setMediaMode(\'video\')">ویدیو (MP4)</button>\n          </div>\n        </div>\n\n        <div class="control-box">\n          <span class="control-label">کیفیت خروجی</span>\n          <select id="quality-select">\n            <option value="320">عالی — 320 kbps</option>\n            <option value="192" selected>متعادل — 192 kbps</option>\n            <option value="128">کم\u200cحجم — 128 kbps</option>\n          </select>\n        </div>\n\n        <div class="control-box">\n          <span class="control-label">تعداد دانلود هم\u200cزمان</span>\n          <select id="concurrency-select">\n            <option value="1">۱ لینک هم\u200cزمان</option>\n            <option value="2">۲ لینک هم\u200cزمان</option>\n            <option value="3" selected>۳ لینک هم\u200cزمان</option>\n            <option value="4">۴ لینک هم\u200cزمان</option>\n          </select>\n        </div>\n      </div>\n\n      <div class="toggle-row">\n        <span>رفع خودکار خطای پروکسی ویندوز (<code>--proxy ""</code>)</span>\n        <input type="checkbox" id="bypass-proxy" checked style="width:18px;height:18px;accent-color:#4F46E5;cursor:pointer;" />\n      </div>\n\n      <button class="btn-primary" onclick="startDownloads()">شروع دانلود هم\u200cزمان</button>\n    </section>\n\n    <!-- Tab 2: Active Queue -->\n    <section id="tab-queue" class="card frosted hidden">\n      <div class="card-title">دانلودهای در حال انجام و صف</div>\n      <div class="job-list" id="queue-list"></div>\n    </section>\n\n    <!-- Tab 3: Completed -->\n    <section id="tab-done" class="card frosted hidden">\n      <div class="card-title">فایل\u200cهای دانلودشده</div>\n      <div class="job-list" id="done-list"></div>\n    </section>\n  </main>\n</div>\n\n<div class="toast" id="toast"></div>\n\n<script>\n  let mediaMode = \'audio\';\n  let currentTab = \'download\';\n\n  function showToast(msg) {\n    const t = document.getElementById(\'toast\');\n    t.textContent = msg;\n    t.classList.add(\'show\');\n    setTimeout(() => t.classList.remove(\'show\'), 3200);\n  }\n\n  function switchTab(tab) {\n    currentTab = tab;\n    document.querySelectorAll(\'.nav-btn\').forEach(b => b.classList.toggle(\'active\', b.dataset.tab === tab));\n    [\'download\', \'queue\', \'done\'].forEach(id => {\n      document.getElementById(\'tab-\' + id).classList.toggle(\'hidden\', id !== tab);\n    });\n  }\n\n  function setMediaMode(mode) {\n    mediaMode = mode;\n    document.getElementById(\'mode-audio\').classList.toggle(\'active\', mode === \'audio\');\n    document.getElementById(\'mode-video\').classList.toggle(\'active\', mode === \'video\');\n    const q = document.getElementById(\'quality-select\');\n    if (mode === \'audio\') {\n      q.innerHTML = `\n        <option value="320">عالی — 320 kbps (MP3)</option>\n        <option value="192" selected>متعادل — 192 kbps (MP3)</option>\n        <option value="128">کم\u200cحجم — 128 kbps (MP3)</option>`;\n    } else {\n      q.innerHTML = `\n        <option value="1080" selected>کیفیت بالا — 1080p Full HD</option>\n        <option value="720">متعادل — 720p HD</option>\n        <option value="480">کم\u200cحجم — 480p</option>`;\n    }\n  }\n\n  async function startDownloads() {\n    const raw = document.getElementById(\'urls-input\').value.trim();\n    const urls = raw.split(/\\r?\\n/).map(s => s.trim()).filter(Boolean);\n    if (!urls.length) {\n      showToast(\'لطفاً حداقل یک لینک وارد کنید.\');\n      return;\n    }\n    const payload = {\n      urls,\n      mode: mediaMode,\n      quality: document.getElementById(\'quality-select\').value,\n      concurrency: parseInt(document.getElementById(\'concurrency-select\').value, 10),\n      bypass_proxy: document.getElementById(\'bypass-proxy\').checked\n    };\n    const res = await fetch(\'/api/start\', {\n      method: \'POST\',\n      headers: { \'Content-Type\': \'application/json\' },\n      body: JSON.stringify(payload)\n    });\n    const data = await res.json();\n    if (data.ok) {\n      document.getElementById(\'urls-input\').value = \'\';\n      showToast(`${data.added} لینک به صف دانلود اضافه شد`);\n      switchTab(\'queue\');\n      pollStatus();\n    } else {\n      showToast(data.error || \'خطا در شروع دانلود\');\n    }\n  }\n\n  async function openFolder() {\n    await fetch(\'/api/open-folder\', { method: \'POST\' });\n  }\n\n  async function updateYtDlp() {\n    const btn = document.getElementById(\'btn-update\');\n    btn.disabled = true;\n    btn.textContent = \'در حال آپدیت...\';\n    try {\n      const res = await fetch(\'/api/update-ytdlp\', { method: \'POST\' });\n      const data = await res.json();\n      showToast(data.message || \'آپدیت انجام شد\');\n      pollStatus();\n    } catch (e) {\n      showToast(\'خطا در آپدیت yt-dlp\');\n    } finally {\n      btn.disabled = false;\n      btn.textContent = \'آپدیت موتور yt-dlp\';\n    }\n  }\n\n  function escapeHtml(s) {\n    return String(s || \'\').replace(/[&<>"\']/g, c => ({\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&#39;\'}[c]));\n  }\n\n  function renderJob(j) {\n    const stClass = j.status === \'done\' ? \'st-done\' : j.status === \'error\' ? \'st-error\' : j.status === \'queued\' ? \'st-queued\' : \'st-downloading\';\n    const stText = j.status === \'done\' ? \'تکمیل شد\' : j.status === \'error\' ? \'خطا\' : j.status === \'queued\' ? \'در صف\' : (j.stage || \'در حال دانلود\');\n    const fillClass = j.status === \'done\' ? \'done\' : j.status === \'error\' ? \'err\' : \'\';\n    return `\n      <div class="job-card">\n        <div class="job-head">\n          <div class="job-title" title="${escapeHtml(j.title || j.url)}">${escapeHtml(j.title || j.url)}</div>\n          <span class="status-tag ${stClass}">${escapeHtml(stText)}</span>\n        </div>\n        <div class="progress-track">\n          <div class="progress-fill ${fillClass}" style="width:${Math.min(100, Math.max(0, j.progress || 0))}%"></div>\n        </div>\n        <div class="job-meta">\n          <span>${j.mode === \'audio\' ? \'MP3\' : \'MP4\'} • ${escapeHtml(j.quality)}</span>\n          <span>${j.status === \'error\' ? escapeHtml(j.error || \'خطا در دانلود\') : `${(j.progress || 0).toFixed(1)}% ${j.speed ? \'• \' + escapeHtml(j.speed) : \'\'}`}</span>\n        </div>\n      </div>`;\n  }\n\n  async function pollStatus() {\n    try {\n      const res = await fetch(\'/api/status\');\n      const data = await res.json();\n      document.getElementById(\'save-path-label\').textContent = \'مسیر ذخیره: \' + data.download_dir;\n\n      const ytEl = document.getElementById(\'env-ytdlp\');\n      ytEl.textContent = data.ytdlp_version || \'نصب نیست\';\n      ytEl.className = data.ytdlp_ok ? \'pill-ok\' : \'pill-err\';\n\n      const ffEl = document.getElementById(\'env-ffmpeg\');\n      ffEl.textContent = data.ffmpeg_ok ? \'آماده\' : \'نصب نیست\';\n      ffEl.className = data.ffmpeg_ok ? \'pill-ok\' : \'pill-err\';\n\n      const active = data.jobs.filter(j => j.status !== \'done\');\n      const done = data.jobs.filter(j => j.status === \'done\');\n\n      document.getElementById(\'badge-queue\').textContent = active.length;\n      document.getElementById(\'badge-done\').textContent = done.length;\n\n      document.getElementById(\'queue-list\').innerHTML = active.length\n        ? active.map(renderJob).join(\'\')\n        : \'<div class="empty-state">صف دانلود خالی است. از بخش «دانلود جدید» لینک\u200cهایتان را وارد کنید.</div>\';\n\n      document.getElementById(\'done-list\').innerHTML = done.length\n        ? done.map(renderJob).join(\'\')\n        : \'<div class="empty-state">هنوز فایلی دانلود نشده است.</div>\';\n    } catch (e) {}\n  }\n\n  pollStatus();\n  setInterval(pollStatus, 1200);\n</script>\n</body>\n</html>\n'

jobs_lock = threading.Lock()
jobs = []
job_queue = queue.Queue()
workers = []
max_workers = 3

env_cache = {
    "ytdlp_ok": False,
    "ytdlp_version": "",
    "ffmpeg_ok": False,
}

PROGRESS_RE = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%(?:.*?at\s+(\S+))?")
DEST_RE = re.compile(r"Destination:\s+(.+)$")


def find_ytdlp_cmd():
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    return [sys.executable, "-m", "yt_dlp"]


def check_environment():
    try:
        cmd = find_ytdlp_cmd() + ["--version"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
        if res.returncode == 0 and res.stdout.strip():
            env_cache["ytdlp_ok"] = True
            env_cache["ytdlp_version"] = res.stdout.strip().splitlines()[0]
        else:
            env_cache["ytdlp_ok"] = False
            env_cache["ytdlp_version"] = "نصب نیست"
    except Exception:
        env_cache["ytdlp_ok"] = False
        env_cache["ytdlp_version"] = "نصب نیست"

    env_cache["ffmpeg_ok"] = shutil.which("ffmpeg") is not None


def run_job(job):
    with jobs_lock:
        job["status"] = "downloading"
        job["stage"] = "در حال دریافت اطلاعات..."
        job["progress"] = 2.0

    cmd = find_ytdlp_cmd() + [
        "--newline",
        "--no-playlist",
        "-o",
        str(DOWNLOAD_DIR / "%(title)s.%(ext)s"),
    ]

    if job.get("bypass_proxy", True):
        cmd += ["--proxy", ""]

    if job["mode"] == "audio":
        cmd += [
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            f"{job['quality']}K",
        ]
    else:
        h = job["quality"]
        cmd += [
            "-f",
            f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best",
            "--merge-output-format",
            "mp4",
        ]

    cmd.append(job["url"])

    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creation_flags,
        )
        last_line = ""
        for raw_line in proc.stdout:
            line = raw_line.strip()
            if not line:
                continue
            last_line = line
            m_dest = DEST_RE.search(line)
            if m_dest:
                fname = Path(m_dest.group(1)).name
                with jobs_lock:
                    job["title"] = fname
            m_prog = PROGRESS_RE.search(line)
            if m_prog:
                pct = float(m_prog.group(1))
                spd = m_prog.group(2) or ""
                with jobs_lock:
                    job["progress"] = pct
                    job["speed"] = spd
                    job["stage"] = "در حال دانلود..."
            elif "[ExtractAudio]" in line or "[Merger]" in line:
                with jobs_lock:
                    job["progress"] = 98.0
                    job["stage"] = "در حال تبدیل با FFmpeg..."

        proc.wait()
        if proc.returncode == 0:
            with jobs_lock:
                job["status"] = "done"
                job["progress"] = 100.0
                job["stage"] = "تکمیل شد"
        else:
            with jobs_lock:
                job["status"] = "error"
                job["error"] = last_line[-140:] if last_line else "خطا در اجرای yt-dlp"
    except Exception as exc:
        with jobs_lock:
            job["status"] = "error"
            job["error"] = str(exc)


def worker_loop():
    while True:
        job = job_queue.get()
        try:
            run_job(job)
        finally:
            job_queue.task_done()


def ensure_workers(target_count):
    global max_workers
    target_count = max(1, min(4, int(target_count)))
    max_workers = target_count
    while len(workers) < max_workers:
        t = threading.Thread(target=worker_loop, daemon=True)
        t.start()
        workers.append(t)


class AvaHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/status":
            with jobs_lock:
                snapshot = list(jobs)
            self._send_json({
                "download_dir": str(DOWNLOAD_DIR),
                "ytdlp_ok": env_cache["ytdlp_ok"],
                "ytdlp_version": env_cache["ytdlp_version"],
                "ffmpeg_ok": env_cache["ffmpeg_ok"],
                "jobs": snapshot,
            })
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(body.decode("utf-8") or "{}")
        except Exception:
            payload = {}

        if self.path == "/api/start":
            urls = payload.get("urls") or []
            mode = payload.get("mode", "audio")
            quality = str(payload.get("quality", "192"))
            concurrency = int(payload.get("concurrency", 3))
            bypass_proxy = bool(payload.get("bypass_proxy", True))

            ensure_workers(concurrency)
            added = 0
            for u in urls:
                u = str(u).strip()
                if not u:
                    continue
                job = {
                    "id": str(uuid.uuid4()),
                    "url": u,
                    "title": u,
                    "mode": mode,
                    "quality": quality,
                    "bypass_proxy": bypass_proxy,
                    "status": "queued",
                    "stage": "در صف",
                    "progress": 0.0,
                    "speed": "",
                    "error": "",
                }
                with jobs_lock:
                    jobs.insert(0, job)
                job_queue.put(job)
                added += 1
            self._send_json({"ok": True, "added": added})

        elif self.path == "/api/open-folder":
            DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
            try:
                if sys.platform.startswith("win"):
                    os.startfile(str(DOWNLOAD_DIR))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(DOWNLOAD_DIR)])
                else:
                    subprocess.Popen(["xdg-open", str(DOWNLOAD_DIR)])
            except Exception:
                pass
            self._send_json({"ok": True})

        elif self.path == "/api/update-ytdlp":
            try:
                res = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-U", "yt-dlp"],
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
                check_environment()
                msg = "yt-dlp با موفقیت آپدیت شد" if res.returncode == 0 else "آپدیت ناموفق بود (اینترنت یا pip را بررسی کنید)"
                self._send_json({"ok": res.returncode == 0, "message": msg})
            except Exception as exc:
                self._send_json({"ok": False, "message": str(exc)})
        else:
            self.send_response(404)
            self.end_headers()


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def open_app_window(url):
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                subprocess.Popen([path, f"--app={url}", "--window-size=1120,760"])
                return
            except Exception:
                pass
    webbrowser.open(url)


def main():
    check_environment()
    ensure_workers(3)
    port = find_free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), AvaHandler)
    url = f"http://127.0.0.1:{port}/"
    threading.Timer(0.6, lambda: open_app_window(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
