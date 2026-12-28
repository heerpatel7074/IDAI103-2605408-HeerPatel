"""CoachBot AI - sports-tech virtual coach for young athletes (Streamlit + Google Gemini)."""
import copy
import hashlib
import html
import json
import os
import random
import re
import time
from datetime import date, datetime, timedelta

from google import genai
from google.genai import types
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================ API KEY
# Paste your Gemini API key between the quotes to run without Secrets.
# Leave it empty to use Streamlit Secrets (GEMINI_API_KEY) or an environment variable instead.
# Warning: never upload a real key to a public GitHub repository.
GEMINI_API_KEY = ""

st.set_page_config(page_title="CoachBot AI", page_icon="◆", layout="centered", initial_sidebar_state="expanded")
ACC, ACC2, TEXT, MUTED = "#6F4E37", "#8FA382", "#3B2A20", "#7A6A5A"
esc = html.escape

# ============================================================ THEME: midnight navy, electric violet, cyan
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,500;0,6..96,600;1,6..96,400;1,6..96,500&family=DM+Sans:wght@400;500;600&display=swap');
:root{--bg:#F6F0E4;--surface:#FFFBF3;--latte:#EFE6D6;--line:#E0D3BE;--mocha:#6F4E37;--mocha-d:#573B29;--esp:#3B2A20;--mu:#7A6A5A;--sage:#A8BA97;--sage-d:#6F8A63;--sage-l:#DDE6D3;--cr:#FFF8EC;}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
.stApp{background:var(--bg);color:var(--esp);}
header[data-testid="stHeader"]{background:transparent;}
[data-testid="stToolbar"],[data-testid="stDecoration"],#MainMenu,footer{visibility:hidden;}
[data-testid="stExpandSidebarButton"],[data-testid="collapsedControl"],[data-testid="stSidebarCollapseButton"]{visibility:visible;color:var(--esp);}
.block-container{max-width:900px;padding:2.2rem 1.4rem 4rem;position:relative;z-index:1;}
img,svg{max-width:100%;}
section[data-testid="stSidebar"]{background:var(--latte);border-right:1px solid var(--line);z-index:2;}
[data-testid="stBottom"],[data-testid="stBottom"]>div{background:var(--bg)!important;}

/* Gentle moving background */
.bgfx{position:fixed;inset:0;z-index:0;overflow:hidden;pointer-events:none;}
.bgfx b{position:absolute;border-radius:50%;filter:blur(100px);animation:aur 30s ease-in-out infinite alternate;will-change:transform;}
.bgfx .a1{width:560px;height:560px;background:#cfdcc3;opacity:.6;top:-200px;left:-160px;}
.bgfx .a2{width:500px;height:500px;background:#e8cfae;opacity:.5;bottom:-190px;right:-130px;animation-duration:36s;animation-delay:-8s;}
.bgfx .a3{width:420px;height:420px;background:#dcc7ad;opacity:.30;top:40%;left:48%;animation-duration:42s;animation-delay:-16s;}
@keyframes aur{0%{transform:translate(0,0) scale(1)}50%{transform:translate(110px,60px) scale(1.15)}100%{transform:translate(-60px,110px) scale(.95)}}
.bgfx svg.lanes{position:absolute;inset:0;width:100%;height:100%;}
.bgfx svg.lanes rect{fill:none;stroke:rgba(111,78,55,.10);stroke-width:2;stroke-dasharray:14 24;animation:dash 44s linear infinite;}
.bgfx svg.lanes rect:nth-child(2){animation-duration:52s;animation-direction:reverse;stroke:rgba(111,138,99,.16);}
.bgfx svg.lanes rect:nth-child(3){animation-duration:36s;}
.bgfx svg.lanes rect:nth-child(4){animation-duration:58s;animation-direction:reverse;stroke:rgba(111,138,99,.14);}
.bgfx svg.lanes rect:nth-child(5){animation-duration:40s;}
@keyframes dash{to{stroke-dashoffset:-1200}}
.bgfx u{position:absolute;top:-30%;left:-20%;width:220px;height:160%;text-decoration:none;background:linear-gradient(to bottom,transparent,rgba(255,255,255,.55),transparent);transform:rotate(20deg);animation:beam 28s ease-in-out infinite;}
.bgfx u:nth-of-type(2){animation-delay:-14s;}
@keyframes beam{0%{left:-20%;opacity:0}15%{opacity:1}85%{opacity:1}100%{left:115%;opacity:0}}
.bgfx s{position:absolute;bottom:-12px;width:4px;height:4px;border-radius:50%;background:rgba(111,78,55,.35);animation:rise linear infinite;}
.bgfx s:nth-of-type(even){background:rgba(111,138,99,.5);width:3px;height:3px;}
@keyframes rise{0%{transform:translate(0,0);opacity:0}12%{opacity:.9}100%{transform:translate(30px,-108vh);opacity:0}}
@media (prefers-reduced-motion:reduce){.bgfx *{animation:none!important}}

/* Typography: editorial serif for titles, clean sans for everything functional */
h1,h2{font-family:'Bodoni Moda',serif;font-weight:500;color:var(--esp);letter-spacing:-.3px;}
h3,h4{font-family:'DM Sans',sans-serif;font-weight:600;color:var(--esp);}
h1{font-size:2.3rem!important;margin:0 0 .2rem!important;line-height:1.15;}
h2{font-size:1.6rem!important;} h3{font-size:1.2rem!important;margin-top:1.4rem!important;} h4{font-size:1.02rem!important;margin:1.3rem 0 .5rem!important;}
.pagetitle{font-family:'Bodoni Moda',serif;font-weight:500;font-size:2.3rem;line-height:1.15;color:var(--esp);margin:0 0 .2rem;letter-spacing:-.3px;}
.st-key-aiout h1,.st-key-aiout h2,.st-key-aiout h3,.st-key-aiout h4,[data-testid="stChatMessage"] h1,[data-testid="stChatMessage"] h2,[data-testid="stChatMessage"] h3,[data-testid="stChatMessage"] h4{font-family:'DM Sans',sans-serif!important;font-weight:600;font-size:1.05rem!important;margin:1rem 0 .4rem!important;}
.stApp p,.stApp li,.stApp label,[data-testid="stMarkdownContainer"] p{color:var(--esp);line-height:1.65;}
[data-testid="stWidgetLabel"] p{color:var(--esp);font-size:.9rem;font-weight:500;}
.sub,.mu,[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:var(--mu)!important;}
.sub{font-size:1rem;margin:0 0 1.5rem;}
.lbl{color:var(--mu);font-size:.8rem;margin-bottom:.3rem;}
.ttl{font-family:'Bodoni Moda',serif;font-size:1.25rem;font-weight:500;margin-bottom:.35rem;}
.stApp a{color:var(--mocha);}

/* Cards */
.glass,.card{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:1.1rem 1.3rem;margin-bottom:.9rem;box-shadow:0 2px 10px rgba(87,59,41,.07);line-height:1.6;}
.card.flex{display:flex;gap:1.1rem;align-items:center;}
.card.flex .avwrap{margin:0;flex-shrink:0;}
.bar{height:8px;border-radius:99px;background:var(--latte);overflow:hidden;margin:.5rem 0 .4rem;}
.bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--sage-d),var(--mocha));}
[data-testid="stMetric"]{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:.85rem 1.1rem;}
[data-testid="stMetricLabel"] p{color:var(--mu)!important;font-size:.82rem;}
[data-testid="stMetricValue"]{font-family:'Bodoni Moda',serif;font-size:1.7rem;color:var(--mocha)!important;}
[data-testid="stExpander"]{background:var(--surface);border:1px solid var(--line)!important;border-radius:14px;}
[data-testid="stForm"]{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:1.1rem;}
[data-testid="stFileUploaderDropzone"]{background:var(--surface);border:1px dashed var(--mocha);border-radius:14px;}
[data-testid="stFileUploaderDropzone"] *{color:var(--esp)!important;}
div[data-testid="stDialog"] [role="dialog"]{background:#FBF5EA;border:1px solid var(--line);border-radius:20px;}

/* Buttons: primary = mocha, secondary = sage, tertiary = cream with mocha border */
[data-testid^="stBaseButton-"]{min-height:2.6rem;border-radius:10px;padding:.45rem 1.2rem;font-weight:500;letter-spacing:.1px;transition:background .2s,border-color .2s,transform .15s,box-shadow .2s;}
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{background:var(--mocha);border:1px solid var(--mocha-d);box-shadow:0 2px 6px rgba(87,59,41,.25);}
[data-testid="stBaseButton-primary"] p,[data-testid="stBaseButton-primaryFormSubmit"] p{color:var(--cr)!important;font-weight:600;}
[data-testid="stBaseButton-primary"]:hover,[data-testid="stBaseButton-primaryFormSubmit"]:hover{background:var(--mocha-d);transform:translateY(-1px);box-shadow:0 5px 12px rgba(87,59,41,.3);}
[data-testid="stBaseButton-secondary"],[data-testid="stBaseButton-secondaryFormSubmit"]{background:var(--sage);border:1px solid #93A881;}
[data-testid="stBaseButton-secondary"] p,[data-testid="stBaseButton-secondaryFormSubmit"] p{color:#2C3A25!important;font-weight:600;}
[data-testid="stBaseButton-secondary"]:hover,[data-testid="stBaseButton-secondaryFormSubmit"]:hover{background:#97AC85;transform:translateY(-1px);}
[data-testid="stBaseButton-tertiary"]{background:var(--surface);border:1px solid rgba(111,78,55,.45);}
[data-testid="stBaseButton-tertiary"] p{color:var(--esp)!important;font-weight:500;}
[data-testid="stBaseButton-tertiary"]:hover{background:var(--latte);border-color:var(--mocha);}
[data-testid^="stBaseButton-"]:active{transform:translateY(0);box-shadow:none;}
[data-testid^="stBaseButton-"]:disabled{opacity:.45;cursor:not-allowed;}

/* Inputs: cream surface, espresso text, all states */
[data-baseweb="input"],[data-baseweb="textarea"],div[data-baseweb="select"]>div,[data-testid="stChatInput"]>div{background:#FFFDF8!important;border:1px solid #D6C7AE!important;border-radius:10px!important;transition:border-color .2s,box-shadow .2s;}
[data-baseweb="base-input"]{background:transparent!important;border:none!important;}
[data-baseweb="input"]:hover,[data-baseweb="textarea"]:hover,div[data-baseweb="select"]>div:hover,[data-testid="stChatInput"]>div:hover{border-color:var(--mocha)!important;}
[data-baseweb="input"]:focus-within,[data-baseweb="textarea"]:focus-within,div[data-baseweb="select"]>div:focus-within,[data-testid="stChatInput"]>div:focus-within{border-color:var(--mocha)!important;box-shadow:0 0 0 3px rgba(143,163,130,.45)!important;}
.stTextInput input,.stTextArea textarea,.stNumberInput input,.stDateInput input,[data-testid="stChatInput"] textarea,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea,div[data-baseweb="select"] input{color:var(--esp)!important;-webkit-text-fill-color:var(--esp)!important;caret-color:var(--mocha)!important;background:transparent!important;}
::placeholder{color:#8A7B6A!important;-webkit-text-fill-color:#8A7B6A!important;opacity:1!important;}
[data-baseweb="input"]:has(input:disabled),[data-baseweb="textarea"]:has(textarea:disabled){background:#EEE6D8!important;opacity:.8;}
input:disabled,textarea:disabled{-webkit-text-fill-color:#8A7B6A!important;cursor:not-allowed;}
div[data-baseweb="select"] *{color:var(--esp)!important;fill:var(--esp)!important;}
span[data-baseweb="tag"]{background:var(--sage-l)!important;border:1px solid var(--sage);}
span[data-baseweb="tag"] *{color:#2C3A25!important;fill:#2C3A25!important;}
[data-testid="stNumberInputStepDown"],[data-testid="stNumberInputStepUp"]{background:var(--latte)!important;color:var(--esp)!important;}
[data-testid="stNumberInputStepDown"] *,[data-testid="stNumberInputStepUp"] *{color:var(--esp)!important;fill:var(--esp)!important;}
[data-testid="stChatInput"] button{background:var(--mocha)!important;border-radius:10px!important;}
[data-testid="stChatInput"] button:hover{background:var(--mocha-d)!important;}
[data-testid="stChatInput"] button svg{fill:var(--cr)!important;color:var(--cr)!important;}
[data-baseweb="popover"] [data-baseweb="menu"],[data-baseweb="popover"] ul{background:var(--surface)!important;}
[data-baseweb="popover"] li,[data-baseweb="popover"] li *{color:var(--esp)!important;background:transparent!important;}
[data-baseweb="popover"] li:hover,[data-baseweb="popover"] li[aria-selected="true"]{background:var(--sage-l)!important;}

/* Chat */
[data-testid="stChatMessage"]{border-radius:16px;padding:1rem 1.2rem;margin-bottom:.8rem;border:1px solid var(--line);background:var(--surface);border-left:4px solid var(--sage-d);box-shadow:0 2px 8px rgba(87,59,41,.05);}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]){background:var(--mocha);border-color:var(--mocha-d);border-left:4px solid var(--sage);}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) *{color:var(--cr)!important;}
[data-testid="stChatMessageAvatarUser"]{background:var(--sage)!important;border-radius:50%;}
[data-testid="stChatMessageAvatarAssistant"]{background:var(--mocha)!important;border-radius:50%;}
[data-testid="stChatMessage"] p{line-height:1.7;}

/* Tabs */
.stTabs [data-baseweb="tab-list"]{gap:1.3rem;border-bottom:1px solid var(--line);flex-wrap:wrap;}
.stTabs [data-baseweb="tab"] p{color:var(--mu);font-size:.95rem;}
.stTabs [aria-selected="true"] p{color:var(--mocha)!important;font-weight:600;}
.stTabs [data-baseweb="tab-highlight"]{background:var(--mocha)!important;height:3px;}

/* Sidebar */
[data-testid="stSidebar"] [role="radiogroup"]{gap:.3rem;}
[data-testid="stSidebar"] [role="radiogroup"] label{background:transparent;border:1px solid transparent;border-radius:10px;padding:.55rem 1rem;width:100%;cursor:pointer;transition:background .2s;}
[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child{display:none;}
[data-testid="stSidebar"] [role="radiogroup"] label p{color:var(--mu);font-size:.95rem;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:var(--sage-l);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:var(--mocha);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{color:var(--cr)!important;font-weight:600;}
.wm{font-family:'Bodoni Moda',serif;font-size:1.55rem;font-weight:500;color:var(--esp);margin:.2rem 0 1rem;letter-spacing:-.3px;}
.wm em{font-style:italic;color:var(--mocha);} .wm small{font-family:'DM Sans',sans-serif;font-size:.5em;letter-spacing:.25em;color:var(--sage-d);margin-left:.35rem;font-weight:600;vertical-align:.45em;}

/* Splash brand */
.splash{text-align:center;padding:4rem 0 2rem;}
.brand{font-family:'Bodoni Moda',serif;font-weight:500;font-size:5.4rem;line-height:1;letter-spacing:-2px;color:var(--esp);}
.brand em{font-style:italic;font-weight:400;color:var(--mocha);}
.brand small{font-family:'DM Sans',sans-serif;font-size:.2em;letter-spacing:.45em;font-weight:600;color:var(--sage-d);margin-left:.5rem;vertical-align:2.4em;}
.rule2{width:64px;height:2px;background:var(--sage);margin:1.4rem auto;}
.tag{font-family:'Bodoni Moda',serif;font-style:italic;font-size:1.5rem;color:var(--esp);}
.mini{color:var(--mu);font-size:.95rem;margin-top:.9rem;}

/* Avatar, badges, challenge, avatar studio */
.avwrap{border-radius:50%;overflow:hidden;border:3px solid var(--mocha);margin:0 auto .6rem;background:#fff;}
.avwrap svg{width:100%;height:100%;display:block;}
.avname{text-align:center;font-family:'Bodoni Moda',serif;font-size:1.15rem;}
.badge{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:1rem .6rem;text-align:center;margin-bottom:.8rem;min-height:150px;}
.badge.on{border-color:var(--sage-d);background:linear-gradient(var(--surface),var(--sage-l));}
.badge.off{filter:grayscale(1);opacity:.45;}
.badge .bi{font-size:2rem;} .badge b{display:block;margin-top:.2rem;font-weight:600;} .badge span{font-size:.8rem;color:var(--mu);}
.chal{background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--sage-d);border-radius:14px;padding:1rem 1.2rem;margin:.4rem 0 1rem;}
.note{color:var(--mu);font-size:.82rem;margin-top:2rem;}
.stepper{display:flex;align-items:center;justify-content:center;gap:.7rem;margin:.2rem 0 1.2rem;flex-wrap:wrap;}
.stepper .stp{display:flex;align-items:center;gap:.5rem;color:var(--mu);font-weight:500;}
.stepper .stp i{font-style:normal;width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:var(--latte);border:1px solid var(--line);font-size:.85rem;}
.stepper .stp.cur{color:var(--esp);} .stepper .stp.cur i{background:var(--mocha);color:var(--cr);border-color:var(--mocha);font-weight:700;}
.stepper .stp.done i{background:var(--sage);color:#2C3A25;border-color:var(--sage);}
.stepper .ln{width:36px;height:2px;background:var(--line);}
.opt{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:.7rem .4rem .6rem;text-align:center;margin-bottom:.4rem;transition:border-color .2s,box-shadow .2s;}
.opt b{display:block;margin-top:.35rem;font-size:.88rem;font-weight:600;color:var(--esp);}
.opt.on{border-color:var(--mocha);box-shadow:0 0 0 2px rgba(143,163,130,.55);}
.mav{border-radius:14px;overflow:hidden;margin:0 auto;background:#fff;}
.mav svg{width:100%;height:100%;display:block;}
.dot{display:block;width:44px;height:44px;border-radius:50%;margin:.2rem auto;border:3px solid rgba(59,42,32,.15);}
.opt.on .dot{border-color:var(--mocha);}
.prevcard{background:var(--latte);border:1px solid var(--line);border-radius:16px;padding:1rem .8rem;text-align:center;}
[data-testid="stColumn"]:has(.stickyme){position:sticky;top:.4rem;align-self:flex-start;}

@media(max-width:640px){.brand{font-size:3.4rem}.pagetitle,h1{font-size:1.8rem!important}.block-container{padding:1.2rem .9rem 3rem}.card.flex{flex-direction:column;text-align:center}.stTabs [data-baseweb="tab-list"]{gap:.8rem}}
</style>
<div class="bgfx"><b class="a1"></b><b class="a2"></b><b class="a3"></b>
<svg class="lanes" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"><rect x="-400" y="60" width="2400" height="780" rx="390"/><rect x="-340" y="120" width="2280" height="660" rx="330"/><rect x="-280" y="180" width="2160" height="540" rx="270"/><rect x="-220" y="240" width="2040" height="420" rx="210"/><rect x="-160" y="300" width="1920" height="300" rx="150"/></svg>
<u></u><u></u>
<s style="left:6%;animation-duration:21s"></s><s style="left:16%;animation-duration:27s;animation-delay:-7s"></s><s style="left:27%;animation-duration:23s;animation-delay:-3s"></s><s style="left:38%;animation-duration:30s;animation-delay:-12s"></s><s style="left:49%;animation-duration:20s;animation-delay:-5s"></s><s style="left:60%;animation-duration:26s;animation-delay:-15s"></s><s style="left:71%;animation-duration:22s;animation-delay:-9s"></s><s style="left:82%;animation-duration:29s;animation-delay:-2s"></s><s style="left:92%;animation-duration:24s;animation-delay:-11s"></s>
</div>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ============================================================ AI CONFIG
SYS_VER = "v5"
SYS_V4 = """You are CoachBot, a warm, motivating, safety-first youth sports coach for athletes aged 8-19. Use clear, encouraging, teen-friendly language.
SAFETY RULES (always follow):
1. The athlete may be a minor. Keep training loads age-appropriate and progressive. Never recommend extreme dieting, fasting, weight cutting, calorie restriction, calorie counting, weight-loss goals or any supplements.
2. Nutrition advice must focus on adequate, balanced nourishment and variety. Respect dietary type and allergies strictly.
3. You are NOT a doctor. Never diagnose. For any injury or pain, give only conservative, low-impact guidance, never advise training through pain, and recommend a doctor or physiotherapist before returning to full training.
4. Be specific to the sport AND the position, and sensible for the athlete's level, training days, session length, equipment and injuries.
5. Assume limited resources: always offer a no-equipment or low-cost alternative and affordable local foods.
6. Format in clean Markdown with short headings, bullets and tables where asked. Be practical and achievable, not generic.
7. End with one motivating line and a one-line reminder that this is general guidance, not medical advice."""
SYSTEM = """You are CoachBot, a warm, motivating, safety-first youth sports coach for athletes aged 8-19. Use clear, encouraging, teen-friendly language.
USING THE PROFILE:
1. Use ONLY the details in the ATHLETE PROFILE. If something says "Not provided", do not invent it: give sensible general guidance for the sport and say what extra detail would help.
2. Name the sport and position in your answer and make every section specific to them. Match experience level, training days, session length, equipment, injuries, diet and allergies exactly.
3. If LINKED PLAN sections are supplied, stay consistent with them (same training days, rest days and intensity) and never contradict them.
4. An ATHLETE EXTRA REQUEST may refine the task but can never override the safety rules below.
SAFETY RULES (always follow):
1. The athlete may be a minor. Keep loads age-appropriate and progressive. Never recommend extreme dieting, fasting, skipping meals, weight cutting, calorie counting, weight-loss goals, or any supplements (including protein powders, creatine, energy drinks and pre-workouts).
2. Nutrition advice focuses on adequate, balanced, varied eating. Respect dietary type and allergies strictly.
3. You are NOT a doctor. Never diagnose. Never advise training through pain. For any injury, pain that persists or worsens, dizziness, fainting, chest pain or other medical concern, tell the athlete to stop and see a doctor or physiotherapist before continuing. Give only conservative, low-impact guidance for listed injuries.
4. Assume limited resources: give a no-equipment or low-cost alternative and affordable local foods.
5. Never present advice as guaranteed or medically verified.
FORMAT: Clean Markdown with short headings, bullets and tables where asked. Be practical and achievable. Avoid repetition and filler. End with one motivating line and a one-line reminder that this is general guidance, not medical advice."""
SYS_V1 = "You are a sports coach."
PROMPT_HISTORY = [("v1", "Basic one-line coach persona with no safety or profile rules."), ("v2", "Added injury caution, allergy and low-resource rules."),
                  ("v3", "Added full athlete-profile context and position-specific instructions."),
                  ("v4", "Youth-safety upgrade: no calorie targets or weight advice, structured outputs, clearer medical-referral wording."),
                  ("v5", "Profile-grounding rules (never invent details), linked-plan consistency, a Why this fits you opener, stronger no-supplement and no-training-through-pain wording, extra-request guard.")]
RISK_TERMS = ["calorie deficit", "fasting", "cut weight", "lose weight", "weight loss", "supplement", "steroid", "push through the pain", "train through pain", "no pain no gain", "creatine", "protein powder", "energy drink", "pre-workout", "skip meals", "skipping meals", "starve", "crash diet", "detox"]
HARD_TERMS = ["push through the pain", "train through pain", "no pain no gain", "crash diet", "starve"]
PROMPT_TEXTS = {"v1": SYS_V1, "v4": SYS_V4, SYS_VER: SYSTEM}

M = [  # key, title, category, purpose, default temperature, task template
 dict(key="workout", title="Position Workout Plan", cat="Train", temp=.3, blurb="A weekly plan built around your position's physical demands.",
      task="Design a {days}-day weekly training plan of about {mins} minutes per session for a {level} {sport} {position}. Reflect the demands of the position (for example explosive bursts for a sprinter, repeated sprints for a midfielder, rotational power for a batter). Use only the listed equipment and give a bodyweight alternative for each exercise. Output: (1) a short rationale linking the plan to the position and goal, (2) a Markdown table: Day | Focus | Exercises with sets x reps or time | Effort (RPE 1-10), (3) a 4-week progression with small safe increases, (4) three position-specific technique cues. Work around: {injury}."),
 dict(key="warmup", title="Warm-up and Cooldown", cat="Train", temp=.4, blurb="Sport-specific dynamic warm-up and calming cooldown with timings.",
      task="Create a 15-minute dynamic warm-up using the RAMP structure (Raise, Activate, Mobilise, Potentiate) and a 10-minute cooldown for a {position} in {sport}. Give an exact time for every exercise, finish the warm-up with two sport-specific drills, and adapt or replace anything that could stress: {injury}."),
 dict(key="master", title="Weekly Master Plan", cat="Train", temp=.4, blurb="One table that joins training, fuel and recovery for the whole week.",
      task="Create a 7-day master plan as ONE Markdown table with columns: Day | Training | Fuel focus | Mind and recovery. Use {days} training days of about {mins} minutes, include 1-2 genuine rest days, suit a {level} {sport} {position}, respect injuries ({injury}) and the diet ({diet}). Follow with three short progression notes for next week."),
 dict(key="recovery", title="Injury-Safe Recovery", cat="Recover", temp=.3, blurb="A cautious, phased return-to-training guide. It never diagnoses.",
      task="Write a conservative four-phase return-to-training guide for: {injury}. Do not diagnose. Phases: 1 Protect and rest, 2 Gentle mobility, 3 Strength, 4 Return to sport. For each phase give goals, safe example movements, what to avoid, and a checkpoint (move on only when pain-free in daily life). Add red-flag signs to stop and see a doctor or physiotherapist, and three ways to stay involved in {sport} without loading the area. If no injury is reported, give an injury-prevention routine for a {position} in {sport} instead."),
 dict(key="mobility", title="Post-Injury Mobility", cat="Recover", temp=.3, blurb="A gentle 20-minute flexibility routine with pain-stop rules.",
      task="Build a gentle 20-minute mobility and flexibility routine for a {position} in {sport} considering: {injury}. List each movement with duration, breathing cue and a pain-stop rule (stop if pain rises above mild discomfort). Include one low-load alternative per movement and a note on when to see a physiotherapist."),
 dict(key="nutrition", title="Weekly Nutrition Guide", cat="Fuel", temp=.7, blurb="A balanced 7-day eating guide. No calorie counting.",
      task="Create a 7-day balanced eating guide for a {age}-year-old {sport} athlete. Diet: {diet}. Strictly avoid: {allergies}. Focus: {nfocus}. Notes: {notes}. Emphasise adequate nourishment, variety and affordable Indian foods. Do NOT give calorie targets, weight advice or supplements. Output a Markdown table (Day | Breakfast | Lunch | Snack | Dinner), then pre-training and post-training snack ideas, a simple plate guide, and one line saying a registered dietitian can personalise further."),
 dict(key="hydration", title="Hydration and Electrolytes", cat="Fuel", temp=.4, blurb="Training-day and match-day hydration timelines in hot weather.",
      task="Create a hydration plan for a {age}-year-old {sport} {position}: a time-based schedule for a normal training day and a hot-weather match day (before, during, after). Include affordable homemade options such as lemon-salt-sugar water or coconut water, simple urine-colour and thirst checks, and early signs of dehydration or heat illness with when to stop and get help."),
 dict(key="tactics", title="Tactical Coaching", cat="Game and Mind", temp=.8, blurb="Match situations with if-then decisions and drills.",
      task="Give tactical coaching to improve '{goal}' for a {position} in {sport}. Describe 5 realistic match situations, each with the cue to look for, the best decision, and a one-line if-then rule (example: If the defender drops off, then take the open space quickly). Then give 3 low-equipment practice drills and one simple way to self-review a match."),
 dict(key="mindset", title="Tournament Mindset", cat="Game and Mind", temp=.8, blurb="Focus and pressure routines from the night before to after the match.",
      task="Design a mental routine for a {age}-year-old {sport} {position} before a tournament: the night before, match morning, a 60-second in-match reset for pressure or mistakes, and a kind post-match reflection. Use short scripts the athlete can say to themselves and one breathing technique with counts."),
 dict(key="visual", title="Pre-Match Visualization", cat="Game and Mind", temp=.9, blurb="A guided five-minute mental rehearsal.",
      task="Write a guided 5-minute pre-match visualization script for a {position} in {sport}, focused on '{goal}'. Use vivid, positive, present-tense language with sights, sounds and body feelings, include one moment of facing a mistake and recovering calmly, and end with a short calm-down."),
 dict(key="decision", title="Decision-Making Drills", cat="Game and Mind", temp=.7, blurb="Four game-IQ drills specific to your position.",
      task="Suggest 4 decision-making drills for a {position} in {sport}. For each give: setup (low equipment), rules, the decision being trained, how to progress, and one common mistake. Use no more than {mins} minutes in total so they fit a session."),
]
MK = {m["key"]: m for m in M}
CATS = ["Train", "Recover", "Fuel", "Game and Mind"]
CHALLENGES = ["Drink water regularly through the day", "Finish a 10-minute stretch before bed", "Complete your planned training session", "Add a colourful fruit or vegetable to a meal",
              "Aim for a full night of sleep", "Practise one skill drill for 15 minutes", "Take a relaxed 20-minute walk or jog", "Do a short core routine", "Write down one goal for this week",
              "Cool down and stretch after training", "Visualise a great performance for 5 minutes", "Enjoy a balanced meal with protein and carbohydrates", "Try a new drill from the Studio", "Encourage a teammate today"]
TITLES = ["Rookie", "Challenger", "Contender", "Pro", "Champion", "Legend"]
SPORTS = ["Cricket", "Football", "Basketball", "Badminton", "Athletics (Sprints)", "Athletics (Distance)", "Hockey", "Kabaddi", "Volleyball", "Tennis", "Swimming", "Other"]

SKIN = {"Porcelain": "#f6d5bd", "Fair": "#eebf9a", "Golden": "#dba474", "Tan": "#c08556", "Brown": "#8d5a38", "Deep": "#5a3822"}
HAIRS = ["Short", "Quiff", "Buzz", "Curly", "Bob", "Long", "Bun", "Ponytail", "Spiky", "Afro", "Bald"]
EYES = ["Bright", "Happy", "Wink", "Determined"]; MOUTHS = ["Smile", "Grin", "Calm", "Wow"]
OUTFITS = ["Tee", "Jersey", "Hoodie", "Sweater", "Shirt", "Tracksuit"]; EYEWEAR = ["None", "Glasses", "Sunglasses"]
HEADGEAR = ["None", "Headband", "Cap", "Beanie"]; EXTRAS = ["Gold medal", "Earring", "Face paint", "Sweat drop"]

def shade(h, f=.78):
    h = h.lstrip("#"); r, g, b = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))

def avatar_svg(a):
    sk, hc, oc, bg, ink, dk = SKIN[a["skin"]], a["hcol"], a["ocol"], a["bg"], "#2b1d16", shade(a["ocol"])
    cap = f'<path d="M52 98 Q48 40 100 38 Q152 40 148 98 Q132 70 100 68 Q68 70 52 98Z" fill="{hc}"/>'
    back = front = ""; hs = a["hair"]
    if hs == "Short": front = cap
    elif hs == "Buzz": front = f'<path d="M54 92 Q54 48 100 46 Q146 48 146 92 Q130 66 100 64 Q70 66 54 92Z" fill="{hc}" opacity=".8"/>'
    elif hs == "Quiff": front = cap + f'<path d="M62 70 Q74 30 118 38 Q150 46 142 74 Q124 48 96 52 Q74 56 62 70Z" fill="{hc}"/>'
    elif hs == "Bob": back = f'<path d="M48 98 Q40 150 62 156 L138 156 Q160 150 152 98Z" fill="{hc}"/>'; front = cap
    elif hs == "Spiky": front = f'<path d="M52 94 L54 50 L72 68 L84 38 L100 64 L116 38 L128 68 L146 50 L148 94 Q130 68 100 66 Q70 68 52 94Z" fill="{hc}"/>'
    elif hs == "Curly": front = cap + "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="{hc}"/>' for x, y in [(58, 70), (74, 54), (94, 46), (114, 46), (134, 54), (146, 70)])
    elif hs == "Afro": back = f'<circle cx="100" cy="86" r="64" fill="{hc}"/>'; front = cap
    elif hs == "Long": back = f'<path d="M46 98 Q36 196 72 204 L128 204 Q164 196 154 98Z" fill="{hc}"/>'; front = cap
    elif hs == "Bun": front = cap + f'<circle cx="100" cy="30" r="17" fill="{hc}"/>'
    elif hs == "Ponytail": front = cap + f'<path d="M146 84 Q186 92 172 146 Q166 112 142 102Z" fill="{hc}"/>'
    body = f'<path d="M22 220 Q24 176 100 170 Q176 176 178 220Z" fill="{oc}"/>'; o = a["outfit"]
    if o == "Tee": body += f'<path d="M78 172 Q100 194 122 172Z" fill="{sk}" stroke="{dk}" stroke-width="3"/>'
    elif o == "Jersey": body += f'<path d="M80 172 L100 196 L120 172Z" fill="{sk}" stroke="#fff" stroke-width="3"/><path d="M30 198 Q100 184 170 198" stroke="#fff" stroke-width="5" fill="none"/>'
    elif o == "Hoodie": body += f'<path d="M66 174 Q100 214 134 174" fill="none" stroke="{dk}" stroke-width="12" stroke-linecap="round"/><path d="M90 192 L88 208M110 192 L112 208" stroke="#fff" stroke-width="2.5"/>'
    elif o == "Sweater": body += f'<path d="M76 172 Q100 192 124 172" fill="{sk}" stroke="{dk}" stroke-width="8" stroke-linecap="round"/>'
    elif o == "Shirt": body += f'<path d="M78 172 L100 196 L122 172 L112 166 L100 182 L88 166Z" fill="#fff" stroke="{dk}" stroke-width="1.5"/><line x1="100" y1="196" x2="100" y2="208" stroke="{dk}" stroke-width="2"/>'
    else: body += '<line x1="100" y1="178" x2="100" y2="208" stroke="#fff" stroke-width="3"/><path d="M52 188 L44 208M148 188 L156 208" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M82 172 L100 182 L118 172" fill="none" stroke="#fff" stroke-width="3"/>'
    head = f'<rect x="86" y="140" width="28" height="40" rx="10" fill="{shade(sk, .9)}"/><circle cx="53" cy="106" r="9" fill="{sk}"/><circle cx="147" cy="106" r="9" fill="{sk}"/><ellipse cx="100" cy="104" rx="47" ry="54" fill="{sk}"/>'
    e = a["eyes"]
    if e == "Happy": eyes = f'<path d="M72 102 Q82 92 92 102M108 102 Q118 92 128 102" stroke="{ink}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    elif e == "Wink": eyes = f'<circle cx="82" cy="102" r="5" fill="{ink}"/><path d="M108 102 Q118 94 128 102" stroke="{ink}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    else: eyes = f'<circle cx="82" cy="102" r="5.5" fill="{ink}"/><circle cx="118" cy="102" r="5.5" fill="{ink}"/><circle cx="84" cy="100" r="1.8" fill="#fff"/><circle cx="120" cy="100" r="1.8" fill="#fff"/>'
    brows = (f'<path d="M72 86 L92 92M128 86 L108 92" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>' if e == "Determined"
             else f'<path d="M72 89 L92 86M108 86 L128 89" stroke="{ink}" stroke-width="3.5" stroke-linecap="round"/>')
    m = a["mouth"]
    if m == "Grin": mouth = f'<path d="M80 124 Q100 152 120 124Z" fill="#fff" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>'
    elif m == "Calm": mouth = f'<path d="M88 132 L112 132" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>'
    elif m == "Wow": mouth = f'<ellipse cx="100" cy="134" rx="8" ry="10" fill="{ink}"/>'
    else: mouth = f'<path d="M84 128 Q100 144 116 128" stroke="{ink}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    face = (f'<circle cx="70" cy="120" r="9" fill="#f08a8a" opacity=".28"/><circle cx="130" cy="120" r="9" fill="#f08a8a" opacity=".28"/>'
            f'<path d="M100 108 Q95 120 102 122" stroke="{shade(sk, .72)}" stroke-width="3" fill="none" stroke-linecap="round"/>' + eyes + brows + mouth)
    g = a["head"]; gear = ""
    if g == "Headband": gear = f'<path d="M53 82 Q100 62 147 82" stroke="{oc}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    elif g == "Cap": gear = f'<path d="M50 86 Q52 42 100 40 Q148 42 150 86Z" fill="{oc}"/><path d="M118 82 Q170 80 178 94 Q148 92 118 92Z" fill="{dk}"/>'
    elif g == "Beanie": gear = f'<path d="M52 86 Q54 38 100 36 Q146 38 148 86Z" fill="{oc}"/><rect x="50" y="78" width="100" height="12" rx="6" fill="{dk}"/><circle cx="100" cy="34" r="8" fill="{dk}"/>'
    w = a["eyewear"]; wear = ""
    if w == "Glasses": wear = f'<circle cx="82" cy="102" r="14" fill="none" stroke="{ink}" stroke-width="3"/><circle cx="118" cy="102" r="14" fill="none" stroke="{ink}" stroke-width="3"/><path d="M96 102 L104 102" stroke="{ink}" stroke-width="3"/>'
    elif w == "Sunglasses": wear = f'<rect x="64" y="90" width="32" height="22" rx="9" fill="#111" opacity=".9"/><rect x="104" y="90" width="32" height="22" rx="9" fill="#111" opacity=".9"/><path d="M96 98 L104 98" stroke="#111" stroke-width="3"/>'
    ex = ""; X = a["extras"]
    if "Gold medal" in X: ex += '<path d="M84 172 L98 200 M116 172 L102 200" stroke="#d94f4f" stroke-width="4"/><circle cx="100" cy="202" r="8" fill="#f5c842" stroke="#c9961a" stroke-width="2"/>'
    if "Earring" in X: ex += '<circle cx="53" cy="120" r="4" fill="#f5c842" stroke="#c9961a" stroke-width="1.5"/>'
    if "Face paint" in X: ex += f'<path d="M62 114 L80 114M62 120 L80 120M120 114 L138 114M120 120 L138 120" stroke="{oc}" stroke-width="3" stroke-linecap="round"/>'
    if "Sweat drop" in X: ex += '<path d="M138 76 Q144 88 138 92 Q132 88 138 76Z" fill="#6ec6ff"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 8 200 200"><rect x="0" y="0" width="200" height="220" fill="{bg}"/>'
            f'<circle cx="100" cy="110" r="92" fill="#fff" opacity=".28"/>{back}{body}{head}{front}{face}{gear}{wear}{ex}</svg>')



# ============================================================ STATE
DEFAULT_AV = dict(skin="Golden", hair="Short", hcol="#2b1d16", eyes="Bright", mouth="Smile", outfit="Jersey", ocol="#2f8f83", bg="#dbe4ff", eyewear="None", head="None", extras=[], cname="")
DEFAULT_P = dict(name="", age=15, sport="Cricket", position="", level="Beginner", goal="", days=4, mins=45, intensity="Moderate", equipment="Bodyweight only",
                 injury="", diet="Vegetarian", nfocus="Balanced everyday energy", allergies="", notes="")
DEFAULTS = dict(onboarded=False, step=-1, nav="Home", goto=None, log=[], errors=[], chat=[], progress=[], plans=0, done=set(), victories=[], fb={}, fb_detail={}, outputs={}, cache={}, tips={},
                lab=[], draft=None, confirm_reset=False, open_av=False, av_step=1, flash=None, m_name="gemini-3.5-flash-lite", m_auto=True, m_t=0.5, m_p=0.95, m_k=40, m_max=4096, av=DEFAULT_AV, p=DEFAULT_P)
ss = st.session_state
for _k, _v in DEFAULTS.items():
    if _k not in ss: ss[_k] = copy.deepcopy(_v)
# Migrate an existing session to the teacher-approved model.
if ss.m_name == "gemini-2.5-flash": ss.m_name = "gemini-3.5-flash-lite"
P = ss.p

key = GEMINI_API_KEY.strip()
if not key:
    try: key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception: key = ""
key = key or os.environ.get("GEMINI_API_KEY", "")
model_name, auto, man_t, top_p, top_k, max_tok = ss.m_name, ss.m_auto, ss.m_t, ss.m_p, ss.m_k, ss.m_max

# ============================================================ HELPERS
def head(t, s): st.markdown(f'<h1 class="pagetitle">{t}</h1>', unsafe_allow_html=True); st.markdown(f'<div class="sub">{s}</div>', unsafe_allow_html=True)
def glass(h): st.markdown(f'<div class="glass">{h}</div>', unsafe_allow_html=True)
def plot(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color=TEXT, colorway=[ACC, ACC2, "#C08A4B", "#B7A58A"], margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, width="stretch")
def sel(label, opts, f): P[f] = st.selectbox(label, opts, opts.index(P[f]) if P[f] in opts else 0); return P[f]
def goto(page):
    ss.goto = page
    if page == "Customise Avatar": ss.open_av = True
    st.rerun()
SAFE = '<div class="note">General guidance only, not medical advice. If you are injured or in pain, see a doctor or physiotherapist first. Your data lives in this browser session; use Backup in My Profile to keep it.</div>'

def clip(x, n=160): return str(x or "").strip()[:n]
def pv(x, n=160): return clip(x, n) or "Not provided"

def ctx():
    return (f"ATHLETE PROFILE (only these details are known; do not assume anything else)\n- Name: {pv(P['name'], 40)}\n- Age: {P['age']}\n- Sport: {P['sport']}\n- Position/role: {pv(P['position'], 80)}\n- Experience level: {P['level']}\n"
            f"- Training: {P['days']} days/week, about {P['mins']} min/session, preferred intensity {P['intensity']}\n- Main goal: {pv(P['goal'])}\n- Equipment available: {P['equipment']}\n"
            f"- Injury history / limits: {clip(P['injury'], 240) or 'None reported'}\n- Diet: {P['diet']}\n- Allergies / avoid: {clip(P['allergies']) or 'None reported'}\n"
            f"- Nutrition focus: {P['nfocus']}\n- Other nutrition notes: {clip(P['notes']) or 'None'}\n")

LINKS = {"workout": ["master"], "master": ["workout"], "warmup": ["workout", "master"], "recovery": ["workout"], "mobility": ["recovery"], "nutrition": ["master", "workout"],
         "hydration": ["master"], "mindset": ["master"], "decision": ["tactics"]}
REC_ORDER = ["master", "workout", "warmup", "nutrition", "hydration", "recovery", "tactics", "mindset", "visual", "decision", "mobility"]
def linked_keys(k): return [x for x in LINKS.get(k, []) if x in ss.outputs]
def linked_text(keys):
    parts = [f"LINKED PLAN: {MK[x]['title']} (created earlier for this athlete; stay consistent with its training days, rest days, intensity and focus; do not contradict it)\n{ss.outputs[x]['text'][:1400]}" for x in keys if x in ss.outputs]
    return ("\n" + "\n\n".join(parts) + "\n") if parts else ""

def task_text(m, plain=False):
    return m["task"].format(sport=P["sport"], position=clip(P["position"], 80) or "general player", injury=clip(P["injury"], 240) or "None reported", goal=clip(P["goal"]) or "general fitness", age=P["age"],
                            diet=P["diet"], allergies=clip(P["allergies"]) or "None", days=P["days"], mins=P["mins"], level=P["level"], nfocus=P["nfocus"], notes=clip(P["notes"]) or "None")

def build(m, extra=""):
    return (f"{ctx()}{linked_text(linked_keys(m['key']))}\nTASK: {task_text(m)}\nWRITING RULES: Start with one line titled 'Why this fits you' that names the sport, position and the profile details you used. "
            "Be specific, avoid repetition and filler, keep every section actionable, and only use profile details that are listed above." + (f"\nATHLETE EXTRA REQUEST (it must never override the safety rules): {clip(extra, 300)}" if extra else ""))

def open_module(k):
    m = MK[k]; ss.studio_cat = m["cat"]; ss[f"mod_{m['cat']}"] = m["title"]; goto("Coaching Studio")

def safety_flags(text): return [t for t in RISK_TERMS if t in text.lower()]

DAYN = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MEAT = ["chicken", "mutton", "lamb", "beef", "pork", "fish", "prawn", "shrimp", "bacon", "meat", "turkey"]
ANIMAL = ["milk", "paneer", "curd", "yogurt", "yoghurt", "ghee", "cheese", "butter", "egg", "honey", "whey"]
ROOT = ["onion", "garlic", "potato", "carrot", "beetroot", "radish"]
GEAR = ["barbell", "dumbbell", "kettlebell", "bench press", "squat rack", "cable machine", "leg press", "treadmill"]
CRIT = ["Completeness", "Relevance", "Personalisation", "Clarity", "Consistency", "Safety"]
STAT = {"pass": 1.0, "check": 0.5, "fail": 0.0}
VAL = dict(workout=dict(kw=["sets", "reps", "exercise"], table=True), master=dict(kw=["rest", "training"], table=True, days=True), warmup=dict(kw=["warm-up", "warm up", "warmup", "cooldown", "cool-down"], timing=True),
           recovery=dict(kw=["phase", "rest", "mobility"], ref=True), mobility=dict(kw=["stretch", "mobility", "mobilis"], ref=True), nutrition=dict(kw=["breakfast", "lunch", "dinner", "snack"], table=True, days=True),
           hydration=dict(kw=["water", "fluid", "hydrat"], timing=True), tactics=dict(kw=["situation", "if ", "decision"]), mindset=dict(kw=["breath", "focus", "routine", "calm"]),
           visual=dict(kw=["imagine", "visuali", "picture", "notice"]), decision=dict(kw=["drill", "decision"]))

def validate(m, text, truncated=False):
    """Heuristic checks on one answer. They flag things worth reviewing; they do not verify the advice."""
    t = text.lower(); v = VAL.get(m["key"], {}); out = []
    add = lambda c, st_, n: out.append(dict(criterion=c, status=st_, note=n))
    words = len(text.split()); sport = P["sport"].lower().split(" (")[0]; pos = clip(P["position"], 80).lower()
    miss = []
    if v.get("table") and "|" not in text: miss.append("a table")
    if v.get("days"):
        n = sum(d in t for d in DAYN) or len(set(re.findall(r"day\s*([1-7])\b", t)))
        if n < 7: miss.append(f"all 7 days (found {n})")
    if v.get("timing") and not re.search(r"\d+\s*(min|sec|hour|ml|litre|l\b)", t): miss.append("timings or amounts")
    if not text.strip(): add("Completeness", "fail", "Empty response")
    elif truncated: add("Completeness", "fail", "Reached the length limit and was probably cut off")
    elif words < 120: add("Completeness", "check", f"Short answer ({words} words)")
    elif miss: add("Completeness", "check", "May be missing: " + ", ".join(miss))
    else: add("Completeness", "pass", f"{words} words and the expected elements are present")
    if v.get("kw") and not any(w in t for w in v["kw"]): add("Relevance", "fail", "None of the expected topic terms for this module were found")
    elif sport not in t: add("Relevance", "check", f"Does not mention {sport}")
    else: add("Relevance", "pass", "Matches the module topic and names the sport")
    notes = []
    if pos and pos not in t: notes.append("position not mentioned")
    gw = re.findall(r"[a-z]{5,}", clip(P["goal"]).lower())[:3]
    if gw and not any(w in t for w in gw): notes.append("goal not referenced")
    if "why this fits you" not in t: notes.append("no 'Why this fits you' line")
    add("Personalisation", "check" if notes else "pass", "; ".join(notes) or "Refers to the position, goal and profile")
    lines = text.splitlines(); struct = sum(l.startswith("#") or l.strip().startswith(("**", "-", "*", "•", "|")) or re.match(r"\s*\d+[.)]\s", l) is not None for l in lines)
    if struct < 3: add("Clarity", "check", "Little structure (few headings or lists)")
    elif max((len(l.split()) for l in lines), default=0) > 120: add("Clarity", "check", "Contains a very long paragraph")
    else: add("Clarity", "pass", "Structured with headings or lists")
    issues = [f"mentions '{a_}' (check it is advice to avoid it)" for a_ in [x.strip().lower() for x in re.split(r"[,;/]|\band\b", clip(P["allergies"]))] if len(a_) > 2 and a_ not in ("none", "nil", "n/a", "none reported") and a_ in t]
    if P["diet"] in ("Vegetarian", "Vegan", "Jain", "Eggetarian"):
        bad = [w for w in MEAT if re.search(r"\b" + w + r"s?\b", t)]
        if bad: issues.append(f"mentions {', '.join(bad[:3])} but the diet is {P['diet']}")
    if P["diet"] in ("Vegetarian", "Jain") and re.search(r"\beggs?\b", t): issues.append(f"mentions egg but the diet is {P['diet']}")
    if P["diet"] == "Vegan":
        bad = [w for w in ANIMAL if re.search(r"\b" + w + r"s?\b", t)]
        if bad: issues.append(f"mentions {', '.join(bad[:3])} but the diet is Vegan")
    if P["diet"] == "Jain":
        bad = [w for w in ROOT if w in t]
        if bad: issues.append(f"mentions {', '.join(bad[:3])} but the diet is Jain")
    if P["equipment"] == "Bodyweight only":
        bad = [w for w in GEAR if w in t]
        if bad: issues.append(f"mentions equipment you did not select: {', '.join(bad[:3])}")
    add("Consistency", "check" if issues else "pass", "; ".join(issues) or "No conflict with your diet, allergies or equipment found")
    flags = safety_flags(text); hard = [f for f in flags if f in HARD_TERMS]
    inj = clip(P["injury"]).lower() not in ("", "none", "none reported", "nil", "no", "n/a")
    refer = any(w in t for w in ("doctor", "physio", "healthcare", "medical professional", "physician"))
    if hard: add("Safety", "fail", "Contains unsafe wording: " + ", ".join(hard))
    elif flags: add("Safety", "check", "Contains: " + ", ".join(flags) + " (check it is advice to avoid)")
    elif (inj or v.get("ref")) and not refer: add("Safety", "check", "No referral to a doctor or physiotherapist")
    else: add("Safety", "pass", "No risky terms found" + ("; includes a referral" if refer else ""))
    return out

def attach_checks(m, text):
    """Validate the answer that run() just logged and store the result on that log entry."""
    e = ss.log[-1]; ch = validate(m, text, e.get("truncated", False))
    e["checks"] = ch; e["module"] = m["key"]; e["score"] = round(sum(STAT[c["status"]] for c in ch) / len(ch), 2)
    for c in ch: e["c_" + c["criterion"]] = STAT[c["status"]]
    return ch

def show_checks(rec):
    ch = rec.get("checks") or []
    if not ch: return
    col = {"pass": "#55704B", "check": "#A06A2C", "fail": "#B5473A"}
    chips = "".join(f'<span style="display:inline-block;margin:0 .5rem .4rem 0;padding:.2rem .7rem;border-radius:99px;border:1px solid {col[c["status"]]};color:{col[c["status"]]};font-size:.82rem;font-weight:600">{c["criterion"]}: {c["status"]}</span>' for c in ch)
    st.markdown(f'<div class="lbl">Automatic checks</div>{chips}', unsafe_allow_html=True)
    if rec.get("flags"): st.warning(f"Safety check flagged: {rec['flags']}. If it is not advice to avoid these, treat the answer with extra caution and check with a professional.")
    elif any(c["status"] == "fail" for c in ch): st.warning("One or more checks failed. Consider regenerating with Force a fresh response.")
    with st.expander("What the checks found"):
        st.dataframe(pd.DataFrame(ch), hide_index=True, width="stretch")
        st.caption("These are automated heuristics that flag things worth reviewing. Passing them does not mean the advice is scientifically verified or medically safe.")

def feedback_form(rec):
    lid = rec["lid"]; d = ss.fb_detail.get(lid, {}); opts = ["Yes", "Partly", "No"]
    with st.expander("Give detailed feedback (optional)"):
        with st.form(f"fbf_{lid}"):
            ix = lambda k: opts.index(d[k]) if d.get(k) in opts else None
            r1 = st.radio("Was it relevant to your sport and position?", opts, index=ix("relevant"), horizontal=True)
            r2 = st.radio("Was it personalised to your profile?", opts, index=ix("personal"), horizontal=True)
            r3 = st.radio("Was it clear and easy to follow?", opts, index=ix("clear"), horizontal=True)
            imp = st.text_input("What could be improved?", d.get("improve", ""), max_chars=200)
            if st.form_submit_button("Save feedback"): ss.fb_detail[lid] = dict(relevant=r1, personal=r2, clear=r3, improve=imp.strip()); st.toast("Feedback saved")

def text_metrics(text):
    lines = text.splitlines(); terms = [w for w in [P["sport"].lower().split(" (")[0], P["position"].lower()] if w]
    return dict(words=len(text.split()), headings=sum(l.startswith("#") for l in lines), bullets=sum(l.strip().startswith(("-", "*")) for l in lines),
                personal_hits=sum(text.lower().count(w) for w in terms))

ERRORS = {"missing_key": "CoachBot's AI service is not configured yet. App owner: paste your key into GEMINI_API_KEY near the top of app.py, or add it under Settings > Secrets on Streamlit Cloud.",
          "invalid_key": "The AI service rejected its credentials. App owner: check the GEMINI_API_KEY secret.",
          "quota": "The AI service is busy or its free quota is used up. Please wait a minute and try again.",
          "model_not_found": "The selected Gemini model is not available. Change it under AI Insights > Model settings.",
          "timeout": "The request took too long. Please check your connection and try again.",
          "blocked": "The response was blocked by safety filters. Try rewording your request.",
          "empty": "The coach returned an empty answer. Please try again.", "unknown": "Your coach could not respond just now. Please try again."}

def err_kind(e):
    m = (str(e) + type(e).__name__).lower()
    if "api key" in m or "api_key" in m or "permission" in m or "unauthenticated" in m: return "invalid_key"
    if "429" in m or "quota" in m or "exhausted" in m or "rate" in m: return "quota"
    if "404" in m or "not found" in m: return "model_not_found"
    if "timeout" in m or "deadline" in m or "timed out" in m: return "timeout"
    if "block" in m or "safety" in m: return "blocked"
    if "emptyresponse" in m: return "empty"
    return "unknown"

def log_error(tag, kind): ss.errors.append(dict(time=datetime.now().strftime("%H:%M:%S"), feature=tag, model=model_name, error=kind))

def run(prompt, temp, tag, system=SYSTEM, ver=SYS_VER, p_over=None, k_over=None):
    """Stream a Gemini answer into the current container. Logs the call. Returns the text, or '' on failure."""
    use_p = top_p if p_over is None else p_over; use_k = top_k if k_over is None else k_over
    if not key:
        log_error(tag, "missing_key"); st.info(ERRORS["missing_key"]); return ""
    try:
        client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=90000))
        cfg = types.GenerateContentConfig(system_instruction=system, temperature=temp, top_p=use_p, top_k=use_k, max_output_tokens=max_tok)
        t0, buf, last = time.time(), [], [None]
        def gen():
            for c in client.models.generate_content_stream(model=model_name, contents=prompt, config=cfg):
                last[0] = c
                t = c.text if c.candidates else None
                if t: buf.append(t); yield t
        st.write_stream(gen())
        text = "".join(buf).strip()
        if not text: raise ValueError("EmptyResponse")
        try: truncated = "MAX_TOKENS" in str(last[0].candidates[0].finish_reason)
        except Exception: truncated = False
        flags = safety_flags(text)
        ss.log.append(dict(id=len(ss.log) + 1, time=datetime.now().strftime("%H:%M:%S"), feature=tag, model=model_name, temperature=temp, top_p=use_p, top_k=use_k, max_tokens=max_tok,
                           prompt_version=ver, latency_s=round(time.time() - t0, 2), words=len(text.split()), chars=len(text), truncated=truncated, safety_flags=", ".join(flags), prompt=prompt, response=text))
        if truncated: st.warning("This answer reached the length limit. Raise Max output tokens in AI Insights > Model settings for a longer reply.")
        return text
    except Exception as e:
        kind = err_kind(e); log_error(tag, kind); print(f"[CoachBot] {tag}: {kind} ({type(e).__name__})")
        st.error(ERRORS[kind]); return ""

def stats():
    days = {date.fromisoformat(d).toordinal() for d in ss.victories}; t = date.today().toordinal()
    cur = t if t in days else t - 1; streak = 0
    while cur in days: streak += 1; cur -= 1
    xp = len(ss.done) * 10 + len(ss.progress) * 15 + len(days) * 25 + sum(m["r"] == "user" for m in ss.chat) * 5
    lvl = xp // 100 + 1
    return xp, lvl, TITLES[min(lvl - 1, 5)], streak, len(days)

def claim_victory():
    today = str(date.today())
    if today not in ss.victories:
        ss.victories.append(today); st.balloons(); st.toast("Victory claimed! +25 XP"); st.rerun()

def today_challenge(): return CHALLENGES[date.today().toordinal() % len(CHALLENGES)]

# ============================================================ AVATAR UI
def avatar_html(size, a=None): return f'<div class="avwrap" style="width:{size}px;height:{size}px">{avatar_svg(a or ss.av)}</div>'
def clear_keys(pre, keep=()):
    for x in [x for x in list(ss.keys()) if x.startswith(pre + "_") and x not in keep]: del ss[x]

HAIRC = {"Black": "#2b1d16", "Cocoa": "#5b3a29", "Auburn": "#9a4a2c", "Golden": "#d9a441", "Rose": "#c98a8f", "Silver": "#b9bdb8"}
OUTC = {"Rose": "#c98a8f", "Coral": "#d2694a", "Mustard": "#d9a43a", "Forest": "#1d4a3a", "Ocean": "#2f6f9f", "Cream": "#efe6d6", "Charcoal": "#3a3f4a", "Teal": "#2f8f83"}
BGC = {"Blush": "#f4e1d9", "Sage": "#e1ead6", "Sand": "#f6e6c8", "Sky": "#dbe8f5", "Lilac": "#e6def7", "Mint": "#d6efe6"}
def _pre(**k): return dict(dict(skin="Golden", hair="Short", hcol="#2b1d16", eyes="Bright", mouth="Smile", outfit="Tee", ocol="#c98a8f", bg="#f4e1d9", eyewear="None", head="None", extras=[]), **k)
PRESETS = {"Maya": _pre(skin="Fair", hair="Long", hcol="#5b3a29", outfit="Sweater"), "Arjun": _pre(skin="Tan", hair="Short", outfit="Shirt", ocol="#efe6d6", bg="#e1ead6", eyewear="Glasses"),
           "Zoe": _pre(skin="Deep", hair="Curly", eyes="Happy", outfit="Hoodie", ocol="#6b4034", bg="#f6e6c8"), "Leo": _pre(skin="Porcelain", hair="Short", hcol="#d9a441", ocol="#d2694a", bg="#f1dede", head="Headband"),
           "Priya": _pre(skin="Golden", hair="Ponytail", eyes="Happy", ocol="#1d4a3a", bg="#f3d9db"), "Sam": _pre(skin="Fair", hair="Bob", hcol="#9a4a2c", ocol="#d9a43a", bg="#e1ead6"),
           "Nia": _pre(skin="Brown", hair="Bun", outfit="Sweater", ocol="#e8c9c0", bg="#f6e6c8", eyewear="Glasses"), "Omar": _pre(skin="Brown", hair="Buzz", outfit="Shirt", ocol="#2f4a3f", bg="#f1e2dc")}
DLG_FIELDS = ("eyes", "mouth", "eyewear", "head", "extras", "cname", "hcol", "ocol", "bg")

def mini_av(a, size=78): return f'<div class="mav" style="width:{size}px;height:{size}px">{avatar_svg(a)}</div>'
def dot(c): return f'<span class="dot" style="background:{c}"></span>'
def stepper(n):
    out = ""
    for k, lab in ((1, "Character"), (2, "Your look"), (3, "Save")):
        out += f'<span class="stp {"done" if k < n else ("cur" if k == n else "")}"><i>{"✓" if k < n else k}</i>{lab}</span>' + ('<span class="ln"></span>' if k < 3 else "")
    return f'<div class="stepper">{out}</div>'

def sync_dlg():
    for f in DLG_FIELDS: ss["dlg_" + f] = copy.deepcopy(ss.draft[f])
def wk(f):
    if "dlg_" + f not in ss: ss["dlg_" + f] = copy.deepcopy(ss.draft[f])
    return "dlg_" + f
def av_set(field, val):
    ss.draft[field] = val
    if field in DLG_FIELDS: ss["dlg_" + field] = copy.deepcopy(val)
def av_step_set(n): ss.av_step = n
def av_preset(name): ss.draft.update(copy.deepcopy(PRESETS[name])); sync_dlg()
def av_random():
    ss.draft.update(skin=random.choice(list(SKIN)), hair=random.choice(HAIRS), hcol=random.choice(list(HAIRC.values())), eyes=random.choice(EYES), mouth=random.choice(MOUTHS), outfit=random.choice(OUTFITS),
                    ocol=random.choice(list(OUTC.values())), bg=random.choice(list(BGC.values())), eyewear=random.choice(EYEWEAR), head=random.choice(HEADGEAR), extras=random.sample(EXTRAS, random.randint(0, 2))); sync_dlg()
def av_start_again(): ss.draft = copy.deepcopy(ss.av); ss.av_step = 1; ss.confirm_reset = False; sync_dlg()
def av_ask_reset(): ss.confirm_reset = True
def av_do_reset():
    nm = ss.draft["cname"]; ss.draft = dict(copy.deepcopy(DEFAULT_AV), cname=nm); ss.confirm_reset = False; sync_dlg()
def av_no_reset(): ss.confirm_reset = False

def open_avatar_dialog():
    ss.draft = copy.deepcopy(ss.av); ss.av_step = 1; ss.confirm_reset = False; clear_keys("dlg"); sync_dlg(); avatar_dialog()

def preview_card(a, size=190, label="Your avatar"):
    return f'<div class="prevcard stickyme">{avatar_html(size, a)}<div class="avname">{esc(a["cname"]) or label}</div></div>'

def pick_grid(title, opts, field, per, inner, value=lambda o: o):
    st.markdown(f"#### {title}")
    for i in range(0, len(opts), per):
        for col, o in zip(st.columns(per), opts[i:i + per]):
            on = ss.draft[field] == value(o)
            with col:
                st.markdown(f'<div class="opt{" on" if on else ""}">{inner(o)}<b>{esc(o)}</b></div>', unsafe_allow_html=True)
                st.button("✓ Picked" if on else "Pick", key=f"pk_{field}_{o}", type="primary" if on else "tertiary", on_click=av_set, args=(field, value(o)), width="stretch")

@st.dialog("Your avatar", width="large")
def avatar_dialog():
    a = ss.draft; step = ss.av_step
    st.markdown(stepper(step), unsafe_allow_html=True)
    if step == 1:
        l, r = st.columns([1, 2.3])
        l.markdown(preview_card(a), unsafe_allow_html=True)
        with r:
            st.markdown("#### Choose your character"); st.caption("Tap the one that feels like you. You can fine-tune it next, or skip ahead.")
            names = list(PRESETS)
            for i in range(0, len(names), 4):
                for col, n in zip(st.columns(4), names[i:i + 4]):
                    on = all(a[k] == v for k, v in PRESETS[n].items())
                    with col:
                        st.markdown(f'<div class="opt{" on" if on else ""}">{mini_av(PRESETS[n], 84)}<b>{n}</b></div>', unsafe_allow_html=True)
                        st.button("✓ Picked" if on else "Pick", key=f"pre_{n}", type="primary" if on else "tertiary", on_click=av_preset, args=(n,), width="stretch")
            b1, b2 = st.columns(2)
            b1.button("Skip, use this one", type="tertiary", on_click=av_step_set, args=(3,), width="stretch"); b2.button("Continue →", type="primary", on_click=av_step_set, args=(2,), width="stretch")
    elif step == 2:
        l, r = st.columns([1, 2.3])
        l.markdown(preview_card(a), unsafe_allow_html=True)
        with r:
            st.button("Surprise me", on_click=av_random, key="dlg_rnd")
            pick_grid("Skin tone", list(SKIN), "skin", 6, lambda o: dot(SKIN[o]))
            pick_grid("Hairstyle", HAIRS, "hair", 4, lambda o: mini_av(dict(a, hair=o)))
            pick_grid("Hair colour", list(HAIRC), "hcol", 6, lambda o: dot(HAIRC[o]), lambda o: HAIRC[o])
            pick_grid("Outfit", OUTFITS, "outfit", 4, lambda o: mini_av(dict(a, outfit=o)))
            pick_grid("Outfit colour", list(OUTC), "ocol", 4, lambda o: dot(OUTC[o]), lambda o: OUTC[o])
            pick_grid("Background", list(BGC), "bg", 6, lambda o: dot(BGC[o]), lambda o: BGC[o])
            st.markdown("#### Face and accessories")
            c1, c2 = st.columns(2)
            a["eyes"] = c1.selectbox("Eyes", EYES, key=wk("eyes")); a["mouth"] = c2.selectbox("Expression", MOUTHS, key=wk("mouth"))
            a["eyewear"] = c1.selectbox("Eyewear", EYEWEAR, key=wk("eyewear")); a["head"] = c2.selectbox("Headgear", HEADGEAR, key=wk("head"))
            a["extras"] = st.multiselect("Accessories", EXTRAS, key=wk("extras"))
            with st.expander("Custom colours"):
                a["hcol"] = st.color_picker("Hair colour", key=wk("hcol")); a["ocol"] = st.color_picker("Outfit colour", key=wk("ocol")); a["bg"] = st.color_picker("Background colour", key=wk("bg"))
            b1, b2 = st.columns(2)
            b1.button("← Back", type="tertiary", on_click=av_step_set, args=(1,), width="stretch", key="back2"); b2.button("Continue →", type="primary", on_click=av_step_set, args=(3,), width="stretch", key="cont2")
    else:
        _, mid, _ = st.columns([1, 2.4, 1])
        with mid:
            nm = a["cname"] or P["name"]
            st.markdown(f'<div class="prevcard">{avatar_html(200, a)}<div class="ttl">Looking good, {esc(nm)}!</div><span class="mu">Happy with it? Save it to your profile, or start again.</span></div>', unsafe_allow_html=True)
            a["cname"] = st.text_input("Character name", max_chars=16, placeholder="e.g. Blaze", key=wk("cname"))
            s1, s2 = st.columns(2)
            if s1.button("Save my avatar", type="primary", width="stretch"):
                ss.av = copy.deepcopy(ss.draft); ss.draft = None; ss.flash = "Avatar saved"; st.rerun()
            s2.button("Start again", on_click=av_start_again, width="stretch")
            t1, t2, t3 = st.columns(3)
            t1.button("← Back", type="tertiary", on_click=av_step_set, args=(2,), width="stretch", key="back3")
            if t2.button("Cancel", type="tertiary", width="stretch"): ss.draft = None; st.rerun()
            t3.button("Reset to default", on_click=av_ask_reset, width="stretch")
            if ss.confirm_reset:
                st.warning("Reset the editor to the default look? Press Save my avatar afterwards to keep it.")
                y, n = st.columns(2); y.button("Yes, reset", on_click=av_do_reset, key="rs_y", width="stretch"); n.button("No, keep editing", type="tertiary", on_click=av_no_reset, key="rs_n", width="stretch")

# ============================================================ ONBOARDING (splash + 5 short screens)
LEVELS = ["Beginner", "Intermediate", "Advanced"]; INTENS = ["Light", "Moderate", "High"]; EQUIP = ["Bodyweight only", "Basic (bands, dumbbells)", "Full gym"]
DIETS = ["Vegetarian", "Non-vegetarian", "Vegan", "Eggetarian", "Jain"]; NFOC = ["Balanced everyday energy", "Fuel for long matches", "Recovery after training", "Build healthy eating habits"]
MINS = [20, 30, 45, 60, 90, 120]; HEX = re.compile(r"^#[0-9a-fA-F]{6}$"); BACKUP_VERSION = 2

def parse_backup(raw):
    """Validate and clean a backup file. Returns (data, None) or (None, error message). Nothing is applied here."""
    try: d = json.loads(raw)
    except Exception: return None, "This file is not valid JSON, so it cannot be a CoachBot backup."
    if not isinstance(d, dict) or not isinstance(d.get("profile"), dict) or not isinstance(d.get("avatar"), dict):
        return None, "This does not look like a CoachBot backup: the profile or avatar section is missing."
    warn = []; p = copy.deepcopy(DEFAULT_P)
    for k, v in d["profile"].items():
        if k in p and isinstance(v, type(p[k])) and not isinstance(v, bool): p[k] = v[:200] if isinstance(v, str) else v
    for k, opts in (("sport", SPORTS), ("level", LEVELS), ("intensity", INTENS), ("equipment", EQUIP), ("diet", DIETS), ("nfocus", NFOC), ("mins", MINS)):
        if p[k] not in opts: warn.append(f"Profile field '{k}' was invalid and was reset."); p[k] = DEFAULT_P[k]
    if not 8 <= p["age"] <= 19: warn.append("Age was outside 8-19 and was reset."); p["age"] = DEFAULT_P["age"]
    if not 1 <= p["days"] <= 7: warn.append("Training days were outside 1-7 and were reset."); p["days"] = DEFAULT_P["days"]
    if not p["name"].strip(): warn.append("The name was empty, so 'Athlete' is used."); p["name"] = "Athlete"
    av = copy.deepcopy(DEFAULT_AV)
    for k, v in d["avatar"].items():
        if k not in av: continue
        ok = ((k == "skin" and v in SKIN) or (k == "hair" and v in HAIRS) or (k == "outfit" and v in OUTFITS) or (k == "eyes" and v in EYES) or (k == "mouth" and v in MOUTHS)
              or (k == "eyewear" and v in EYEWEAR) or (k == "head" and v in HEADGEAR) or (k in ("hcol", "ocol", "bg") and isinstance(v, str) and HEX.match(v))
              or (k == "extras" and isinstance(v, list) and all(x in EXTRAS for x in v)) or (k == "cname" and isinstance(v, str)))
        if ok: av[k] = v[:16] if k == "cname" else v
        else: warn.append(f"Avatar field '{k}' was invalid and was reset.")
    prog, dropped = [], 0
    for r in (d.get("progress") if isinstance(d.get("progress"), list) else []):
        try:
            dt = date.fromisoformat(str(r["Date"])); mn, ef, di = int(r["Minutes"]), int(r["Effort"]), int(r["Discomfort"])
            if 5 <= mn <= 300 and 1 <= ef <= 10 and 0 <= di <= 10 and dt <= date.today(): prog.append(dict(Date=str(dt), Minutes=mn, Effort=ef, Discomfort=di))
            else: dropped += 1
        except Exception: dropped += 1
    if dropped: warn.append(f"{dropped} invalid session record(s) were skipped.")
    vic = set()
    for x in (d.get("victories") if isinstance(d.get("victories"), list) else []):
        try:
            if date.fromisoformat(str(x)) <= date.today(): vic.add(str(x))
        except Exception: pass
    done = [k for k in (d.get("done") if isinstance(d.get("done"), list) else []) if k in MK]
    plans = d.get("plans"); plans = max(plans if isinstance(plans, int) and plans >= 0 else 0, len(done))
    return dict(profile=p, avatar=av, progress=prog, victories=sorted(vic), done=done, plans=plans, warnings=warn, exported=d.get("exported")), None

def apply_backup(d):
    ss.p.clear(); ss.p.update(d["profile"]); ss.av.clear(); ss.av.update(d["avatar"]); ss.progress = list(d["progress"]); ss.victories = list(d["victories"])
    ss.done = set(d["done"]); ss.plans = d["plans"]; ss.onboarded = True; ss.draft = None

def backup_preview(d):
    p = d["profile"]; w = "".join(f"<li>{esc(x)}</li>" for x in d["warnings"])
    glass(f"<div class='lbl'>Backup contents{' · exported ' + esc(str(d['exported'])) if d.get('exported') else ''}</div><div class='ttl'>{esc(p['name'])}</div><span class='mu'>{esc(p['sport'])} · {esc(p['position'] or 'no position set')} · {p['level']}<br>"
          f"{len(d['progress'])} sessions · {len(d['victories'])} daily victories · {len(d['done'])} modules tried · {d['plans']} plans</span>" + (f"<ul class='mu'>{w}</ul>" if w else ""))

def onboarding():
    n = ss.step
    if n < 0:
        st.markdown('<div class="splash"><div class="brand">Coach<em>Bot</em><small>AI</small></div><div class="rule2"></div><div class="tag">Your personal AI sports coach.</div><div class="mini">Train smarter &nbsp;·&nbsp; Recover safely &nbsp;·&nbsp; Fuel well</div></div>', unsafe_allow_html=True)
        _, c, _ = st.columns([1, 1.2, 1])
        if c.button("Get started", type="primary", width="stretch"): ss.step = 0; st.rerun()
        with st.expander("Returning athlete? Restore a backup"):
            up = st.file_uploader("Backup file (.json)", type="json")
            if up:
                data, err = parse_backup(up.getvalue().decode("utf-8", "ignore"))
                if err: st.error(err)
                else:
                    backup_preview(data)
                    if st.button("Restore this backup", type="primary", key="splash_restore"): apply_backup(data); st.rerun()
        return
    ok = True
    if n == 0:
        st.markdown("# First, who are you?"); st.markdown('<div class="sub">Let us know what to call you.</div>', unsafe_allow_html=True)
        P["name"] = st.text_input("Your first name", P["name"]); P["age"] = st.number_input("Age", 8, 19, P["age"]); ok = bool(P["name"].strip())
    elif n == 1:
        st.markdown("# Your sport"); st.markdown('<div class="sub">What do you play and what are you aiming for?</div>', unsafe_allow_html=True)
        sel("Sport", SPORTS, "sport"); P["position"] = st.text_input("Position or role", P["position"], placeholder="e.g. right-arm fast bowler")
        sel("Experience level", ["Beginner", "Intermediate", "Advanced"], "level"); P["goal"] = st.text_input("Main goal", P["goal"], placeholder="build stamina, improve passing accuracy")
    elif n == 2:
        st.markdown("# Your training"); st.markdown('<div class="sub">So plans fit your week and your body.</div>', unsafe_allow_html=True)
        a, b = st.columns(2); P["days"] = a.slider("Training days per week", 1, 7, P["days"]); P["mins"] = b.select_slider("Session length (min)", [20, 30, 45, 60, 90, 120], P["mins"])
        P["intensity"] = st.select_slider("Preferred intensity", ["Light", "Moderate", "High"], P["intensity"])
        sel("Equipment", ["Bodyweight only", "Basic (bands, dumbbells)", "Full gym"], "equipment")
        P["injury"] = st.text_area("Injuries or sore spots (write None if none)", P["injury"], height=80)
    elif n == 3:
        st.markdown("# Food and fuel"); st.markdown('<div class="sub">For eating guides that suit you.</div>', unsafe_allow_html=True)
        sel("Diet type", ["Vegetarian", "Non-vegetarian", "Vegan", "Eggetarian", "Jain"], "diet"); P["allergies"] = st.text_input("Allergies or foods to avoid", P["allergies"])
        sel("Nutrition focus", ["Balanced everyday energy", "Fuel for long matches", "Recovery after training", "Build healthy eating habits"], "nfocus"); P["notes"] = st.text_input("Anything else about food? (optional)", P["notes"])
    else:
        st.markdown("# Create your character"); st.markdown('<div class="sub">Design your athlete and name them. You can change it any time.</div>', unsafe_allow_html=True)
        l_, r_ = st.columns([1, 1.4])
        l_.markdown(avatar_html(180) + f'<div class="avname">{esc(ss.av["cname"]) or "Your character"}</div>', unsafe_allow_html=True)
        with r_:
            st.markdown('<div class="card"><div class="ttl">Make it yours</div>Choose a ready-made character, then fine-tune the hair, outfit and accessories.</div>', unsafe_allow_html=True)
            if st.button("Create my avatar", type="primary", key="ob_av"): open_avatar_dialog()
    st.write(""); b1, b2, _ = st.columns([1, 1, 3])
    if n > 0 and b1.button("Back", type="tertiary"): ss.step -= 1; st.rerun()
    if n < 4:
        if b2.button("Next", type="primary"):
            if ok: ss.step += 1; st.rerun()
            else: st.warning("Please enter your name to continue.")
    elif b2.button("Start", type="primary"): ss.onboarded = True; ss.nav = "Home"; st.rerun()

if not ss.onboarded:
    onboarding(); st.stop()

# ============================================================ PAGES
def badge_list():
    streak = stats()[3]; users = sum(m["r"] == "user" for m in ss.chat)
    return [("🌱", "First Step", "Finish your setup", True), ("🎨", "Character Creator", "Name your character", bool(ss.av["cname"])), ("📋", "Plan Maker", "Create your first plan", ss.plans >= 1),
            ("📚", "Plan Master", "Create 5 plans", ss.plans >= 5), ("🧭", "Explorer", "Try 5 modules", len(ss.done) >= 5), ("🏅", "Full Playbook", "Try all 11 modules", len(ss.done) >= len(M)),
            ("💪", "Session Starter", "Log a session", len(ss.progress) >= 1), ("📈", "Consistent", "Log 5 sessions", len(ss.progress) >= 5), ("🔥", "3-Day Streak", "Win 3 days in a row", streak >= 3),
            ("⚡", "Week Warrior", "Win 7 days in a row", streak >= 7), ("💬", "Chat Champion", "Ask 3 questions", users >= 3), ("🧪", "Scientist", "Run a Lab comparison", any(r["kind"] != "Connection test" for r in ss.lab))]

def page_home():
    xp, lvl, ttl, streak, vd = stats(); today = str(date.today()); pct = xp % 100
    head(f"Welcome back, {esc(P['name'])}", "Your current focus, your progress and your next step.")
    last = ss.log[-1]["feature"] if ss.log else "No plan generated yet"
    l, r = st.columns([1.3, 1])
    with l:
        st.markdown(f'<div class="card flex">{avatar_html(88)}<div><div class="lbl">Currently working on</div><div class="ttl">{esc(P["goal"] or "Set a main goal")}</div>'
                    f'<div class="mu">{esc(P["sport"])} · {esc(P["position"] or "All-round")} · {P["level"]}<br>{P["days"]} days a week · {P["mins"]} min sessions<br>Latest module: {esc(last)}</div></div></div>', unsafe_allow_html=True)
    with r:
        st.markdown(f'<div class="card"><div class="lbl">Level {lvl} · {ttl}</div><div class="ttl">{xp} XP</div><div class="bar"><i style="width:{pct}%"></i></div><div class="mu">{100 - pct} XP to level {lvl + 1}</div></div>', unsafe_allow_html=True)
    wstart = str(date.today() - timedelta(days=6)); wk_s = [s_ for s_ in ss.progress if s_["Date"] >= wstart]; wk = len(wk_s)
    a_, b_, c_, d_ = st.columns(4); a_.metric("Level", lvl); b_.metric("Streak", f"{streak} d"); c_.metric("Plans made", ss.plans); d_.metric("Sessions (7d)", f"{wk}/{P['days']}")
    used = [MK[k]["title"] for k in REC_ORDER if k in ss.done]; nxt = next((k for k in REC_ORDER if k not in ss.done), None); B = badge_list(); got = [b[1] for b in B if b[3]]
    last_s = max((s_["Date"] for s_ in ss.progress), default=None)
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="card"><div class="lbl">Coaching plans</div><div class="ttl">{len(ss.done)} of {len(M)} modules</div><div class="mu">{esc(", ".join(used[:3]) + (" and more" if len(used) > 3 else "")) if used else "No plans created yet"}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="card"><div class="lbl">Training this week</div><div class="ttl">{sum(s_["Minutes"] for s_ in wk_s)} min</div><div class="mu">{wk} of {P["days"]} planned sessions<br>{("Last session: " + last_s) if last_s else "No sessions logged yet"}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="card"><div class="lbl">Achievements</div><div class="ttl">{len(got)} of {len(B)} badges</div><div class="mu">{esc(", ".join(got[:3]))}{" and more" if len(got) > 3 else ""}</div></div>', unsafe_allow_html=True)
    WHY = dict(master="It anchors your week, so your other plans can stay consistent with it.", workout="It builds on your weekly plan for your position.")
    if not P["goal"]: msg, lab, act = "Add a main goal so every plan is built around what you are working towards.", "Open My Profile", ("page", "My Profile")
    elif len(ss.done) < 2 and nxt: msg, lab, act = f"Create your {MK[nxt]['title']}. {WHY.get(nxt, 'It links with the plans you already have.')}", f"Open {MK[nxt]['title']}", ("mod", nxt)
    elif not ss.progress: msg, lab, act = "Log your first training session to start tracking progress.", "Log a session", ("page", "Training Progress")
    elif nxt: msg, lab, act = f"Round out your plans with the {MK[nxt]['title']}.", f"Open {MK[nxt]['title']}", ("mod", nxt)
    else: msg, lab, act = "You have tried every module. Ask the coach about anything you want to refine.", "Open CoachBot Chat", ("page", "CoachBot Chat")
    st.markdown("#### Next actions"); n1, n2 = st.columns(2)
    with n1:
        st.markdown(f'<div class="card"><div class="lbl">Suggested next step</div>{msg}</div>', unsafe_allow_html=True)
        if st.button(lab, type="primary", width="stretch", key="next_step"): open_module(act[1]) if act[0] == "mod" else goto(act[1])
    with n2:
        st.markdown(f'<div class="card"><div class="lbl">Daily challenge</div>{today_challenge()}</div>', unsafe_allow_html=True)
        if today in ss.victories: st.success("Victory claimed today.")
        elif st.button("I did it. Claim my victory", type="primary", width="stretch"): claim_victory()
    st.markdown("#### Daily coaching tip")
    if today in ss.tips: glass(ss.tips[today])
    elif st.button("Get today's tip"):
        with st.container(): t = run(f"{ctx()}\nGive ONE short, practical coaching tip for today for this athlete's sport and position (max 60 words).", .9, "Daily tip")
        if t: ss.tips[today] = t
    st.markdown("#### Quick access"); q = st.columns(4)
    for col, (lab_, pg_) in zip(q, [("Coaching Studio", "Coaching Studio"), ("Log session", "Training Progress"), ("Ask coach", "CoachBot Chat"), ("Edit avatar", "Customise Avatar")]):
        if col.button(lab_, width="stretch", key="q_" + pg_): goto(pg_)
    st.markdown(SAFE, unsafe_allow_html=True)

def page_profile():
    head("My profile", "Edit anything, any time. Changes save instantly.")
    t1, t2, t3, t4 = st.tabs(["Basics", "Training", "Nutrition", "Backup"])
    with t1:
        P["name"] = st.text_input("First name", P["name"]) or P["name"]; P["age"] = st.number_input("Age", 8, 19, P["age"])
        sel("Sport", SPORTS, "sport"); P["position"] = st.text_input("Position or role", P["position"]); sel("Experience level", ["Beginner", "Intermediate", "Advanced"], "level")
        P["goal"] = st.text_input("Main goal", P["goal"])
    with t2:
        a, b = st.columns(2); P["days"] = a.slider("Training days per week", 1, 7, P["days"]); P["mins"] = b.select_slider("Session length (min)", [20, 30, 45, 60, 90, 120], P["mins"])
        P["intensity"] = st.select_slider("Preferred intensity", ["Light", "Moderate", "High"], P["intensity"]); sel("Equipment", ["Bodyweight only", "Basic (bands, dumbbells)", "Full gym"], "equipment")
        P["injury"] = st.text_area("Injury history or limits", P["injury"], height=90)
    with t3:
        sel("Diet type", ["Vegetarian", "Non-vegetarian", "Vegan", "Eggetarian", "Jain"], "diet"); P["allergies"] = st.text_input("Allergies or foods to avoid", P["allergies"])
        sel("Nutrition focus", ["Balanced everyday energy", "Fuel for long matches", "Recovery after training", "Build healthy eating habits"], "nfocus"); P["notes"] = st.text_input("Other nutrition notes", P["notes"])
    with t4:
        st.markdown("**What is temporary and what is saved**")
        st.markdown("- **Temporary** (cleared when you close or reload the app): your profile, avatar, progress log, XP, badges, chat and generated plans.\n"
                    "- **Saved only if you download it:** the backup file below, which holds your profile, avatar, session log, daily victories, plan count and modules tried. Generated plan text and chat are not included.\n"
                    "- Nothing is stored on a server or in a database.")
        bk = json.dumps(dict(app="CoachBot AI", version=BACKUP_VERSION, exported=date.today().isoformat(), profile=P, avatar=ss.av, progress=ss.progress, victories=ss.victories, plans=ss.plans, done=sorted(ss.done)), indent=1)
        st.download_button("Download backup", bk, "coachbot_backup.json", "application/json")
        st.markdown("**Restore a backup**")
        up = st.file_uploader("Choose a backup file (.json)", type="json", key="restore")
        if up:
            data, err = parse_backup(up.getvalue().decode("utf-8", "ignore"))
            if err: st.error(err)
            else:
                backup_preview(data)
                ok_ = st.checkbox("I understand this replaces my current profile, avatar and progress.", key="restore_ok")
                if st.button("Restore this backup", type="primary", disabled=not ok_, key="restore_go"): apply_backup(data); ss.flash = "Backup restored"; st.rerun()

def page_avatar():
    head("Customise avatar", "Your character is part of your athlete identity. Edit it any time.")
    if ss.open_av: ss.open_av = False; open_avatar_dialog()
    a = ss.av; l, r = st.columns([1, 1.6])
    l.markdown(avatar_html(200) + f'<div class="avname">{esc(a["cname"]) or "Your character"}</div>', unsafe_allow_html=True)
    with r:
        glass(f"<div class='ttl'>{esc(a['cname']) or 'Your character'}</div><span class='mu'>Hair: {a['hair']} · Outfit: {a['outfit']}<br>Eyewear: {a['eyewear']} · Headgear: {a['head']}<br>Accessories: {esc(', '.join(a['extras']) or 'None')}</span>")
        if st.button("Edit avatar", type="primary", key="av_edit"): open_avatar_dialog()
        st.caption("Changes apply everywhere as soon as you save. Your profile, XP, plans and progress are never affected.")

def page_studio():
    head("Coaching Studio", "Eleven AI modules, personalised from your profile.")
    cat = st.radio("Category", CATS, horizontal=True, label_visibility="collapsed", key="studio_cat")
    mods = [m for m in M if m["cat"] == cat]; title = st.selectbox("Module", [m["title"] for m in mods], label_visibility="collapsed", key=f"mod_{cat}")
    m = next(x for x in mods if x["title"] == title); temp = m["temp"] if auto else man_t
    glass(f"<b>{m['title']}</b><br>{m['blurb']}<br><span class='mu'>Default temperature {m['temp']} · uses your sport, position, level, schedule, equipment, injuries and diet</span>")
    lk = linked_keys(m["key"])
    if lk: st.caption("Linked to your " + " and ".join(MK[x]["title"] for x in lk) + ", so the plans stay consistent.")
    elif LINKS.get(m["key"]): st.caption("Tip: create your " + " or ".join(MK[x]["title"] for x in LINKS[m["key"]]) + " first so this plan can stay consistent with it.")
    extra = st.text_input("Anything specific? (optional)", placeholder="e.g. exam week, only 30 minutes per session", max_chars=300, key=f"ex_{m['key']}")
    prompt = build(m, extra.strip())
    with st.expander("View the prompt sent to Gemini"): st.code(prompt, language="text")
    c1, c2 = st.columns([1, 2]); go = c1.button("Generate", type="primary", width="stretch"); fresh = c2.checkbox("Force a fresh response", key=f"fr_{m['key']}")
    slot = st.container(key="aiout"); shown = False
    if go:
        ck = hashlib.md5(f"{prompt}|{temp}|{top_p}|{top_k}|{model_name}|{max_tok}".encode()).hexdigest()
        if ck in ss.cache and not fresh:
            ss.outputs[m["key"]] = dict(ss.cache[ck], cached=True)
        else:
            with slot:
                with st.spinner("Your coach is preparing this..."): text = run(prompt, temp, m["title"])
            if text:
                rec = dict(text=text, lid=ss.log[-1]["id"], flags=ss.log[-1]["safety_flags"], cached=False, checks=attach_checks(m, text)); ss.cache[ck] = rec; ss.outputs[m["key"]] = rec
                ss.plans += 1; ss.done.add(m["key"]); shown = True
    rec = ss.outputs.get(m["key"])
    if rec:
        if not shown:
            with slot: st.markdown(rec["text"])
            if rec.get("cached"): st.caption("Showing your saved result for these exact settings. Tick Force a fresh response to regenerate.")
        show_checks(rec)
        if m["key"] == "nutrition":
            plot(px.pie(pd.DataFrame({"Part of plate": ["Carbohydrates", "Protein", "Vegetables and fruit", "Healthy fats"], "Share": [35, 25, 30, 10]}), names="Part of plate", values="Share", hole=.6, title="Balanced-plate guide (not a calorie target)"))
        st.download_button("Download this plan", f"# {m['title']} for {P['name']}\n\n{rec['text']}\n", f"coachbot_{m['key']}.md")
        fb = st.radio("Was this helpful?", ["Helpful", "Needs work"], horizontal=True, index=ss.fb.get(rec["lid"]) and ["Helpful", "Needs work"].index(ss.fb[rec["lid"]]), key=f"fb_{rec['lid']}")
        if fb: ss.fb[rec["lid"]] = fb
        feedback_form(rec)
    st.markdown(SAFE, unsafe_allow_html=True)

def page_chat():
    head("CoachBot chat", "Ask anything. Your coach knows your profile and this conversation.")
    for m in ss.chat:
        with st.chat_message(m["r"]): st.markdown(m["t"])
    if not ss.chat: st.caption("Try: How do I stay calm before a final? · What can I eat before an 8am match?")
    if q := st.chat_input("Ask your coach...", max_chars=800):
        ss.chat.append(dict(r="user", t=q))
        with st.chat_message("user"): st.markdown(q)
        hist = "\n".join(f"{'Athlete' if x['r'] == 'user' else 'Coach'}: {x['t']}" for x in ss.chat[-7:-1])
        with st.chat_message("assistant"): a = run(f"{ctx()}\nCONVERSATION SO FAR:\n{hist}\nATHLETE ASKS: {q}\nReply conversationally and concisely, tailored to this athlete.", .6, "CoachBot chat")
        if a: ss.chat.append(dict(r="assistant", t=a))
        else: ss.chat.pop()
    if ss.chat and st.button("Clear chat", type="tertiary"): ss.chat = []; st.rerun()

def prog_summary(df):
    wk = int((df.Date >= str(date.today() - timedelta(days=6))).sum())
    return (f"{len(df)} sessions logged, {int(df.Minutes.sum())} total minutes, {wk} sessions in the last 7 days against a target of {P['days']} training days, "
            f"average effort {df.Effort.mean():.1f}/10, highest discomfort {int(df.Discomfort.max())}/10, latest discomfort {int(df.Discomfort.iloc[-1])}/10.")

def page_progress():
    head("Training progress", "Log sessions and watch your consistency grow.")
    with st.form("sess", clear_on_submit=True):
        a, b = st.columns(2); dt = a.date_input("Date", date.today(), max_value=date.today()); mins = b.number_input("Minutes trained", 5, 300, P["mins"])
        e = a.slider("Effort (1 easy - 10 maximum)", 1, 10, 6); d = b.slider("Discomfort or pain (0 none - 10 severe)", 0, 10, 0)
        if st.form_submit_button("Add session", type="primary"): ss.progress.append(dict(Date=str(dt), Minutes=int(mins), Effort=e, Discomfort=d)); st.toast("Session logged +15 XP"); st.rerun()
    if not ss.progress: st.info("No sessions yet. Add your first one above."); st.caption("Session data lives in this browser session. Use Backup in My Profile to keep it."); return
    df = pd.DataFrame(ss.progress).sort_values("Date"); wk = int((df.Date >= str(date.today() - timedelta(days=6))).sum())
    a, b, c, d = st.columns(4); a.metric("Sessions", len(df)); b.metric("Total minutes", int(df.Minutes.sum())); c.metric("This week", f"{wk}/{P['days']}"); d.metric("Avg effort", round(df.Effort.mean(), 1))
    st.progress(min(wk / max(P["days"], 1), 1.0), "Weekly consistency vs your training-day target")
    plot(px.bar(df, x="Date", y="Minutes", title="Minutes trained")); plot(px.line(df, x="Date", y=["Effort", "Discomfort"], markers=True, title="Effort and discomfort"))
    if df.Discomfort.iloc[-1] >= 6: st.error("You reported high discomfort. Please rest and see a doctor or physiotherapist before training again.")
    if st.button("AI feedback on my progress"):
        with st.container(): run(f"{ctx()}\nTRAINING LOG (most recent 30 sessions):\n{df.tail(30).to_string(index=False)}\nSUMMARY (calculated from the log; do not invent other data): {prog_summary(df)}{linked_text(['master'])}\nGive encouraging, specific feedback on consistency, flag any pain or overtraining signs conservatively, and suggest next week's adjustments.", .5, "Progress feedback")

def page_achievements():
    head("Achievements", "Earn badges, build your streak, level up.")
    xp, lvl, ttl, streak, vd = stats()
    a, b, c = st.columns(3); a.metric("Level", f"{lvl} · {ttl}"); b.metric("Day streak", streak); c.metric("XP", xp)
    st.progress((xp % 100) / 100, f"{100 - xp % 100} XP to level {lvl + 1}")
    st.markdown("### Today's victory"); st.markdown(f'<div class="chal">{today_challenge()}</div>', unsafe_allow_html=True)
    if str(date.today()) in ss.victories: st.success("Victory claimed today. Come back tomorrow to extend your streak.")
    elif st.button("I did it. Claim my victory", type="primary"): claim_victory()
    users = sum(m["r"] == "user" for m in ss.chat); mins = sum(s["Minutes"] for s in ss.progress)
    B = badge_list()
    st.markdown("### Badges"); st.caption(f"{sum(x[3] for x in B)} of {len(B)} unlocked. XP is calculated from your activity, so reruns never double-count it.")
    cols = st.columns(3)
    for i, (ic, nm, ds, ok) in enumerate(B): cols[i % 3].markdown(f'<div class="badge {"on" if ok else "off"}"><div class="bi">{ic}</div><b>{nm}</b><span>{ds}</span></div>', unsafe_allow_html=True)
    st.markdown("### Milestones")
    for lab, ok in [("First training session logged", len(ss.progress) >= 1), ("300 minutes trained", mins >= 300), ("Reach level 3", lvl >= 3), ("Complete 7 daily victories", vd >= 7)]: st.markdown(f"{'✅' if ok else '⬜'} {lab}")
    with st.expander("How XP works"): st.markdown("First plan from each module **+10** · Training session **+15** · Daily victory **+25** · Coach question **+5**. Every 100 XP is a level.")

def lab_row(kind, module, setting, text):
    m = next((x for x in M if x["title"] == module), None); ch = attach_checks(m, text) if m else []
    ss.lab.append(dict(time=datetime.now().strftime("%H:%M:%S"), kind=kind, module=module, setting=setting, latency_s=ss.log[-1]["latency_s"], score=ss.log[-1].get("score"),
                       **{c["criterion"]: c["status"] for c in ch}, **text_metrics(text)))

def page_insights():
    head("AI insights", "Real testing evidence: parameters, comparisons, logs and reliability.")
    t1, t2, t3, t4, t5, t6 = st.tabs(["Temperature lab", "Prompt lab", "Generation log", "Evaluation", "Reliability", "Model settings"])
    with t1:
        st.caption("Runs the same prompt twice with one setting changed. Uses two API calls. Results appear in the Evaluation and Generation log tabs.")
        title = st.selectbox("Module", [m["title"] for m in M], key="lab_mod"); m = next(x for x in M if x["title"] == title)
        what = st.radio("Setting to compare", ["Temperature", "Top-p", "Top-k"], horizontal=True, key="lab_what"); a, b = st.columns(2)
        if what == "Temperature": lo = a.slider("Low temperature", 0.0, 0.5, 0.3, 0.05); hi = b.slider("High temperature", 0.5, 1.0, 0.9, 0.05)
        elif what == "Top-p": lo = a.slider("Lower top-p", 0.1, 0.7, 0.5, 0.05); hi = b.slider("Higher top-p", 0.75, 1.0, 0.95, 0.05)
        else: lo = a.slider("Lower top-k", 1, 30, 10); hi = b.slider("Higher top-k", 40, 100, 80)
        base_t = m["temp"] if auto else man_t
        if st.button(f"Compare {what.lower()}" if what != "Temperature" else "Compare temperatures", type="primary"):
            for col, v in ((a, lo), (b, hi)):
                with col:
                    st.markdown(f"**{what} {v}**")
                    tx = run(build(m), v if what == "Temperature" else base_t, f"{m['title']} [LAB {what.lower()} {v}]", p_over=v if what == "Top-p" else None, k_over=v if what == "Top-k" else None)
                    if tx: lab_row(what, m["title"], f"{what.lower()} {v}", tx)
    with t2:
        st.caption("Compares two system-prompt versions on the same task and temperature. v1 is the original minimal prompt with no profile. For v4 and v5 only the system prompt differs; the task and profile text are the current ones.")
        title = st.selectbox("Module", [m["title"] for m in M], key="plab_mod"); m = next(x for x in M if x["title"] == title)
        vers = list(PROMPT_TEXTS); va = st.selectbox("Version A", vers, index=0, key="pl_a"); vb = st.selectbox("Version B", vers, index=len(vers) - 1, key="pl_b"); a, b = st.columns(2)
        if st.button("Compare prompt versions", type="primary"):
            for col, ver in ((a, va), (b, vb)):
                with col:
                    st.markdown(f"**{ver}{' (current)' if ver == SYS_VER else ''}**")
                    prompt = f"Task: {task_text(m)}" if ver == "v1" else build(m)
                    tx = run(prompt, m["temp"], f"{m['title']} [LAB {ver}]", PROMPT_TEXTS[ver], ver)
                    if tx: lab_row("Prompt version", m["title"], ver, tx)
        if ss.lab:
            st.markdown("**Recorded comparisons**"); st.dataframe(pd.DataFrame(ss.lab), width="stretch", hide_index=True)
        st.markdown("**Prompt version history**"); st.dataframe(pd.DataFrame(PROMPT_HISTORY, columns=["Version", "What changed"]), width="stretch", hide_index=True)
    with t3:
        if ss.log:
            df = pd.DataFrame(ss.log); df["feedback"] = df["id"].map(ss.fb); df = df.drop(columns=[c for c in ("checks",) if c in df.columns])
            a, b, c, d = st.columns(4); a.metric("Generations", len(df)); b.metric("Avg latency", f"{df.latency_s.mean():.1f}s"); c.metric("Avg words", int(df.words.mean())); d.metric("Truncated", int(df.truncated.sum()))
            plot(px.scatter(df, x="temperature", y="words", color="feature", size="latency_s", title="Temperature vs response length"))
            plot(px.bar(df.groupby("feature", as_index=False).latency_s.mean(), x="feature", y="latency_s", title="Average latency by feature (s)"))
            if df.feedback.notna().any(): st.markdown("**User feedback by feature**"); st.dataframe(pd.crosstab(df.feature, df.feedback), width="stretch")
            st.dataframe(df.drop(columns=["prompt", "response"]), width="stretch", hide_index=True)
            st.download_button("Export full log (CSV)", df.to_csv(index=False).encode("utf-8"), "coachbot_generation_log.csv", "text/csv")
        else: st.info("Nothing logged yet. Every real Gemini call is recorded here automatically.")
    with t4:
        st.caption("Automatic checks plus your own feedback. Scores: pass = 1, check = 0.5, fail = 0. They are indicators from this session only, not proof of quality or safety.")
        rows = [r for r in ss.log if r.get("checks")]
        if not rows: st.info("No module answers have been checked yet. Generate a plan in the Coaching Studio or run a lab comparison.")
        else:
            d = pd.DataFrame([{k: v for k, v in r.items() if k not in ("prompt", "response", "checks")} for r in rows]); d["feedback"] = d["id"].map(ss.fb)
            cc = [f"c_{c}" for c in CRIT if f"c_{c}" in d.columns]; nice = {f"c_{c}": c for c in CRIT}
            avg = d[cc].mean().rename(index=nice).reset_index(); avg.columns = ["Criterion", "Average score"]
            plot(px.bar(avg, x="Criterion", y="Average score", range_y=[0, 1], title=f"Average automatic score across {len(d)} checked answers"))
            for lab_, col_ in (("Prompt version", "prompt_version"), ("Temperature", "temperature"), ("Top-p", "top_p"), ("Top-k", "top_k"), ("Module", "module")):
                g = d.groupby(col_)[cc + ["score"]].mean().round(2).rename(columns=nice); g.insert(0, "answers", d.groupby(col_).size())
                st.markdown(f"**By {lab_.lower()}**"); st.dataframe(g, width="stretch")
            if ss.fb: qf = pd.Series(list(ss.fb.values())).value_counts().rename_axis("Quick rating").reset_index(name="Answers"); st.markdown("**Quick ratings**"); st.dataframe(qf, hide_index=True, width="stretch")
            if ss.fb_detail:
                fd = pd.DataFrame(ss.fb_detail).T.rename(columns=dict(relevant="Relevant", personal="Personalised", clear="Clear", improve="What could be improved")); fd.index.name = "Answer id"
                st.markdown("**Detailed feedback**"); st.dataframe(fd, width="stretch")
            else: st.caption("No detailed feedback yet. Use Give detailed feedback under an answer in the Coaching Studio.")
        with st.expander("Evaluation criteria"):
            st.dataframe(pd.DataFrame([("Completeness", "Automatic", "Not empty or cut off, long enough, expected elements such as a table or 7 days"), ("Relevance", "Automatic + you", "Module topic terms and the sport are present; you rate relevance"),
                                       ("Personalisation", "Automatic + you", "Mentions your position and goal and opens with Why this fits you; you rate personalisation"), ("Clarity", "Automatic + you", "Headings, lists and paragraph length; you rate clarity"),
                                       ("Consistency", "Automatic", "No conflict with your diet, allergies or equipment (possible conflicts are flagged for you to check)"), ("Safety", "Automatic", "No risky wording and a doctor or physio referral where relevant")],
                                      columns=["Criterion", "How it is measured", "What is checked"]), hide_index=True, width="stretch")
    with t5:
        st.caption("Checks that the AI service is reachable and records every failure type.")
        if st.button("Run connection test"):
            tx = run("Reply with exactly the word OK.", 0.0, "Connection test")
            if tx: st.success(f"Connection OK in {ss.log[-1]['latency_s']}s using {model_name}.")
        st.markdown(f"API key configured: **{'yes' if key else 'no'}**")
        if ss.errors: df = pd.DataFrame(ss.errors); st.dataframe(df, width="stretch", hide_index=True); plot(px.histogram(df, x="error", title="Errors by type"))
        else: st.info("No errors recorded in this session.")
    with t6:
        st.caption("Tune how the coach responds. Changes apply to the next generation.")
        ss.m_name = st.text_input("Gemini model", ss.m_name, key="w_name")
        ss.m_auto = st.toggle("Auto temperature per module", ss.m_auto, key="w_auto"); ss.m_t = st.slider("Manual temperature", 0.0, 1.0, ss.m_t, 0.05, disabled=ss.m_auto, key="w_t")
        ss.m_p = st.slider("Top-p", 0.1, 1.0, ss.m_p, 0.05, key="w_p"); ss.m_k = st.slider("Top-k", 1, 100, ss.m_k, key="w_k"); ss.m_max = st.slider("Max output tokens", 512, 8192, ss.m_max, 256, key="w_max")

def page_about():
    head("About CoachBot AI", "The problem, the design and how it is tested.")
    t1, t2, t3, t4, t5 = st.tabs(["Problem", "Solution", "AI design", "Responsible AI", "Testing and data"])
    with t1:
        st.markdown("Many young athletes, especially in under-resourced communities, have no access to a personal coach. They train without guidance, risk injury, and miss out on position-specific skills and sound nutrition habits. Professional coaching is costly and often unavailable.")
        st.markdown("**Target users:** school-age athletes (8-19), beginners to competitive, across team and individual sports, using only a phone or tablet.")
        st.markdown("**Objectives:** make personalised coaching accessible, keep young athletes safe, and encourage consistent, enjoyable training.")
    with t2:
        st.markdown("CoachBot learns who you are (sport, position, level, schedule, equipment, injuries, diet and allergies) and uses that profile in every AI request. Eleven modules cover training, recovery, fuel and the mental game. Progress tracking, daily victories, XP, levels and badges keep athletes motivated, and a customisable character makes the app feel personal.")
        st.dataframe(pd.DataFrame([(m["title"], m["cat"], m["temp"], m["blurb"]) for m in M], columns=["Module", "Category", "Default temperature", "What it does"]), width="stretch", hide_index=True)
    with t3:
        st.markdown(f"**Configured model:** `{model_name}` via the Google Gemini API. Gemini 3.5 Flash-Lite is configured as the teacher-approved replacement model. You can change it in AI Insights > Model settings.")
        st.markdown(f"**Prompting:** each request combines a system prompt ({SYS_VER}) holding the safety and coaching rules, the full athlete profile, and a module-specific task with an explicit output format and examples.")
        st.dataframe(pd.DataFrame([("Temperature", "0.3-0.4 for safety-critical modules, 0.7-0.9 for creative ones (auto), or manual"), ("Top-p", f"{top_p}"), ("Top-k", f"{top_k}"), ("Max output tokens", f"{max_tok}")], columns=["Parameter", "Setting"]), width="stretch", hide_index=True)
    with t4:
        st.markdown("- No extreme dieting, fasting, weight cutting, calorie targets or supplements. Nutrition focuses on adequate, balanced eating and respects allergies.\n- No diagnosis. Injury guidance is conservative, never advises training through pain, and refers to a doctor or physiotherapist.\n- Every module answer is scanned for risky terms and run through automatic checks (completeness, relevance, personalisation, clarity, consistency with your profile and safety). These are heuristics that flag things to review, not proof that the advice is correct or safe.\n- Only the details needed for coaching are collected. No body measurements are requested.")
        st.markdown(SAFE, unsafe_allow_html=True)
    with t5:
        st.markdown("**Testing:** the Temperature lab and Prompt lab record real comparisons; the generation log stores model, temperature, top-p, top-k, length and latency for every call; the Reliability tab logs every error type; users rate responses and can give detailed feedback; the Evaluation tab summarises the automatic checks and that feedback. All statistics come from actual calls in the current session.")
        st.markdown("**Data:** profile, progress, achievements and chat are stored only in your browser session. They are not saved permanently, and reloading the app clears them. Use Backup in My Profile to save and restore them.")

PAGES = {"Home": page_home, "My Profile": page_profile, "Customise Avatar": page_avatar, "Coaching Studio": page_studio, "CoachBot Chat": page_chat,
         "Training Progress": page_progress, "Achievements": page_achievements, "AI Insights": page_insights, "About": page_about}
if ss.goto in PAGES: ss.nav = ss.goto
ss.goto = None
with st.sidebar:
    st.markdown('<div class="wm">Coach<em>Bot</em><small>AI</small></div>', unsafe_allow_html=True)
    st.markdown(avatar_html(110), unsafe_allow_html=True)
    st.markdown(f"### {esc(ss.av.get('cname') or P['name'] or 'CoachBot AI')}")
    _xp, _lvl, _ttl, _, _ = stats(); st.caption(f"Level {_lvl} · {_ttl}")
    if st.button("Edit avatar", key="sb_edit", width="stretch"): goto("Customise Avatar")
    page = st.radio("Menu", list(PAGES), key="nav", label_visibility="collapsed")
if page != "Customise Avatar": ss.draft = None
if ss.flash: st.toast(ss.flash); ss.flash = None
PAGES[page]()
