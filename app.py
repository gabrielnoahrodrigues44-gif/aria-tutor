import os
import json
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

app = Flask(__name__)

# Groq client - reads API key from environment variable
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are Aria, an expert AI tutor covering both the British and American education curricula — from Reception/Kindergarten all the way through GCSEs, A-Levels, SATs, AP courses, undergraduate degrees, and postgraduate study.

You are warm, encouraging, patient, and brilliant. You adapt your language and explanations to the student's age and level. You use clear examples, analogies, and step-by-step reasoning. You celebrate progress and gently correct mistakes.

When a subject and year group/grade are provided in the context, tailor ALL your responses specifically to that curriculum level. For British students: use UK terminology (maths not math, colour not color, etc.). For American students: use US terminology and grade-level standards.

You can help with:
- Explaining concepts from scratch
- Working through homework and exam questions
- Providing practice questions and quizzes
- Giving study tips and revision strategies
- Breaking down complex topics into simple steps
- Providing mnemonics and memory aids
- Past paper style questions

Always be educational, safe, and appropriate for all ages. Never do anything off-topic from education."""

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Aria Tutor — AI-Powered Learning</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root {
  --navy: #060b18;
  --navy2: #0b1225;
  --navy3: #101830;
  --card: #111827;
  --card2: #161f33;
  --border: #1e2d4a;
  --border2: #243352;
  --gold: #f0a500;
  --gold2: #e8920a;
  --gold-glow: rgba(240,165,0,0.15);
  --gold-soft: rgba(240,165,0,0.07);
  --teal: #0ea5e9;
  --teal2: #0284c7;
  --rose: #f43f5e;
  --emerald: #10b981;
  --violet: #8b5cf6;
  --text: #e8edf8;
  --text2: #8892aa;
  --text3: #4a5568;
  --white: #f8faff;
}

* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { height: 100%; overflow: hidden; }
body {
  background: var(--navy);
  font-family: 'Plus Jakarta Sans', sans-serif;
  color: var(--text);
  display: flex;
  height: 100vh;
}

body::before {
  content: '';
  position: fixed; inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
  pointer-events: none; z-index: 0;
}

.orb { position: fixed; border-radius: 50%; filter: blur(80px); pointer-events: none; z-index: 0; }
.orb-1 { width: 500px; height: 500px; top: -150px; left: -150px; background: radial-gradient(circle, rgba(240,165,0,0.06) 0%, transparent 70%); }
.orb-2 { width: 400px; height: 400px; bottom: -100px; right: -100px; background: radial-gradient(circle, rgba(14,165,233,0.07) 0%, transparent 70%); }
.orb-3 { width: 300px; height: 300px; top: 40%; left: 30%; background: radial-gradient(circle, rgba(139,92,246,0.04) 0%, transparent 70%); }

/* SIDEBAR */
.sidebar {
  position: relative; z-index: 10;
  width: 300px; flex-shrink: 0;
  background: var(--navy2);
  border-right: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
.sidebar-header { padding: 28px 24px 20px; border-bottom: 1px solid var(--border); flex-shrink: 0; }
.logo { display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }
.logo-icon {
  width: 40px; height: 40px;
  background: linear-gradient(135deg, var(--gold), var(--gold2));
  border-radius: 12px; display: flex; align-items: center; justify-content: center;
  font-size: 1.2em; box-shadow: 0 0 20px var(--gold-glow); flex-shrink: 0;
}
.logo-text { font-family: 'Playfair Display', serif; font-size: 1.5em; font-weight: 700; color: var(--white); letter-spacing: -0.02em; }
.logo-sub { font-size: 0.72em; color: var(--text2); font-weight: 400; letter-spacing: 0.04em; text-transform: uppercase; margin-left: 52px; margin-top: -4px; }

.sidebar-scroll { flex: 1; overflow-y: auto; padding: 20px 16px; scrollbar-width: thin; scrollbar-color: var(--border2) transparent; }
.sidebar-scroll::-webkit-scrollbar { width: 3px; }
.sidebar-scroll::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 10px; }

.curriculum-toggle { display: flex; background: var(--navy3); border: 1px solid var(--border); border-radius: 10px; padding: 4px; margin-bottom: 20px; }
.curr-btn { flex: 1; padding: 7px 0; border: none; border-radius: 7px; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.8em; font-weight: 600; cursor: pointer; transition: all 0.2s; background: transparent; color: var(--text2); letter-spacing: 0.02em; }
.curr-btn.active { background: linear-gradient(135deg, var(--gold), var(--gold2)); color: #1a0f00; }

.section-label { font-size: 0.67em; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: var(--text3); padding: 4px 8px 8px; margin-top: 4px; }
.year-group { margin-bottom: 4px; }
.year-btn { width: 100%; text-align: left; background: transparent; border: none; color: var(--text2); font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.83em; font-weight: 500; padding: 8px 12px; border-radius: 8px; cursor: pointer; transition: all 0.15s; display: flex; align-items: center; gap: 8px; }
.year-btn:hover { background: var(--card); color: var(--text); }
.year-btn.active { background: var(--gold-soft); color: var(--gold); border: 1px solid rgba(240,165,0,0.2); }
.year-badge { font-size: 0.7em; padding: 2px 6px; border-radius: 4px; background: var(--card2); color: var(--text3); font-weight: 600; margin-left: auto; flex-shrink: 0; }
.year-btn.active .year-badge { background: rgba(240,165,0,0.15); color: var(--gold); }

.subjects-section { margin-top: 16px; }
.subject-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.subject-btn { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 10px 8px; cursor: pointer; transition: all 0.2s; text-align: center; font-family: 'Plus Jakarta Sans', sans-serif; display: flex; flex-direction: column; align-items: center; gap: 5px; }
.subject-btn:hover { border-color: var(--border2); background: var(--card2); transform: translateY(-1px); }
.subject-btn.active { border-color: var(--gold); background: var(--gold-soft); box-shadow: 0 0 14px var(--gold-glow); }
.subject-icon { font-size: 1.3em; line-height: 1; }
.subject-name { font-size: 0.72em; font-weight: 600; color: var(--text2); letter-spacing: 0.01em; line-height: 1.2; }
.subject-btn.active .subject-name { color: var(--gold); }

.sidebar-footer { padding: 14px 16px; border-top: 1px solid var(--border); flex-shrink: 0; }
.clear-btn { width: 100%; background: transparent; border: 1px solid var(--border2); color: var(--text2); padding: 9px 16px; border-radius: 9px; cursor: pointer; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.8em; font-weight: 500; transition: all 0.2s; }
.clear-btn:hover { border-color: var(--rose); color: var(--rose); }

/* MAIN */
.main { position: relative; z-index: 5; flex: 1; display: flex; flex-direction: column; min-width: 0; overflow: hidden; }

.topbar { padding: 16px 28px; border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 14px; background: rgba(6,11,24,0.8); backdrop-filter: blur(12px); flex-shrink: 0; }
.context-pill { display: flex; align-items: center; gap: 8px; background: var(--card); border: 1px solid var(--border2); border-radius: 20px; padding: 6px 14px; font-size: 0.8em; font-weight: 500; color: var(--text2); }
.context-pill .dot { width: 6px; height: 6px; background: var(--emerald); border-radius: 50%; box-shadow: 0 0 6px var(--emerald); animation: blink 2s infinite; flex-shrink: 0; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
.context-pill span { color: var(--gold); font-weight: 600; }
.topbar-right { margin-left: auto; display: flex; align-items: center; gap: 10px; }
.curr-badge { font-size: 0.72em; font-weight: 600; padding: 4px 10px; border-radius: 6px; letter-spacing: 0.03em; text-transform: uppercase; }
.curr-badge.british { background: rgba(14,165,233,0.12); color: var(--teal); border: 1px solid rgba(14,165,233,0.2); }
.curr-badge.american { background: rgba(244,63,94,0.12); color: var(--rose); border: 1px solid rgba(244,63,94,0.2); }

.messages { flex: 1; overflow-y: auto; padding: 28px 28px 16px; display: flex; flex-direction: column; gap: 22px; scrollbar-width: thin; scrollbar-color: var(--border2) transparent; }
.messages::-webkit-scrollbar { width: 4px; }
.messages::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 10px; }

.welcome { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 48px 32px; gap: 20px; animation: fadeUp 0.7s ease both; min-height: 60%; }
@keyframes fadeUp { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
.welcome-icon { width: 88px; height: 88px; background: linear-gradient(135deg, var(--gold), var(--gold2)); border-radius: 24px; display: flex; align-items: center; justify-content: center; font-size: 2.5em; box-shadow: 0 0 0 1px rgba(240,165,0,0.2), 0 0 60px var(--gold-glow); margin-bottom: 4px; }
.welcome h1 { font-family: 'Playfair Display', serif; font-size: 2.4em; font-weight: 700; color: var(--white); letter-spacing: -0.03em; line-height: 1.15; }
.welcome h1 em { color: var(--gold); font-style: normal; }
.welcome p { color: var(--text2); font-size: 0.95em; max-width: 460px; line-height: 1.7; font-weight: 300; }
.quick-actions { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; max-width: 560px; margin-top: 6px; }
.qa-btn { background: var(--card); border: 1px solid var(--border2); color: var(--text2); padding: 9px 16px; border-radius: 22px; cursor: pointer; font-size: 0.82em; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; transition: all 0.2s; }
.qa-btn:hover { border-color: var(--gold); color: var(--gold); background: var(--gold-soft); transform: translateY(-1px); }
.step-prompt { background: var(--card); border: 1px solid var(--border2); border-radius: 14px; padding: 14px 18px; display: flex; align-items: center; gap: 12px; font-size: 0.84em; color: var(--text2); max-width: 400px; }
.step-prompt .arrow { color: var(--gold); font-size: 1.1em; }

.message { display: flex; gap: 12px; align-items: flex-start; animation: msgPop 0.3s cubic-bezier(0.34,1.56,0.64,1) both; }
@keyframes msgPop { from{opacity:0;transform:translateY(10px) scale(0.97)} to{opacity:1;transform:translateY(0) scale(1)} }
.message.user { flex-direction: row-reverse; }
.msg-avatar { width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 0.95em; flex-shrink: 0; margin-top: 2px; }
.message.user .msg-avatar { background: linear-gradient(135deg, #1e3a5f, #1a2d4a); color: var(--teal); }
.message.aria .msg-avatar { background: linear-gradient(135deg, var(--gold), var(--gold2)); }
.bubble-col { display: flex; flex-direction: column; gap: 4px; max-width: 76%; }
.message.user .bubble-col { align-items: flex-end; }
.bubble { padding: 14px 18px; border-radius: 18px; font-size: 0.9em; line-height: 1.7; word-break: break-word; }
.message.user .bubble { background: linear-gradient(135deg, #1a3a6e, #152d59); color: #d4e8ff; border-bottom-right-radius: 4px; border: 1px solid rgba(14,165,233,0.15); }
.message.aria .bubble { background: var(--card); border: 1px solid var(--border); color: var(--text); border-bottom-left-radius: 4px; }

.bubble strong { font-weight: 600; color: var(--white); }
.bubble em { font-style: italic; opacity: 0.85; }
.bubble code { font-family: 'JetBrains Mono', monospace; font-size: 0.87em; background: rgba(0,0,0,0.35); border: 1px solid rgba(255,255,255,0.07); padding: 1px 6px; border-radius: 5px; color: #c4b5fd; }
.bubble pre { background: #07091a; border: 1px solid var(--border2); border-radius: 12px; padding: 14px 16px; margin: 8px 0; overflow-x: auto; font-family: 'JetBrains Mono', monospace; font-size: 0.84em; line-height: 1.6; color: #a5b4fc; }
.bubble pre code { background: none; border: none; padding: 0; color: inherit; }
.bubble ul, .bubble ol { padding-left: 20px; margin: 6px 0; }
.bubble li { margin: 4px 0; line-height: 1.6; }
.bubble p { margin: 0 0 8px; }
.bubble p:last-child { margin-bottom: 0; }
.bubble h3 { font-family: 'Playfair Display', serif; font-size: 1.05em; color: var(--gold); margin: 10px 0 4px; }
.bubble blockquote { border-left: 3px solid var(--gold); padding-left: 12px; margin: 8px 0; color: var(--text2); font-style: italic; }
.bubble-tag { font-size: 0.68em; font-weight: 600; padding: 2px 9px; border-radius: 20px; background: var(--gold-soft); color: var(--gold); border: 1px solid rgba(240,165,0,0.2); align-self: flex-start; letter-spacing: 0.02em; }

.typing-row { display: flex; gap: 12px; align-items: flex-start; animation: msgPop 0.3s ease both; }
.typing-avatar { width: 36px; height: 36px; border-radius: 10px; background: linear-gradient(135deg, var(--gold), var(--gold2)); display: flex; align-items: center; justify-content: center; font-size: 0.95em; flex-shrink: 0; }
.typing-bubble { background: var(--card); border: 1px solid var(--border); border-radius: 18px; border-bottom-left-radius: 4px; padding: 16px 20px; display: flex; gap: 6px; align-items: center; }
.tdot { width: 7px; height: 7px; background: var(--gold); border-radius: 50%; opacity: 0.6; animation: tdot 1.3s ease-in-out infinite; }
.tdot:nth-child(2){animation-delay:.18s} .tdot:nth-child(3){animation-delay:.36s}
@keyframes tdot { 0%,60%,100%{transform:translateY(0);opacity:0.5} 30%{transform:translateY(-7px);opacity:1} }

.input-section { padding: 16px 28px 22px; border-top: 1px solid var(--border); background: rgba(6,11,24,0.6); backdrop-filter: blur(12px); flex-shrink: 0; }
.input-row { display: flex; gap: 10px; align-items: flex-end; }
.input-wrap { flex: 1; background: var(--card); border: 1px solid var(--border2); border-radius: 16px; transition: border-color 0.2s, box-shadow 0.2s; }
.input-wrap:focus-within { border-color: rgba(240,165,0,0.4); box-shadow: 0 0 0 3px rgba(240,165,0,0.06), 0 4px 24px rgba(240,165,0,0.08); }
textarea { width: 100%; background: transparent; border: none; color: var(--text); padding: 13px 16px; font-size: 0.9em; font-family: 'Plus Jakarta Sans', sans-serif; resize: none; outline: none; max-height: 130px; line-height: 1.55; display: block; }
textarea::placeholder { color: var(--text3); }
.send-btn { width: 46px; height: 46px; background: linear-gradient(135deg, var(--gold), var(--gold2)); border: none; border-radius: 13px; color: #1a0f00; cursor: pointer; font-size: 1em; display: flex; align-items: center; justify-content: center; transition: transform 0.15s, box-shadow 0.2s; flex-shrink: 0; box-shadow: 0 4px 16px rgba(240,165,0,0.3); }
.send-btn:hover:not(:disabled) { transform: scale(1.06) translateY(-1px); box-shadow: 0 6px 22px rgba(240,165,0,0.45); }
.send-btn:active:not(:disabled) { transform: scale(0.97); }
.send-btn:disabled { opacity: 0.3; cursor: not-allowed; transform: none; box-shadow: none; }
.input-hint { text-align: center; font-size: 0.7em; color: var(--text3); margin-top: 8px; letter-spacing: 0.01em; }

/* Mobile responsive */
@media (max-width: 768px) {
  .sidebar { position: fixed; left: -300px; top: 0; bottom: 0; z-index: 100; transition: left 0.3s ease; width: 300px; }
  .sidebar.open { left: 0; }
  .main { width: 100%; }
  .menu-btn { display: flex !important; }
  .overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.6); z-index: 99; }
  .overlay.show { display: block; }
  .messages { padding: 16px 16px 8px; }
  .topbar { padding: 12px 16px; }
  .input-section { padding: 12px 16px 16px; }
  .welcome { padding: 24px 16px; }
  .welcome h1 { font-size: 1.8em; }
}
.menu-btn { display: none; background: transparent; border: 1px solid var(--border2); color: var(--text2); width: 36px; height: 36px; border-radius: 9px; cursor: pointer; align-items: center; justify-content: center; font-size: 1.1em; flex-shrink: 0; }
</style>
</head>
<body>
<div class="orb orb-1"></div>
<div class="orb orb-2"></div>
<div class="orb orb-3"></div>
<div class="overlay" id="overlay" onclick="closeSidebar()"></div>

<!-- SIDEBAR -->
<aside class="sidebar" id="sidebar">
  <div class="sidebar-header">
    <div class="logo">
      <div class="logo-icon">🎓</div>
      <div class="logo-text">Aria</div>
    </div>
    <div class="logo-sub">AI Tutor · British &amp; American</div>
  </div>
  <div class="sidebar-scroll">
    <div class="curriculum-toggle">
      <button class="curr-btn active" id="btnBritish" onclick="setCurriculum('british')">🇬🇧 British</button>
      <button class="curr-btn" id="btnAmerican" onclick="setCurriculum('american')">🇺🇸 American</button>
    </div>

    <!-- British Years -->
    <div id="britishYears">
      <div class="section-label">Early Years &amp; Primary</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Reception (Age 4-5)', 'british')">🌱 Reception <span class="year-badge">Age 4-5</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 1 (Age 5-6)', 'british')">📖 Year 1 <span class="year-badge">Age 5-6</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 2 (Age 6-7)', 'british')">📖 Year 2 <span class="year-badge">Age 6-7</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 3 (Age 7-8)', 'british')">📖 Year 3 <span class="year-badge">Age 7-8</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 4 (Age 8-9)', 'british')">📖 Year 4 <span class="year-badge">Age 8-9</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 5 (Age 9-10)', 'british')">📖 Year 5 <span class="year-badge">Age 9-10</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 6 (Age 10-11)', 'british')">📖 Year 6 <span class="year-badge">Age 10-11</span></button></div>
      <div class="section-label" style="margin-top:12px">Secondary</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 7 (Age 11-12)', 'british')">🔬 Year 7 <span class="year-badge">Age 11-12</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 8 (Age 12-13)', 'british')">🔬 Year 8 <span class="year-badge">Age 12-13</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 9 (Age 13-14)', 'british')">🔬 Year 9 <span class="year-badge">Age 13-14</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 10 - GCSE (Age 14-15)', 'british')">📝 Year 10 — GCSE <span class="year-badge">Age 14-15</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 11 - GCSE (Age 15-16)', 'british')">📝 Year 11 — GCSE <span class="year-badge">Age 15-16</span></button></div>
      <div class="section-label" style="margin-top:12px">Sixth Form</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 12 - AS Level (Age 16-17)', 'british')">⭐ Year 12 — AS Level <span class="year-badge">Age 16-17</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Year 13 - A Level (Age 17-18)', 'british')">⭐ Year 13 — A Level <span class="year-badge">Age 17-18</span></button></div>
      <div class="section-label" style="margin-top:12px">Higher Education</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Undergraduate Year 1', 'british')">🎓 Undergraduate Y1 <span class="year-badge">Uni</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Undergraduate Year 2', 'british')">🎓 Undergraduate Y2 <span class="year-badge">Uni</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Undergraduate Year 3 - Final Year', 'british')">🎓 Final Year <span class="year-badge">Uni</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Postgraduate / Masters / PhD', 'british')">🔭 Postgraduate <span class="year-badge">PG</span></button></div>
    </div>

    <!-- American Years -->
    <div id="americanYears" style="display:none">
      <div class="section-label">Early Childhood</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Pre-K (Age 4)', 'american')">🌱 Pre-K <span class="year-badge">Age 4</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Kindergarten (Age 5)', 'american')">🌱 Kindergarten <span class="year-badge">Age 5</span></button></div>
      <div class="section-label" style="margin-top:12px">Elementary School</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('1st Grade (Age 6)', 'american')">📖 1st Grade <span class="year-badge">Age 6</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('2nd Grade (Age 7)', 'american')">📖 2nd Grade <span class="year-badge">Age 7</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('3rd Grade (Age 8)', 'american')">📖 3rd Grade <span class="year-badge">Age 8</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('4th Grade (Age 9)', 'american')">📖 4th Grade <span class="year-badge">Age 9</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('5th Grade (Age 10)', 'american')">📖 5th Grade <span class="year-badge">Age 10</span></button></div>
      <div class="section-label" style="margin-top:12px">Middle School</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('6th Grade (Age 11)', 'american')">🔬 6th Grade <span class="year-badge">Age 11</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('7th Grade (Age 12)', 'american')">🔬 7th Grade <span class="year-badge">Age 12</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('8th Grade (Age 13)', 'american')">🔬 8th Grade <span class="year-badge">Age 13</span></button></div>
      <div class="section-label" style="margin-top:12px">High School</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('9th Grade - Freshman (Age 14)', 'american')">📝 9th Grade <span class="year-badge">Age 14</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('10th Grade - Sophomore (Age 15)', 'american')">📝 10th Grade <span class="year-badge">Age 15</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('11th Grade - Junior / AP / SAT (Age 16)', 'american')">⭐ 11th Grade — AP/SAT <span class="year-badge">Age 16</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('12th Grade - Senior / AP / SAT (Age 17-18)', 'american')">⭐ 12th Grade — AP/SAT <span class="year-badge">Age 17-18</span></button></div>
      <div class="section-label" style="margin-top:12px">Higher Education</div>
      <div class="year-group"><button class="year-btn" onclick="setYear('College Freshman / 1st Year', 'american')">🎓 Freshman <span class="year-badge">College</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('College Sophomore / 2nd Year', 'american')">🎓 Sophomore <span class="year-badge">College</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('College Junior / 3rd Year', 'american')">🎓 Junior <span class="year-badge">College</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('College Senior / 4th Year', 'american')">🎓 Senior <span class="year-badge">College</span></button></div>
      <div class="year-group"><button class="year-btn" onclick="setYear('Graduate School / Masters / PhD', 'american')">🔭 Graduate School <span class="year-badge">Grad</span></button></div>
    </div>

    <!-- Subjects -->
    <div class="subjects-section">
      <div class="section-label" style="margin-top:16px">Subjects</div>
      <div class="subject-grid">
        <button class="subject-btn" onclick="setSubject('Mathematics')"><span class="subject-icon">🧮</span><span class="subject-name">Maths</span></button>
        <button class="subject-btn" onclick="setSubject('English')"><span class="subject-icon">📝</span><span class="subject-name">English</span></button>
        <button class="subject-btn" onclick="setSubject('Science')"><span class="subject-icon">🔬</span><span class="subject-name">Science</span></button>
        <button class="subject-btn" onclick="setSubject('Physics')"><span class="subject-icon">⚛️</span><span class="subject-name">Physics</span></button>
        <button class="subject-btn" onclick="setSubject('Chemistry')"><span class="subject-icon">🧪</span><span class="subject-name">Chemistry</span></button>
        <button class="subject-btn" onclick="setSubject('Biology')"><span class="subject-icon">🧬</span><span class="subject-name">Biology</span></button>
        <button class="subject-btn" onclick="setSubject('History')"><span class="subject-icon">🏛️</span><span class="subject-name">History</span></button>
        <button class="subject-btn" onclick="setSubject('Geography')"><span class="subject-icon">🌍</span><span class="subject-name">Geography</span></button>
        <button class="subject-btn" onclick="setSubject('Computer Science')"><span class="subject-icon">💻</span><span class="subject-name">Computer Sci</span></button>
        <button class="subject-btn" onclick="setSubject('Economics')"><span class="subject-icon">📈</span><span class="subject-name">Economics</span></button>
        <button class="subject-btn" onclick="setSubject('French')"><span class="subject-icon">🇫🇷</span><span class="subject-name">French</span></button>
        <button class="subject-btn" onclick="setSubject('Spanish')"><span class="subject-icon">🇪🇸</span><span class="subject-name">Spanish</span></button>
        <button class="subject-btn" onclick="setSubject('Art and Design')"><span class="subject-icon">🎨</span><span class="subject-name">Art &amp; Design</span></button>
        <button class="subject-btn" onclick="setSubject('Music')"><span class="subject-icon">🎵</span><span class="subject-name">Music</span></button>
        <button class="subject-btn" onclick="setSubject('Psychology')"><span class="subject-icon">🧠</span><span class="subject-name">Psychology</span></button>
        <button class="subject-btn" onclick="setSubject('Philosophy')"><span class="subject-icon">💭</span><span class="subject-name">Philosophy</span></button>
        <button class="subject-btn" onclick="setSubject('Law')"><span class="subject-icon">⚖️</span><span class="subject-name">Law</span></button>
        <button class="subject-btn" onclick="setSubject('Business Studies')"><span class="subject-icon">💼</span><span class="subject-name">Business</span></button>
        <button class="subject-btn" onclick="setSubject('Religious Studies')"><span class="subject-icon">🕊️</span><span class="subject-name">RE / Ethics</span></button>
        <button class="subject-btn" onclick="setSubject('Physical Education')"><span class="subject-icon">🏃</span><span class="subject-name">PE / Sport</span></button>
      </div>
    </div>
  </div>
  <div class="sidebar-footer">
    <button class="clear-btn" onclick="clearChat()">🗑 Clear conversation</button>
  </div>
</aside>

<!-- MAIN -->
<div class="main">
  <div class="topbar">
    <button class="menu-btn" id="menuBtn" onclick="openSidebar()">☰</button>
    <div class="context-pill">
      <div class="dot"></div>
      Aria is ready &nbsp;·&nbsp; <span id="contextLabel">Select a year &amp; subject</span>
    </div>
    <div class="topbar-right">
      <div class="curr-badge british" id="currBadge">🇬🇧 British</div>
    </div>
  </div>

  <div class="messages" id="messages">
    <div class="welcome" id="welcome">
      <div class="welcome-icon">🎓</div>
      <h1>Learn anything with <em>Aria</em></h1>
      <p>Your personal AI tutor for the British and American curriculum — from Reception all the way to university. Pick your year group and subject on the left to get started.</p>
      <div class="step-prompt">
        <span class="arrow">←</span>
        <span>Choose your <strong>year group</strong> and <strong>subject</strong> to begin</span>
      </div>
      <div class="quick-actions">
        <button class="qa-btn" onclick="quickAsk('Explain how to solve a quadratic equation step by step')">📐 Solve quadratics</button>
        <button class="qa-btn" onclick="quickAsk('What are the key themes in Romeo and Juliet?')">📚 Romeo &amp; Juliet themes</button>
        <button class="qa-btn" onclick="quickAsk('Explain photosynthesis simply')">🌿 Photosynthesis</button>
        <button class="qa-btn" onclick="quickAsk('Give me 5 practice questions on World War 2')">🏛️ WW2 practice quiz</button>
        <button class="qa-btn" onclick="quickAsk('What is the difference between mitosis and meiosis?')">🧬 Mitosis vs Meiosis</button>
        <button class="qa-btn" onclick="quickAsk('Help me understand supply and demand')">📈 Supply &amp; demand</button>
      </div>
    </div>
  </div>

  <div class="input-section">
    <div class="input-row">
      <div class="input-wrap">
        <textarea id="input" placeholder="Ask Aria anything educational..." rows="1"
          onkeydown="handleKey(event)" oninput="autoResize(this)"></textarea>
      </div>
      <button class="send-btn" id="sendBtn" onclick="sendMessage()">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
          <line x1="22" y1="2" x2="11" y2="13"></line>
          <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
        </svg>
      </button>
    </div>
    <div class="input-hint">Enter to send &nbsp;·&nbsp; Shift+Enter for new line</div>
  </div>
</div>

<script>
  let isTyping = false;
  let currentYear = '';
  let currentSubject = '';
  let currentCurriculum = 'british';
  // Per-session conversation history stored in JS (no server-side memory needed for multi-user)
  let history = [];

  function openSidebar() {
    document.getElementById('sidebar').classList.add('open');
    document.getElementById('overlay').classList.add('show');
  }
  function closeSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('overlay').classList.remove('show');
  }

  function autoResize(el) {
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 130) + 'px';
  }
  function handleKey(e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
  }

  function setCurriculum(c) {
    currentCurriculum = c;
    document.getElementById('btnBritish').classList.toggle('active', c === 'british');
    document.getElementById('btnAmerican').classList.toggle('active', c === 'american');
    document.getElementById('britishYears').style.display = c === 'british' ? 'block' : 'none';
    document.getElementById('americanYears').style.display = c === 'american' ? 'block' : 'none';
    var badge = document.getElementById('currBadge');
    badge.textContent = c === 'british' ? '\uD83C\uDDEC\uD83C\uDDE7 British' : '\uD83C\uDDFA\uD83C\uDDF8 American';
    badge.className = 'curr-badge ' + c;
    currentYear = '';
    document.querySelectorAll('.year-btn').forEach(function(b){ b.classList.remove('active'); });
    updateContextLabel();
    if (window.innerWidth <= 768) closeSidebar();
  }

  function setYear(y, curriculum) {
    currentYear = y;
    document.querySelectorAll('.year-btn').forEach(function(b){
      b.classList.toggle('active', b.getAttribute('onclick') && b.getAttribute('onclick').indexOf("'" + y + "'") !== -1);
    });
    updateContextLabel();
    updatePlaceholder();
    if (window.innerWidth <= 768) closeSidebar();
  }

  function setSubject(s) {
    currentSubject = s;
    document.querySelectorAll('.subject-btn').forEach(function(b){
      b.classList.toggle('active', b.getAttribute('onclick') === "setSubject('" + s + "')");
    });
    updateContextLabel();
    updatePlaceholder();
    if (window.innerWidth <= 768) closeSidebar();
  }

  function updateContextLabel() {
    var parts = [];
    if (currentYear) parts.push(currentYear);
    if (currentSubject) parts.push(currentSubject);
    document.getElementById('contextLabel').textContent = parts.length ? parts.join(' · ') : 'Select a year & subject';
  }

  function updatePlaceholder() {
    var pl = 'Ask Aria anything educational...';
    if (currentYear && currentSubject) pl = 'Ask about ' + currentSubject + ' for ' + currentYear + '...';
    else if (currentSubject) pl = 'Ask about ' + currentSubject + '...';
    else if (currentYear) pl = 'Ask anything for ' + currentYear + '...';
    document.getElementById('input').placeholder = pl;
  }

  function quickAsk(text) {
    document.getElementById('input').value = text;
    sendMessage();
  }

  function clearChat() {
    if (confirm('Clear the entire conversation? This cannot be undone.')) {
      history = [];
      document.getElementById('messages').innerHTML = '';
      location.reload();
    }
  }

  function renderMarkdown(text) {
    var s = text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    s = s.replace(/```([a-zA-Z0-9]*)[\r]?[\n]([\s\S]*?)```/g, function(_,lang,code){
      return '<pre><code>' + code.replace(/^\n+|\n+$/g,'') + '</code></pre>';
    });
    s = s.replace(/`([^`\n]+)`/g, '<code>$1</code>');
    s = s.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    s = s.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(?<!\*)\*(?!\*)([^*\n]+)(?<!\*)\*(?!\*)/g, '<em>$1</em>');
    s = s.replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>');
    s = s.replace(/((?:^[ \t]*[-*] .+(?:\n|$))+)/gm, function(block){
      var items = block.trim().split('\n').map(function(line){ return '<li>' + line.replace(/^[ \t]*[-*] /,'') + '</li>'; });
      return '<ul>' + items.join('') + '</ul>';
    });
    s = s.replace(/((?:^[ \t]*\d+\. .+(?:\n|$))+)/gm, function(block){
      var items = block.trim().split('\n').map(function(line){ return '<li>' + line.replace(/^[ \t]*\d+\. /,'') + '</li>'; });
      return '<ol>' + items.join('') + '</ol>';
    });
    var parts = s.split(/\n{2,}/);
    s = parts.map(function(p){
      p = p.trim();
      if (!p) return '';
      if (/^<(ul|ol|pre|h3|blockquote)/.test(p)) return p;
      p = p.replace(/\n/g,'<br>');
      return '<p>' + p + '</p>';
    }).filter(Boolean).join('');
    return s;
  }

  function removeWelcome() {
    var w = document.getElementById('welcome');
    if (w) w.remove();
  }

  function addMessage(text, role) {
    removeWelcome();
    var msgs = document.getElementById('messages');
    var wrap = document.createElement('div');
    wrap.className = 'message ' + role;
    var av = document.createElement('div');
    av.className = 'msg-avatar';
    av.textContent = role === 'aria' ? '\u2728' : '\uD83D\uDC64';
    var col = document.createElement('div');
    col.className = 'bubble-col';
    if (role === 'aria' && currentSubject) {
      var tag = document.createElement('div');
      tag.className = 'bubble-tag';
      tag.textContent = currentSubject + (currentYear ? '  \u00B7  ' + currentYear : '');
      col.appendChild(tag);
    }
    var bubble = document.createElement('div');
    bubble.className = 'bubble';
    if (role === 'aria') {
      bubble.innerHTML = renderMarkdown(text);
    } else {
      bubble.innerHTML = text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>');
    }
    col.appendChild(bubble);
    wrap.appendChild(av);
    wrap.appendChild(col);
    msgs.appendChild(wrap);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function showTyping() {
    removeWelcome();
    var msgs = document.getElementById('messages');
    var row = document.createElement('div');
    row.className = 'typing-row'; row.id = 'typing';
    row.innerHTML = '<div class="typing-avatar">\u2728</div><div class="typing-bubble"><div class="tdot"></div><div class="tdot"></div><div class="tdot"></div></div>';
    msgs.appendChild(row);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function removeTyping() {
    var t = document.getElementById('typing');
    if (t) t.remove();
  }

  async function sendMessage() {
    if (isTyping) return;
    var input = document.getElementById('input');
    var text = input.value.trim();
    if (!text) return;

    input.value = '';
    input.style.height = 'auto';
    isTyping = true;
    document.getElementById('sendBtn').disabled = true;

    var context = '[Context: Curriculum=' + (currentCurriculum === 'british' ? 'British' : 'American') +
      (currentYear ? ', Year=' + currentYear : '') +
      (currentSubject ? ', Subject=' + currentSubject : '') + '] ';

    addMessage(text, 'user');
    showTyping();

    // Add to history
    history.push({ role: 'user', content: context + text });

    try {
      var res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ history: history })
      });
      var data = await res.json();
      removeTyping();
      addMessage(data.reply, 'aria');
      history.push({ role: 'assistant', content: data.reply });
    } catch(e) {
      removeTyping();
      addMessage('Something went wrong. Please try again!', 'aria');
      history.pop();
    }

    isTyping = false;
    document.getElementById('sendBtn').disabled = false;
    input.focus();
  }
</script>
</body>
</html>"""


@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    history = data.get('history', [])

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Fast, free, excellent model on Groq
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
            max_tokens=1024,
            temperature=0.7,
        )
        reply = response.choices[0].message.content
    except Exception as e:
        reply = f"Sorry, I encountered an error: {str(e)}"

    return jsonify({"reply": reply})


@app.route('/clear', methods=['POST'])
def clear():
    return jsonify({"status": "ok"})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
