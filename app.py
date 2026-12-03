import json
import os
import time
import re
import hashlib
from datetime import datetime
from html import escape as html_escape
from pathlib import Path
from typing import Any, Tuple, List, Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from fpdf import FPDF
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

st.set_page_config(
    page_title="TruthLens Intelligence — Verifying What We See Online",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# CUSTOM CSS & MODERN OBSERVATORY DESIGN SYSTEM
# ---------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    letter-spacing: -0.01em;
}

code, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Hide Streamlit top header bar and clean up top whitespace */
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 1.5rem !important;
    z-index: 1 !important;
}

#MainMenu, footer {
    visibility: hidden;
}

/* Base canvas background & breathing room */
.block-container {
    padding-top: 3.5rem !important;
    padding-bottom: 4rem !important;
    max-width: 1220px !important;
}

/* Header & Hero */
.brand-title {
    font-size: 2.75rem;
    font-weight: 800;
    background: linear-gradient(135deg, #38bdf8 0%, #818cf8 45%, #c084fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.035em;
    margin-bottom: 0.25rem;
    display: flex;
    align-items: center;
    gap: 12px;
}

.radar-tag {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(56, 189, 248, 0.08);
    border: 1px solid rgba(56, 189, 248, 0.22);
    padding: 4px 14px;
    border-radius: 9999px;
    font-size: 0.72rem;
    font-weight: 700;
    color: #38bdf8;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-top: 0.5rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 0 15px rgba(56, 189, 248, 0.1);
}

.radar-dot {
    width: 7px;
    height: 7px;
    background-color: #38bdf8;
    border-radius: 50%;
    box-shadow: 0 0 10px #38bdf8;
    animation: pulse 1.8s infinite;
}

@keyframes pulse {
    0% { transform: scale(0.9); opacity: 0.8; }
    50% { transform: scale(1.35); opacity: 1; box-shadow: 0 0 14px #38bdf8; }
    100% { transform: scale(0.9); opacity: 0.8; }
}

/* Preset Quick-Pills Bar */
.preset-section-title {
    font-size: 0.78rem;
    font-weight: 700;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 6px;
}

div[data-testid="stHorizontalBlock"] div.stButton > button {
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 600;
    padding: 0.45rem 0.8rem;
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.07);
    color: #cbd5e1;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
    background: rgba(56, 189, 248, 0.12);
    border-color: rgba(56, 189, 248, 0.35);
    color: #38bdf8;
    transform: translateY(-1.5px);
    box-shadow: 0 4px 16px rgba(56, 189, 248, 0.15);
}

.st-key-preset_panel {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.55) 0%, rgba(15, 23, 42, 0.28) 100%);
    border: 1px solid rgba(148, 163, 184, 0.16) !important;
    border-radius: 16px !important;
    padding: 0.85rem 1rem 0.35rem !important;
    margin-bottom: 0.85rem;
    box-shadow: 0 10px 28px rgba(2, 6, 23, 0.28);
}

.st-key-preset_panel div[data-testid="stHorizontalBlock"] div.stButton > button {
    min-height: 3.05rem;
    white-space: normal;
    line-height: 1.25;
    background: rgba(15, 23, 42, 0.72);
}

.st-key-preset_panel [data-testid="stCaptionContainer"] {
    margin-top: 0.15rem;
    margin-bottom: 0.35rem;
}

div[data-testid="stIFrame"] {
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    overflow: hidden;
    border: 0;
}

.preset-loaded-chip {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.38);
    color: #e2e8f0;
    border-radius: 10px;
    padding: 8px 12px;
    font-size: 0.82rem;
    font-weight: 650;
    margin: 0.35rem 0 0.55rem;
}

.preset-loaded-chip code {
    color: #7dd3fc;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
}

/* Modern Clean Metric Tiles (De-congested 3-column responsive grid) */
.metric-tile {
    background: linear-gradient(160deg, rgba(30, 41, 59, 0.5) 0%, rgba(15, 23, 42, 0.65) 100%);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.28);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    min-height: 110px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.metric-tile:hover {
    transform: translateY(-2.5px);
    border-color: rgba(56, 189, 248, 0.3);
    box-shadow: 0 10px 30px rgba(56, 189, 248, 0.12);
}

.metric-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
}

.metric-kicker {
    font-size: 0.72rem;
    font-weight: 700;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.metric-value-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 8px;
}

.metric-sub {
    font-size: 0.78rem;
    color: #94a3b8;
}

.metric-sub b {
    color: #f1f5f9;
}

/* Refined Pill Badges */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 3px 11px;
    border-radius: 7px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.01em;
    white-space: nowrap;
}

.badge-true {
    background: rgba(16, 185, 129, 0.12);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.28);
}

.badge-false {
    background: rgba(239, 68, 68, 0.12);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.28);
}

.badge-warning {
    background: rgba(245, 158, 11, 0.12);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.28);
}

.badge-psyop {
    background: rgba(168, 85, 247, 0.12);
    color: #c084fc;
    border: 1px solid rgba(168, 85, 247, 0.28);
}

.badge-neutral {
    background: rgba(148, 163, 184, 0.1);
    color: #94a3b8;
    border: 1px solid rgba(148, 163, 184, 0.22);
}

/* Floating Sleek Action Button */
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #0284c7 0%, #4f46e5 50%, #7c3aed 100%);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 12px;
    font-weight: 700;
    font-size: 0.96rem;
    padding: 0.72rem 1.6rem;
    letter-spacing: 0.02em;
    box-shadow: 0 4px 22px rgba(79, 70, 229, 0.38);
    transition: all 0.25s ease;
}

div.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 30px rgba(79, 70, 229, 0.6);
    transform: translateY(-1.5px);
}

/* Tabs Bar */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background-color: transparent;
    padding: 8px 0 14px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    padding: 7px 15px;
    background-color: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.05);
    font-size: 0.84rem;
    font-weight: 600;
    color: #94a3b8;
    transition: all 0.2s ease;
}

.stTabs [aria-selected="true"] {
    background: rgba(56, 189, 248, 0.12) !important;
    border-color: rgba(56, 189, 248, 0.38) !important;
    color: #38bdf8 !important;
}

/* Compare Matrix */
.claim-card {
    background: rgba(239, 68, 68, 0.05);
    border-left: 3.5px solid #ef4444;
    padding: 14px 16px;
    border-radius: 0 10px 10px 0;
    margin-bottom: 10px;
    border-top: 1px solid rgba(239, 68, 68, 0.1);
    border-right: 1px solid rgba(239, 68, 68, 0.1);
    border-bottom: 1px solid rgba(239, 68, 68, 0.1);
}

.reality-card {
    background: rgba(16, 185, 129, 0.05);
    border-left: 3.5px solid #10b981;
    padding: 14px 16px;
    border-radius: 0 10px 10px 0;
    margin-bottom: 10px;
    border-top: 1px solid rgba(16, 185, 129, 0.1);
    border-right: 1px solid rgba(16, 185, 129, 0.1);
    border-bottom: 1px solid rgba(16, 185, 129, 0.1);
}

/* Timeline Stepper */
.timeline-card {
    position: relative;
    padding-left: 28px;
    margin-bottom: 20px;
    border-left: 2px solid rgba(56, 189, 248, 0.35);
}

.timeline-dot {
    position: absolute;
    left: -6.5px;
    top: 4px;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #38bdf8;
    box-shadow: 0 0 10px #38bdf8;
}

.timeline-phase {
    font-size: 0.78rem;
    font-weight: 700;
    color: #38bdf8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 3px;
}

.timeline-platform {
    display: inline-block;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.3);
    color: #a5b4fc;
    padding: 2px 10px;
    border-radius: 6px;
    font-size: 0.74rem;
    font-weight: 600;
    margin-bottom: 6px;
}

.timeline-body {
    background: rgba(15, 23, 42, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    padding: 14px 16px;
    backdrop-filter: blur(8px);
}

/* Clickable forensic metric bars */
.metric-tile.tl-metric-bar {
    cursor: pointer;
    user-select: none;
    position: relative;
    overflow: hidden;
}

.metric-tile.tl-metric-bar::before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.14), transparent 58%);
    opacity: 0;
    transition: opacity 0.25s ease;
    pointer-events: none;
}

.metric-tile.tl-metric-bar:hover::before {
    opacity: 1;
}

.metric-tile.tl-metric-bar:focus-visible {
    outline: 2px solid rgba(56, 189, 248, 0.75);
    outline-offset: 2px;
}

.metric-cta {
    margin-top: 9px;
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748b;
    display: flex;
    align-items: center;
    gap: 5px;
    transition: color 0.2s ease, transform 0.2s ease;
}

.metric-tile.tl-metric-bar:hover .metric-cta {
    color: #38bdf8;
    transform: translateX(3px);
}

/* In-page jump action styled like a secondary button */
a.tl-jump-btn {
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    min-height: 2.45rem;
    padding: 0.45rem 0.85rem;
    border-radius: 10px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.32);
    color: #34d399 !important;
    font-size: 0.82rem;
    font-weight: 700;
    text-decoration: none !important;
    white-space: nowrap;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

a.tl-jump-btn:hover {
    background: rgba(16, 185, 129, 0.18);
    border-color: rgba(16, 185, 129, 0.6);
    color: #6ee7b7 !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.2);
}

#tl-results-anchor {
    scroll-margin-top: 0.75rem;
}

#tl-debunk-card {
    scroll-margin-top: 1.25rem;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------
# DIRECT ARTICLE URL SCRAPER
# ---------------------------------------------------------
def scrape_article_from_url(url: str) -> dict[str, Any]:
    """Extracts headline, clean body text, publisher name, and featured lead image from any URL."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    
    resp = requests.get(url, headers=headers, timeout=12)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    
    # 1. Headline / Title
    title = ""
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()
    elif soup.title and soup.title.string:
        title = soup.title.string.strip()
        
    # 2. Publisher / Site name
    site_name = ""
    og_site = soup.find("meta", property="og:site_name")
    if og_site and og_site.get("content"):
        site_name = og_site["content"].strip()
    else:
        site_name = urlparse(url).netloc
        
    # 3. Lead Image (og:image)
    image_bytes = None
    image_mime = None
    og_image = soup.find("meta", property="og:image")
    if og_image and og_image.get("content"):
        img_url = og_image["content"].strip()
        if img_url.startswith("//"):
            img_url = "https:" + img_url
        elif img_url.startswith("/"):
            parsed = urlparse(url)
            img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
        try:
            img_resp = requests.get(img_url, headers=headers, timeout=6)
            if img_resp.status_code == 200 and "image" in img_resp.headers.get("Content-Type", ""):
                image_bytes = img_resp.content
                image_mime = img_resp.headers.get("Content-Type", "image/jpeg").split(";")[0]
        except Exception:
            pass

    # 4. Clean Body Content
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
        tag.decompose()
        
    article_tag = soup.find("article") or soup.find("main") or soup.find(class_=re.compile(r"article|story|entry|content", re.I))
    container = article_tag if article_tag else soup.body
    
    paragraphs = []
    if container:
        for p in container.find_all("p"):
            text = p.get_text().strip()
            if len(text) > 35 and not re.search(r"cookie policy|privacy policy|terms of service|subscribe|all rights reserved", text, re.I):
                paragraphs.append(text)
                
    body_text = "\n\n".join(paragraphs)
    if not body_text:
        meta_desc = soup.find("meta", property="og:description") or soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            body_text = meta_desc["content"].strip()

    return {
        "title": title,
        "site_name": site_name,
        "body_text": body_text,
        "image_bytes": image_bytes,
        "image_mime": image_mime,
        "url": url,
    }


# ---------------------------------------------------------
# EXHIBITION PRESENTATION DOSSIER GENERATOR
# ---------------------------------------------------------
def sanitize_pdf_text(t: Any) -> str:
    """Sanitizes text for standard Latin-1 PDF font rendering."""
    if not t:
        return ""
    reps = {
        "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
        "\u2014": "--", "\u2013": "-", "\u2026": "...", "\u2022": "-",
        "\u00a0": " ", "\u200b": ""
    }
    t_str = str(t)
    for k, v in reps.items():
        t_str = t_str.replace(k, v)
    return t_str.encode("latin-1", "ignore").decode("latin-1")


def smart_truncate(text: Any, max_len: int) -> str:
    """Shortens text for shareable cards without cutting a sentence (or a word) in half.

    Prefers the last complete sentence inside the budget; falls back to the last
    whole word plus an ellipsis, so a WhatsApp counter-message never ends on a
    dangling phrase like "...investigation by DLNR and".
    """
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(clean) <= max_len:
        return clean

    window = clean[:max_len]
    sentences = list(re.finditer(r"[.!?][\"'\u2019\u201d)\]]?(?=\s)", window))
    if sentences and sentences[-1].end() >= max_len * 0.4:
        return clean[: sentences[-1].end()].strip() + " \u2026"

    cut = window.rfind(" ")
    if cut <= 0:
        return window.rstrip(" ,;:-") + "\u2026"
    return window[:cut].rstrip(" ,;:-\u2013\u2014") + "\u2026"


def generate_social_debunk_message(
    headline: str,
    fact: dict,
    gov_resp: Optional[dict] = None,
    authority: Optional[dict] = None,
    audio_forensics: Optional[dict] = None,
    visual: Optional[dict] = None,
    truth: Optional[dict] = None,
    sources: Optional[list] = None,
) -> str:
    """Builds a polite, clear, and highly shareable counter-message for WhatsApp, Telegram, and social media."""
    verdict = fact.get("verdict", "False")
    is_false = any(w in verdict.lower() for w in ["false", "fabricated", "hoax", "fake"])
    is_misleading = any(w in verdict.lower() for w in ["misleading", "mixed", "unverified"])

    if is_false:
        tag = "🛑 *FACT-CHECK ALERT: FALSE / FABRICATED CLAIM*"
    elif is_misleading:
        tag = "⚠️ *FACT-CHECK ALERT: MISLEADING / OUT OF CONTEXT*"
    else:
        tag = "ℹ️ *FACT-CHECK VERIFICATION UPDATE*"

    lines = [tag, ""]
    clean_title = smart_truncate(headline or "This forwarded claim", 110)
    lines.append(f"📌 *Topic Under Review:* \"{clean_title}\"")
    lines.append(f"📊 *Verification Verdict:* {verdict} (Confidence: {fact.get('confidence', 0)}%)")
    lines.append("")

    # Official Government / PIB match
    if gov_resp and gov_resp.get("has_official_response"):
        agency = gov_resp.get("agency_name", "Official Agency")
        res_type = gov_resp.get("response_type", "Official Debunk")
        v_tag = gov_resp.get("official_verdict", "Refuted")
        lines.append(f"🏛️ *Official Authority Action:*")
        lines.append(f"• Agency: *{agency}* ({res_type})")
        lines.append(f"• Official Stance: *{v_tag}*")
        summary_txt = gov_resp.get("statement_summary", "").strip()
        if summary_txt:
            lines.append(f"• Summary: {smart_truncate(summary_txt, 320)}")
        ref_num = gov_resp.get("official_ref", "").strip()
        if ref_num:
            lines.append(f"• Official Ref: {ref_num}")
        lines.append("")

    # Official Misinfo / Authority Warning
    elif authority and authority.get("show_official_panic_alert"):
        spk = authority.get("speaker_name_or_office", "Official")
        fnd = authority.get("verified_database_findings", "").strip()
        lines.append("🚨 *Official Misinformation Alert:*")
        lines.append(f"• Genuine Speaker: {spk}")
        lines.append(f"• Verified Database Reality: {smart_truncate(fnd, 260)}")
        lines.append("")

    # Audio forensics alert
    if audio_forensics and audio_forensics.get("has_audio"):
        a_verd = audio_forensics.get("verdict", "")
        if audio_forensics.get("is_ai_voice_cloned"):
            lines.append("🎙️ *Audio Forensic Audit:*")
            lines.append(f"• Voice Status: 🚨 *AI Voice Clone / Synthesized Speech Detected*")
            lines.append(f"• Forensic Detail: {smart_truncate(audio_forensics.get('forensic_summary', ''), 220)}")
            lines.append("")
        elif audio_forensics.get("is_spliced_audio"):
            lines.append("🎙️ *Audio Forensic Audit:*")
            lines.append(f"• Voice Status: ⚠️ *Audio Splicing / Digital Edits Detected*")
            lines.append("")

    # Visual forensics alert
    if visual and visual.get("has_image") and visual.get("is_ai_generated"):
        lines.append("📸 *Visual Forensic Audit:*")
        lines.append(f"• Image Status: 🤖 *AI-Generated / Deepfake Visual Detected*")
        lines.append("")

    # Ground truth reality
    real_story = (truth.get("real_story") if truth else "") or fact.get("summary", "")
    if real_story:
        lines.append("🔍 *What the Verified Facts Say:*")
        lines.append(smart_truncate(real_story, 600))
        lines.append("")

    # Top citation link
    if sources and len(sources) > 0:
        top_url = sources[0].get("url", "")
        if top_url:
            lines.append(f"🔗 *Primary Source / Corroboration:* {top_url}")
            lines.append("")

    lines.append("🙏 *Responsible Sharing Request:*")
    lines.append("Please kindly hold off on forwarding this message to other groups until everyone has checked the verified facts. Let's keep our digital spaces safe and accurate.")
    lines.append("")
    lines.append("— *Audited via TruthLens Forensic Engine* 🔎")

    return "\n".join(lines)


def render_propagation_network_graph(
    timeline_nodes: List[dict],
    virality_velocity: str = "Standard",
    lifecycle_stage: str = "Active",
    gov_agency: str = "PIB Fact Check",
) -> str:
    """Builds a rich, interactive HTML5 physics force-directed propagation network graph.

    Judges can click and drag nodes to inspect how a story jumps from Anonymous Forums
    -> Bot Amplifiers -> Viral Inflection -> Fact-Checker Debunk.
    """

    # Define the 4 standard node stages with colors and roles
    default_stages = [
        {
            "id": "node_seed",
            "label": "🌱 01. Seed Node",
            "short": "Seed",
            "group": "seed",
            "color": "#f59e0b",
            "border": "#fbbf24",
            "glow": "rgba(245, 158, 11, 0.55)",
            "desc": "Anonymous Forum / Unverified Origin",
            "vector": "4chan / Private Telegram / Unverified Blog",
            "time": "Hour 0",
        },
        {
            "id": "node_bot",
            "label": "🤖 02. Bot Amplifiers",
            "short": "Bot Amplification",
            "group": "bots",
            "color": "#ef4444",
            "border": "#f87171",
            "glow": "rgba(239, 68, 68, 0.5)",
            "desc": "Coordinated Inauthentic Amplification & Emotion Seeding",
            "vector": "Sockpuppet Network / Automated Retweet Rings",
            "time": "+2 to +6 Hours",
        },
        {
            "id": "node_viral",
            "label": "⚡ 03. Viral Inflection",
            "short": "Viral Inflection",
            "group": "viral",
            "color": "#a855f7",
            "border": "#c084fc",
            "glow": "rgba(168, 85, 247, 0.6)",
            "desc": "Peak Public Contagion & WhatsApp Forward Saturation",
            "vector": "Influencer Reposts / High-Velocity Group Chats",
            "time": "+12 to +24 Hours",
        },
        {
            "id": "node_debunk",
            "label": "🛑 04. Official Debunk",
            "short": "Official Debunk",
            "group": "debunk",
            "color": "#10b981",
            "border": "#34d399",
            "glow": "rgba(16, 185, 129, 0.55)",
            "desc": f"Official Institutional Refutation ({gov_agency})",
            "vector": "Official Gazette / Press Information Bureau / FEMA",
            "time": "+36 Hours",
        },
    ]

    # Overlay with dynamic data from timeline if available
    if timeline_nodes and len(timeline_nodes) >= 1:
        for idx, n in enumerate(timeline_nodes[:4]):
            if idx < len(default_stages):
                p_desc = n.get("event_description", "")
                p_plat = n.get("platform_or_source", "")
                p_time = n.get("estimated_timeframe", "")
                p_phase = n.get("phase", default_stages[idx]["label"])
                if p_desc:
                    default_stages[idx]["desc"] = p_desc
                if p_plat:
                    default_stages[idx]["vector"] = p_plat
                if p_time:
                    default_stages[idx]["time"] = p_time
                if p_phase:
                    default_stages[idx]["label"] = p_phase

    def _clip(text: Any, limit: int) -> str:
        """Keeps node labels short enough for the canvas."""
        value = str(text or "").strip()
        if len(value) <= limit:
            return value
        return value[: limit - 1].rstrip() + "…"

    def _meta(stage_label: str, time_txt: str, vector_txt: str, desc_txt: str) -> dict:
        return {
            "phase": html_escape(str(stage_label or "")),
            "time": html_escape(str(time_txt or "")),
            "vector": html_escape(str(vector_txt or "")),
            "desc": html_escape(str(desc_txt or "")),
        }

    nodes_js = []
    edges_js = []

    # Main spine nodes
    for s in default_stages:
        nodes_js.append({
            "id": s["id"],
            "label": _clip(s["label"], 30),
            "title": f'{_clip(s["label"], 40)} · {_clip(s["time"], 26)}',
            "meta": _meta(s["label"], s["time"], s["vector"], s["desc"]),
            "color": {
                "background": s["color"],
                "border": s["border"],
                "highlight": {"background": "#38bdf8", "border": "#ffffff"},
            },
            "size": 34,
            "font": {
                "color": "#f8fafc",
                "face": "Plus Jakarta Sans, Inter, system-ui, sans-serif",
                "size": 12,
                "bold": True,
                "strokeWidth": 3,
                "strokeColor": "rgba(2, 6, 23, 0.9)",
                "vadjust": -20,
            },
            "shape": "dot",
            "borderWidth": 3,
            "shadow": {"enabled": True, "color": s["glow"], "size": 22, "x": 0, "y": 0},
        })

    # Spine edges
    edges_js.append({
        "from": "node_seed", "to": "node_bot", "label": "Seed Amplification",
        "color": {"color": "rgba(245, 158, 11, 0.7)", "highlight": "#38bdf8", "opacity": 0.9},
        "arrows": {"to": {"enabled": True, "scaleFactor": 0.7}},
        "width": 2.5, "dashes": [7, 7],
    })
    edges_js.append({
        "from": "node_bot", "to": "node_viral", "label": "Viral Surge",
        "color": {"color": "rgba(239, 68, 68, 0.8)", "highlight": "#38bdf8", "opacity": 0.95},
        "arrows": {"to": {"enabled": True, "scaleFactor": 0.8}},
        "width": 3.5,
    })
    edges_js.append({
        "from": "node_viral", "to": "node_debunk", "label": "Forensic Counter-Debunk",
        "color": {"color": "rgba(16, 185, 129, 0.85)", "highlight": "#38bdf8", "opacity": 0.95},
        "arrows": {"to": {"enabled": True, "scaleFactor": 0.8}},
        "width": 3.5,
    })

    # Satellites around Bot Amplifiers
    bot_satellites = [
        ("bot_cluster_1", "🤖 Bot Vector α", "#f87171"),
        ("bot_cluster_2", "🤖 Bot Vector β", "#f87171"),
        ("bot_cluster_3", "🤖 Bot Vector γ", "#f87171"),
    ]
    for b_id, b_lbl, b_col in bot_satellites:
        nodes_js.append({
            "id": b_id,
            "label": b_lbl,
            "title": "Coordinated inauthentic sockpuppet account",
            "meta": _meta("Amplifier Node", "Amplification window", "Sockpuppet account network",
                          "Coordinated inauthentic amplifier routed from the seed node."),
            "color": {"background": "rgba(239, 68, 68, 0.35)", "border": b_col},
            "size": 15,
            "font": {"color": "#cbd5e1", "size": 9.5, "strokeWidth": 2, "strokeColor": "rgba(2, 6, 23, 0.85)"},
            "shape": "dot",
            "borderWidth": 1.5,
            "shadow": {"enabled": True, "color": "rgba(239, 68, 68, 0.35)", "size": 10, "x": 0, "y": 0},
        })
        edges_js.append({
            "from": "node_bot", "to": b_id,
            "color": {"color": "rgba(239, 68, 68, 0.35)", "highlight": "#38bdf8"},
            "width": 1.5, "dashes": [2, 4],
        })

    # Satellites around Viral Inflection
    viral_satellites = [
        ("viral_grp_1", "📱 WhatsApp Family Groups", "#c084fc"),
        ("viral_grp_2", "📢 Telegram Broadcast Channels", "#c084fc"),
        ("viral_grp_3", "🐦 X / Twitter Quote Spikes", "#c084fc"),
    ]
    for v_id, v_lbl, v_col in viral_satellites:
        nodes_js.append({
            "id": v_id,
            "label": v_lbl,
            "title": "Unvetted public forward velocity",
            "meta": _meta("Forward Vector", "Peak contagion", v_lbl.replace("📱 ", "").replace("📢 ", "").replace("🐦 ", ""),
                          "Unvetted public forwarding carries the narrative beyond the original audience."),
            "color": {"background": "rgba(168, 85, 247, 0.35)", "border": v_col},
            "size": 17,
            "font": {"color": "#e9d5ff", "size": 9.5, "strokeWidth": 2, "strokeColor": "rgba(2, 6, 23, 0.85)"},
            "shape": "dot",
            "borderWidth": 1.5,
            "shadow": {"enabled": True, "color": "rgba(168, 85, 247, 0.4)", "size": 12, "x": 0, "y": 0},
        })
        edges_js.append({
            "from": "node_viral", "to": v_id,
            "color": {"color": "rgba(168, 85, 247, 0.4)", "highlight": "#38bdf8"},
            "width": 1.8,
        })

    # Satellites around Official Debunk
    nodes_js.append({
        "id": "registry_corroboration",
        "label": "🛡️ TruthLens Forensic Audit",
        "title": "Evidence registry & counter-message issued",
        "meta": _meta("Evidence Registry", "Post-debunk", "TruthLens audit registry",
                      "Evidence registry entry and shareable counter-message issued for this narrative."),
        "color": {"background": "rgba(16, 185, 129, 0.45)", "border": "#34d399"},
        "size": 18,
        "font": {"color": "#6ee7b7", "size": 10, "bold": True, "strokeWidth": 2, "strokeColor": "rgba(2, 6, 23, 0.85)"},
        "shape": "dot",
        "borderWidth": 2,
        "shadow": {"enabled": True, "color": "rgba(16, 185, 129, 0.45)", "size": 14, "x": 0, "y": 0},
    })
    edges_js.append({
        "from": "node_debunk", "to": "registry_corroboration",
        "color": {"color": "rgba(16, 185, 129, 0.6)", "highlight": "#38bdf8"},
        "width": 2,
    })

    # Header sequence rail assembled from the same stage data
    rail_html = ""
    for idx, s in enumerate(default_stages):
        if idx:
            rail_html += '<span class="tl-step-arrow">›</span>'
        rail_html += (
            '<div class="tl-step">'
            f'<span class="tl-step-dot" style="background:{s["color"]};box-shadow:0 0 8px {s["color"]}"></span>'
            f'<span class="tl-step-name">{html_escape(s["short"])}</span>'
            f'<span class="tl-step-time">{html_escape(str(s["time"]))}</span>'
            '</div>'
        )

    nodes_json_str = json.dumps(nodes_js)
    edges_json_str = json.dumps(edges_js)

    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
      <style type="text/css">
        * { box-sizing: border-box; }

        html, body {
          margin: 0;
          padding: 0;
          height: 100%;
          background: #070b14;
          color: #f1f5f9;
          font-family: 'Plus Jakarta Sans', Inter, system-ui, -apple-system, sans-serif;
          overflow: hidden;
        }

        .tl-frame {
          position: relative;
          height: 100vh;
          border-radius: 16px;
          overflow: hidden;
          border: 1px solid rgba(56, 189, 248, 0.22);
          background:
            radial-gradient(1100px 460px at 10% -12%, rgba(56, 189, 248, 0.16), transparent 62%),
            radial-gradient(900px 460px at 94% 112%, rgba(168, 85, 247, 0.18), transparent 62%),
            radial-gradient(760px 420px at 52% 48%, rgba(30, 41, 59, 0.85), #070b14 72%);
          box-shadow: inset 0 0 100px rgba(2, 6, 23, 0.9);
        }

        /* Slow aurora sweep behind the graph */
        .tl-aurora {
          position: absolute;
          inset: -45%;
          background: conic-gradient(from 0deg,
            rgba(56, 189, 248, 0.10),
            transparent 28%,
            rgba(168, 85, 247, 0.12) 58%,
            transparent 84%);
          animation: tl-spin 32s linear infinite;
          opacity: 0.75;
          pointer-events: none;
        }

        @keyframes tl-spin {
          to { transform: rotate(360deg); }
        }

        /* Faint forensic dot grid */
        .tl-frame::before {
          content: "";
          position: absolute;
          inset: 0;
          background-image: radial-gradient(rgba(148, 163, 184, 0.16) 1px, transparent 1px);
          background-size: 22px 22px;
          -webkit-mask-image: radial-gradient(circle at 50% 45%, rgba(0, 0, 0, 0.9), transparent 78%);
          mask-image: radial-gradient(circle at 50% 45%, rgba(0, 0, 0, 0.9), transparent 78%);
          opacity: 0.5;
          pointer-events: none;
        }

        #network {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
        }

        /* Header */
        .tl-header {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          padding: 12px 16px 22px;
          display: flex;
          align-items: flex-start;
          justify-content: space-between;
          gap: 14px;
          background: linear-gradient(180deg, rgba(7, 11, 20, 0.94) 0%, rgba(7, 11, 20, 0.55) 62%, transparent 100%);
          z-index: 6;
          pointer-events: none;
        }

        .tl-title {
          font-size: 12px;
          font-weight: 800;
          letter-spacing: 0.14em;
          text-transform: uppercase;
          color: #e2e8f0;
          display: flex;
          align-items: center;
          gap: 9px;
          white-space: nowrap;
        }

        .tl-live {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          font-size: 9px;
          font-weight: 800;
          letter-spacing: 0.18em;
          color: #34d399;
        }

        .tl-live i {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: #34d399;
          box-shadow: 0 0 10px #34d399;
          display: block;
          animation: tl-blink 1.7s ease-in-out infinite;
        }

        @keyframes tl-blink {
          0%, 100% { opacity: 0.3; transform: scale(0.8); }
          50% { opacity: 1; transform: scale(1.3); }
        }

        .tl-chips {
          display: flex;
          gap: 6px;
          flex-wrap: wrap;
          justify-content: flex-end;
        }

        .tl-chip {
          font-size: 9.5px;
          font-weight: 700;
          letter-spacing: 0.05em;
          padding: 4px 10px;
          border-radius: 999px;
          border: 1px solid rgba(148, 163, 184, 0.24);
          background: rgba(15, 23, 42, 0.8);
          color: #cbd5e1;
          white-space: nowrap;
        }

        .tl-chip b { color: #38bdf8; font-weight: 800; }

        .tl-chip.viral {
          border-color: rgba(168, 85, 247, 0.42);
          background: rgba(168, 85, 247, 0.16);
          color: #e9d5ff;
        }

        .tl-chip.viral b { color: #d8b4fe; }

        /* Stage sequence rail */
        .tl-rail {
          position: absolute;
          top: 44px;
          left: 16px;
          right: 16px;
          z-index: 5;
          display: flex;
          align-items: center;
          gap: 7px;
          overflow: hidden;
          pointer-events: none;
        }

        .tl-step {
          display: flex;
          align-items: center;
          gap: 6px;
          padding: 4px 10px;
          border-radius: 8px;
          background: rgba(15, 23, 42, 0.72);
          border: 1px solid rgba(148, 163, 184, 0.16);
          font-size: 9.5px;
          color: #cbd5e1;
          white-space: nowrap;
        }

        .tl-step-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          display: block;
        }

        .tl-step-name {
          font-weight: 700;
          letter-spacing: 0.05em;
          text-transform: uppercase;
        }

        .tl-step-time {
          color: #94a3b8;
          font-family: 'JetBrains Mono', ui-monospace, monospace;
          font-size: 9px;
        }

        .tl-step-arrow {
          color: #475569;
          font-size: 14px;
          line-height: 1;
        }

        /* Legend */
        .tl-legend {
          position: absolute;
          bottom: 12px;
          right: 14px;
          z-index: 6;
          display: flex;
          gap: 11px;
          flex-wrap: wrap;
          padding: 8px 12px;
          border-radius: 10px;
          background: rgba(7, 11, 20, 0.85);
          border: 1px solid rgba(255, 255, 255, 0.09);
          backdrop-filter: blur(10px);
          -webkit-backdrop-filter: blur(10px);
          font-size: 9.5px;
          color: #cbd5e1;
          pointer-events: none;
        }

        .tl-legend .item {
          display: flex;
          align-items: center;
          gap: 5px;
        }

        .tl-legend i {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          display: block;
        }

        /* Node inspector */
        #tl-details {
          position: absolute;
          bottom: 12px;
          left: 14px;
          z-index: 7;
          display: none;
          max-width: 380px;
          padding: 12px 14px;
          border-radius: 12px;
          background: rgba(7, 11, 20, 0.94);
          border: 1px solid rgba(56, 189, 248, 0.38);
          box-shadow: 0 18px 42px rgba(2, 6, 23, 0.65);
          backdrop-filter: blur(10px);
          -webkit-backdrop-filter: blur(10px);
        }

        .tl-details-head {
          font-size: 11px;
          font-weight: 800;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          color: #38bdf8;
          margin-bottom: 7px;
        }

        .tl-details-row {
          font-size: 10.5px;
          color: #e2e8f0;
          margin-top: 4px;
          line-height: 1.4;
        }

        .tl-details-row span {
          display: inline-block;
          min-width: 56px;
          font-size: 8.5px;
          font-weight: 800;
          letter-spacing: 0.12em;
          color: #64748b;
        }

        .tl-details-desc {
          margin-top: 8px;
          padding-top: 8px;
          border-top: 1px dashed rgba(148, 163, 184, 0.22);
          font-size: 10.5px;
          line-height: 1.5;
          color: #cbd5e1;
        }

        .tl-details-hint {
          margin-top: 8px;
          font-size: 8.5px;
          letter-spacing: 0.1em;
          text-transform: uppercase;
          color: #475569;
        }
      </style>
    </head>
    <body>
      <div class="tl-frame">
        <div class="tl-aurora"></div>

        <div class="tl-header">
          <div class="tl-title">
            🌐 Narrative Propagation Timeline
            <span class="tl-live"><i></i> LIVE PHYSICS</span>
          </div>
          <div class="tl-chips">
            <span class="tl-chip viral">⚡ Velocity <b>__VELOCITY__</b></span>
            <span class="tl-chip">📡 Stage <b>__STAGE__</b></span>
            <span class="tl-chip">🛡️ Debunk Source <b>__AGENCY__</b></span>
            <span class="tl-chip">🔗 Nodes <b>__NODE_COUNT__</b></span>
          </div>
        </div>

        <div class="tl-rail">__RAIL__</div>

        <div id="network"></div>
        <div id="tl-details"></div>

        <div class="tl-legend">
          <div class="item"><i style="background:#f59e0b;box-shadow:0 0 8px #f59e0b"></i> Seed</div>
          <div class="item"><i style="background:#ef4444;box-shadow:0 0 8px #ef4444"></i> Bot Rings</div>
          <div class="item"><i style="background:#a855f7;box-shadow:0 0 8px #a855f7"></i> Viral Inflection</div>
          <div class="item"><i style="background:#10b981;box-shadow:0 0 8px #10b981"></i> Official Debunk</div>
        </div>
      </div>

      <script type="text/javascript">
        (function () {
          var nodes = new vis.DataSet(__NODES__);
          var edges = new vis.DataSet(__EDGES__);
          var container = document.getElementById("network");

          var options = {
            autoResize: true,
            layout: { improvedLayout: true, randomSeed: 7 },
            nodes: {
              shape: "dot",
              borderWidth: 2,
              scaling: { min: 8, max: 40 }
            },
            edges: {
              smooth: { type: "cubicBezier", forceDirection: "horizontal", roundness: 0.42 },
              font: {
                color: "#94a3b8",
                size: 9,
                face: "Plus Jakarta Sans, Inter, sans-serif",
                background: "rgba(7, 11, 20, 0.72)",
                strokeWidth: 0
              },
              selectionWidth: 2,
              hoverWidth: 1.4
            },
            physics: {
              barnesHut: {
                gravitationalConstant: -6200,
                centralGravity: 0.28,
                springLength: 168,
                springConstant: 0.045,
                damping: 0.1,
                avoidOverlap: 0.25
              },
              minVelocity: 0.6,
              stabilization: { enabled: true, iterations: 260, updateInterval: 25, fit: true }
            },
            interaction: {
              hover: true,
              tooltipDelay: 160,
              zoomView: true,
              dragView: true,
              navigationButtons: false,
              keyboard: false,
              multiselect: false
            }
          };

          var network = new vis.Network(container, { nodes: nodes, edges: edges }, options);

          network.once("stabilizationIterationsDone", function () {
            network.fit({ animation: { duration: 700, easingFunction: "easeInOutQuad" } });
          });

          network.on("click", function (params) {
            var box = document.getElementById("tl-details");
            if (params.nodes.length > 0) {
              var node = nodes.get(params.nodes[0]) || {};
              var meta = node.meta || {};
              var html = '<div class="tl-details-head">' + (node.label || "Node") + "</div>";
              if (meta.phase) html += '<div class="tl-details-row"><span>PHASE</span>' + meta.phase + "</div>";
              if (meta.time) html += '<div class="tl-details-row"><span>TIME</span>' + meta.time + "</div>";
              if (meta.vector) html += '<div class="tl-details-row"><span>VECTOR</span>' + meta.vector + "</div>";
              if (meta.desc) html += '<div class="tl-details-desc">' + meta.desc + "</div>";
              html += '<div class="tl-details-hint">Drag to simulate propagation forces</div>';
              box.innerHTML = html;
              box.style.display = "block";
            } else {
              box.style.display = "none";
            }
          });

          // Breathing halo on the two most volatile nodes
          var tick = 0;
          window.setInterval(function () {
            tick += 0.06;
            nodes.update({ id: "node_viral", size: 34 + Math.sin(tick) * 4.5 });
            nodes.update({ id: "node_debunk", size: 31 + Math.sin(tick + 2.1) * 3 });
          }, 90);
        })();
      </script>
    </body>
    </html>
    """

    html_code = (
        html_code.replace("__NODES__", nodes_json_str)
        .replace("__EDGES__", edges_json_str)
        .replace("__RAIL__", rail_html)
        .replace("__VELOCITY__", html_escape(str(virality_velocity)))
        .replace("__STAGE__", html_escape(str(lifecycle_stage)))
        .replace("__AGENCY__", html_escape(str(gov_agency)))
        .replace("__NODE_COUNT__", str(len(nodes_js)))
    )
    return html_code


class ExhibitionDossierPDF(FPDF):
    def header(self):
        self.set_fill_color(15, 23, 42)
        self.rect(0, 0, 210, 14, "F")
        self.set_fill_color(14, 165, 233)
        self.rect(0, 14, 210, 1.2, "F")

        self.set_font("Helvetica", "B", 8)
        self.set_text_color(56, 189, 248)
        self.set_xy(10, 3)
        self.cell(115, 8, "SCIENCE EXHIBITION PROTOTYPE // TRUTHLENS CASE STUDY", align="L")
        self.set_text_color(148, 163, 184)
        self.set_xy(125, 3)
        self.cell(75, 8, datetime.now().strftime("%d %b %Y | %H:%M UTC"), align="R")
        self.set_y(20)

    def footer(self):
        self.set_y(-12)
        self.set_draw_color(226, 232, 240)
        self.line(10, 285, 200, 285)
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(100, 116, 139)
        self.cell(110, 8, "TruthLens Evidence Dossier | One Report -> Three Lenses (Fact, Influence, Origin)", align="L")
        self.cell(80, 8, f"Page {self.page_no()}/{{nb}}", align="R")


def generate_pdf_dossier(
    subject_title: str,
    subject_text: str,
    fact: dict,
    psy: dict,
    truth: dict,
    visual: dict,
    timeline: dict,
    sources: list,
    model_name: str,
    used_search: bool,
    authority: Optional[dict] = None,
    gov_resp: Optional[dict] = None,
    audio_forensics: Optional[dict] = None,
) -> bytes:
    """Builds an exhibition-grade presentation dossier matching the science fair case study slides."""
    pdf = ExhibitionDossierPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    case_id = f"TL-EXHIBIT-{hashlib.md5((subject_title + subject_text).encode('utf-8')).hexdigest()[:8].upper()}"

    # 1. Title Block
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 7, "TruthLens: Verifying What We See Online", ln=1)

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, "A visual evidence system for separating claim, support, and reality.", ln=1)

    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 4.5, f"CASE STUDY REF: {case_id}  |  ENGINE: {model_name}  |  GROUNDING: {'Live Google Search' if used_search else 'Internal Knowledge'}", ln=1)
    pdf.ln(3)

    # 2. Audited Claim Card
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(226, 232, 240)
    card_y = pdf.get_y()
    pdf.rect(10, card_y, 190, 20, "FD")
    pdf.set_fill_color(99, 102, 241)
    pdf.rect(10, card_y, 3.5, 20, "F")

    pdf.set_xy(16, card_y + 2)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 4, "INPUT REPORT UNDER INVESTIGATION:", ln=1)

    pdf.set_x(16)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(15, 23, 42)
    title_disp = subject_title.strip() if subject_title.strip() else subject_text[:140] + "..."
    pdf.multi_cell(180, 4.2, sanitize_pdf_text(title_disp))
    pdf.set_y(card_y + 24)

    # Official Misinformation Alert Block in PDF
    if authority and authority.get("show_official_panic_alert"):
        ay = pdf.get_y()
        pdf.set_fill_color(254, 242, 242)
        pdf.set_draw_color(239, 68, 68)
        pdf.rect(10, ay, 190, 15, "FD")
        pdf.set_fill_color(239, 68, 68)
        pdf.rect(10, ay, 3, 15, "F")

        pdf.set_xy(15, ay + 1.5)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(185, 28, 28)
        pdf.cell(0, 3.5, "SPECIAL FORENSIC ALERT: OFFICIAL MISINFORMATION (AUTHORITY BIAS DEFENSE)", ln=1)

        pdf.set_x(15)
        pdf.set_font("Helvetica", "B", 7)
        pdf.set_text_color(15, 23, 42)
        spk = sanitize_pdf_text(authority.get("speaker_name_or_office", "Official"))
        auth = sanitize_pdf_text(authority.get("speaker_authenticity", "Authentic"))
        pdf.cell(0, 3.5, f"Speaker Status: {auth} ({spk})  |  Risk: {sanitize_pdf_text(authority.get('public_panic_risk', 'High'))} Panic Threat", ln=1)

        pdf.set_x(15)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(71, 85, 105)
        fnd = sanitize_pdf_text(authority.get("verified_database_findings", ""))[:130]
        pdf.cell(0, 3.5, f"Database Reality: {fnd}", ln=1)

        pdf.set_y(ay + 18)

    # Official Government Response Matcher Block in PDF
    if gov_resp and gov_resp.get("has_official_response"):
        gy = pdf.get_y()
        pdf.set_fill_color(240, 249, 255)
        pdf.set_draw_color(186, 230, 253)
        pdf.rect(10, gy, 190, 14, "FD")
        pdf.set_fill_color(14, 165, 233)
        pdf.rect(10, gy, 2.5, 14, "F")

        pdf.set_xy(14, gy + 1.2)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(3, 105, 161)
        ag_name = sanitize_pdf_text(gov_resp.get("agency_name", "Government Agency"))
        resp_type = sanitize_pdf_text(gov_resp.get("response_type", "Official Debunk"))
        v_tag = sanitize_pdf_text(gov_resp.get("official_verdict", "Refuted"))
        pdf.cell(0, 3.5, f"OFFICIAL GOVERNMENT RESPONSE MATCH: {ag_name} [{resp_type}] -- {v_tag}", ln=1)

        pdf.set_x(14)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(180, 3.2, sanitize_pdf_text(gov_resp.get("statement_summary", "")))
        pdf.set_y(gy + 16)

    # 3. Three Lenses Architecture Cards
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 5, "ONE REPORT -> THREE LENSES (EXECUTIVE OVERVIEW)", ln=1)
    pdf.ln(1)

    c_w = 61
    c_h = 24
    y_lenses = pdf.get_y()

    # Lens 1: Fact Integrity
    v_fact = fact.get("verdict", "Unknown")
    f_color = (16, 185, 129) if any(w in v_fact.lower() for w in ["likely true", "mostly true"]) else ((239, 68, 68) if any(w in v_fact.lower() for w in ["false", "fabricated"]) else (245, 158, 11))
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(226, 232, 240)
    pdf.rect(10, y_lenses, c_w, c_h, "FD")
    pdf.set_fill_color(f_color[0], f_color[1], f_color[2])
    pdf.rect(10, y_lenses, 3, c_h, "F")

    pdf.set_xy(15, y_lenses + 2)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(c_w - 7, 4, "LENS 01 -- FACT INTEGRITY")
    pdf.set_xy(15, y_lenses + 7)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(f_color[0], f_color[1], f_color[2])
    pdf.cell(c_w - 7, 5, sanitize_pdf_text(v_fact[:20]))
    pdf.set_xy(15, y_lenses + 14)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(c_w - 7, 4, f"Confidence: {fact.get('confidence', 0)}%")

    # Lens 2: Influence Profiling
    v_psy = psy.get("verdict", "Unknown")
    pdf.set_fill_color(248, 250, 252)
    pdf.rect(74, y_lenses, c_w, c_h, "FD")
    pdf.set_fill_color(168, 85, 247)
    pdf.rect(74, y_lenses, 3, c_h, "F")

    pdf.set_xy(79, y_lenses + 2)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(c_w - 7, 4, "LENS 02 -- INFLUENCE TACTICS")
    pdf.set_xy(79, y_lenses + 7)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(168, 85, 247)
    pdf.cell(c_w - 7, 5, sanitize_pdf_text(v_psy[:20]))
    pdf.set_xy(79, y_lenses + 14)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(c_w - 7, 4, f"Coordination Threat: {psy.get('confidence', 0)}%")

    # Lens 3: Ground Truth Origin
    has_orig = bool(truth.get("distortion_mechanism"))
    pdf.set_fill_color(248, 250, 252)
    pdf.rect(138, y_lenses, c_w, c_h, "FD")
    pdf.set_fill_color(14, 165, 233)
    pdf.rect(138, y_lenses, 3, c_h, "F")

    pdf.set_xy(143, y_lenses + 2)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(c_w - 7, 4, "LENS 03 -- GROUND TRUTH")
    pdf.set_xy(143, y_lenses + 7)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(14, 165, 233)
    pdf.cell(c_w - 7, 5, "ORIGIN RECONSTRUCTED" if has_orig else "ORGANIC REPORT")
    pdf.set_xy(143, y_lenses + 14)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(c_w - 7, 4, "Historical Match" if has_orig else "Direct Claim")

    pdf.set_y(y_lenses + c_h + 4)

    # Propagation Timeline in PDF
    nodes = timeline.get("timeline_nodes", [])
    if nodes:
        pdf.set_fill_color(30, 41, 59)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(0, 6, "  NARRATIVE PROPAGATION & LIFECYCLE TIMELINE", fill=True, ln=1)
        pdf.ln(1.5)

        v_vel = timeline.get("virality_velocity", "Standard")
        l_stage = timeline.get("lifecycle_stage", "Tracked")
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(14, 165, 233)
        pdf.cell(0, 4, f"PROPAGATION VELOCITY: {sanitize_pdf_text(v_vel)}  |  LIFECYCLE STATUS: {sanitize_pdf_text(l_stage)}", ln=1)
        pdf.ln(1)

        for n in nodes[:4]:
            ny = pdf.get_y()
            pdf.set_fill_color(248, 250, 252)
            pdf.set_draw_color(226, 232, 240)
            pdf.rect(10, ny, 190, 13, "FD")
            pdf.set_fill_color(14, 165, 233)
            pdf.rect(10, ny, 2.5, 13, "F")

            pdf.set_xy(14, ny + 1.2)
            pdf.set_font("Helvetica", "B", 7.5)
            pdf.set_text_color(15, 23, 42)
            p_name = sanitize_pdf_text(n.get("phase", "Phase"))
            p_plat = sanitize_pdf_text(n.get("platform_or_source", ""))
            p_time = sanitize_pdf_text(n.get("estimated_timeframe", ""))
            pdf.cell(60, 3.5, f"{p_name} [{p_time}]")
            pdf.set_font("Helvetica", "I", 7)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(120, 3.5, f"Vector: {p_plat}", ln=1)

            pdf.set_x(14)
            pdf.set_font("Helvetica", "", 7.5)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(180, 3.5, sanitize_pdf_text(n.get("event_description", "")))
            pdf.set_y(ny + 15)

    # Dimension 01: Factual Integrity
    pdf.set_fill_color(30, 41, 59)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(0, 6, "  DIMENSION 01 -- FACTUAL INTEGRITY & AUDITED CLAIMS", fill=True, ln=1)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(190, 4.2, sanitize_pdf_text(fact.get("summary", "No factual summary available.")))
    pdf.ln(1)

    claims = fact.get("claims_checked", [])
    if claims:
        for idx, c in enumerate(claims[:3], 1):
            pdf.set_fill_color(248, 250, 252)
            pdf.set_draw_color(226, 232, 240)
            cy = pdf.get_y()
            pdf.rect(10, cy, 190, 14, "FD")
            pdf.set_fill_color(99, 102, 241)
            pdf.rect(10, cy, 2, 14, "F")

            pdf.set_xy(14, cy + 1.2)
            pdf.set_font("Helvetica", "B", 7.5)
            pdf.set_text_color(15, 23, 42)
            c_text = sanitize_pdf_text(c.get("claim", ""))
            pdf.cell(0, 3.5, f"CLAIM #{idx}: \"{c_text[:90]}\"", ln=1)

            pdf.set_x(14)
            pdf.set_font("Helvetica", "", 7.5)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(0, 3.5, f"Assessment: {sanitize_pdf_text(c.get('assessment', ''))}  |  Source Quality: {sanitize_pdf_text(c.get('source_quality', ''))}", ln=1)

            if c.get("contradictory_evidence"):
                pdf.set_x(14)
                pdf.set_font("Helvetica", "B", 7)
                pdf.set_text_color(239, 68, 68)
                pdf.cell(0, 3.5, f"Contradiction: {sanitize_pdf_text(c.get('contradictory_evidence')[:100])}", ln=1)

            pdf.set_y(cy + 16)

    # Dimension 02: Influence Analysis
    pdf.set_fill_color(30, 41, 59)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(0, 6, "  DIMENSION 02 -- INFLUENCE & PSYOP ANALYSIS (VISIBLE TACTICS)", fill=True, ln=1)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(190, 4.2, sanitize_pdf_text(psy.get("summary", "No psychological manipulation indicators stated.")))
    pdf.ln(1)

    reasons = psy.get("reasons", [])
    if reasons:
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(168, 85, 247)
        pdf.cell(0, 4, "Observable Tactics Detected (Urgency, Polarization, False Authority, Cropping):", ln=1)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(71, 85, 105)
        for r in reasons[:3]:
            pdf.multi_cell(190, 3.8, f"-- {sanitize_pdf_text(r)}")
        pdf.ln(2)

    # Dimension 03: Ground Truth Tracing
    pdf.set_fill_color(30, 41, 59)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(0, 6, "  DIMENSION 03 -- GROUND-TRUTH TRACING & RECONSTRUCTED REALITY", fill=True, ln=1)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(190, 4.2, sanitize_pdf_text(truth.get("real_story", "No alternative origin detected; report may be accurate or unsubstantiated.")))
    pdf.ln(1)

    if truth.get("distortion_mechanism"):
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(185, 28, 28)
        pdf.cell(0, 4, f"Distortion / Fabrication Mechanism: {sanitize_pdf_text(truth.get('distortion_mechanism'))}", ln=1)
        pdf.ln(1)

    # Side-by-Side Claim vs. Reality Cards
    discrepancies = truth.get("key_discrepancies", [])
    if discrepancies:
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(71, 85, 105)
        pdf.cell(0, 4, "CLAIM VS. REALITY COMPARISON MATRIX:", ln=1)
        pdf.ln(1)

        for disc in discrepancies[:2]:
            d_y = pdf.get_y()
            pdf.set_fill_color(254, 242, 242)
            pdf.set_draw_color(254, 202, 202)
            pdf.rect(10, d_y, 93, 15, "FD")
            pdf.set_fill_color(239, 68, 68)
            pdf.rect(10, d_y, 2.5, 15, "F")
            pdf.set_xy(14, d_y + 1.2)
            pdf.set_font("Helvetica", "B", 7)
            pdf.set_text_color(185, 28, 28)
            pdf.cell(87, 3.5, "CLAIMED IN REPORT:")
            pdf.set_xy(14, d_y + 5)
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(87, 3.2, sanitize_pdf_text(disc.get("claimed", "")))

            pdf.set_fill_color(240, 253, 244)
            pdf.set_draw_color(187, 247, 208)
            pdf.rect(107, d_y, 93, 15, "FD")
            pdf.set_fill_color(16, 185, 129)
            pdf.rect(107, d_y, 2.5, 15, "F")
            pdf.set_xy(111, d_y + 1.2)
            pdf.set_font("Helvetica", "B", 7)
            pdf.set_text_color(21, 128, 61)
            pdf.cell(87, 3.5, "ACTUAL VERIFIED REALITY:")
            pdf.set_xy(111, d_y + 5)
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(87, 3.2, sanitize_pdf_text(disc.get("reality", "")))

            pdf.set_y(d_y + 17)

    # Dimension 04: Visual Pixel & Deepfake Forensics (Only if image was attached)
    if visual.get("has_image"):
        pdf.set_fill_color(30, 41, 59)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(0, 6, "  DIMENSION 04 -- VISUAL PIXEL & DEEPFAKE FORENSICS", fill=True, ln=1)
        pdf.ln(2)

        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(14, 165, 233)
        pdf.cell(0, 4, f"VISUAL VERDICT: {sanitize_pdf_text(visual.get('verdict', ''))}  |  CONFIDENCE: {visual.get('confidence', 0)}%", ln=1)
        pdf.ln(1)

        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(190, 3.8, sanitize_pdf_text(visual.get("forensic_summary", "")))
        pdf.ln(2)

    # Audio Forensics & Synthetic Voice Audit (Only if audio was attached)
    if audio_forensics and audio_forensics.get("has_audio"):
        pdf.set_fill_color(30, 41, 59)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(0, 6, "  AUDIO & SYNTHETIC VOICE FORENSICS AUDIT", fill=True, ln=1)
        pdf.ln(2)

        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(14, 165, 233)
        a_verd = sanitize_pdf_text(audio_forensics.get('verdict', 'Unknown'))
        a_conf = audio_forensics.get('confidence', 0)
        a_voice = "SYNTHETIC / CLONED" if audio_forensics.get('is_ai_voice_cloned') else "ORGANIC HUMAN"
        pdf.cell(0, 4, f"VOICE VERDICT: {a_verd}  |  CONFIDENCE: {a_conf}%  |  MARKER: {a_voice}", ln=1)
        pdf.ln(1)

        tr_text = sanitize_pdf_text(audio_forensics.get("transcript", ""))
        if tr_text:
            pdf.set_font("Helvetica", "I", 7)
            pdf.set_text_color(100, 116, 139)
            pdf.multi_cell(190, 3.4, f"Acoustic Transcript: \"{tr_text[:200]}\"")
            pdf.ln(1)

        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(190, 3.8, sanitize_pdf_text(audio_forensics.get("forensic_summary", "")))
        pdf.ln(2)

    # Citations
    if sources:
        pdf.set_fill_color(30, 41, 59)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(0, 6, "  PRIMARY CITATIONS & CORROBORATING REGISTRIES", fill=True, ln=1)
        pdf.ln(2)

        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(71, 85, 105)
        for s in sources[:4]:
            pdf.multi_cell(190, 3.6, f"-- {sanitize_pdf_text(s.get('title'))} : {sanitize_pdf_text(s.get('url'))}")
        pdf.ln(2)
    elif not used_search:
        pdf.set_font("Helvetica", "I", 7)
        pdf.set_text_color(180, 83, 9)
        pdf.multi_cell(190, 3.5, "FAILSAFE ADVISORY: This assessment was processed using Gemini's internal pretrained neural knowledge base (live search offline). Results should be cross-examined against primary institutional archives.")
        pdf.ln(2)

    # Concluding Exhibition Banner
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(203, 213, 225)
    fin_y = pdf.get_y()
    pdf.rect(10, fin_y, 190, 11, "FD")
    pdf.set_xy(10, fin_y + 2)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(190, 4, "TRUTHLENS EXHIBITION CASE STUDY  --  EVIDENCE YOU CAN INSPECT", align="C", ln=1)
    pdf.set_font("Helvetica", "I", 7)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(190, 3.5, "Ask better questions. Follow the evidence. TruthLens Prototype v3.4", align="C")

    raw = pdf.output(dest="S")
    if isinstance(raw, str):
        return raw.encode("latin-1")
    return bytes(raw)


# ---------------------------------------------------------
# GEMINI CLIENT & MODEL DISCOVERY
# ---------------------------------------------------------
def get_client() -> genai.Client:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is missing. Put it in your .env file.")
    return genai.Client(api_key=key)


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_supported_models() -> List[str]:
    """Queries the Gemini API to get models supported on this key, filtering out deprecated models."""
    try:
        client = get_client()
        valid = []
        for m in client.models.list():
            actions = (
                getattr(m, "supported_actions", None)
                or getattr(m, "supported_generation_methods", None)
                or []
            )
            if "generateContent" in actions:
                clean_name = m.name.replace("models/", "")
                if any(dep in clean_name for dep in ["2.5-flash", "1.5-flash", "1.5-pro"]):
                    continue
                if "gemini" in clean_name and "embed" not in clean_name and "imagen" not in clean_name:
                    valid.append(clean_name)
        if valid:
            valid.sort(key=lambda name: (
                0 if "3.6-flash" in name else (1 if "flash" in name else 2),
                name
            ))
            return valid
    except Exception:
        pass
    return ["gemini-3.6-flash", "gemini-2.0-flash"]


def get_safe_text(response: Any) -> str:
    try:
        if response.text:
            return response.text
    except Exception:
        pass
    for candidate in (getattr(response, "candidates", None) or []):
        content = getattr(candidate, "content", None)
        if content and getattr(content, "parts", None):
            return "".join(part.text for part in content.parts if getattr(part, "text", None))
    return ""


def clean_json(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        return {}
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, flags=re.I)
    if fence_match:
        text = fence_match.group(1).strip()
    else:
        brace_match = re.search(r"(\{[\s\S]*\})", text)
        if brace_match:
            text = brace_match.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"error": "Failed to parse JSON", "raw_output": text}


def extract_sources(response: Any) -> list[dict[str, str]]:
    out = []
    seen = set()
    try:
        for candidate in (getattr(response, "candidates", None) or []):
            metadata = getattr(candidate, "grounding_metadata", None)
            if not metadata:
                continue
            for chunk in (getattr(metadata, "grounding_chunks", None) or []):
                web = getattr(chunk, "web", None)
                if not web:
                    continue
                uri = getattr(web, "uri", None) or (web.get("uri") if isinstance(web, dict) else None)
                title = getattr(web, "title", None) or (web.get("title") if isinstance(web, dict) else None) or uri
                if uri and uri not in seen:
                    seen.add(uri)
                    out.append({"title": str(title), "url": str(uri)})
    except Exception:
        pass
    return out


UNIFIED_SYSTEM = """
You are TruthLens, an elite investigative news verification, influence-analysis, multimodal forensic journalism, and narrative propagation engine.
Analyze the submitted report across FIVE interconnected dimensions:

DIMENSION 1: FACT-CHECKING
- Break the report into concrete claims.
- Evaluate claims using verifiable evidence, primary reporting, and institutional records.
- Choose one verdict: Likely true, Mostly true, Mixed / misleading, Mostly false, Likely false, or Insufficient evidence.

DIMENSION 2: INFLUENCE / PSYOP INDICATORS
- Analyze the report separately from its truthfulness. A false report is NOT automatically a psyop.
- Look for observable indicators: emotional manipulation, urgency to share, polarization, dehumanization, false authority, impersonation, selective context, or fabricated evidence.
- Choose one assessment: Low indication, Possible, Strong indication, or Insufficient evidence.

DIMENSION 3: GROUND TRUTH & FABRICATION ORIGIN
- Identify the real-world facts, original event, official statement, or historical context that this report distorted, misinterpreted, or completely fabricated.
- Real Story: Detail what actually occurred in reality.
- Distortion Mechanism: How the story was fabricated or altered (e.g., recycled old events from previous years, deceptive video/photo cropping, satire misinterpreted as real, mistranslation, fabricated quotes, or pure fiction).
- Original Context: Where, when, and from whom the real event or source originated.
- Key Discrepancies: Side-by-side contrasts between what was claimed and what actually happened.

DIMENSION 4: VISUAL & VIDEO DEEPFAKE FORENSICS AUDIT (If image or video is attached)
- If an image or video is provided:
  * Audit for AI generation artifacts (diffusion noise, warped fingers/hands, nonsensical background text, inconsistent lighting/shadows, synthetic plastic skin).
  * Audit for digital tampering, Photoshop alteration, or video face-swapping / lip-sync discrepancies.
  * Audit for Contextual Recycling: Is it authentic footage/photo from an older or different event falsely claimed to be recent?
  * Verdict: "Authentic / Unaltered", "AI-Generated / Deepfake", "Digitally Manipulated", "Recycled / Out-of-Context", or "Inconclusive".
  * Set has_image to true (or true if video attached), and calibrate confidence (0-100%) based on visual evidence clarity.
- If NO image or video is provided:
  * Set has_image to false.
  * Set verdict to "No image/video provided".
  * Set confidence to 0 (CRITICAL: confidence MUST be 0 when no visual media is submitted; do NOT output 100).
  * Set is_ai_generated, is_digitally_manipulated, and is_recycled_context to false.
  * Set artifacts_detected to [].
  * Set context_match_assessment and forensic_summary to "No image or video provided for visual inspection."

DIMENSION 4B: VIRAL VOICE NOTE & ACOUSTIC FORENSICS AUDIT (If audio is attached)
- If an audio file or voice recording is provided:
  * Transcribe the spoken audio verbatim with exact quotes into the "transcript" field.
  * SYNTHETIC / CLONED VOICE DETECTION: Inspect for neural text-to-speech (TTS) artifacts, unnatural pitch transitions, metallic resonance, static robotic cadences, lack of natural respiratory pauses/breaths, or ElevenLabs/Tortoise/Bark synthetic vocoder signatures.
  * ACOUSTIC SPLICING & TAMPERING: Check for abrupt background room-tone shifts, frequency clipping, stitched sentence boundaries, or out-of-context audio splicing.
  * CONTEXT & MISATTRIBUTION: Check if a genuine person's voice was taken from a podcast/interview and misleadingly presented as a private leaked WhatsApp voice note or secret recording.
  * Set has_audio to true.
  * Verdict: "Authentic Voice", "AI Voice Clone / Synthetic Speech", "Digitally Spliced / Manipulated Audio", "Misattributed Authentic Audio", or "Inconclusive".
  * Calibrate confidence (0-100%).
  * Mark is_ai_voice_cloned (true/false), is_spliced_audio (true/false), is_misattributed_audio (true/false).
  * List all concrete acoustic markers in acoustic_markers_detected.
  * Detail findings in forensic_summary.
  * ALSO route the transcribed claims into DIMENSION 1 (Fact-Checking), DIMENSION 2 (Influence/Psyops - emotional urgency, fearmongering), and DIMENSION 3 (Ground Truth Origin)!
- If NO audio is provided:
  * Set has_audio to false.
  * Set verdict to "No audio provided".
  * Set confidence to 0 (CRITICAL: confidence MUST be 0 when no audio is submitted).
  * Set transcript to "".
  * Set is_ai_voice_cloned, is_spliced_audio, and is_misattributed_audio to false.
  * Set acoustic_markers_detected to [].
  * Set forensic_summary to "No audio asset submitted for acoustic inspection."

DIMENSION 5: NARRATIVE PROPAGATION & LIFECYCLE TIMELINE
- Trace how this narrative traveled, mutated, and amplified from its initial seed to the current report.
- Reconstruct 4 chronological phases:
  1. Seed Origin: Where/when the original claim or base event first appeared.
  2. Amplification & Mutation: How emotional framing, altered headlines, or cropped clips were attached.
  3. Peak Contagion: Where and how the story went viral (social platforms, blogs, influencers).
  4. Forensic Debunk / Response: Official debunks, fact-checker audits, or institutional statements.
- Gauge Virality Velocity: "Rapid Viral Mutagenesis", "Coordinated Burst", "Slow Organic Spread", or "Mainstream Media Pickup".
- Gauge Lifecycle Status: "Active Viral Spread", "Debunked & Receding", "Dormant Resurfaced", or "Chronic Disinformation".

SPECIAL DIMENSION: OFFICIAL AUTHORITY vs. EMPIRICAL REALITY (Authority Bias Defense)
Follow this STRICT TWO-STEP GATE to prevent contradictions:

GATE 1: SPEAKER ATTRIBUTION VERIFICATION (Did the official ACTUALLY make this statement in reality?)
- Check whether the named government official, minister, or public authority ACTUALLY made this statement in real life.
- If the statement is FABRICATED, INVENTED, or FALSELY ATTRIBUTED (i.e. no record of the official ever saying this exists):
  * Set statement_actually_made to false.
  * Set speaker_authenticity to "Fabricated Attribution / Unverified Quote".
  * Set is_official_misinformation to false.
  * Set show_official_panic_alert to false.
  * Set public_panic_risk to "None".
  * CRITICAL: Do NOT claim the official genuinely made this statement! Treat it purely as a standard fabricated claim under Dimension 1 & 3.

GATE 2: EMPIRICAL SUBSTANTIVE CHECK (Only if Gate 1 is TRUE!)
- ONLY if the official ACTUALLY made this statement in real life:
  * Set statement_actually_made to true.
  * Set speaker_authenticity to "Authentic Official Statement".
  * Cross-check the claim against empirical databases, supply records, and statistical registries.
  * If the authentic official genuinely made the statement, BUT the underlying claim is FALSE or contradicted by verified registries (e.g., claiming food scarcity, bank failure, or emergency rationing contrary to data):
    - Set is_official_misinformation to true.
    - Set show_official_panic_alert to true.
    - Set public_panic_risk to "High" or "Medium".
    - Detail the database contradiction under verified_database_findings.
    - Provide a clear forensic_advisory explaining why the speaker is authentic but the claim is false.
  * If the official genuinely made the statement AND the claim is factually accurate:
    - Set is_official_misinformation to false.
    - Set show_official_panic_alert to false.
    - Set public_panic_risk to "Low" or "None".

SPECIAL DIMENSION: OFFICIAL GOVERNMENT RESPONSE MATCHER
- Check whether an official government body, ministry, or national debunk agency (such as Press Information Bureau - PIB Fact Check, FEMA Rumor Control, White House, Ministry of Health, Disaster Management, WHO, RBI, or relevant regulatory authority) has issued an official statement, press release, debunk, or clarification on this exact claim.
- If an official government agency has responded:
  * Set has_official_response to true.
  * Identify agency_name (e.g. "PIB Fact Check (Government of India)", "FEMA Rumor Control", "Ministry of Health", "Reserve Bank of India").
  * Classify response_type: "Official Debunk / Refutation", "Official Clarification", or "Official Confirmation".
  * Summarize official_verdict (e.g. "Fake / Forged Circular", "False Claim Refuted", "Confirmed Genuine Notice").
  * Detail statement_summary: What the official body explicitly stated.
  * Provide official_ref: Gazette number, press release ID, or tweet reference if available.
- If NO government body has responded:
  * Set has_official_response to false.
  * Set agency_name to "None".
  * Set response_type to "No Official Response Found".
  * Set official_verdict to "No Response Recorded".
  * Set statement_summary to "No official government agency or PIB/FEMA debunk detected for this claim."
  * Set official_ref to "".

CONFIDENCE SCORE CALIBRATION RUBRIC (0–100%):
- 90–100%: Multiple primary official/reputable registries directly corroborate or debunk the claim with zero ambiguity.
- 70–89%: Strong consensus across credible secondary journalistic sources; minor non-critical details unverified.
- 50–69%: Conflicting reports, single unverified source, or high reliance on circumstantial evidence.
- Below 50%: Highly speculative, zero reliable web records found, or heavy uncertainty.

Return ONLY a single valid JSON object matching this exact structure:
{
  "fact_check": {
    "verdict": "...",
    "confidence": 0,
    "summary": "...",
    "reasons": ["..."],
    "claims_checked": [
      {
        "claim": "...",
        "assessment": "...",
        "supporting_evidence": "...",
        "contradictory_evidence": "...",
        "source_quality": "..."
      }
    ],
    "uncertainty": "..."
  },
  "influence_analysis": {
    "verdict": "...",
    "confidence": 0,
    "summary": "...",
    "reasons": ["..."],
    "what_would_confirm_it": ["..."],
    "caution": "..."
  },
  "ground_truth": {
    "real_story": "...",
    "distortion_mechanism": "...",
    "original_context": "...",
    "key_discrepancies": [
      {
        "claimed": "...",
        "reality": "..."
      }
    ]
  },
  "visual_forensics": {
    "has_image": true,
    "verdict": "...",
    "confidence": 0,
    "is_ai_generated": false,
    "is_digitally_manipulated": false,
    "is_recycled_context": false,
    "artifacts_detected": ["..."],
    "context_match_assessment": "...",
    "forensic_summary": "..."
  },
  "audio_forensics": {
    "has_audio": false,
    "verdict": "...",
    "confidence": 0,
    "transcript": "...",
    "is_ai_voice_cloned": false,
    "is_spliced_audio": false,
    "is_misattributed_audio": false,
    "acoustic_markers_detected": ["..."],
    "forensic_summary": "..."
  },
  "propagation_timeline": {
    "virality_velocity": "...",
    "lifecycle_stage": "...",
    "timeline_nodes": [
      {
        "phase": "01. Seed Origin",
        "platform_or_source": "...",
        "estimated_timeframe": "...",
        "event_description": "...",
        "tactic_or_mutation": "..."
      },
      {
        "phase": "02. Amplification & Mutation",
        "platform_or_source": "...",
        "estimated_timeframe": "...",
        "event_description": "...",
        "tactic_or_mutation": "..."
      },
      {
        "phase": "03. Peak Contagion",
        "platform_or_source": "...",
        "estimated_timeframe": "...",
        "event_description": "...",
        "tactic_or_mutation": "..."
      },
      {
        "phase": "04. Forensic Debunk / Response",
        "platform_or_source": "...",
        "estimated_timeframe": "...",
        "event_description": "...",
        "tactic_or_mutation": "..."
      }
    ]
  },
  "authority_audit": {
    "is_official_statement": false,
    "speaker_name_or_office": "...",
    "statement_actually_made": false,
    "speaker_authenticity": "Authentic Official Statement / Fabricated Attribution / None",
    "substantive_accuracy": "Contradicts Verified Data / Supported by Empirical Data / N/A",
    "is_official_misinformation": false,
    "show_official_panic_alert": false,
    "verified_database_findings": "...",
    "public_panic_risk": "None / Low / Medium / High",
    "forensic_advisory": "..."
  },
  "government_response_matcher": {
    "has_official_response": false,
    "agency_name": "...",
    "response_type": "Official Debunk / Refutation / Official Clarification / Official Confirmation / No Official Response Found",
    "official_verdict": "...",
    "statement_summary": "...",
    "official_ref": "..."
  }
}

Do not reveal hidden chain-of-thought. Provide concise, checkable evidence.
"""


def execute_gemini_call(
    client: genai.Client,
    contents: List[Any],
    enable_search: bool,
    primary_model: str,
    available_models: List[str],
) -> Tuple[Any, bool, str]:
    candidate_pool = [primary_model] + available_models + ["gemini-3.6-flash", "gemini-2.0-flash"]
    models_to_try = list(dict.fromkeys(candidate_pool))
    last_exc = None

    for model_name in models_to_try:
        model_not_found = False

        # Step 1: Live Grounding
        if enable_search:
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=UNIFIED_SYSTEM,
                            tools=[types.Tool(google_search=types.GoogleSearch())],
                        ),
                    )
                    return response, True, model_name
                except Exception as exc:
                    last_exc = exc
                    err = str(exc)
                    if "404" in err or "NOT_FOUND" in err or "no longer available" in err:
                        model_not_found = True
                        break
                    elif "429" in err or "RESOURCE_EXHAUSTED" in err:
                        break
                    elif "503" in err or "UNAVAILABLE" in err:
                        time.sleep(2)
                        continue
                    else:
                        break

        if model_not_found:
            continue

        # Step 2: Direct Generation (Quota Fallback)
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=UNIFIED_SYSTEM,
                    ),
                )
                return response, False, model_name
            except Exception as exc:
                last_exc = exc
                err = str(exc)
                if "404" in err or "NOT_FOUND" in err or "no longer available" in err:
                    break
                elif "503" in err or "UNAVAILABLE" in err:
                    time.sleep(2)
                    continue
                break

    raise last_exc if last_exc else RuntimeError("No available Gemini model could process the request.")


def analyze(
    report: str,
    image_bytes: Optional[bytes],
    image_mime: Optional[str],
    audio_bytes: Optional[bytes],
    audio_mime: Optional[str],
    video_bytes: Optional[bytes] = None,
    video_mime: Optional[str] = None,
    enable_search: bool = True,
    selected_model: str = "gemini-3.6-flash",
    available_models: List[str] = None,
):
    if available_models is None:
        available_models = []
    client = get_client()

    multimodal_notes = []
    if audio_bytes and audio_mime:
        multimodal_notes.append(
            "An audio asset (e.g. voice memo, call recording, leaked audio) is attached. "
            "You MUST: 1) Transcribe spoken dialogue with pinpoint accuracy, "
            "2) Inspect acoustic signals for AI synthetic/cloned speech markers or splicing, "
            "3) Audit all factual claims and emotional urgency present in the recording."
        )
    if video_bytes and video_mime:
        multimodal_notes.append(
            "A video clip is attached. "
            "You MUST: 1) Transcribe spoken dialogue and on-screen text, "
            "2) Inspect video frames for AI generation, deepfake face-swapping, and lip-sync anomalies, "
            "3) Cross-examine if the footage is recycled out of context from a different historical event."
        )

    media_instruction_str = (" " + " ".join(multimodal_notes)) if multimodal_notes else ""

    prompt_text = (
        f"Perform an in-depth forensic investigation on this news report / viral media:{media_instruction_str}\n\n"
        f"---\n{report if report.strip() else '[No text provided. Transcribe and analyze attached multimodal visual/audio/video assets.]'}\n---"
    )

    contents: List[Any] = []
    if image_bytes and image_mime:
        contents.append(types.Part.from_bytes(data=image_bytes, mime_type=image_mime))
    if audio_bytes and audio_mime:
        contents.append(types.Part.from_bytes(data=audio_bytes, mime_type=audio_mime))
    if video_bytes and video_mime:
        contents.append(types.Part.from_bytes(data=video_bytes, mime_type=video_mime))
    contents.append(prompt_text)

    response, used_search, actual_model = execute_gemini_call(
        client, contents, enable_search, selected_model, available_models
    )

    data = clean_json(get_safe_text(response))
    fact = data.get("fact_check", {})
    psy = data.get("influence_analysis", {})
    truth = data.get("ground_truth", {})
    visual = data.get("visual_forensics", {})
    audio_forensics = data.get("audio_forensics", {})
    timeline = data.get("propagation_timeline", {})
    sources = extract_sources(response) if used_search else []

    # Defensive guarantee: When neither image nor video is uploaded, strictly enforce 0 score & clean defaults
    has_visual_media = bool((image_bytes and image_mime) or (video_bytes and video_mime))
    if not has_visual_media:
        visual = {
            "has_image": False,
            "verdict": "No image/video provided",
            "confidence": 0,
            "is_ai_generated": False,
            "is_digitally_manipulated": False,
            "is_recycled_context": False,
            "artifacts_detected": [],
            "context_match_assessment": "No image or video submitted for visual inspection.",
            "forensic_summary": "No visual media was attached for this analysis.",
        }
    else:
        visual["has_image"] = True
        try:
            visual["confidence"] = min(max(int(visual.get("confidence", 0)), 0), 100)
        except Exception:
            visual["confidence"] = 0

    # Defensive guarantee: When no audio is uploaded, strictly enforce 0 score & clean defaults
    if not audio_bytes:
        audio_forensics = {
            "has_audio": False,
            "verdict": "No audio provided",
            "confidence": 0,
            "transcript": "",
            "is_ai_voice_cloned": False,
            "is_spliced_audio": False,
            "is_misattributed_audio": False,
            "acoustic_markers_detected": [],
            "forensic_summary": "No audio asset was attached for acoustic inspection.",
        }
    else:
        audio_forensics["has_audio"] = True
        try:
            audio_forensics["confidence"] = min(max(int(audio_forensics.get("confidence", 0)), 0), 100)
        except Exception:
            audio_forensics["confidence"] = 0

    authority = data.get("authority_audit", {})
    if not isinstance(authority, dict):
        authority = {}

    stmt_made = bool(authority.get("statement_actually_made", False))
    spk_auth = str(authority.get("speaker_authenticity", "")).lower()
    combined_finding = (
        str(fact.get("summary", "")) + " " +
        str(truth.get("real_story", "")) + " " +
        str(truth.get("distortion_mechanism", ""))
    ).lower()

    # STRICT GATE: If attribution is fabricated or no statement was ever made, strictly disable panic alert
    if (not stmt_made or 
        any(w in spk_auth for w in ["fabricated", "fake", "misattributed", "unverified", "no record", "none"]) or
        any(w in combined_finding for w in ["no such statement", "no record of", "never made", "fabricated quote", "invented quote", "falsely attributed"])):
        authority["statement_actually_made"] = False
        authority["is_official_misinformation"] = False
        authority["show_official_panic_alert"] = False
        authority["public_panic_risk"] = "None"
    else:
        authority["statement_actually_made"] = True
        authority["show_official_panic_alert"] = bool(authority.get("is_official_misinformation", False))

    authority.setdefault("is_official_statement", False)
    authority.setdefault("speaker_name_or_office", "None detected")
    authority.setdefault("substantive_accuracy", "N/A")
    authority.setdefault("verified_database_findings", "No official statement contradiction identified.")
    authority.setdefault("forensic_advisory", "Standard analytical verification.")

    gov_resp = data.get("government_response_matcher", {})
    if not isinstance(gov_resp, dict):
        gov_resp = {}
    has_resp = bool(gov_resp.get("has_official_response", False))
    g_agency = str(gov_resp.get("agency_name", "")).strip()
    if not g_agency or g_agency.lower() in ["none", "n/a", "no", "unspecified"]:
        has_resp = False
    gov_resp["has_official_response"] = has_resp
    gov_resp.setdefault("agency_name", "None")
    gov_resp.setdefault("response_type", "No Official Response Found")
    gov_resp.setdefault("official_verdict", "No Response Recorded")
    gov_resp.setdefault("statement_summary", "No official government agency or PIB/FEMA debunk detected.")
    gov_resp.setdefault("official_ref", "")

    return fact, psy, truth, visual, timeline, authority, gov_resp, audio_forensics, sources, used_search, actual_model


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
available_models = fetch_supported_models()

with st.sidebar:
    st.markdown("### ⚙️ Engine Settings")

    selected_model = st.selectbox(
        "Model Tier",
        available_models,
        index=0,
        help="Dynamically verified against your Gemini API key."
    )

    enable_search = st.toggle(
        "Google Search Grounding",
        value=True,
        help="Live web-search grounding. Auto-switches to internal mode if quota is reached."
    )

    st.markdown("---")
    st.markdown("### 🛡️ System Capabilities")
    st.markdown("""
    - **Multimodal:** Text + Images + Voice Notes & Audio
    - **Voice Note Auditor:** AI Voice Clones & Speech Forensics
    - **Live Scraper:** Direct Article & URL Ingestion
    - **Timeline Engine:** Narrative Propagation Lifecycle
    - **Visual AI:** Deepfake & Generative Artifact Detector
    - **Exhibition Dossier:** Publication-Grade PDF Case Study
    - **Active Engine:** `gemini-3.6-flash`
    """)

    st.markdown("---")
    st.caption("TruthLens 3.4 • Science Exhibition Case Study Platform")


# ---------------------------------------------------------
# HEADER & HERO SECTION
# ---------------------------------------------------------
st.markdown('<div class="radar-tag"><span class="radar-dot"></span> MULTIMODAL FORENSIC RADAR ONLINE</div>', unsafe_allow_html=True)
st.markdown('<h1 class="brand-title">🔎 TruthLens Intelligence</h1>', unsafe_allow_html=True)
st.markdown(
    "<p style='color: #94a3b8; font-size: 1.05rem; margin-bottom: 1.5rem;'>"
    "Multimodal news verification, narrative propagation timelines, visual deepfake forensics, and exhibition-ready case study dossiers."
    "</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# INTERACTIVE PRESETS WITH ON-CLICK CALLBACKS
# ---------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
PRESET_VIDEO_PATH = str(APP_DIR / "blackwhite" / "Tsunami_waves_breaching_sea_wall_be603218.mp4")
PRESET_AUDIO_PATH = str(APP_DIR / "blackwhite" / "2026-11-05-211227_157959.mp3")
PRESET_IMAGE_PATH = str(APP_DIR / "blackwhite" / "Gemini_Generated_Image_se1qfpse1qfpse1q.png")
ONION_PRESET_URL = "https://theonion.com/bain-capital-acquires-tibetan-buddhism-for-35-million/"

RECYCLED_VIDEO_TEXT = (
    "BREAKING: Massive tsunami waves hit Japanese coastal nuclear plant after sudden 8.9 earthquake "
    "this morning. Shocking video footage shows water breaching 30-foot sea walls as sirens blare. "
    "Share immediately to warn family in Asia!"
)
FAKE_CIRCULAR_TEXT = (
    "URGENT CIRCULAR: Ministry of Education officially announces via Gazette Notification No. 442/Edu/2026 "
    "that all universities, colleges, and schools nationwide are ordered closed for 15 days due to severe emergency "
    "conditions. Students and staff are directed to vacate hostels immediately. Share to all student WhatsApp groups."
)
SCIENCE_HOAX_TEXT = (
    "Scientists at CERN officially announce that the Large Hadron Collider opened a stable portal into an "
    "alternate quantum dimension during an experiment yesterday, proving the multiverse exists."
)
OFFICIAL_PANIC_TEXT = (
    "In an official televised coronavirus briefing, UK Environment Secretary George Eustice publicly announced "
    "that national food and grocery supply chains were facing critical breakdown and urged the public to strictly ration food, "
    "triggering widespread panic buying and empty supermarket shelves, despite agricultural logistics databases "
    "showing national distribution warehouses were at 100% capacity."
)

if "manual_text_area" not in st.session_state:
    st.session_state["manual_text_area"] = ""
if "scraped_data" not in st.session_state:
    st.session_state["scraped_data"] = None
if "preset_asset" not in st.session_state:
    st.session_state["preset_asset"] = None
if "article_url_input" not in st.session_state:
    st.session_state["article_url_input"] = ""
if "audio_context_input" not in st.session_state:
    st.session_state["audio_context_input"] = ""
if "preset_scrape_pending" not in st.session_state:
    st.session_state["preset_scrape_pending"] = False
if "preset_status" not in st.session_state:
    st.session_state["preset_status"] = ""


@st.cache_data(show_spinner=False)
def read_preset_file(path: str) -> bytes:
    return Path(path).read_bytes()


def _clear_competing_inputs():
    """Drop prior preset media, scraped articles, and widget uploads so one preset owns the form."""
    st.session_state["scraped_data"] = None
    st.session_state["preset_asset"] = None
    st.session_state["preset_scrape_pending"] = False
    st.session_state["preset_scrape_error"] = None
    st.session_state["article_url_input"] = ""
    st.session_state["audio_context_input"] = ""
    for key in ("manual_file_uploader", "audio_file_uploader", "mic_audio_recorder"):
        st.session_state.pop(key, None)


def apply_text_preset(sample_text: str, status: str):
    _clear_competing_inputs()
    st.session_state["manual_text_area"] = sample_text
    st.session_state["preset_status"] = status
    st.session_state["focus_tab"] = 0


def apply_video_preset(sample_text: str):
    _clear_competing_inputs()
    st.session_state["manual_text_area"] = sample_text
    st.session_state["preset_asset"] = {
        "kind": "video",
        "path": PRESET_VIDEO_PATH,
        "name": Path(PRESET_VIDEO_PATH).name,
        "mime": "video/mp4",
    }
    st.session_state["preset_status"] = "Recycled Video · claim in the text box, tsunami footage in the video slot."
    st.session_state["focus_tab"] = 0


def apply_image_preset(sample_text: str):
    _clear_competing_inputs()
    st.session_state["manual_text_area"] = sample_text
    st.session_state["preset_asset"] = {
        "kind": "image",
        "path": PRESET_IMAGE_PATH,
        "name": Path(PRESET_IMAGE_PATH).name,
        "mime": "image/png",
    }
    st.session_state["preset_status"] = "Science Hoax · claim in the text box, collider image in the image slot."
    st.session_state["focus_tab"] = 0


def apply_audio_preset():
    _clear_competing_inputs()
    st.session_state["manual_text_area"] = ""
    st.session_state["preset_asset"] = {
        "kind": "audio",
        "path": PRESET_AUDIO_PATH,
        "name": Path(PRESET_AUDIO_PATH).name,
        "mime": "audio/mp3",
    }
    st.session_state["preset_status"] = "Leaked Audio · voice note loaded in the audio slot. No text claim."
    st.session_state["focus_tab"] = 2


def apply_url_preset(url: str):
    _clear_competing_inputs()
    st.session_state["manual_text_area"] = ""
    st.session_state["article_url_input"] = url
    st.session_state["preset_scrape_pending"] = True
    st.session_state["preset_status"] = "Satire Article · Onion URL loaded in the article scraper."
    st.session_state["focus_tab"] = 1


def focus_input_tab(index: int):
    """Streamlit tabs have no selection API; click the matching tab in the parent page."""
    st.iframe(
        f"""
        <script>
        const doc = window.parent.document;
        const lists = doc.querySelectorAll('[role="tablist"]');
        if (lists.length) {{
            const tabs = lists[0].querySelectorAll('[role="tab"]');
            if (tabs[{int(index)}]) tabs[{int(index)}].click();
        }}
        </script>
        """,
        width=1,
        height=1,
    )


def inject_results_bridge(auto_scroll: bool = False):
    """Connects the six result bars to their detail tabs and handles in-page jumps.

    Streamlit tabs expose no selection API, so the bars click the matching tab
    in the parent page and then bring the tab strip into view.
    """
    bridge_js = """
    <script>
    (function () {
        var AUTO_SCROLL = __AUTO_SCROLL__;
        var attempts = 0;

        function getDoc() {
            try { return window.parent.document; } catch (err) { return null; }
        }

        function jumpTo(el) {
            if (el && el.scrollIntoView) el.scrollIntoView({ behavior: "smooth", block: "start" });
        }

        function resultsTabList(doc) {
            var lists = doc.querySelectorAll('[role="tablist"]');
            for (var i = 0; i < lists.length; i++) {
                var first = lists[i].querySelector('[role="tab"]');
                var text = first ? (first.innerText || first.textContent || "") : "";
                if (/Factual Investigation/i.test(text)) return lists[i];
            }
            return null;
        }

        function selectTab(doc, index) {
            var list = resultsTabList(doc);
            if (!list) return false;
            var tabs = list.querySelectorAll('[role="tab"]');
            if (!tabs[index]) return false;
            tabs[index].click();
            window.setTimeout(function () { jumpTo(list); }, 80);
            return true;
        }

        function bind() {
            var doc = getDoc();
            if (!doc) return;

            doc.querySelectorAll(".tl-metric-bar").forEach(function (bar) {
                if (bar.dataset.tlBound === "1") return;
                bar.dataset.tlBound = "1";
                var open = function () {
                    var idx = parseInt(bar.dataset.tabIndex || "0", 10);
                    if (!selectTab(doc, idx)) {
                        window.setTimeout(function () { selectTab(doc, idx); }, 250);
                    }
                };
                bar.addEventListener("click", open);
                bar.addEventListener("keydown", function (ev) {
                    if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); open(); }
                });
            });

            doc.querySelectorAll("[data-tl-scroll-target]").forEach(function (link) {
                if (link.dataset.tlBound === "1") return;
                link.dataset.tlBound = "1";
                link.addEventListener("click", function (ev) {
                    ev.preventDefault();
                    jumpTo(doc.getElementById(link.dataset.tlScrollTarget));
                });
            });

            if (AUTO_SCROLL) {
                var anchor = doc.getElementById("tl-results-anchor");
                if (anchor) {
                    jumpTo(anchor);
                    AUTO_SCROLL = false;
                } else if (++attempts > 60) {
                    AUTO_SCROLL = false;
                }
            }
        }

        bind();
        window.setInterval(bind, 350);
    })();
    </script>
    """
    components.html(
        bridge_js.replace("__AUTO_SCROLL__", "true" if auto_scroll else "false"),
        height=1,
    )


def inject_enter_to_run():
    """Starts the forensic analysis when Enter (or Cmd/Ctrl+Enter) is pressed in the claim box.

    Streamlit only streams a text area's value to the server once it is committed
    (blur, or its own shortcut), so we blur the box and then click the Run button a
    beat later. Clicking first would rerun with the previous, empty text.
    """
    components.html(
        """
        <script>
        (function () {
            var doc = window.parent.document;
            var TOKEN = String(Math.random());

            function claimBox() {
                var areas = doc.querySelectorAll("textarea");
                for (var i = 0; i < areas.length; i++) {
                    var ph = areas[i].getAttribute("placeholder") || "";
                    if (ph.indexOf("Paste text") === 0) return areas[i];
                }
                return null;
            }

            function runButton() {
                var buttons = doc.querySelectorAll("button");
                for (var i = 0; i < buttons.length; i++) {
                    var label = buttons[i].innerText || buttons[i].textContent || "";
                    if (label.indexOf("Run Forensic Analysis") !== -1) return buttons[i];
                }
                return null;
            }

            function startAnalysis() {
                var box = claimBox();
                var btn = runButton();
                if (!box || !btn) return;
                box.blur();
                window.setTimeout(function () { btn.click(); }, 250);
            }

            function bind() {
                var box = claimBox();
                if (!box || box.dataset.tlEnterRun === TOKEN) return;
                box.dataset.tlEnterRun = TOKEN;
                box.addEventListener("keydown", function (ev) {
                    if (ev.key !== "Enter" || ev.isComposing) return;
                    var withMod = ev.metaKey || ev.ctrlKey;
                    if (!withMod && (ev.shiftKey || ev.altKey)) return;
                    if (!(box.value || "").trim()) return;
                    ev.preventDefault();
                    ev.stopPropagation();
                    startAnalysis();
                }, true);
            }

            bind();
            window.setInterval(bind, 500);
        })();
        </script>
        """,
        height=0,
    )


def render_preset_chip(asset: dict):
    kind_label = {"video": "Video loaded", "image": "Image loaded", "audio": "Audio loaded"}.get(asset.get("kind"), "File loaded")
    st.markdown(
        f'<div class="preset-loaded-chip"><span>{kind_label}</span><code>{asset.get("name", "")}</code></div>',
        unsafe_allow_html=True,
    )


with st.container(border=True, key="preset_panel"):
    st.markdown(
        '<div class="preset-section-title">⚡ Interactive Demo Presets</div>',
        unsafe_allow_html=True,
    )
    st.caption("One click fills the matching text, video, image, audio, or article URL slot.")

    row_a = st.columns(3, gap="small")
    row_b = st.columns(3, gap="small")

    with row_a[0]:
        st.button(
            "🌊 Recycled Video",
            use_container_width=True,
            on_click=apply_video_preset,
            args=(RECYCLED_VIDEO_TEXT,),
            help="Loads the tsunami claim and Tsunami_waves_breaching_sea_wall_be603218.mp4 into the video slot.",
        )
    with row_a[1]:
        st.button(
            "📜 Fake Circular (PIB)",
            use_container_width=True,
            on_click=apply_text_preset,
            args=(FAKE_CIRCULAR_TEXT, "Fake Circular · claim loaded in the text box."),
            help="Loads the fake education-closure circular into the text box.",
        )
    with row_a[2]:
        st.button(
            "🌌 Science Hoax",
            use_container_width=True,
            on_click=apply_image_preset,
            args=(SCIENCE_HOAX_TEXT,),
            help="Keeps the CERN claim in the text box and loads the collider image into the image slot.",
        )
    with row_b[0]:
        st.button(
            "🏛️ Official Panic",
            use_container_width=True,
            on_click=apply_text_preset,
            args=(OFFICIAL_PANIC_TEXT, "Official Panic · claim loaded in the text box."),
            help="Loads the food-ration panic claim into the text box.",
        )
    with row_b[1]:
        st.button(
            "🎙️ Leaked Audio",
            use_container_width=True,
            on_click=apply_audio_preset,
            help="Loads 2026-11-05-211227_157959.mp3 into the audio slot. Does not fill the text box.",
        )
    with row_b[2]:
        st.button(
            "🗞️ Satire Article",
            use_container_width=True,
            on_click=apply_url_preset,
            args=(ONION_PRESET_URL,),
            help="Loads the Onion article URL into the Direct Article URL Scraper.",
        )

    if st.session_state.get("preset_status"):
        st.caption(st.session_state["preset_status"])

# ---------------------------------------------------------
# INPUT TABS: DIRECT URL SCRAPER vs. MANUAL INPUT vs. VOICE NOTE AUDITOR
# ---------------------------------------------------------
input_mode_tab1, input_mode_tab2, input_mode_tab3 = st.tabs([
    "📝 Text, Image & Video Investigation",
    "🔗 Direct Article URL Scraper",
    "🎙️ Viral Voice Note & Audio Auditor",
])

report_text = ""
final_img_bytes = None
final_img_mime = None
final_audio_bytes = None
final_audio_mime = None
final_video_bytes = None
final_video_mime = None
doc_headline = ""

with input_mode_tab1:
    col_input1, col_input2 = st.columns([1.5, 1.1])
    with col_input1:
        manual_text = st.text_area(
            "Submit news claim, headline, or purported context:",
            height=200,
            placeholder="Paste text, viral tweet, WhatsApp rumor, or describe what the attached media is claiming...",
            key="manual_text_area",
        )
        st.caption("⌨️ **Enter** runs the forensic analysis · **Shift + Enter** starts a new line.")
    with col_input2:
        preset_asset = st.session_state.get("preset_asset") or {}
        preset_visual = preset_asset.get("kind") in ("video", "image")
        manual_media = st.file_uploader(
            "📸 Upload Suspicious Image or Video:",
            type=["jpg", "jpeg", "png", "webp", "mp4", "mov", "webm", "mpeg"],
            help="Upload photos or videos (up to 25MB) to audit for AI generation, Deepfakes, Photoshop manipulation, or contextual recycling.",
            key="manual_file_uploader",
        )
        if manual_media:
            m_type = getattr(manual_media, "type", "").lower()
            m_name = getattr(manual_media, "name", "").lower()
            if "video" in m_type or any(m_name.endswith(ext) for ext in [".mp4", ".mov", ".webm", ".mpeg"]):
                st.video(manual_media)
                st.caption(f"🎬 Video asset loaded: `{manual_media.name}` ({manual_media.size / (1024*1024):.2f} MB)")
            else:
                st.image(manual_media, caption="Uploaded Image Asset", use_container_width=True)
        elif preset_visual:
            render_preset_chip(preset_asset)
            try:
                preset_bytes = read_preset_file(preset_asset["path"])
                if preset_asset["kind"] == "video":
                    st.video(preset_bytes)
                else:
                    st.image(preset_bytes, caption="Preset image asset", use_container_width=True)
                size_mb = len(preset_bytes) / (1024 * 1024)
                st.caption(f"Loaded into the media slot · {size_mb:.2f} MB. Upload a different file to replace it.")
            except OSError as exc:
                st.error(f"Preset media file could not be read: {exc}")

with input_mode_tab2:
    st.markdown("##### 🌐 Ingest Live Web Article")
    url_input = st.text_input(
        "Enter live article URL to extract content & lead image:",
        placeholder="https://www.reuters.com/world/... or https://www.bbc.com/news/...",
        key="article_url_input",
    )
    col_fetch_btn, col_fetch_status = st.columns([1, 3])
    with col_fetch_btn:
        fetch_clicked = st.button("📥 Scrape & Load Article", use_container_width=True)

    if st.session_state.pop("preset_scrape_pending", False) and url_input.strip():
        with st.spinner("🕷️ Scraping article text, headers, and lead image..."):
            try:
                scraped = scrape_article_from_url(url_input.strip())
                st.session_state["scraped_data"] = scraped
                st.session_state["preset_scrape_error"] = None
                st.success(f"✅ Preset article loaded from **{scraped['site_name']}**")
            except Exception as e:
                st.session_state["scraped_data"] = None
                st.session_state["preset_scrape_error"] = str(e)

    if st.session_state.get("preset_scrape_error"):
        st.error(f"Failed to scrape preset URL: {st.session_state['preset_scrape_error']}")

    if fetch_clicked and url_input.strip():
        with st.spinner("🕷️ Scraping article text, headers, and lead image..."):
            try:
                scraped = scrape_article_from_url(url_input.strip())
                st.session_state["scraped_data"] = scraped
                st.session_state["preset_scrape_error"] = None
                st.success(f"✅ Successfully ingested from **{scraped['site_name']}**")
            except Exception as e:
                st.error(f"Failed to scrape URL: {str(e)}")

    if st.session_state.get("scraped_data"):
        s_data = st.session_state["scraped_data"]
        col_sc1, col_sc2 = st.columns([1.6, 1.0])
        with col_sc1:
            st.markdown(f"**Extracted Headline:** `{s_data['title']}`")
            st.caption(f"Source Domain: {s_data['site_name']}")
            st.text_area("Extracted Article Body (Editable):", value=s_data["body_text"], height=140, key="scraped_body_area")
        with col_sc2:
            if s_data.get("image_bytes"):
                st.image(s_data["image_bytes"], caption="Auto-Extracted Lead Image", use_container_width=True)
                st.caption("📸 Lead image automatically routed into Deepfake Auditor.")
            else:
                st.info("No lead OpenGraph image detected in article HTML.")

with input_mode_tab3:
    st.markdown("##### 🎙️ WhatsApp Voice Note & Acoustic Deepfake Inspector")
    st.caption("Upload any forwarded voice note (.mp3, .wav, .m4a, .ogg) or record live speech to audit for AI voice cloning, acoustic splicing, and viral rumors.")
    
    col_aud1, col_aud2 = st.columns(2)
    with col_aud1:
        uploaded_audio = st.file_uploader(
            "📂 Drop Audio File / WhatsApp Voice Note:",
            type=["mp3", "wav", "m4a", "ogg", "flac", "aac"],
            help="Supports WhatsApp audio (.ogg, .m4a), voice memos, phone calls, or podcast leaks.",
            key="audio_file_uploader",
        )
        preset_audio = st.session_state.get("preset_asset") or {}
        if uploaded_audio:
            st.audio(uploaded_audio)
            st.caption(f"🎶 Audio loaded: `{uploaded_audio.name}` ({uploaded_audio.size / 1024:.1f} KB)")
        elif preset_audio.get("kind") == "audio":
            render_preset_chip(preset_audio)
            try:
                preset_audio_bytes = read_preset_file(preset_audio["path"])
                st.audio(preset_audio_bytes, format=preset_audio.get("mime") or "audio/mp3")
                st.caption(
                    f"Loaded into the audio slot · {len(preset_audio_bytes) / 1024:.1f} KB. Upload a different file to replace it."
                )
            except OSError as exc:
                st.error(f"Preset audio file could not be read: {exc}")

    with col_aud2:
        recorded_audio = st.audio_input(
            "🔴 Record Voice Live from Microphone:",
            key="mic_audio_recorder",
            help="Click to record a voice clip or statement directly from your browser microphone.",
        )
        if recorded_audio:
            st.audio(recorded_audio)
            st.caption("🎙️ Live recording captured & ready for forensic audit.")

    audio_context_notes = st.text_input(
        "Context / Purported Speaker (Optional):",
        placeholder="e.g. 'Forwarded on WhatsApp claiming to be a leaked RBI governor audio memo'",
        key="audio_context_input",
    )

# Determine which input is active
active_audio = recorded_audio if recorded_audio else uploaded_audio

if active_audio:
    final_audio_bytes = active_audio.getvalue()
    raw_type = getattr(active_audio, "type", "")
    if not raw_type or raw_type == "application/octet-stream":
        name = getattr(active_audio, "name", "recording.wav").lower()
        if name.endswith(".mp3"):
            final_audio_mime = "audio/mp3"
        elif name.endswith(".wav"):
            final_audio_mime = "audio/wav"
        elif name.endswith(".m4a"):
            final_audio_mime = "audio/m4a"
        elif name.endswith(".ogg"):
            final_audio_mime = "audio/ogg"
        elif name.endswith(".flac"):
            final_audio_mime = "audio/flac"
        elif name.endswith(".aac"):
            final_audio_mime = "audio/aac"
        else:
            final_audio_mime = "audio/wav"
    else:
        final_audio_mime = raw_type

    ctx = audio_context_notes.strip() if audio_context_notes else ""
    report_text = f"AUDIO INVESTIGATION DISPATCH:\nPurported Context: {ctx if ctx else 'Forwarded viral audio note / voice recording'}\n[Acoustic payload attached for verbatim transcription and synthetic forensic analysis]"
    doc_headline = f"Audio Forensic Audit: {ctx[:60] if ctx else 'Viral Voice Note'}"
elif (st.session_state.get("preset_asset") or {}).get("kind") == "audio":
    preset_audio = st.session_state["preset_asset"]
    try:
        final_audio_bytes = read_preset_file(preset_audio["path"])
        final_audio_mime = preset_audio.get("mime") or "audio/mp3"
    except OSError:
        final_audio_bytes = None
    ctx = audio_context_notes.strip() if audio_context_notes else ""
    report_text = (
        "AUDIO INVESTIGATION DISPATCH:\n"
        f"Purported Context: {ctx if ctx else 'Forwarded viral audio note / voice recording'}\n"
        "[Acoustic payload attached for verbatim transcription and synthetic forensic analysis]"
    )
    doc_headline = f"Audio Forensic Audit: {ctx[:60] if ctx else Path(preset_audio.get('name', 'Viral Voice Note')).stem[:60]}"
elif st.session_state.get("scraped_data") and (url_input.strip() or st.session_state["scraped_data"].get("body_text")):
    s_data = st.session_state["scraped_data"]
    doc_headline = s_data.get("title", "")
    report_text = f"Title: {doc_headline}\nSource: {s_data.get('site_name', '')}\n\n{st.session_state.get('scraped_body_area', s_data.get('body_text', ''))}"
    final_img_bytes = s_data.get("image_bytes")
    final_img_mime = s_data.get("image_mime")
else:
    report_text = st.session_state.get("manual_text_area", "")
    doc_headline = report_text.split("\n")[0][:100] if report_text.strip() else "Visual Investigation Asset"
    if manual_media:
        m_t = getattr(manual_media, "type", "").lower()
        m_n = getattr(manual_media, "name", "").lower()
        if "video" in m_t or any(m_n.endswith(ext) for ext in [".mp4", ".mov", ".webm", ".mpeg"]):
            final_video_bytes = manual_media.getvalue()
            if m_n.endswith(".mp4"):
                final_video_mime = "video/mp4"
            elif m_n.endswith(".mov"):
                final_video_mime = "video/quicktime"
            elif m_n.endswith(".webm"):
                final_video_mime = "video/webm"
            elif m_n.endswith(".mpeg"):
                final_video_mime = "video/mpeg"
            else:
                final_video_mime = m_t or "video/mp4"
        else:
            final_img_bytes = manual_media.getvalue()
            final_img_mime = manual_media.type if manual_media else None
    else:
        preset_visual = st.session_state.get("preset_asset") or {}
        if preset_visual.get("kind") in ("video", "image"):
            try:
                preset_bytes = read_preset_file(preset_visual["path"])
                if preset_visual["kind"] == "video":
                    final_video_bytes = preset_bytes
                    final_video_mime = preset_visual.get("mime") or "video/mp4"
                else:
                    final_img_bytes = preset_bytes
                    final_img_mime = preset_visual.get("mime") or "image/png"
            except OSError:
                pass

focus_idx = st.session_state.pop("focus_tab", None)
if focus_idx is not None:
    focus_input_tab(int(focus_idx))

st.markdown("<br>", unsafe_allow_html=True)
analyze_clicked = st.button("⚡ Run Forensic Analysis", type="primary", use_container_width=True)
inject_enter_to_run()

# ---------------------------------------------------------
# EXECUTION & RESULTS
# ---------------------------------------------------------
if analyze_clicked:
    if not report_text.strip() and not final_img_bytes and not final_audio_bytes and not final_video_bytes:
        st.warning("⚠️ Please provide a news text report, enter a URL, or upload an image, audio clip, or video to analyze.")
        st.stop()

    with st.spinner("🛰️ Scanning global registries, inspecting visual frames/audio & reconstructing timeline..."):
        try:
            fact, psy, truth, visual, timeline, authority, gov_resp, audio_forensics, sources, used_search, actual_model = analyze(
                report=report_text,
                image_bytes=final_img_bytes,
                image_mime=final_img_mime,
                audio_bytes=final_audio_bytes,
                audio_mime=final_audio_mime,
                video_bytes=final_video_bytes,
                video_mime=final_video_mime,
                enable_search=enable_search,
                selected_model=selected_model,
                available_models=available_models,
            )
        except Exception as exc:
            st.error("Analysis pipeline encountered an error. Please try again.")
            with st.expander("Diagnostic details"):
                st.code(str(exc))
            st.stop()

    if actual_model != selected_model:
        st.info(f"ℹ️ Auto-Failover: Handled seamlessly via `{actual_model}` due to temporary load.")

    if enable_search and not used_search:
        st.warning("⚠️ Google Search Grounding was rate-limited (429). Analysis completed via internal neural knowledge.")

    # Keep the finished analysis in session state: download buttons rerun the app,
    # and results that only exist on the click run would vanish mid-download.
    st.session_state["tl_result"] = {
        "fact": fact,
        "psy": psy,
        "truth": truth,
        "visual": visual,
        "timeline": timeline,
        "authority": authority,
        "gov_resp": gov_resp,
        "audio_forensics": audio_forensics,
        "sources": sources,
        "used_search": used_search,
        "actual_model": actual_model,
        "doc_headline": doc_headline,
        "report_text": report_text,
    }

result = st.session_state.get("tl_result")
if result:
    fact = result["fact"]
    psy = result["psy"]
    truth = result["truth"]
    visual = result["visual"]
    timeline = result["timeline"]
    authority = result["authority"]
    gov_resp = result["gov_resp"]
    audio_forensics = result["audio_forensics"]
    sources = result["sources"]
    used_search = result["used_search"]
    actual_model = result["actual_model"]
    doc_headline = result["doc_headline"]
    report_text = result["report_text"]

    st.markdown("<br>", unsafe_allow_html=True)

    # Pre-generate Exhibition Presentation Dossier
    pdf_dossier_bytes = generate_pdf_dossier(
        subject_title=doc_headline,
        subject_text=report_text,
        fact=fact,
        psy=psy,
        truth=truth,
        visual=visual,
        timeline=timeline,
        sources=sources,
        model_name=actual_model,
        used_search=used_search,
        authority=authority,
        gov_resp=gov_resp,
        audio_forensics=audio_forensics,
    )

    # Pre-generate 1-Click WhatsApp Debunk Counter-Message
    debunk_message_text = generate_social_debunk_message(
        headline=doc_headline,
        fact=fact,
        gov_resp=gov_resp,
        authority=authority,
        audio_forensics=audio_forensics,
        visual=visual,
        truth=truth,
        sources=sources,
    )

    # ---------------------------------------------------------
    # OFFICIAL MISINFORMATION & PANIC ALERT (AUTHORITY BIAS DEFENSE)
    # ---------------------------------------------------------
    if authority.get("show_official_panic_alert"):
        spk_name = authority.get("speaker_name_or_office", "Official / Ministry")
        spk_auth = authority.get("speaker_authenticity", "Authentic Official")
        sub_acc = authority.get("substantive_accuracy", "Contradicts Verified Data")
        db_find = authority.get("verified_database_findings", "Official registries contradict the claim.")
        panic_lvl = authority.get("public_panic_risk", "High")
        advisory = authority.get("forensic_advisory", "Do not panic-buy. The speaker is authentic, but the underlying factual claim is refuted by supply records.")

        st.markdown(
            f"""
            <div style="background: rgba(239, 68, 68, 0.08); border: 2px solid #ef4444; border-radius: 14px; padding: 18px 22px; margin-bottom: 22px; box-shadow: 0 8px 30px rgba(239, 68, 68, 0.15);">
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; margin-bottom: 8px;">
                    <span style="color: #f87171; font-weight: 800; font-size: 1.05rem; letter-spacing: 0.03em; display: flex; align-items: center; gap: 8px;">
                        🚨 OFFICIAL MISINFORMATION ALERT &nbsp;·&nbsp; AUTHORITY BIAS DEFENSE
                    </span>
                    <span style="background: rgba(239, 68, 68, 0.2); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.4); padding: 3px 12px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">
                        ⚠️ Public Panic Threat: {panic_lvl}
                    </span>
                </div>
                <div style="color: #f1f5f9; font-size: 0.95rem; line-height: 1.6; margin-bottom: 10px;">
                    <strong>Speaker Verification:</strong> <span style="color: #38bdf8;">{spk_auth} ({spk_name})</span> genuinely made this statement.<br>
                    <strong>Empirical Reality:</strong> <span style="color: #f87171; font-weight: 700;">{sub_acc}</span> -- {db_find}
                </div>
                <div style="background: rgba(15, 23, 42, 0.7); border-radius: 8px; padding: 10px 14px; border: 1px solid rgba(255, 255, 255, 0.08); font-size: 0.85rem; color: #cbd5e1;">
                    <span style="color: #fbbf24; font-weight: 700;">🛡️ Forensic Advisory:</span> {advisory}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif authority.get("statement_actually_made") and not authority.get("is_official_misinformation"):
        spk_name = authority.get("speaker_name_or_office", "Official Agency")
        st.markdown(
            f"""
            <div style="background: rgba(16, 185, 129, 0.08); border: 1px solid #10b981; border-radius: 12px; padding: 12px 18px; margin-bottom: 18px;">
                <span style="color: #34d399; font-weight: 700; font-size: 0.95rem;">
                    🏛️ Verified Official Communication ({spk_name}) -- Empirical records corroborate the statement.
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---------------------------------------------------------
    # OFFICIAL GOVERNMENT RESPONSE MATCHER CARD
    # ---------------------------------------------------------
    if gov_resp.get("has_official_response"):
        g_agency = gov_resp.get("agency_name", "Government Authority")
        g_type = gov_resp.get("response_type", "Official Debunk")
        g_verdict = gov_resp.get("official_verdict", "Refuted")
        g_stmt = gov_resp.get("statement_summary", "")
        g_ref = gov_resp.get("official_ref", "")

        if any(w in g_type.lower() or w in g_verdict.lower() for w in ["debunk", "fake", "refut", "fabricat", "false", "hoax"]):
            g_badge_cls = "badge-false"
            g_icon = "🛑"
        elif "confirm" in g_type.lower() or "authentic" in g_verdict.lower():
            g_badge_cls = "badge-true"
            g_icon = "✅"
        else:
            g_badge_cls = "badge-warning"
            g_icon = "ℹ️"

        st.markdown(
            f"""
            <div style="background: rgba(14, 165, 233, 0.08); border: 1.5px solid rgba(56, 189, 248, 0.35); border-radius: 14px; padding: 16px 20px; margin-bottom: 20px; box-shadow: 0 8px 25px rgba(14, 165, 233, 0.12);">
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 8px;">
                    <span style="color: #38bdf8; font-weight: 800; font-size: 1.0rem; letter-spacing: 0.03em; display: flex; align-items: center; gap: 8px;">
                        🏛️ OFFICIAL GOVERNMENT RESPONSE MATCHED &nbsp;·&nbsp; {g_agency}
                    </span>
                    <span class="badge {g_badge_cls}">{g_icon} {g_verdict}</span>
                </div>
                <div style="color: #f1f5f9; font-size: 0.92rem; line-height: 1.55;">
                    <strong>Official Agency Stance [{g_type}]:</strong> {g_stmt}
                </div>
                {f'<div style="margin-top: 6px; font-size: 0.8rem; color: #94a3b8;"><b>Bulletin / Registry Reference:</b> {g_ref}</div>' if g_ref else ''}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---------------------------------------------------------
    # EXECUTIVE SUMMARY CARDS (HERO METRICS - 5 PILLARS)
    # ---------------------------------------------------------
    st.markdown('<div id="tl-results-anchor"></div>', unsafe_allow_html=True)
    col_brief_title, col_actions = st.columns([1.4, 1.8])
    with col_brief_title:
        st.markdown("### 📊 Executive Forensic Briefing")
    with col_actions:
        col_act1, col_act2, col_act3 = st.columns(3)
        with col_act1:
            st.download_button(
                "📄 Dossier (PDF)",
                data=pdf_dossier_bytes,
                file_name=f"TruthLens_Exhibition_CaseStudy_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        with col_act2:
            st.markdown(
                '<a class="tl-jump-btn" href="#tl-debunk-card" data-tl-scroll-target="tl-debunk-card">'
                "💬 Debunk Card</a>",
                unsafe_allow_html=True,
            )
        with col_act3:
            _speech_summary = (
                f"TruthLens 6 Forensic Scores. "
                f"1, Factuality: {fact.get('verdict', 'Unknown')}, {fact.get('confidence', 0)} percent. "
                f"2, Influence: {psy.get('verdict', 'Unknown')}, {psy.get('confidence', 0)} percent. "
                f"3, Origin: {truth.get('distortion_mechanism', 'Analyzed')}. "
                f"4, Voice Forensics: {audio_forensics.get('verdict', 'No audio')}, {audio_forensics.get('confidence', 0)} percent. "
                f"5, Visual Forensics: {visual.get('verdict', 'No visual')}, {visual.get('confidence', 0)} percent. "
                f"6, Propagation: {timeline.get('velocity', 'Tracked')}."
            )
            _speech_json = json.dumps(_speech_summary)
            components.html(
                f"""
                <button id="tl-speak-btn" onclick="tlToggleSpeak()" style="
                    width: 100%; height: 39px; border-radius: 10px;
                    background: rgba(56, 189, 248, 0.12);
                    border: 1px solid rgba(56, 189, 248, 0.4);
                    color: #38bdf8; font-family: 'Plus Jakarta Sans', sans-serif;
                    font-size: 13px; font-weight: 700; cursor: pointer;
                    display: flex; align-items: center; justify-content: center; gap: 6px;">
                    🔊 Speak 6 Scores
                </button>
                <script>
                    const tlText = {_speech_json};
                    function tlToggleSpeak() {{
                        const btn = document.getElementById('tl-speak-btn');
                        if (!('speechSynthesis' in window)) {{
                            btn.innerText = '🔇 No TTS';
                            return;
                        }}
                        if (window.speechSynthesis.speaking) {{
                            window.speechSynthesis.cancel();
                            btn.innerText = '🔊 Speak 6 Scores';
                            return;
                        }}
                        const utter = new SpeechSynthesisUtterance(tlText);
                        utter.rate = 1.02;
                        utter.onend = () => {{ btn.innerText = '🔊 Speak 6 Scores'; }};
                        utter.onerror = () => {{ btn.innerText = '🔊 Speak 6 Scores'; }};
                        btn.innerText = '⏹️ Stop Audio';
                        window.speechSynthesis.speak(utter);
                    }}
                </script>
                """,
                height=44,
            )

    # ---------------------------------------------------------
    # EXECUTIVE SUMMARY TILES (DE-CONGESTED TWO-ROW 3x2 GRID)
    # ---------------------------------------------------------
    verdict = fact.get("verdict", "Unknown")
    if any(w in verdict.lower() for w in ["likely true", "mostly true"]):
        badge_cls = "badge-true"
        v_icon = "✅"
    elif any(w in verdict.lower() for w in ["false", "fabricated"]):
        badge_cls = "badge-false"
        v_icon = "❌"
    else:
        badge_cls = "badge-warning"
        v_icon = "⚠️"

    psy_verdict = psy.get("verdict", "Unknown")
    psy_badge = "badge-psyop" if "strong" in psy_verdict.lower() or "possible" in psy_verdict.lower() else "badge-true"

    has_aud = bool(final_audio_bytes and audio_forensics.get("has_audio", False))
    if not has_aud:
        aud_verdict = "No Audio"
        aud_badge = "badge-neutral"
        aud_icon = "⚪"
        aud_score_disp = "N/A"
        aud_prog = 0.0
    else:
        aud_verdict = audio_forensics.get("verdict", "Unknown")
        if audio_forensics.get("is_ai_voice_cloned") or "clone" in aud_verdict.lower() or "synthetic" in aud_verdict.lower():
            aud_badge = "badge-false"
            aud_icon = "🤖"
        elif audio_forensics.get("is_spliced_audio") or "splice" in aud_verdict.lower() or "manipulat" in aud_verdict.lower():
            aud_badge = "badge-warning"
            aud_icon = "✂️"
        elif "authentic" in aud_verdict.lower():
            aud_badge = "badge-true"
            aud_icon = "🎙️"
        else:
            aud_badge = "badge-warning"
            aud_icon = "🎧"
        aud_score_disp = f"{audio_forensics.get('confidence', 0)}%"
        aud_prog = min(max(int(audio_forensics.get("confidence", 0)), 0), 100) / 100

    has_vis = bool((final_img_bytes or final_video_bytes) and visual.get("has_image", False))
    if not has_vis:
        vis_verdict = "No Visual/Video"
        vis_badge = "badge-neutral"
        vis_icon = "⚪"
        vis_score_disp = "N/A"
        vis_prog = 0.0
    else:
        vis_verdict = visual.get("verdict", "Unknown")
        if any(w in vis_verdict.lower() for w in ["ai", "manipulated", "synthetic", "deepfake"]):
            vis_badge = "badge-false"
            vis_icon = "🤖"
        elif any(w in vis_verdict.lower() for w in ["recycled", "out-of-context"]):
            vis_badge = "badge-warning"
            vis_icon = "🔄"
        elif "authentic" in vis_verdict.lower():
            vis_badge = "badge-true"
            vis_icon = "🎬" if final_video_bytes else "📷"
        else:
            vis_badge = "badge-warning"
            vis_icon = "🔍"
        vis_score_disp = f"{visual.get('confidence', 0)}%"
        vis_prog = min(max(int(visual.get("confidence", 0)), 0), 100) / 100

    if authority.get("show_official_panic_alert"):
        orig_text = "Official Misinfo"
        orig_badge = "badge-false"
        orig_match = "Data Refuted"
        orig_icon = "🏛️"
    else:
        has_origin = bool(truth.get("distortion_mechanism"))
        orig_text = "Manipulated" if has_origin else "Organic"
        orig_badge = "badge-warning" if has_origin else "badge-true"
        orig_match = "Historical" if has_origin else "Direct"
        orig_icon = "🕵️"

    vir_vel = timeline.get("virality_velocity", "Standard")
    vir_stage = timeline.get("lifecycle_stage", "Tracked")

    # Row 1: Core Truth Dimensions (Fact, Psyop, Origin)
    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
    r1_col1, r1_col2, r1_col3 = st.columns(3)

    with r1_col1:
        st.markdown(
            f"""
            <div class="metric-tile tl-metric-bar" id="tl-bar-fact" data-tab-index="0" role="button" tabindex="0" title="Open the Factual Investigation tab">
                <div class="metric-header">
                    <span class="metric-kicker">01 // Factual Integrity</span>
                    <span class="metric-sub">Confidence: <b>{fact.get('confidence', 0)}%</b></span>
                </div>
                <div class="metric-value-row">
                    <span class="badge {badge_cls}">{v_icon} {verdict}</span>
                </div>
                <div class="metric-cta">Open Factual Investigation &#8599;</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(min(max(int(fact.get("confidence", 0)), 0), 100) / 100)

    with r1_col2:
        st.markdown(
            f"""
            <div class="metric-tile tl-metric-bar" id="tl-bar-influence" data-tab-index="4" role="button" tabindex="0" title="Open the Influence &amp; Psyop Analysis tab">
                <div class="metric-header">
                    <span class="metric-kicker">02 // Influence Threat</span>
                    <span class="metric-sub">Threat Index: <b>{psy.get('confidence', 0)}%</b></span>
                </div>
                <div class="metric-value-row">
                    <span class="badge {psy_badge}">🧠 {psy_verdict}</span>
                </div>
                <div class="metric-cta">Open Influence &amp; Psyop Analysis &#8599;</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(min(max(int(psy.get("confidence", 0)), 0), 100) / 100)

    with r1_col3:
        st.markdown(
            f"""
            <div class="metric-tile tl-metric-bar" id="tl-bar-origin" data-tab-index="5" role="button" tabindex="0" title="Open the Ground Truth &amp; Origin Tracing tab">
                <div class="metric-header">
                    <span class="metric-kicker">03 // Ground Truth Origin</span>
                    <span class="metric-sub">Pattern: <b>{orig_match}</b></span>
                </div>
                <div class="metric-value-row">
                    <span class="badge {orig_badge}">{orig_icon} {orig_text}</span>
                </div>
                <div class="metric-cta">Open Ground Truth &amp; Origin &#8599;</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(1.0 if not has_origin else 0.4)

    # Row 2: Multimodal & Propagation Vectors (Voice, Visual, Virality)
    st.markdown("<div style='margin-top: 0.25rem;'></div>", unsafe_allow_html=True)
    r2_col1, r2_col2, r2_col3 = st.columns(3)

    with r2_col1:
        st.markdown(
            f"""
            <div class="metric-tile tl-metric-bar" id="tl-bar-voice" data-tab-index="1" role="button" tabindex="0" title="Open the Voice &amp; Audio Auditor tab">
                <div class="metric-header">
                    <span class="metric-kicker">04 // Voice Note Auditor</span>
                    <span class="metric-sub">Acoustic Score: <b>{aud_score_disp}</b></span>
                </div>
                <div class="metric-value-row">
                    <span class="badge {aud_badge}">{aud_icon} {aud_verdict}</span>
                </div>
                <div class="metric-cta">Open Voice &amp; Audio Auditor &#8599;</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(aud_prog)

    with r2_col2:
        st.markdown(
            f"""
            <div class="metric-tile tl-metric-bar" id="tl-bar-visual" data-tab-index="3" role="button" tabindex="0" title="Open the Visual Forensics &amp; Deepfakes tab">
                <div class="metric-header">
                    <span class="metric-kicker">05 // Visual & Video Forensics</span>
                    <span class="metric-sub">Media Score: <b>{vis_score_disp}</b></span>
                </div>
                <div class="metric-value-row">
                    <span class="badge {vis_badge}">{vis_icon} {vis_verdict}</span>
                </div>
                <div class="metric-cta">Open Visual Forensics &#8599;</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(vis_prog)

    with r2_col3:
        st.markdown(
            f"""
            <div class="metric-tile tl-metric-bar" id="tl-bar-velocity" data-tab-index="2" role="button" tabindex="0" title="Open the Propagation Timeline tab">
                <div class="metric-header">
                    <span class="metric-kicker">06 // Propagation Velocity</span>
                    <span class="metric-sub">Lifecycle: <b>{vir_stage}</b></span>
                </div>
                <div class="metric-value-row">
                    <span class="badge badge-psyop">⚡ {vir_vel}</span>
                </div>
                <div class="metric-cta">Open Propagation Timeline &#8599;</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(0.85 if "rapid" in vir_vel.lower() else (0.5 if "burst" in vir_vel.lower() else 0.3))

    # ---------------------------------------------------------
    # TABBED DETAILED BREAKDOWN
    # ---------------------------------------------------------
    st.markdown("<br>", unsafe_allow_html=True)
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "🔍 Factual Investigation",
        "🎙️ Voice & Audio Auditor",
        "🕸️ Propagation Timeline",
        "📸 Visual Forensics & Deepfakes",
        "🧠 Influence & Psyop Analysis",
        "🕵️ Ground Truth & Origin Tracing",
        "🔗 Verified Sources & Export"
    ])

    with tab1:
        # Failsafe Notice: Epistemic & Neural Knowledge Boundary Advisory
        if not used_search:
            st.markdown(
                """
                <div style="background: rgba(245, 158, 11, 0.08); border: 1.5px solid rgba(245, 158, 11, 0.35); border-radius: 12px; padding: 12px 16px; margin-bottom: 16px;">
                    <span style="color: #fbbf24; font-weight: 700; font-size: 0.88rem; display: flex; align-items: center; gap: 7px;">
                        ⚠️ FAILSAFE NOTICE: INTERNAL NEURAL KNOWLEDGE AUDIT
                    </span>
                    <div style="color: #cbd5e1; font-size: 0.82rem; margin-top: 5px; line-height: 1.5;">
                        This assessment is generated strictly from <b>Gemini's internal pretrained neural knowledge base</b> (live search was bypassed or offline). 
                        Because state-sponsored disinformation or covert censorship can influence public records, and neural models may have cut-off blindspots or hallucinations, 
                        this result should be treated as an investigative lead and cross-referenced with empirical archives.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div style="background: rgba(56, 189, 248, 0.06); border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 10px; padding: 10px 14px; margin-bottom: 16px;">
                    <span style="color: #38bdf8; font-weight: 600; font-size: 0.82rem;">
                        🛡️ Multi-Registry Audit: Corroborated with live web registries. Note: Highly complex geopolitical claims carry epistemic uncertainty and require independent physical verification.
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("#### 📋 Investigation Summary")
        st.info(fact.get("summary", "No summary provided."))

        if authority.get("statement_actually_made"):
            st.markdown("#### 🏛️ Authority vs. Empirical Ground-Truth Audit")
            col_a1, col_a2 = st.columns(2)
            with col_a1:
                st.markdown(
                    f"""
                    <div style="background: rgba(56, 189, 248, 0.08); border-left: 4px solid #38bdf8; padding: 12px 14px; border-radius: 0 10px 10px 0; margin-bottom: 12px;">
                        <span style="font-size: 0.8rem; font-weight: 700; color: #38bdf8; text-transform: uppercase;">Speaker Attribution Check</span>
                        <div style="font-size: 0.95rem; color: #f1f5f9; margin-top: 4px;"><strong>Official Source:</strong> {authority.get('speaker_name_or_office', 'Official')}</div>
                        <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 2px;"><strong>Attribution Status:</strong> <span style="color: #38bdf8; font-weight: 700;">{authority.get('speaker_authenticity', 'Authentic')}</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_a2:
                is_off_mis = authority.get("is_official_misinformation", False)
                stat_col = "#ef4444" if is_off_mis else "#10b981"
                st.markdown(
                    f"""
                    <div style="background: rgba({'239, 68, 68' if is_off_mis else '16, 185, 129'}, 0.08); border-left: 4px solid {stat_col}; padding: 12px 14px; border-radius: 0 10px 10px 0; margin-bottom: 12px;">
                        <span style="font-size: 0.8rem; font-weight: 700; color: {stat_col}; text-transform: uppercase;">Empirical Database Verification</span>
                        <div style="font-size: 0.95rem; color: #f1f5f9; margin-top: 4px;"><strong>Data Alignment:</strong> <span style="color: {stat_col}; font-weight: 700;">{authority.get('substantive_accuracy', 'Verified')}</span></div>
                        <div style="font-size: 0.85rem; color: #cbd5e1; margin-top: 2px;">{authority.get('verified_database_findings', '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("#### ⚖️ Key Supporting & Contradictory Reasons")
        for reason in fact.get("reasons", []):
            st.markdown(f"- {reason}")

        st.markdown("#### 🔬 Claims Audited")
        for item in fact.get("claims_checked", []):
            with st.expander(f"📌 Claim: {item.get('claim', 'Claim detail')}"):
                st.write(f"**Assessment:** {item.get('assessment', '')}")
                col_ev1, col_ev2 = st.columns(2)
                with col_ev1:
                    st.markdown(f"**Supporting Evidence:**\n\n{item.get('supporting_evidence', 'None')}")
                with col_ev2:
                    st.markdown(f"**Contradictory Evidence:**\n\n{item.get('contradictory_evidence', 'None')}")
                st.caption(f"Source Quality Rating: {item.get('source_quality', 'Unspecified')}")

        if fact.get("uncertainty"):
            st.markdown(f"**Uncertainty / Missing Data:** `{fact.get('uncertainty')}`")

        st.markdown("#### 🏛️ Official Government Response & Press Releases")
        if gov_resp.get("has_official_response"):
            col_gr1, col_gr2 = st.columns([1.2, 1.8])
            with col_gr1:
                st.markdown(
                    f"""
                    <div style="background: rgba(14, 165, 233, 0.08); border-left: 4px solid #0ea5e9; padding: 12px 14px; border-radius: 0 10px 10px 0;">
                        <span style="font-size: 0.8rem; font-weight: 700; color: #38bdf8; text-transform: uppercase;">Official Responding Agency</span>
                        <div style="font-size: 0.95rem; color: #f1f5f9; margin-top: 4px;"><strong>Agency:</strong> {gov_resp.get('agency_name', 'Government Authority')}</div>
                        <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 2px;"><strong>Response Action:</strong> {gov_resp.get('response_type', 'Official Communiqué')}</div>
                        <div style="font-size: 0.85rem; color: #38bdf8; font-weight: 700; margin-top: 2px;">Verdict: {gov_resp.get('official_verdict', 'Clarification')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_gr2:
                st.markdown(
                    f"""
                    <div style="background: rgba(15, 23, 42, 0.55); border: 1px solid rgba(255,255,255,0.08); padding: 12px 14px; border-radius: 10px;">
                        <span style="font-size: 0.8rem; font-weight: 700; color: #94a3b8; text-transform: uppercase;">Agency Statement Excerpt</span>
                        <div style="font-size: 0.9rem; color: #e2e8f0; margin-top: 4px;">{gov_resp.get('statement_summary', '')}</div>
                        {f'<div style="font-size: 0.8rem; color: #38bdf8; margin-top: 6px;"><b>Reference / Bulletin:</b> {gov_resp.get("official_ref")}</div>' if gov_resp.get('official_ref') else ''}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("⚪ **No Official Government Response Detected:** No dedicated press release, bulletin, or debunk from agencies like PIB, FEMA, or line ministries was matched in public registries for this submission.")

    with tab2:
        st.markdown("#### 🎙️ Viral Voice Note & Acoustic Forensics Inspector")
        if final_audio_bytes:
            col_aud_p1, col_aud_p2 = st.columns([1, 1.4])
            with col_aud_p1:
                st.audio(final_audio_bytes, format=final_audio_mime or "audio/wav")
                st.caption(f"Audio payload format: `{final_audio_mime}`")

                st.markdown("##### 🔊 Verbatim Speech Transcript:")
                tr = audio_forensics.get("transcript", "").strip()
                if tr:
                    st.markdown(
                        f"""
                        <div style="background: rgba(15, 23, 42, 0.65); border: 1.5px solid rgba(56, 189, 248, 0.3); border-radius: 10px; padding: 12px 16px; font-style: italic; color: #f1f5f9; font-size: 0.95rem; line-height: 1.5;">
                            "{tr}"
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.info("No spoken dialogue recognized or audio consists of non-verbal noise.")

            with col_aud_p2:
                st.markdown(f"**Acoustic Verdict:** `{audio_forensics.get('verdict', 'Unknown')}`")
                st.info(audio_forensics.get("forensic_summary", "No acoustic forensic summary available."))

                st.markdown("##### 🧬 Speech Forensic Indicators:")
                c_a1, c_a2, c_a3 = st.columns(3)
                with c_a1:
                    is_clone = audio_forensics.get("is_ai_voice_cloned", False)
                    st.markdown(f"**AI Voice Clone:** {'🚨 YES' if is_clone else '✅ NO'}")
                with c_a2:
                    is_splice = audio_forensics.get("is_spliced_audio", False)
                    st.markdown(f"**Spliced / Edited:** {'⚠️ YES' if is_splice else '✅ NO'}")
                with c_a3:
                    is_misattr = audio_forensics.get("is_misattributed_audio", False)
                    st.markdown(f"**Misattributed:** {'🔄 YES' if is_misattr else '✅ NO'}")

                st.markdown("---")
                st.markdown("##### 🎧 Detected Acoustic Tampering & Vocoder Markers:")
                markers = audio_forensics.get("acoustic_markers_detected", [])
                if markers:
                    for m in markers:
                        st.markdown(f"- ⚠️ {m}")
                else:
                    st.markdown("- *No neural vocoder distortions, robotic cadence, or splice seams detected.*")
        else:
            st.info("💡 **No audio file or live microphone recording was provided for this run.** Use the 'Viral Voice Note & Audio Auditor' tab above to drop an audio file or record from your microphone.")

    with tab3:
        st.markdown("#### 🕸️ Interactive Narrative Propagation Network")
        st.caption("Physics-based force-directed simulation tracing how the narrative jumped across digital vectors. Click and drag nodes to interact with the propagation physics in real-time.")

        col_tmeta1, col_tmeta2 = st.columns(2)
        with col_tmeta1:
            st.markdown(f"**Propagation Velocity:** `{timeline.get('virality_velocity', 'Standard')}`")
        with col_tmeta2:
            st.markdown(f"**Lifecycle Status:** `{timeline.get('lifecycle_stage', 'Active')}`")

        nodes = timeline.get("timeline_nodes", [])
        g_agency_name = gov_resp.get("agency_name", "PIB Fact Check") if gov_resp else "PIB Fact Check"

        # Interactive 2D Network Simulation Web (PyVis / vis-network HTML5)
        graph_html = render_propagation_network_graph(
            timeline_nodes=nodes,
            virality_velocity=timeline.get("virality_velocity", "Standard"),
            lifecycle_stage=timeline.get("lifecycle_stage", "Active"),
            gov_agency=g_agency_name,
        )
        components.html(graph_html, height=540, scrolling=False)

        st.markdown("#### 📜 Chronological Vector Trajectory Stepper")
        if nodes:
            for n in nodes:
                p_name = n.get("phase", "Phase")
                p_plat = n.get("platform_or_source", "Unknown Platform")
                p_time = n.get("estimated_timeframe", "Undetermined")
                p_desc = n.get("event_description", "")
                p_tact = n.get("tactic_or_mutation", "")

                st.markdown(
                    f"""
                    <div class="timeline-card">
                        <div class="timeline-dot"></div>
                        <div class="timeline-phase">{p_name} &nbsp;·&nbsp; <span style="color: #94a3b8; font-weight: 500;">{p_time}</span></div>
                        <div class="timeline-platform">📍 Vector: {p_plat}</div>
                        <div class="timeline-body">
                            <p style="margin: 0; color: #f1f5f9; font-size: 0.95rem;">{p_desc}</p>
                            {f'<p style="margin: 8px 0 0 0; color: #38bdf8; font-size: 0.85rem;"><b>🧬 Mutation / Tactic:</b> {p_tact}</p>' if p_tact else ''}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No chronological propagation nodes could be reconstructed for this submission.")

    with tab4:
        st.markdown("#### 🔬 Visual & Video Deepfake Forensic Audit")
        has_vis_asset = bool(final_img_bytes or final_video_bytes)
        if has_vis_asset:
            col_vimg, col_vdetails = st.columns([1, 1.4])
            with col_vimg:
                if final_video_bytes:
                    st.video(final_video_bytes, format=final_video_mime or "video/mp4")
                    st.caption("🎬 Analyzed Video Asset Stream")
                elif final_img_bytes:
                    st.image(final_img_bytes, caption="Analyzed Visual Asset", use_container_width=True)

            with col_vdetails:
                st.markdown(f"**Visual Verdict:** `{visual.get('verdict', 'Unknown')}`")
                st.info(visual.get("forensic_summary", "No visual forensic summary available."))

                st.markdown("##### 🧬 Forensic Indicator Flags:")
                c_f1, c_f2, c_f3 = st.columns(3)
                with c_f1:
                    is_ai = visual.get("is_ai_generated", False)
                    st.markdown(f"**AI Generated / Deepfake:** {'🚨 YES' if is_ai else '✅ NO'}")
                with c_f2:
                    is_manip = visual.get("is_digitally_manipulated", False)
                    st.markdown(f"**Manipulated / Edited:** {'⚠️ YES' if is_manip else '✅ NO'}")
                with c_f3:
                    is_recyc = visual.get("is_recycled_context", False)
                    st.markdown(f"**Recycled Context:** {'🔄 YES' if is_recyc else '✅ NO'}")

                st.markdown("---")
                st.markdown("##### 🔍 Detected Visual / Video Artifacts:")
                artifacts = visual.get("artifacts_detected", [])
                if artifacts:
                    for art in artifacts:
                        st.markdown(f"- ⚠️ {art}")
                else:
                    st.markdown("- *No anomalous pixel tampering, lip-sync mismatch, or generative artifacts detected.*")

                st.markdown("##### 📌 Contextual Match Assessment:")
                st.write(visual.get("context_match_assessment", "N/A"))
        else:
            st.info("💡 **No image or video was submitted for this run.** Upload an image, video, or scrape a URL with a lead image to activate visual deepfake detection.")

    with tab5:
        st.markdown("#### 🎯 Observable Psychological Manipulation Tactics")
        st.write(psy.get("summary", ""))

        st.markdown("#### 🚨 Indicator Breakdown")
        for reason in psy.get("reasons", []):
            st.markdown(f"- ⚠️ {reason}")

        st.markdown("#### 🔐 Verification Criteria for State/Organized Coordination")
        for item in psy.get("what_would_confirm_it", []):
            st.markdown(f"- 🔍 {item}")

        if psy.get("caution"):
            st.warning(f"**Forensic Caution:** {psy.get('caution')}")

    with tab6:
        st.markdown("#### 📰 The Real Story (Ground Truth)")
        st.markdown(
            f"""
            <div style="background: rgba(30, 41, 59, 0.5); padding: 18px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.08); margin-bottom: 15px;">
            {truth.get("real_story", "No independent origin identified. The report is either accurate or complete fiction without verifiable basis.")}
            </div>
            """,
            unsafe_allow_html=True
        )

        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("#### 🧬 Distortion & Fabrication Mechanism")
            st.info(truth.get("distortion_mechanism", "None identified."))
        with col_m2:
            st.markdown("#### 📍 Original Context & Timeline")
            st.markdown(f"**Root Source:** {truth.get('original_context', 'Undetermined')}")

        discrepancies = truth.get("key_discrepancies", [])
        if discrepancies:
            st.markdown("#### ⚖️ Side-by-Side: Claim vs. Reality")
            for idx, disc in enumerate(discrepancies, 1):
                st.markdown(f"**Discrepancy #{idx}**")
                col_c, col_r = st.columns(2)
                with col_c:
                    st.markdown(
                        f"""
                        <div class="claim-card">
                            <strong style="color: #f87171;">❌ CLAIMED IN REPORT</strong><br>
                            <span style="font-size: 0.95rem;">{disc.get('claimed', '')}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with col_r:
                    st.markdown(
                        f"""
                        <div class="reality-card">
                            <strong style="color: #34d399;">✅ ACTUAL REALITY</strong><br>
                            <span style="font-size: 0.95rem;">{disc.get('reality', '')}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with tab7:
        st.markdown("#### 🔗 Grounded Primary & Journalistic Sources")
        if used_search and sources:
            for s in sources:
                st.markdown(f"- 🌐 [{s['title']}]({s['url']})")
        elif not used_search:
            st.info("Live search was bypassed. Sourced from internal training knowledge.")
        else:
            st.info("No specific links were cited in metadata.")

        st.markdown("---")
        st.markdown("#### 📥 Official Exhibition Dossier, Debunk Card & Data Export")
        col_exp1, col_exp2, col_exp3 = st.columns(3)

        with col_exp1:
            st.download_button(
                "📄 Download Exhibition Case Study Dossier (PDF)",
                data=pdf_dossier_bytes,
                file_name=f"TruthLens_Exhibition_CaseStudy_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        with col_exp2:
            st.download_button(
                "💬 Download WhatsApp Debunk Card (.txt)",
                data=debunk_message_text,
                file_name="TruthLens_WhatsApp_Debunk.txt",
                mime="text/plain",
                use_container_width=True,
            )

        with col_exp3:
            export_data = {
                "case_id": f"TL-EXHIBIT-{hashlib.md5((doc_headline + report_text).encode('utf-8')).hexdigest()[:8].upper()}",
                "timestamp": datetime.now().isoformat(),
                "model_used": actual_model,
                "grounded_search": used_search,
                "fact_check": fact,
                "influence_analysis": psy,
                "ground_truth": truth,
                "visual_forensics": visual,
                "audio_forensics": audio_forensics,
                "propagation_timeline": timeline,
                "authority_audit": authority,
                "government_response_matcher": gov_resp,
                "debunk_counter_message": debunk_message_text,
                "sources": sources,
            }
            st.download_button(
                "💾 Export Raw Audit Data (JSON)",
                data=json.dumps(export_data, indent=2, ensure_ascii=False),
                file_name="truthlens_forensic_report.json",
                mime="application/json",
                use_container_width=True,
            )

    # ---------------------------------------------------------
    # 1-CLICK WHATSAPP DEBUNK CARD (kept at the end of the report)
    # ---------------------------------------------------------
    st.markdown("---")
    st.markdown('<div id="tl-debunk-card"></div>', unsafe_allow_html=True)
    st.markdown("#### 💬 1-Click WhatsApp & Social Media Debunk Counter-Message")
    st.caption("A polite, formal, yet simple reply card pre-formatted with bold tags for WhatsApp & social media group chats. Use the copy icon in the upper right of the box to instantly copy and paste:")
    st.code(debunk_message_text, language="markdown")
    col_db_share1, col_db_share2 = st.columns([1.5, 1])
    with col_db_share1:
        st.caption("💡 *Tip: Sending a respectful, evidence-backed debunk is the most effective way to halt viral misinfo without causing hostility in family/community groups.*")
    with col_db_share2:
        st.download_button(
            "📥 Save Counter-Message as Text File",
            data=debunk_message_text,
            file_name="TruthLens_WhatsApp_Debunk.txt",
            mime="text/plain",
            use_container_width=True,
        )

    # Wire metric bars -> detail tabs, the jump button, and the post-analysis auto-scroll.
    inject_results_bridge(auto_scroll=analyze_clicked)