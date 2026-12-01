import uuid
import math
import html
import io
import re
import threading
import unicodedata
from datetime import date, datetime, timedelta
from urllib.parse import quote

import pandas as pd
import requests
import speech_recognition as sr
import streamlit as st
from gtts import gTTS


st.set_page_config(
    page_title="TAXIYA · Mobilité au Maroc",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="collapsed",
)
DRIVER_DARK_CSS = """
[data-testid="stAppViewContainer"], [data-testid="stHeader"], .stApp { background:#0b0b0b !important; color:#fff !important; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color:#fff !important; }
.hero p, .eyebrow, .fine, .metric-label, .metric-note, .stop small { color:#bdbdbd !important; }
.card, .receipt, [data-testid="stVerticalBlockBorderWrapper"] > div { background:#191919 !important; color:#fff !important; border-color:#333 !important; }
input, textarea, [data-baseweb="input"] > div, [data-baseweb="select"] > div,
[data-baseweb="popover"], [data-baseweb="menu"] { background:#191919 !important; color:#fff !important; border-color:#444 !important; }
[data-baseweb="select"] *, [data-baseweb="menu"] *, [role="option"] { color:#fff !important; }
[data-testid="stAlert"] { background:#191919 !important; color:#fff !important; border-color:#444 !important; }
div.stButton > button, [data-testid="stFormSubmitButton"] button { min-height:3.5rem !important; font-size:1rem !important; font-weight:750 !important; border-radius:12px !important; border:1px solid #fff !important; background:#fff !important; color:#111 !important; -webkit-text-fill-color:#111 !important; }
div.stButton > button *, [data-testid="stFormSubmitButton"] button * { color:#111 !important; -webkit-text-fill-color:#111 !important; }
[data-testid="stToggle"] label { color:#fff !important; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#fff !important; border-bottom-color:#fff !important; }
hr { border-color:#333 !important; }
"""
DRIVER_LIGHT_CSS = """
[data-testid="stAppViewContainer"], [data-testid="stHeader"], .stApp { background:#f4f4f4 !important; color:#111 !important; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"], label, label * { color:#111 !important; }
.hero p, .eyebrow, .fine, .metric-label, .metric-note, .stop small { color:#666 !important; }
.card, .receipt, [data-testid="stVerticalBlockBorderWrapper"] > div { background:#fff !important; color:#111 !important; border-color:#ddd !important; }
input, textarea, [data-baseweb="input"] > div, [data-baseweb="select"] > div, [data-baseweb="popover"], [data-baseweb="menu"] { background:#fff !important; color:#111 !important; border-color:#ccc !important; }
[data-baseweb="select"] *, [data-baseweb="menu"] *, [role="option"] { color:#111 !important; }
[data-testid="stAlert"] { background:#fff !important; color:#111 !important; border-color:#ddd !important; }
div.stButton > button, [data-testid="stFormSubmitButton"] button { min-height:3.4rem !important; border-radius:12px !important; border:1px solid #111 !important; background:#111 !important; color:#fff !important; -webkit-text-fill-color:#fff !important; }
div.stButton > button *, [data-testid="stFormSubmitButton"] button * { color:#fff !important; -webkit-text-fill-color:#fff !important; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#111 !important; border-bottom-color:#111 !important; }
hr { border-color:#ddd !important; }
"""

st.markdown(
    """
    <style>
    :root { --ink:#20251d; --muted:#62695d; --line:#e2e6dd; --accent:#c8ee60; --accent-strong:#a9d83c; --surface:#fff; --canvas:#f5f7f1; }
    html, body, [class*="css"] { font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; color:var(--ink); }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarContent"] { background:var(--canvas) !important; color:var(--ink) !important; }
    [data-testid="stSidebar"] { border-right:1px solid var(--line); }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:var(--ink); }
    [data-testid="stAppViewContainer"] .main .block-container { max-width:1240px; padding:1.2rem 2rem 4rem; }
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, label, label * { color:var(--ink) !important; opacity:1 !important; font-weight:600; }
    [data-baseweb="select"] > div, [data-baseweb="popover"], [data-baseweb="menu"] { background:var(--surface) !important; color:var(--ink) !important; border-color:var(--line) !important; }
    [data-baseweb="select"] *, [data-baseweb="menu"] *, [role="option"] { color:var(--ink) !important; }
    input, textarea, [data-baseweb="input"] > div { background:var(--surface) !important; color:var(--ink) !important; border-color:var(--line) !important; border-radius:12px !important; }
    input:focus, textarea:focus, [data-baseweb="input"] > div:focus-within { border-color:var(--accent-strong) !important; box-shadow:0 0 0 3px #c8ee6038 !important; }
    [data-testid="stRadio"] label, [data-testid="stCheckbox"] label, [data-testid="stToggle"] label { color:var(--ink) !important; }
    h1,h2,h3 { font-family:inherit !important; letter-spacing:-.035em; color:var(--ink) !important; }
    h1 { font-size:2.35rem !important; font-weight:780 !important; }
    h2 { font-weight:740 !important; }
    .eyebrow { color:var(--muted); text-transform:uppercase; font-size:.72rem; letter-spacing:.13em; font-weight:800; }
    .hero { padding:1.15rem 0 1.15rem; }
    .hero h1 { margin:.3rem 0 .35rem; }
    .hero p { color:var(--muted); font-size:1.02rem; max-width:740px; }
    .card { background:var(--surface); border:1px solid var(--line); border-radius:20px; padding:1.2rem 1.35rem; box-shadow:0 5px 18px #1a291008; }
    .card-title { font-family:inherit; font-weight:750; font-size:1.12rem; margin-bottom:.8rem; }
    .metric-label { color:var(--muted); font-size:.9rem; margin-bottom:.2rem; }
    .metric-value { font-family:inherit; font-weight:800; font-size:1.8rem; }
    .metric-note { color:var(--muted); font-size:.9rem; margin-top:.15rem; }
    .fare { font-family:inherit; font-size:2.25rem; font-weight:820; letter-spacing:-.04em; }
    .pill { display:inline-block; background:#f0f7dc; color:#35451a; border:1px solid #deedb8; border-radius:99px; padding:.32rem .7rem; font-size:.8rem; font-weight:750; }
    .stop { border-left:2px solid var(--accent-strong); padding:0 0 .9rem 1rem; margin-left:.4rem; position:relative; }
    .stop:before { content:''; position:absolute; width:10px;height:10px;left:-6px;top:4px;border-radius:50%;background:var(--accent-strong); }
    .stop small { color:var(--muted); }
    .receipt { background:var(--surface); border:1px dashed #aab29f; border-radius:18px; padding:1.2rem; }
    div.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] button { background:var(--accent) !important; color:#20251d !important; -webkit-text-fill-color:#20251d !important; border:1px solid var(--accent) !important; }
    div.stButton > button[kind="primary"] *, [data-testid="stFormSubmitButton"] button * { color:#20251d !important; -webkit-text-fill-color:#20251d !important; }
    div.stButton > button, [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a { min-height:3.15rem; border:1px solid var(--line); border-radius:13px; color:var(--ink); font-weight:700; transition:transform .15s ease, box-shadow .15s ease; }
    div.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover, [data-testid="stLinkButton"] a:hover { transform:translateY(-1px); box-shadow:0 6px 16px #1a29101a; border-color:var(--accent-strong); }
    [data-testid="stTabs"] [role="tablist"] { gap:.35rem; border-bottom:1px solid var(--line); }
    [data-testid="stTabs"] button { padding:.75rem 1rem; color:var(--muted); font-weight:700; }
    [data-testid="stTabs"] button[aria-selected="true"] { color:var(--ink) !important; border-bottom:3px solid var(--accent-strong) !important; }
    [data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:.8rem 1rem; box-shadow:0 4px 14px #1a291008; }
    [data-testid="stMetricValue"] { color:var(--ink); font-weight:800; }
    [data-testid="stAlert"] { border:1px solid var(--line); border-radius:14px; }
    [data-testid="stVerticalBlockBorderWrapper"] > div { background:var(--surface); border-color:var(--line) !important; border-radius:18px !important; }
    hr { border-color:var(--line); }
    .taxiya-brand { display:flex; align-items:center; gap:.65rem; font-size:1.22rem; font-weight:850; letter-spacing:-.04em; color:var(--ink); }
    .taxiya-brand-mark { display:inline-grid; place-items:center; width:2.35rem; height:2.35rem; border-radius:12px; background:var(--accent); font-size:1.3rem; }
    .top-role { display:inline-flex; align-items:center; border:1px solid var(--line); background:var(--surface); border-radius:99px; padding:.45rem .85rem; font-weight:750; }
.driver-status { display:flex; align-items:center; gap:.8rem; padding:.85rem 1rem; border-radius:16px; border:1px solid #cce8a5; background:#f1f9e6; color:#273718; }
.driver-status-dot { width:.8rem; height:.8rem; flex:0 0 auto; border-radius:50%; background:#49a84a; box-shadow:0 0 0 5px #49a84a20; }
.driver-status small { display:block; margin-top:.1rem; color:#5b6651; }
.driver-status.is-offline { background:#fff1ee; border-color:#f0c6bd; color:#612d24; }
.driver-status.is-offline .driver-status-dot { background:#d45445; box-shadow:0 0 0 5px #d4544520; }
.driver-status.is-offline small { color:#77524b; }
.dashboard-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(145px,1fr)); gap:.7rem; margin:.6rem 0 .9rem; }
.dashboard-kpi { min-width:0; background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:.8rem .9rem; box-shadow:0 4px 14px #1a291008; }
.dashboard-kpi span { display:block; color:var(--muted); font-size:.76rem; font-weight:650; line-height:1.25; }
.dashboard-kpi strong { display:block; margin-top:.3rem; color:var(--ink); font-size:1.25rem; font-weight:820; overflow-wrap:anywhere; }
    @media (max-width: 768px) {
        [data-testid="stAppViewContainer"] .main .block-container { padding:1rem .85rem 5rem; max-width:100%; }
        [data-testid="stHorizontalBlock"] { flex-wrap:wrap; gap:.65rem; }
        [data-testid="stHorizontalBlock"] > [data-testid="column"] { min-width:min(100%, 260px) !important; flex:1 1 100% !important; }
        [data-testid="stHorizontalBlock"]:has(#traveller-map-panel) > [data-testid="column"]:first-child { order:2; }
        [data-testid="stHorizontalBlock"]:has(#traveller-map-panel) > [data-testid="column"]:last-child { order:1; }
        h1 { font-size:1.8rem !important; line-height:1.15 !important; }
        h2 { font-size:1.45rem !important; }
        h3 { font-size:1.2rem !important; }
        div.stButton > button, [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a { min-height:3.45rem; width:100%; font-size:1rem; }
        [data-testid="stAudioInput"] { width:100%; min-height:4rem; }
        [data-testid="stMetric"] { padding:.7rem .4rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Style TAXIYA: contraste noir/blanc, grille propre et actions de réservation visibles.
st.markdown(
    """
    <style>
    :root { --ink:#f7f7f7; --muted:#b9b9b9; --line:#353535; --accent:#ffffff; --accent-strong:#ffffff; --surface:#171717; --canvas:#080808; }
    html, body, [class*="css"] { color:#f7f7f7 !important; font-family:Inter,Arial,sans-serif !important; }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarContent"] { background:#080808 !important; color:#f7f7f7 !important; }
    [data-testid="stAppViewContainer"] .main .block-container { max-width:1380px !important; padding:1rem 1.5rem 3rem !important; }
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, label, label * { color:#f7f7f7 !important; opacity:1 !important; font-weight:650 !important; }
    [data-baseweb="select"] > div, [data-baseweb="popover"], [data-baseweb="menu"], [data-baseweb="input"] > div { background:#171717 !important; color:#f7f7f7 !important; border-color:#414141 !important; border-radius:12px !important; }
    [data-baseweb="select"] *, [data-baseweb="menu"] *, [role="option"], input, textarea { color:#f7f7f7 !important; }
    input, textarea { background:#171717 !important; border-radius:12px !important; }
    h1,h2,h3 { color:#f7f7f7 !important; font-family:Inter,Arial,sans-serif !important; letter-spacing:-.04em !important; }
    h1 { font-weight:800 !important; font-size:2.25rem !important; }
    h2,h3 { font-weight:760 !important; }
    .hero { padding:.5rem 0 .8rem !important; }
    .hero p { color:#b9b9b9 !important; font-size:.96rem !important; }
    .card { background:#171717 !important; border:1px solid #303030 !important; border-radius:18px !important; box-shadow:0 5px 20px #00000024 !important; }
    .receipt { background:#171717 !important; border:1px dashed #707070 !important; border-radius:16px !important; }
    .fare-card { background:#fff !important; color:#111 !important; border:0 !important; border-radius:20px !important; padding:1.25rem !important; box-shadow:0 8px 24px #0005 !important; }
    .fare-card .metric-label, .fare-card .fine, .fare-card .fare { color:#111 !important; }
    .fare-card .metric-label, .fare-card .fine { opacity:.72; }
    .fare-card .fare { font-size:2.65rem !important; font-weight:850 !important; }
    .pill { background:#292929 !important; color:#fff !important; border:1px solid #444 !important; border-radius:99px !important; font-weight:750 !important; }
    div.stButton > button, [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a { border-radius:12px !important; min-height:3.2rem !important; border:1px solid #555 !important; background:#171717 !important; color:#fff !important; -webkit-text-fill-color:#fff !important; font-weight:750 !important; box-shadow:none !important; }
    div.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a[kind="primary"] { background:#fff !important; color:#111 !important; -webkit-text-fill-color:#111 !important; border-color:#fff !important; }
    div.stButton > button[kind="primary"] *, [data-testid="stFormSubmitButton"] button * { color:#111 !important; -webkit-text-fill-color:#111 !important; }
    div.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover { background:#ddd !important; color:#111 !important; border-color:#ddd !important; }
    [data-testid="stTabs"] [role="tablist"] { gap:.25rem; border-bottom:1px solid #ddd; }
    [data-testid="stTabs"] button { color:#aaa !important; font-weight:700 !important; }
    [data-testid="stTabs"] button[aria-selected="true"] { color:#fff !important; border-bottom:3px solid #fff !important; }
    [data-testid="stMetric"], .dashboard-kpi { background:#171717 !important; border:1px solid #303030 !important; border-radius:15px !important; box-shadow:none !important; }
    .dashboard-kpi span { color:#aaa !important; }
    .dashboard-kpi strong { color:#fff !important; }
    [data-testid="stVerticalBlockBorderWrapper"] > div { background:#141414 !important; border-color:#303030 !important; border-radius:16px !important; }
    [data-testid="stExpander"] { background:#141414 !important; border:1px solid #303030 !important; border-radius:14px !important; }
    [data-testid="stAlert"] { background:#171717 !important; border-radius:12px !important; border:1px solid #444 !important; color:#fff !important; }
    .taxiya-brand { color:#fff !important; font-weight:850 !important; }
    .taxiya-brand-mark { background:#fff !important; color:#111 !important; border-radius:10px !important; }
    .top-role { background:#fff !important; color:#111 !important; border:0 !important; border-radius:99px !important; }
    .driver-status { border-radius:14px !important; box-shadow:none !important; }
    .dashboard-grid { grid-template-columns:repeat(auto-fit,minmax(150px,1fr)) !important; }
    @media (max-width:768px) {
        [data-testid="stAppViewContainer"] .main .block-container { padding:.75rem .75rem 3rem !important; }
        h1 { font-size:1.8rem !important; }
        div.stButton > button, [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a { min-height:3.6rem !important; width:100% !important; }
        .fare-card .fare { font-size:2.2rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
RATES = {
    "MAD": 1.0, "EUR": 10.85, "USD": 10.02, "GBP": 12.75, "CHF": 11.35,
    "CAD": 7.25, "AUD": 6.55, "NZD": 6.05, "JPY": 0.067, "CNY": 1.39,
    "INR": 0.12, "KRW": 0.0074, "SGD": 7.55, "HKD": 1.28, "AED": 2.73,
    "SAR": 2.67, "QAR": 2.75, "KWD": 32.50, "BHD": 26.55, "OMR": 26.00,
    "SEK": 0.95, "NOK": 0.93, "DKK": 1.45, "PLN": 2.53, "TRY": 0.29,
    "BRL": 1.75, "MXN": 0.56, "ZAR": 0.55,
}
CURRENCY_NAMES = {
    "MAD": "Dirham marocain", "EUR": "Euro", "USD": "Dollar américain", "GBP": "Livre sterling",
    "CHF": "Franc suisse", "CAD": "Dollar canadien", "AUD": "Dollar australien",
    "NZD": "Dollar néo-zélandais", "JPY": "Yen japonais", "CNY": "Yuan chinois",
    "INR": "Roupie indienne", "KRW": "Won sud-coréen", "SGD": "Dollar de Singapour",
    "HKD": "Dollar de Hong Kong", "AED": "Dirham des Émirats", "SAR": "Riyal saoudien",
    "QAR": "Riyal qatari", "KWD": "Dinar koweïtien", "BHD": "Dinar bahreïni",
    "OMR": "Rial omanais", "SEK": "Couronne suédoise", "NOK": "Couronne norvégienne",
    "DKK": "Couronne danoise", "PLN": "Zloty polonais", "TRY": "Livre turque",
    "BRL": "Real brésilien", "MXN": "Peso mexicain", "ZAR": "Rand sud-africain",
}
TRAVELLER_LANGUAGES = {
    "Français": ("fr", "fr-FR"), "English · Anglais": ("en", "en-US"),
    "Español · Espagnol": ("es", "es-ES"), "Deutsch · Allemand": ("de", "de-DE"),
    "Italiano · Italien": ("it", "it-IT"), "Português · Portugais": ("pt", "pt-PT"),
    "Nederlands · Néerlandais": ("nl", "nl-NL"), "Türkçe · Turc": ("tr", "tr-TR"),
    "Русский · Russe": ("ru", "ru-RU"), "中文 · Chinois": ("zh-CN", "zh-CN"),
    "日本語 · Japonais": ("ja", "ja-JP"), "한국어 · Coréen": ("ko", "ko-KR"),
    "हिन्दी · Hindi": ("hi", "hi-IN"), "اردو · Ourdou": ("ur", "ur-PK"),
    "العربية · Arabe": ("ar", "ar"), "Polski · Polonais": ("pl", "pl-PL"),
    "Svenska · Suédois": ("sv", "sv-SE"), "Bahasa Indonesia · Indonésien": ("id", "id-ID"),
    "Українська · Ukrainien": ("uk", "uk-UA"), "বাংলা · Bengali": ("bn", "bn-BD"),
    "Ελληνικά · Grec": ("el", "el-GR"), "Čeština · Tchèque": ("cs", "cs-CZ"),
    "Română · Roumain": ("ro", "ro-RO"), "עברית · Hébreu": ("he", "he-IL"),
    "ไทย · Thaï": ("th", "th-TH"), "Tiếng Việt · Vietnamien": ("vi", "vi-VN"),
    "Bahasa Melayu · Malais": ("ms", "ms-MY"), "Filipino · Philippin": ("tl", "tl-PH"),
    "فارسی · Persan": ("fa", "fa-IR"), "Kiswahili · Swahili": ("sw", "sw-KE"),
    "Norsk · Norvégien": ("no", "no-NO"), "Dansk · Danois": ("da", "da-DK"),
    "Suomi · Finnois": ("fi", "fi-FI"), "Hrvatski · Croate": ("hr", "hr-HR"),
    "Српски · Serbe": ("sr", "sr-RS"), "Български · Bulgare": ("bg", "bg-BG"),
    "Lietuvių · Lituanien": ("lt", "lt-LT"), "Latviešu · Letton": ("lv", "lv-LV"),
    "Eesti · Estonien": ("et", "et-EE"),
}

FALLBACK_CITIES = {
    "Agadir": (30.4278, -9.5981), "Al Hoceïma": (35.2446, -3.9317),
    "Béni Mellal": (32.3373, -6.3498), "Casablanca": (33.5731, -7.5898),
    "Chefchaouen": (35.1688, -5.2636), "Dakhla": (23.6848, -15.9570),
    "El Jadida": (33.2316, -8.5007), "Errachidia": (31.9314, -4.4244),
    "Essaouira": (31.5085, -9.7595), "Fès": (34.0331, -5.0003),
    "Guelmim": (28.9870, -10.0574), "Ifrane": (33.5228, -5.1109),
    "Kénitra": (34.2610, -6.5802), "Laâyoune": (27.1536, -13.2033),
    "Marrakech": (31.6295, -7.9811), "Meknès": (33.8935, -5.5473),
    "Mohammédia": (33.6866, -7.3830), "Nador": (35.1681, -2.9335),
    "Ouarzazate": (30.9335, -6.9370), "Oujda": (34.6814, -1.9086),
    "Rabat": (34.0209, -6.8416), "Safi": (32.2994, -9.2372),
    "Settat": (33.0010, -7.6166), "Tanger": (35.7595, -5.8340),
    "Taroudant": (30.4703, -8.8760), "Tétouan": (35.5889, -5.3626),
    "Tiznit": (29.6974, -9.7316), "Taza": (34.2256, -4.0080),
    "Sidi Ifni": (29.3797, -10.1720), "Khémisset": (33.8240, -6.0669),
}

# Points faciles à reconnaître. Les options génériques restent disponibles
# pour les villes où aucun lieu précis n'est répertorié.
CITY_PICKUP_POINTS = {
    "Casablanca": ["Gare Casa-Voyageurs", "Aéroport Mohammed V", "Stade Mohammed V", "Place des Nations Unies"],
    "Rabat": ["Gare Rabat-Agdal", "Gare Rabat-Ville", "Aéroport Rabat-Salé", "Stade Prince Moulay Abdellah"],
    "Tanger": ["Gare Tanger-Ville", "Aéroport Tanger Ibn Battouta", "Grand Stade de Tanger"],
    "Marrakech": ["Gare de Marrakech", "Aéroport Marrakech-Ménara", "Grand Stade de Marrakech"],
    "Fès": ["Gare de Fès", "Aéroport Fès-Saïss", "Complexe sportif de Fès"],
}

SMALL_TAXI_DEMAND_ZONES = {
    "Gare Casa-Voyageurs": {"signals": ["Gare", "Heure de pointe matin"], "reason": "Arrivées de trains et départs domicile-travail."},
    "Gare Casa-Port": {"signals": ["Gare", "Heure de pointe soir"], "reason": "Correspondances et retours du soir."},
    "Aéroport Mohammed V": {"signals": ["Gare", "Événement"], "reason": "Arrivées de voyageurs, selon l’horaire."},
    "Stade Mohammed V": {"signals": ["Événement", "Heure de pointe soir"], "reason": "Sorties de match et événements."},
    "Place des Nations Unies": {"signals": ["Heure de pointe soir", "Pluie"], "reason": "Centre-ville et correspondances."},
    "Gare Rabat-Agdal": {"signals": ["Gare", "Heure de pointe matin"], "reason": "Arrivées de trains et trajets domicile-travail."},
    "Grand Stade de Tanger": {"signals": ["Événement"], "reason": "Sorties d’événements, selon le calendrier."},
    "Aéroport Marrakech-Ménara": {"signals": ["Gare", "Événement"], "reason": "Arrivées de voyageurs, selon l’horaire."},
}
SMALL_TAXI_DEMAND_ZONES_DARIJA = {
    "Gare Casa-Voyageurs": ("محطة كازا ڤواياجور", "الناس كيوصلو بالتران وكيمشيو للخدمة."),
    "Gare Casa-Port": ("محطة كازابور", "كاينين المسافرين والناس راجعين للعشية."),
    "Aéroport Mohammed V": ("مطار محمد الخامس", "راقب وقت وصول الطيارات."),
    "Stade Mohammed V": ("ملعب محمد الخامس", "من بعد الماتشات والتظاهرات كيكونو الناس خارجين."),
    "Place des Nations Unies": ("ساحة الأمم المتحدة", "وسط المدينة وفيها التنقلات."),
    "Gare Rabat-Agdal": ("محطة الرباط أكدال", "وصول التران والناس ديال الخدمة."),
    "Grand Stade de Tanger": ("الملعب الكبير ديال طنجة", "من بعد الماتشات والتظاهرات كيخرجو الناس."),
    "Aéroport Marrakech-Ménara": ("مطار مراكش المنارة", "راقب وقت وصول الطيارات."),
}
SMALL_TAXI_ZONE_CITIES = {
    "Gare Casa-Voyageurs": "Casablanca", "Gare Casa-Port": "Casablanca",
    "Aéroport Mohammed V": "Casablanca", "Stade Mohammed V": "Casablanca",
    "Place des Nations Unies": "Casablanca", "Gare Rabat-Agdal": "Rabat",
    "Grand Stade de Tanger": "Tanger", "Aéroport Marrakech-Ménara": "Marrakech",
}

GRAND_TAXI_LINES = [
    "Casablanca ↔ Rabat", "Rabat ↔ Kénitra", "Tanger ↔ Tétouan",
    "Fès ↔ Meknès", "Marrakech ↔ Essaouira", "Autre ligne fixe",
]
GRAND_TAXI_LINES_DARIJA = {
    "Casablanca ↔ Rabat": "الدار البيضاء ↔ الرباط",
    "Rabat ↔ Kénitra": "الرباط ↔ القنيطرة",
    "Tanger ↔ Tétouan": "طنجة ↔ تطوان",
    "Fès ↔ Meknès": "فاس ↔ مكناس",
    "Marrakech ↔ Essaouira": "مراكش ↔ الصويرة",
    "Autre ligne fixe": "خط آخر",
}
TRAVELLER_LANGUAGES_DARIJA = {
    "Français": "الفرنسية", "English · Anglais": "الإنجليزية",
    "Español · Espagnol": "الإسبانية", "Deutsch · Allemand": "الألمانية",
    "Italiano · Italien": "الإيطالية", "Português · Portugais": "البرتغالية",
    "Nederlands · Néerlandais": "الهولندية", "Türkçe · Turc": "التركية",
    "Русский · Russe": "الروسية", "中文 · Chinois": "الصينية",
    "日本語 · Japonais": "اليابانية", "한국어 · Coréen": "الكورية",
    "हिन्दी · Hindi": "الهندية", "اردو · Ourdou": "الأردية",
    "العربية · Arabe": "العربية", "Polski · Polonais": "البولندية",
    "Svenska · Suédois": "السويدية", "Bahasa Indonesia · Indonésien": "الإندونيسية",
    "Українська · Ukrainien": "الأوكرانية", "বাংলা · Bengali": "البنغالية",
    "Ελληνικά · Grec": "اليونانية", "Čeština · Tchèque": "التشيكية",
    "Română · Roumain": "الرومانية", "עברית · Hébreu": "العبرية",
    "ไทย · Thaï": "التايلاندية", "Tiếng Việt · Vietnamien": "الفيتنامية",
    "Bahasa Melayu · Malais": "الملايوية", "Filipino · Philippin": "الفلبينية",
    "فارسی · Persan": "الفارسية", "Kiswahili · Swahili": "السواحيلية",
    "Norsk · Norvégien": "النرويجية", "Dansk · Danois": "الدنماركية",
    "Suomi · Finnois": "الفنلندية", "Hrvatski · Croate": "الكرواتية",
    "Српски · Serbe": "الصربية", "Български · Bulgare": "البلغارية",
    "Lietuvių · Lituanien": "الليتوانية", "Latviešu · Letton": "اللاتفية",
    "Eesti · Estonien": "الإستونية",
}

DRIVER_EXPENSES = {
    "fuel_diesel": "Gasoil · مازوط",
    "fuel_petrol": "Essence · ليسانس",
    "wash": "Lavage · الغسيل",
    "repair": "Réparation · تصليح",
    "other": "Autre · مصروف آخر",
}

DRIVER_NUMBER_WORDS = {
    # Darija and Arabic
    "واحد": 1, "واحدة": 1, "جوج": 2, "زوج": 2, "ثلاثة": 3, "تلاتة": 3,
    "ثلاث": 3, "ربعة": 4, "أربعة": 4, "خمسة": 5, "خمس": 5, "ستة": 6,
    "ست": 6, "سبعة": 7, "سبع": 7, "تمانية": 8, "ثمانية": 8, "تسعة": 9,
    "تسع": 9, "عشرة": 10, "عشر": 10, "حداش": 11, "طناش": 12,
    "عشرين": 20, "عشرون": 20, "ثلاثين": 30, "تلاتين": 30, "أربعين": 40,
    "خمسين": 50, "ستين": 60, "سبعين": 70, "تمانين": 80, "ثمانين": 80,
    "تسعين": 90, "مية": 100, "مئة": 100, "مائة": 100, "ميتين": 200,
    "مئتين": 200, "مائتين": 200, "ثلاثمية": 300, "تلاثمية": 300,
    "ربعمية": 400, "أربعمية": 400, "خمسمية": 500, "ستمية": 600,
    "سبعمية": 700, "تمانمية": 800, "تسعمية": 900, "ألف": 1000,
    # French, for drivers who dictate mixed phrases
    "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5,
    "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10, "onze": 11,
    "douze": 12, "vingt": 20, "trente": 30, "quarante": 40, "cinquante": 50,
    "soixante": 60, "cent": 100, "cents": 100, "mille": 1000,
}


def normalize_driver_speech(text):
    text = str(text or "").lower().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    text = unicodedata.normalize("NFD", text)
    return "".join(character for character in text if unicodedata.category(character) != "Mn")


DRIVER_NUMBER_WORDS_NORMALIZED = {
    normalize_driver_speech(word): value for word, value in DRIVER_NUMBER_WORDS.items()
}


def extract_driver_amount(text):
    normalized = normalize_driver_speech(text)
    currency_match = re.search(r"(?:درهم|درهما|درهمات|dhs?|mad|d\s*h)", normalized)
    number_matches = list(re.finditer(r"(?<![\w])\d+(?:[.,]\d+)?", normalized))
    if number_matches:
        match = number_matches[0]
        if currency_match:
            before_currency = [item for item in number_matches if item.start() < currency_match.start()]
            if before_currency:
                match = before_currency[-1]
        return float(match.group(0).replace(",", "."))

    currency_position = currency_match.start() if currency_match else len(normalized)
    tokens = re.findall(r"[\w-]+", normalized[:currency_position], flags=re.UNICODE)
    sequences = []
    current_sequence = []
    for raw_token in tokens:
        token = raw_token.replace("-", "")
        if token == "و" and current_sequence:
            continue
        value = DRIVER_NUMBER_WORDS_NORMALIZED.get(token)
        if value is None and token.startswith("و"):
            value = DRIVER_NUMBER_WORDS_NORMALIZED.get(token[1:])
        if value is None:
            if current_sequence:
                sequences.append(current_sequence)
                current_sequence = []
        else:
            current_sequence.append((value, token))
    if current_sequence:
        sequences.append(current_sequence)

    values = []
    number_sequence = sequences[-1] if sequences else []
    index = 0
    while index < len(number_sequence):
        value, _token = number_sequence[index]
        next_token = number_sequence[index + 1][1] if index + 1 < len(number_sequence) else ""
        if value < 10 and next_token in {"مية", "مئة", "مائة", "cent", "cents"}:
            values.append(value * 100)
            index += 2
            continue
        if value < 10 and next_token in {"الف", "mille"}:
            values.append(value * 1000)
            index += 2
            continue
        values.append(value)
        index += 1
    return float(sum(values)) if values else None


def classify_driver_speech(text):
    normalized = normalize_driver_speech(text)
    if any(keyword in normalized for keyword in (
        "بلايص خاوين", "البلايص الخاوين", "البلايص الخاويين", "بلايص خاويين",
        "blassa libre", "places libres", "sieges libres",
    )):
        return {"kind": "seats", "category": "", "amount": extract_driver_amount(text)}

    expense_categories = [
        ("fuel_diesel", ("مازوط", "كازوال", "gasoil", "diesel")),
        ("fuel_petrol", ("ليسانس", "بنزين", "essence", "petrol")),
        ("wash", ("غسيل", "غسلت", "lavage", "lave")),
        ("repair", ("تصليح", "صلحت", "فران", "فرامل", "reparation", "repair", "vidange", "pneu")),
        ("other", ("مصروف", "صرف", "depense", "paye")),
    ]
    for category, keywords in expense_categories:
        if any(keyword in normalized for keyword in keywords):
            amount = extract_driver_amount(text)
            return {"kind": "expense", "category": category, "amount": amount}

    trip_keywords = ("كورسة", "كورس", "رحلة", "وصلت", "course", "trajet", "ride")
    income_keywords = ("ربحت", "خديت", "دخل", "مدخول", "مداخيل", "خلصني", "قبضت", "recette", "recu", "gagne", "encaiss")
    is_trip = any(keyword in normalized for keyword in trip_keywords)
    is_income = is_trip or any(keyword in normalized for keyword in income_keywords)
    if is_income:
        amount = extract_driver_amount(text)
        payment_method = "digital" if any(keyword in normalized for keyword in ("كارت", "بطاقة", "carte", "mobile")) else "cash"
        return {"kind": "trip" if is_trip else "revenue", "category": payment_method, "amount": amount}

    destination_keywords = ("الوجهة", "سير ل", "نمشي ل", "غادي ل", "مشيت ل", "ديستيناسيون", "destination", "va a", "aller a")
    if any(keyword in normalized for keyword in destination_keywords):
        return {"kind": "destination", "category": "", "amount": None}
    return {"kind": "unknown", "category": "", "amount": None}


def points_for_city(city_name):
    return ["Centre-ville", "Gare principale", "Zone taxi officielle"] + CITY_PICKUP_POINTS.get(city_name, []) + ["Autre point"]


def auth_is_configured():
    try:
        return bool(st.secrets.get("auth", {}).get("redirect_uri"))
    except Exception:
        return False


@st.cache_data(ttl=86400, show_spinner=False)
def load_cities():
    """Charge les communes urbaines et leurs coordonnées depuis l’API de référence."""
    base_url = "https://communes.pages.dev/api/communes"
    first = requests.get(f"{base_url}?type=urban&sort=name&page=1", timeout=12)
    first.raise_for_status()
    first_payload = first.json()
    places = first_payload.get("data", [])
    pages = first_payload.get("meta", {}).get("totalPages", 1)
    for page in range(2, pages + 1):
        response = requests.get(f"{base_url}?type=urban&sort=name&page={page}", timeout=12)
        response.raise_for_status()
        places.extend(response.json().get("data", []))
    cities = {}
    for place in places:
        name = place.get("name", {}).get("fr")
        centroid = place.get("centroid", {})
        try:
            lat, lon = float(centroid["lat"]), float(centroid["lng"])
        except (KeyError, TypeError, ValueError):
            continue
        if name:
            arabic = place.get("name", {}).get("ar", "")
            label = f"{name} · {arabic}" if arabic else name
            cities[label] = {"name": name, "lat": lat, "lon": lon}
    if not cities:
        raise ValueError("La liste des communes est vide")
    return dict(sorted(cities.items(), key=lambda item: item[1]["name"].casefold()))


def haversine_km(a, b):
    lat1, lon1 = math.radians(a["lat"]), math.radians(a["lon"])
    lat2, lon2 = math.radians(b["lat"]), math.radians(b["lon"])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    angle = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(angle))


@st.cache_data(ttl=3600, max_entries=64, show_spinner=False)
def make_speech_audio(text_to_speak, language_code):
    """Génère un MP3 lisible avec le lecteur audio natif de Streamlit."""
    audio_file = io.BytesIO()
    gTTS(text=text_to_speak, lang=language_code).write_to_fp(audio_file)
    return audio_file.getvalue()


def audio_player(text_to_speak, language_code, label):
    try:
        st.caption(label)
        st.audio(
            make_speech_audio(text_to_speak, language_code),
            format="audio/mpeg",
        )
    except Exception:
        st.caption(f"Audio momentanément indisponible : {label.lower()}.")


def optional_secret(name, section=None):
    try:
        values = st.secrets.get(section, {}) if section else st.secrets
        return str(values.get(name, "")).strip()
    except Exception:
        return ""


def twilio_auth_configured():
    return all(optional_secret(name, "twilio") for name in ("api_key_sid", "api_key_secret", "verify_service_sid"))


def supabase_storage_configured():
    return bool(optional_secret("url", "supabase") and optional_secret("secret_key", "supabase"))


@st.cache_resource
def shared_ride_request_store():
    return {"items": [], "lock": threading.Lock()}


@st.cache_resource
def shared_driver_finance_store():
    return {"items": [], "lock": threading.Lock()}


@st.cache_resource
def shared_driver_entry_store():
    return {"items": [], "lock": threading.Lock()}


RIDE_REQUEST_FIELDS = (
    "id,traveller_user_id,origin_city,destination_city,pickup_point,dropoff_point,"
    "taxi_type,passenger_count,fare_mad,payment,status,driver_user_id,created_at,"
    "accepted_at,started_at,completed_at,cancelled_at"
)


def save_ride_request_cloud(ride_request):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.post(
        f"{project_url}/rest/v1/ride_requests",
        params={"on_conflict": "id"},
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates,return=minimal",
        },
        json=ride_request,
        timeout=8,
    )
    response.raise_for_status()


def load_open_ride_requests_cloud():
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.get(
        f"{project_url}/rest/v1/ride_requests",
        params={
            "select": RIDE_REQUEST_FIELDS,
            "status": "eq.pending",
            "order": "created_at.desc",
            "limit": "100",
        },
        headers={"apikey": secret_key},
        timeout=8,
    )
    response.raise_for_status()
    return response.json()


def load_traveller_ride_requests_cloud(traveller_user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.get(
        f"{project_url}/rest/v1/ride_requests",
        params={
            "select": RIDE_REQUEST_FIELDS,
            "traveller_user_id": f"eq.{traveller_user_id}",
            "order": "created_at.desc",
            "limit": "20",
        },
        headers={"apikey": secret_key},
        timeout=8,
    )
    response.raise_for_status()
    return response.json()


def load_driver_active_ride_cloud(driver_user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.get(
        f"{project_url}/rest/v1/ride_requests",
        params={
            "select": RIDE_REQUEST_FIELDS,
            "driver_user_id": f"eq.{driver_user_id}",
            "status": "eq.in_progress",
            "order": "started_at.desc",
            "limit": "1",
        },
        headers={"apikey": secret_key},
        timeout=8,
    )
    response.raise_for_status()
    rows = response.json()
    return {**rows[0], "_storage": "cloud"} if rows else None


def accept_ride_request_cloud(request_id, driver_user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.patch(
        f"{project_url}/rest/v1/ride_requests",
        params={"id": f"eq.{request_id}", "status": "eq.pending"},
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        },
        json={
            "status": "in_progress",
            "driver_user_id": driver_user_id,
            "accepted_at": datetime.now().astimezone().isoformat(),
            "started_at": datetime.now().astimezone().isoformat(),
        },
        timeout=8,
    )
    response.raise_for_status()
    return bool(response.json())


def complete_ride_request_cloud(request_id, driver_user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.patch(
        f"{project_url}/rest/v1/ride_requests",
        params={
            "id": f"eq.{request_id}",
            "driver_user_id": f"eq.{driver_user_id}",
            "status": "eq.in_progress",
        },
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        },
        json={"status": "completed", "completed_at": datetime.now().astimezone().isoformat()},
        timeout=8,
    )
    response.raise_for_status()
    return bool(response.json())


def cancel_ride_request_cloud(request_id, traveller_user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.patch(
        f"{project_url}/rest/v1/ride_requests",
        params={
            "id": f"eq.{request_id}",
            "traveller_user_id": f"eq.{traveller_user_id}",
            "status": "eq.pending",
        },
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        },
        json={"status": "cancelled", "cancelled_at": datetime.now().astimezone().isoformat()},
        timeout=8,
    )
    response.raise_for_status()
    return bool(response.json())


def send_phone_code(phone_number):
    service_sid = optional_secret("verify_service_sid", "twilio")
    response = requests.post(
        f"https://verify.twilio.com/v2/Services/{service_sid}/Verifications",
        data={"To": phone_number, "Channel": "sms"},
        auth=(optional_secret("api_key_sid", "twilio"), optional_secret("api_key_secret", "twilio")),
        timeout=12,
    )
    response.raise_for_status()
    return response.json().get("status") == "pending"


def check_phone_code(phone_number, code):
    service_sid = optional_secret("verify_service_sid", "twilio")
    response = requests.post(
        f"https://verify.twilio.com/v2/Services/{service_sid}/VerificationCheck",
        data={"To": phone_number, "Code": code.strip()},
        auth=(optional_secret("api_key_sid", "twilio"), optional_secret("api_key_secret", "twilio")),
        timeout=12,
    )
    response.raise_for_status()
    return response.json().get("status") == "approved"


def normalize_phone_number(value):
    phone = re.sub(r"[\s().-]", "", value.strip())
    if phone.startswith("00"):
        phone = "+" + phone[2:]
    elif phone.startswith("0") and len(phone) == 10:
        phone = "+212" + phone[1:]
    elif phone.startswith("212"):
        phone = "+" + phone
    if not re.fullmatch(r"\+[1-9]\d{7,14}", phone):
        raise ValueError("Entrez un numéro au format international, par exemple +212 6 12 34 56 78.")
    return phone


def save_driver_entry_cloud(entry):
    entry.setdefault("id", uuid.uuid4().hex)
    entry.setdefault("user_id", st.session_state.get("active_user_id", "demo"))
    entry.setdefault("created_at", datetime.now().astimezone().isoformat())
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    if not project_url or not secret_key:
        raise RuntimeError("La sauvegarde sécurisée n’est pas configurée.")
    payload = {
        "id": entry["id"],
        "user_id": entry["user_id"],
        "entry_type": entry["kind"],
        "content": entry["text"],
        "created_at": entry["created_at"],
    }
    response = requests.post(
        f"{project_url}/rest/v1/driver_entries",
        params={"on_conflict": "id"},
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates,return=minimal",
        },
        json=payload,
        timeout=8,
    )
    response.raise_for_status()


def load_driver_entries_cloud(user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.get(
        f"{project_url}/rest/v1/driver_entries",
        params={
            "select": "id,user_id,entry_type,content,created_at",
            "user_id": f"eq.{user_id}",
            "order": "created_at.desc",
            "limit": "30",
        },
        headers={"apikey": secret_key},
        timeout=8,
    )
    response.raise_for_status()
    rows = response.json()
    return [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "kind": row["entry_type"],
            "text": row["content"],
            "time": str(row["created_at"])[11:16],
            "created_at": row["created_at"],
            "saved": True,
        }
        for row in reversed(rows)
    ]


def record_driver_activity_entry(kind, text, record_id=None):
    entry = {
        "id": record_id or uuid.uuid4().hex,
        "user_id": st.session_state.get("active_user_id", "demo"),
        "kind": kind,
        "text": text[:1000],
        "time": datetime.now().astimezone().strftime("%H:%M"),
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": False,
    }
    current = st.session_state.setdefault("driver_voice_entries", [])
    existing_index = next((i for i, item in enumerate(current) if item.get("id") == entry["id"]), None)
    if existing_index is None:
        current.append(entry)
    else:
        current[existing_index] = entry
    entry_store = shared_driver_entry_store()
    with entry_store["lock"]:
        entry_store["items"] = [item for item in entry_store["items"] if item.get("id") != entry["id"]]
        entry_store["items"].append(entry.copy())
    if supabase_storage_configured():
        try:
            save_driver_entry_cloud(entry)
            entry["saved"] = True
            return "saved"
        except (requests.RequestException, RuntimeError):
            return "pending"
    return "session_only"


def save_owner_record_cloud(record):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    payload = {
        "id": record["id"],
        "user_id": record["user_id"],
        "record_type": record["record_type"],
        "payload": record["payload"],
        "created_at": record["created_at"],
    }
    response = requests.post(
        f"{project_url}/rest/v1/owner_records",
        params={"on_conflict": "id"},
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates,return=minimal",
        },
        json=payload,
        timeout=8,
    )
    response.raise_for_status()


def load_owner_records_cloud(user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.get(
        f"{project_url}/rest/v1/owner_records",
        params={
            "select": "id,user_id,record_type,payload,created_at",
            "user_id": f"eq.{user_id}",
            "order": "created_at.desc",
            "limit": "1000",
        },
        headers={"apikey": secret_key},
        timeout=8,
    )
    response.raise_for_status()
    return [
        {**row, "saved": True}
        for row in reversed(response.json())
    ]


def save_driver_finance_cloud(record):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.post(
        f"{project_url}/rest/v1/driver_finance",
        params={"on_conflict": "id"},
        headers={
            "apikey": secret_key,
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates,return=minimal",
        },
        json={
            "id": record["id"],
            "user_id": record["user_id"],
            "record_type": record["record_type"],
            "category": record["category"],
            "amount": record["amount"],
            "day": record["day"],
            "note": record["note"],
            "created_at": record["created_at"],
        },
        timeout=8,
    )
    response.raise_for_status()


def load_driver_finance_cloud(user_id):
    project_url = optional_secret("url", "supabase").rstrip("/")
    secret_key = optional_secret("secret_key", "supabase")
    response = requests.get(
        f"{project_url}/rest/v1/driver_finance",
        params={
            "select": "id,user_id,record_type,category,amount,day,note,created_at",
            "user_id": f"eq.{user_id}",
            "order": "created_at.desc",
            "limit": "200",
        },
        headers={"apikey": secret_key},
        timeout=8,
    )
    response.raise_for_status()
    return [{**row, "saved": True} for row in reversed(response.json())]


def record_driver_finance(record_type, category, amount, day, note="", record_id=None):
    record = {
        "id": record_id or uuid.uuid4().hex,
        "user_id": st.session_state.get("active_user_id", ""),
        "record_type": record_type,
        "category": category,
        "amount": float(amount),
        "day": day,
        "note": note.strip(),
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": False,
    }
    existing_index = next(
        (index for index, item in enumerate(st.session_state.driver_finance_records) if item["id"] == record["id"]),
        None,
    )
    if existing_index is None:
        st.session_state.driver_finance_records.append(record)
    else:
        st.session_state.driver_finance_records[existing_index] = record
    finance_store = shared_driver_finance_store()
    with finance_store["lock"]:
        finance_store["items"] = [item for item in finance_store["items"] if item.get("id") != record["id"]]
        finance_store["items"].append(record.copy())
    if supabase_storage_configured() and st.session_state.get("is_real_user", False):
        try:
            save_driver_finance_cloud(record)
            record["saved"] = True
            return "saved"
        except requests.RequestException:
            return "pending"
    return "session_only"


def record_owner_action(record_type, payload, record_id=None, demo=False):
    record = {
        "id": record_id or uuid.uuid4().hex,
        "user_id": st.session_state.get("active_user_id", ""),
        "record_type": record_type,
        "payload": payload,
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": bool(demo),
        "demo": bool(demo),
    }
    records = st.session_state.owner_demo_records if demo else st.session_state.owner_records
    existing_index = next(
        (index for index, current in enumerate(records) if current["id"] == record["id"]),
        None,
    )
    if existing_index is None:
        records.append(record)
    else:
        records[existing_index] = record

    if not demo and supabase_storage_configured() and st.session_state.get("is_real_user", False):
        try:
            save_owner_record_cloud(record)
            record["saved"] = True
            return "saved"
        except requests.RequestException:
            return "pending"
    return "session_only"


def owner_demo_record(record_type, payload, user_id, record_id):
    return {
        "id": record_id,
        "user_id": user_id,
        "record_type": record_type,
        "payload": payload,
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": True,
        "demo": True,
    }


def build_owner_demo_records(today, user_id):
    records = []
    profiles = [
        {"driver_id": "demo-driver-amina", "driver": "Amina", "vehicle": "Taxi · 12345-A-6", "settlement_type": "percentage", "settlement_value": 20.0},
        {"driver_id": "demo-driver-youssef", "driver": "Youssef", "vehicle": "Taxi · 67890-B-6", "settlement_type": "fixed_daily", "settlement_value": 180.0},
    ]
    for profile in profiles:
        records.append(owner_demo_record("driver_profile", profile, user_id, profile["driver_id"]))

    for profile, days_ago, amount, rides in [
        (profiles[0], 0, 920.0, 14), (profiles[0], 1, 810.0, 12),
        (profiles[0], 3, 760.0, 11), (profiles[1], 0, 780.0, 10),
        (profiles[1], 2, 840.0, 12), (profiles[1], 5, 690.0, 9),
    ]:
        record_day = today - timedelta(days=days_ago)
        share = amount * profile["settlement_value"] / 100 if profile["settlement_type"] == "percentage" else profile["settlement_value"]
        payload = {
            "date": record_day.isoformat(), "driver_id": profile["driver_id"],
            "driver": profile["driver"], "vehicle": profile["vehicle"],
            "amount": amount, "rides": rides, "settlement_type": profile["settlement_type"],
            "settlement_value": profile["settlement_value"], "owner_share": share,
            "owner_paid": max(0.0, share - (35.0 if profile["driver"] == "Amina" else 60.0)) if days_ago == 0 else share,
        }
        record_id = f"demo-daily-{profile['driver_id']}-{record_day.isoformat()}"
        records.append(owner_demo_record("driver_daily", payload, user_id, record_id))

    records.extend([
        owner_demo_record("maintenance", {
            "vehicle": profiles[0]["vehicle"], "driver_id": profiles[0]["driver_id"],
            "maintenance": "Vidange", "last_date": (today - timedelta(days=35)).isoformat(),
            "next_due": (today + timedelta(days=12)).isoformat(), "cost": 650.0,
            "current_km": 165500, "interval_km": 8000, "next_due_km": 173500,
        }, user_id, "demo-maintenance-amina"),
        owner_demo_record("maintenance", {
            "vehicle": profiles[1]["vehicle"], "driver_id": profiles[1]["driver_id"],
            "maintenance": "Pneus", "last_date": (today - timedelta(days=12)).isoformat(),
            "next_due": (today + timedelta(days=70)).isoformat(), "cost": 1800.0,
            "current_km": 89200, "interval_km": 0, "next_due_km": 0,
        }, user_id, "demo-maintenance-youssef"),
        owner_demo_record("vehicle_odometer", {
            "vehicle": profiles[0]["vehicle"], "driver_id": profiles[0]["driver_id"],
            "driver": profiles[0]["driver"], "current_km": 172900,
        }, user_id, "demo-odometer-amina"),
        owner_demo_record("vehicle_odometer", {
            "vehicle": profiles[1]["vehicle"], "driver_id": profiles[1]["driver_id"],
            "driver": profiles[1]["driver"], "current_km": 89200,
        }, user_id, "demo-odometer-youssef"),
    ])
    return records


class TranslationUnavailable(Exception):
    pass


@st.cache_data(ttl=1800, max_entries=256, show_spinner=False)
def translate_darija_text(text, target_language, source_language="ar"):
    """Essaie plusieurs fournisseurs afin d’éviter un blocage sur un quota partagé."""
    if len(text.encode("utf-8")) > 500:
        raise ValueError("Le message est trop long. Enregistrez une phrase plus courte.")
    providers = [
        (
            "Google Cloud Translation",
            "https://translation.googleapis.com/language/translate/v2",
            "google",
        ),
        (
            "Google Traduction · secours",
            "https://translate.googleapis.com/translate_a/single",
            "google_web",
        ),
        (
            "LibreTranslate · Argos",
            "https://translate.argosopentech.com/translate",
            "libretranslate",
        ),
        (
            "LibreTranslate · Fedilab",
            "https://translate.fedilab.app/translate",
            "libretranslate",
        ),
        (
            "MyMemory",
            "https://api.mymemory.translated.net/get",
            "mymemory",
        ),
    ]
    google_key = optional_secret("GOOGLE_TRANSLATE_API_KEY")
    for provider_name, endpoint, provider_type in providers:
        if provider_type == "google" and not google_key:
            continue
        try:
            if provider_type == "libretranslate":
                response = requests.post(
                    endpoint,
                    json={"q": text, "source": source_language, "target": target_language, "format": "text"},
                    timeout=8,
                )
                response.raise_for_status()
                translated = response.json().get("translatedText", "").strip()
            elif provider_type == "google":
                response = requests.post(
                    endpoint,
                    params={"key": google_key},
                    json={"q": text, "source": source_language, "target": target_language, "format": "text"},
                    timeout=12,
                )
                response.raise_for_status()
                translated = response.json()["data"]["translations"][0]["translatedText"].strip()
            elif provider_type == "google_web":
                response = requests.get(
                    endpoint,
                    params={
                        "client": "gtx",
                        "sl": source_language,
                        "tl": target_language,
                        "dt": "t",
                        "q": text,
                    },
                    headers={"User-Agent": "Mozilla/5.0 TAXIYA/1.0"},
                    timeout=12,
                )
                response.raise_for_status()
                segments = response.json()[0]
                translated = "".join(segment[0] for segment in segments if segment and segment[0]).strip()
            else:
                memory_params = {"q": text, "langpair": f"{source_language}|{target_language}"}
                contact_email = optional_secret("MYMEMORY_EMAIL")
                if contact_email:
                    memory_params["de"] = contact_email
                response = requests.get(
                    endpoint,
                    params=memory_params,
                    timeout=8,
                )
                response.raise_for_status()
                payload = response.json()
                if payload.get("responseStatus") != 200:
                    raise ValueError("Le service a refusé la demande.")
                translated = payload.get("responseData", {}).get("translatedText", "").strip()
            translated = html.unescape(translated)
            if translated:
                return translated, provider_name
        except (requests.RequestException, ValueError, KeyError, TypeError):
            continue
    raise TranslationUnavailable(
        "Aucun service de traduction n’a répondu. Votre phrase est conservée : "
        "réessayez ou configurez GOOGLE_TRANSLATE_API_KEY dans les secrets Streamlit."
    )


def waze_deep_link(destination, avoid_tolls=False):
    """Ouvre Waze sur une destination; la navigation est assurée par Waze."""
    params = [
        "q=" + quote(destination, safe=""),
        "navigate=yes",
        "vehicle_type=taxi",
        f"avoid_tolls={'true' if avoid_tolls else 'false'}",
        "utm_source=TAXIYA",
    ]
    return "https://waze.com/ul?" + "&".join(params)


def transcribe_darija_audio(audio_upload):
    recognizer = sr.Recognizer()
    with sr.AudioFile(io.BytesIO(audio_upload.getvalue())) as source:
        audio = recognizer.record(source)
    return recognizer.recognize_google(audio, language="ar-MA")


def transcribe_pending_driver_command():
    audio_bytes = st.session_state.get("driver_pending_audio")
    command_kind = st.session_state.get("driver_pending_kind")
    if not audio_bytes or not command_kind:
        return "no_audio"
    try:
        command_text = transcribe_darija_audio(io.BytesIO(audio_bytes))
    except sr.UnknownValueError:
        return "not_understood"
    except sr.RequestError:
        return "network_error"
    except (OSError, ValueError, EOFError):
        st.session_state.driver_pending_audio = None
        st.session_state.driver_pending_kind = None
        return "bad_audio"

    auto_action = classify_driver_speech(command_text) if command_kind == "AUTO" else None
    if auto_action:
        entry_kind = {
            "expense": "💸 Dépense", "trip": "🚕 Course", "revenue": "💰 Recette",
            "destination": "📍 Destination", "unknown": "🎙️ Parole",
        }.get(auto_action["kind"], "🎙️ Parole")
    else:
        entry_kind = command_kind
    entry = {
        "id": uuid.uuid4().hex,
        "user_id": st.session_state.get("active_user_id", "demo"),
        "kind": entry_kind,
        "text": command_text,
        "time": datetime.now().astimezone().strftime("%H:%M"),
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": False,
    }
    st.session_state.driver_voice_entries.append(entry)
    st.session_state.driver_voice_entries = st.session_state.driver_voice_entries[-30:]
    st.session_state.driver_pending_audio = None
    st.session_state.driver_pending_kind = None
    if command_kind == "AUTO":
        st.session_state.driver_last_voice_action = {**auto_action, "text": command_text}
        if auto_action["kind"] == "destination":
            st.session_state.driver_destination = command_text
            st.session_state.driver_destination_confirmed = False
            st.session_state.pop("driver_course_draft", None)
            st.session_state.pop("driver_course_confirmed", None)
        elif auto_action["kind"] == "seats":
            if auto_action["amount"] is None:
                st.session_state.driver_last_voice_action["status"] = "amount_missing"
                return "amount_missing"
            max_seats = int(st.session_state.get("grand_taxi_capacity", 6))
            st.session_state.driver_grand_taxi_seats_pending = max(0, min(int(auto_action["amount"]), max_seats))
            st.session_state.driver_last_voice_action["status"] = "session_only"
            return "seats_updated"
        elif auto_action["kind"] in {"expense", "revenue", "trip"}:
            st.session_state.pop("driver_destination", None)
            st.session_state.pop("driver_destination_confirmed", None)
            if auto_action["amount"] is None and auto_action["kind"] != "trip":
                st.session_state.driver_last_voice_action["status"] = "amount_missing"
                if supabase_storage_configured() and st.session_state.get("is_real_user", False):
                    try:
                        save_driver_entry_cloud(entry)
                        entry["saved"] = True
                    except (requests.RequestException, RuntimeError):
                        pass
                return "amount_missing"
            if auto_action["kind"] in {"revenue", "trip"}:
                category = "trip" if auto_action["kind"] == "trip" and auto_action["amount"] is None else auto_action["category"]
                note = f"course: {command_text}" if auto_action["kind"] == "trip" else command_text
                amount = float(auto_action["amount"] or 0)
                record_status = record_driver_finance("revenue", category, amount, date.today().isoformat(), note)
                st.session_state.driver_course_draft = command_text if auto_action["kind"] == "trip" else None
                st.session_state.driver_course_confirmed = False
            else:
                record_status = record_driver_finance(
                    "expense", auto_action["category"], auto_action["amount"],
                    date.today().isoformat(), command_text,
                )
            st.session_state.driver_last_voice_action["status"] = record_status
            entry["saved"] = record_status in {"saved", "session_only"}
            return record_status
        else:
            st.session_state.driver_last_voice_action["status"] = "unclassified"
            return "unclassified"
    elif command_kind.startswith("📍"):
        st.session_state.driver_destination = command_text
        st.session_state.driver_destination_confirmed = False
        st.session_state.pop("driver_course_draft", None)
        st.session_state.pop("driver_course_confirmed", None)
    elif command_kind.startswith("🚕"):
        st.session_state.driver_course_draft = command_text
        st.session_state.driver_course_confirmed = False
        st.session_state.pop("driver_destination", None)
        st.session_state.pop("driver_destination_confirmed", None)

    if supabase_storage_configured() and st.session_state.get("is_real_user", False):
        try:
            save_driver_entry_cloud(entry)
            entry["saved"] = True
            if command_kind == "AUTO":
                st.session_state.driver_last_voice_action["status"] = "saved"
            return "saved"
        except (requests.RequestException, RuntimeError):
            if command_kind == "AUTO":
                st.session_state.driver_last_voice_action["status"] = "pending_save"
            return "pending_save"
    if command_kind == "AUTO":
        st.session_state.driver_last_voice_action["status"] = "session_only"
    return "session_only"


def money(value, currency="MAD"):
    symbols = {"EUR": "€", "USD": "$", "GBP": "£", "JPY": "¥", "CNY": "¥", "INR": "₹", "BRL": "R$"}
    decimals = 0 if currency in {"MAD", "JPY", "KRW"} else 2
    amount = f"{value:,.{decimals}f}".replace(",", " ")
    symbol = symbols.get(currency)
    if symbol and currency in {"EUR", "GBP", "INR"}:
        return f"{amount} {symbol}"
    if symbol:
        return f"{symbol}{amount}"
    return f"{amount} {currency}"


def header(kicker, title, subtitle):
    kicker_html = f'<div class="eyebrow">{kicker}</div>' if kicker else ""
    subtitle_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f'<div class="hero">{kicker_html}<h1>{title}</h1>{subtitle_html}</div>',
        unsafe_allow_html=True,
    )


if "receipt" not in st.session_state:
    st.session_state.receipt = None
if "traveller_ride_history" not in st.session_state:
    st.session_state.traveller_ride_history = []
if "rides" not in st.session_state:
    st.session_state.rides = 1
if "reviews" not in st.session_state:
    st.session_state.reviews = []
if "driver_voice_entries" not in st.session_state:
    st.session_state.driver_voice_entries = []
if "driver_finance_records" not in st.session_state:
    st.session_state.driver_finance_records = []
if "ride_reports" not in st.session_state:
    st.session_state.ride_reports = []
if "owner_records" not in st.session_state:
    st.session_state.owner_records = []
if "owner_demo_records" not in st.session_state:
    st.session_state.owner_demo_records = []
if "driver_grand_departures" not in st.session_state:
    st.session_state.driver_grand_departures = []
if st.session_state.get("demo_access_version") != "profile-selection-v3":
    st.session_state.demo_access = False
    st.session_state.pop("demo_phone", None)
    st.session_state.pop("demo_role", None)
    st.session_state.demo_access_version = "profile-selection-v3"
st.session_state.setdefault("driver_night_mode", True)


# Écran de connexion avant l'affichage des espaces.
oidc_enabled = auth_is_configured()
phone_auth_enabled = twilio_auth_configured()
oidc_logged_in = oidc_enabled and bool(getattr(st.user, "is_logged_in", False))
verified_phone = st.session_state.get("verified_phone")
phone_logged_in = bool(verified_phone)
is_real_user = oidc_logged_in or phone_logged_in

if not is_real_user and (oidc_enabled or phone_auth_enabled):
    st.markdown("<div class='taxiya-brand'><span class='taxiya-brand-mark'>🚕</span> TAXIYA</div>", unsafe_allow_html=True)
    login_subtitle = "Choisissez votre profil et connectez-vous avec votre numéro." if phone_auth_enabled else "Choisissez votre profil puis connectez-vous."
    header("", "Connexion rapide", login_subtitle)
    login_role_labels = {
        "traveller": "🧳 Voyageur",
        "driver": "🚕 Chauffeur",
        "owner": "🧾 Propriétaire",
    }
    st.selectbox(
        "Quel profil voulez-vous ouvrir ?",
        list(login_role_labels),
        format_func=lambda value: login_role_labels[value],
        key="login_role",
    )
    if oidc_enabled and st.button("Se connecter avec mon compte", type="primary", use_container_width=True):
        st.session_state.authenticated_role = st.session_state.get("login_role", "traveller")
        st.login()

    if phone_auth_enabled:
        with st.form("phone_login_send_form"):
            phone_input = st.text_input("📱 Numéro de téléphone · رقم الهاتف", placeholder="+212 6 12 34 56 78")
            send_code = st.form_submit_button("Recevoir un code SMS", type="primary", use_container_width=True)
        if send_code:
            try:
                normalized_phone = normalize_phone_number(phone_input)
            except ValueError as error:
                st.warning(str(error))
            else:
                now_seconds = datetime.now().timestamp()
                last_sent_phone = st.session_state.get("last_otp_phone")
                last_sent_at = st.session_state.get("last_otp_sent_at", 0)
                wait_seconds = max(0, 60 - int(now_seconds - last_sent_at)) if normalized_phone == last_sent_phone else 0
                if wait_seconds:
                    st.warning(f"Attendez {wait_seconds} secondes avant de demander un autre code.")
                else:
                    try:
                        sent = send_phone_code(normalized_phone)
                    except (requests.RequestException, ValueError):
                        st.error("Le SMS n’a pas pu être envoyé. Vérifiez votre numéro et réessayez quand le réseau revient.")
                    else:
                        if sent:
                            st.session_state.pending_login_phone = normalized_phone
                            st.session_state.pending_login_role = st.session_state.get("login_role", "traveller")
                            st.session_state.last_otp_phone = normalized_phone
                            st.session_state.last_otp_sent_at = now_seconds
                            st.session_state.otp_attempts = 0
                            st.success("Code envoyé. Consultez vos SMS.")
                        else:
                            st.error("Le code n’a pas pu être envoyé. Vérifiez votre numéro et réessayez.")

        pending_login_phone = st.session_state.get("pending_login_phone")
        if pending_login_phone:
            with st.form("phone_login_verify_form"):
                otp_code = st.text_input("Code reçu par SMS", max_chars=10)
                verify_code = st.form_submit_button("Confirmer le code", type="primary", use_container_width=True)
            if verify_code:
                if st.session_state.get("otp_attempts", 0) >= 5:
                    st.session_state.pop("pending_login_phone", None)
                    st.warning("Trop d’essais. Demandez un nouveau code pour continuer.")
                else:
                    try:
                        verified = check_phone_code(pending_login_phone, otp_code)
                    except (requests.RequestException, ValueError):
                        st.error("Vérification indisponible. Votre numéro et le code restent affichés; réessayez quand le réseau revient.")
                    else:
                        if verified:
                            st.session_state.verified_phone = pending_login_phone
                            st.session_state.authenticated_role = st.session_state.pop("pending_login_role", "traveller")
                            st.session_state.pop("pending_login_phone", None)
                            st.session_state.pop("otp_attempts", None)
                            st.rerun()
                        else:
                            st.session_state.otp_attempts = st.session_state.get("otp_attempts", 0) + 1
                            st.warning("Code incorrect ou expiré. Vérifiez le SMS et réessayez.")

if not is_real_user:
    if not st.session_state.get("demo_access", False) or not st.session_state.get("demo_phone"):
        st.markdown("<div class='taxiya-brand'><span class='taxiya-brand-mark'>🚕</span> TAXIYA</div>", unsafe_allow_html=True)
        header("", "Connexion", "Choisissez votre profil et entrez votre numéro.")
        st.info("En mode démonstration, le numéro n’est pas confirmé par SMS.")
        with st.form("demo_phone_entry_form"):
            demo_phone_input = st.text_input("📱 Numéro de téléphone · رقم الهاتف", placeholder="+212 6 12 34 56 78")
            demo_role = st.selectbox(
                "Profil",
                ["traveller", "driver", "owner"],
                format_func=lambda value: {
                    "traveller": "🧳 Voyageur",
                    "driver": "🚕 Chauffeur",
                    "owner": "🧾 Propriétaire",
                }[value],
                key="demo_login_role",
            )
            enter_demo = st.form_submit_button("Entrer dans l’application", type="primary", use_container_width=True)
        if enter_demo:
            try:
                st.session_state.demo_phone = normalize_phone_number(demo_phone_input)
            except ValueError as error:
                st.warning(str(error))
            else:
                st.session_state.demo_access = True
                st.session_state.demo_role = demo_role
                st.rerun()
        st.stop()
    st.session_state.setdefault("active_user_id", "demo:" + st.session_state.get("demo_phone", "anonymous"))
else:
    if phone_logged_in:
        st.session_state.active_user_id = "phone:" + verified_phone
    else:
        st.session_state.active_user_id = "oidc:" + (
            getattr(st.user, "sub", "") or getattr(st.user, "email", "authenticated")
        )
st.session_state.is_real_user = is_real_user

ROLE_MODE = {
    "traveller": "🧳 Voyageur",
    "driver": "🚕 Chauffeur",
    "owner": "🧾 Propriétaire",
}
if is_real_user:
    active_role = st.session_state.get("authenticated_role", "traveller")
else:
    active_role = st.session_state.get("demo_role", "traveller")
    if active_role not in ROLE_MODE:
        active_role = "traveller"
st.session_state.active_role = active_role
mode = ROLE_MODE[active_role]
driver_night_mode = active_role == "driver" and st.session_state.get("driver_night_mode", True)
if driver_night_mode:
    st.markdown(f"<style>{DRIVER_DARK_CSS}</style>", unsafe_allow_html=True)
elif active_role == "driver":
    st.markdown(f"<style>{DRIVER_LIGHT_CSS}</style>", unsafe_allow_html=True)

with st.container(border=True):
    nav_logo, nav_role, nav_night, nav_exit = st.columns([1.6, 1.5, 1.0, 1.1])
    with nav_logo:
        st.markdown("<div class='taxiya-brand'><span class='taxiya-brand-mark'>🚕</span> TAXIYA</div>", unsafe_allow_html=True)
    with nav_role:
        st.markdown(f"<div class='top-role'>{html.escape(mode)}</div>", unsafe_allow_html=True)
    with nav_night:
        if active_role == "driver":
            st.toggle("🌙 Nuit", key="driver_night_mode")
    with nav_exit:
        exit_label = "↩ Changer de profil"
        if st.button(exit_label, key="top_exit_button", use_container_width=True):
            if oidc_logged_in:
                st.logout()
            for key in (
                "verified_phone", "active_user_id", "demo_phone", "demo_role",
                "authenticated_role", "pending_login_role", "pending_login_phone",
                "driver_destination", "driver_destination_confirmed", "driver_course_draft",
                "driver_course_confirmed", "driver_pending_audio", "driver_pending_kind",
                "owner_demo_mode", "owner_data_source", "accepted_ride_request_id",
            ):
                st.session_state.pop(key, None)
            st.session_state.demo_access = False
            st.session_state.driver_voice_entries = []
            st.session_state.driver_finance_records = []
            st.session_state.driver_finance_user_id = None
            st.session_state.driver_finance_loaded = False
            st.session_state.driver_finance_attempted = False
            st.session_state.driver_history_loaded = False
            st.session_state.driver_history_attempted = False
            st.session_state.owner_records = []
            st.session_state.owner_demo_records = []
            st.session_state.owner_history_loaded = False
            st.session_state.owner_history_attempted = False
            st.session_state.driver_grand_departures = []
            st.rerun()


if mode == "🧳 Voyageur":
    header("", "Où allez-vous ?", "Choisissez votre destination, vérifiez l’estimation et commandez votre taxi.")

    st.write("")
    left, right = st.columns([.9, 1.1], gap="large")
    with left:
        st.markdown("<div id='traveller-form-panel'></div>", unsafe_allow_html=True)
        st.markdown('<div class="card-title">Votre trajet</div>', unsafe_allow_html=True)
        try:
            city_data = load_cities()
            city_source_note = ""
        except (requests.RequestException, ValueError, KeyError) as error:
            city_data = {
                name: {"name": name, "lat": point[0], "lon": point[1]}
                for name, point in FALLBACK_CITIES.items()
            }
            city_source_note = "Liste réduite temporaire."
        city_options = list(city_data.keys())
        casablanca_option = next((i for i, label in enumerate(city_options) if city_data[label]["name"].casefold() == "casablanca"), 0)
        rabat_option = next((i for i, label in enumerate(city_options) if city_data[label]["name"].casefold() == "rabat"), min(1, len(city_options) - 1))
        origin_col, destination_col = st.columns(2)
        with origin_col:
            origin_key = st.selectbox("📍 Ville de départ", city_options, index=casablanca_option, key="origin_city")
        with destination_col:
            destination_key = st.selectbox("🎯 Destination", city_options, index=rabat_option, key="destination_city")
        origin, destination = city_data[origin_key], city_data[destination_key]
        with st.expander("⚙️ Options de course", expanded=False):
            pickup_col, dropoff_col = st.columns(2)
            with pickup_col:
                pickup_point = st.selectbox("📍 Point de prise en charge", points_for_city(origin["name"]), key="pickup_point")
                if pickup_point == "Autre point":
                    pickup_point = st.text_input("Précisez le lieu de départ", key="pickup_custom").strip() or "Lieu à préciser"
            with dropoff_col:
                dropoff_point = st.selectbox("🏁 Point d’arrivée", points_for_city(destination["name"]), key="dropoff_point")
                if dropoff_point == "Autre point":
                    dropoff_point = st.text_input("Précisez le lieu d’arrivée", key="dropoff_custom").strip() or "Lieu à préciser"
            taxi_col, passenger_col = st.columns(2)
            with taxi_col:
                taxi_type = st.selectbox("🚕 Type de taxi", ["Petit taxi", "Grand taxi"], key="taxi_type")
            passenger_limit = 3 if taxi_type == "Petit taxi" else 6
            with passenger_col:
                passenger_count = st.number_input(
                    "👥 Nombre de voyageurs",
                    min_value=1,
                    max_value=passenger_limit,
                    value=1,
                    step=1,
                    key=f"passenger_count_{taxi_type}",
                )
            c1, c2 = st.columns(2)
            with c1:
                currency = st.selectbox("Afficher le prix en", list(RATES.keys()), format_func=lambda c: f"{c} · {CURRENCY_NAMES[c]}")
            with c2:
                payment = st.selectbox("Moyen de paiement", ["Espèces · Cash", "Carte bancaire", "Apple Pay / Google Pay", "Portefeuille mobile"])
        route = f"{origin['name']} → {destination['name']}"
        distance_km = haversine_km(origin, destination) * 1.25
        distance_km = max(3, distance_km)
        base_fare, rate_per_km = (12, 5.5) if taxi_type == "Petit taxi" else (25, 7)
        fare_mad = round(base_fare + distance_km * rate_per_km)
        minutes = max(10, round(distance_km * 2.5))
        fx_fare = fare_mad / RATES[currency]
        st.markdown(
            f'<div class="card fare-card" style="margin:.8rem 0">'
            f'<div class="metric-label">🚕 Prix estimé · {taxi_type}</div>'
            f'<div class="fare">{money(fx_fare, currency)}</div>'
            f'<div class="fine">≈ {money(fare_mad)} · {distance_km:.0f} km · {minutes} min de trajet</div>'
            f'<div class="fine">{passenger_count} voyageur(s)</div></div>',
            unsafe_allow_html=True,
        )
        if city_source_note:
            st.caption(city_source_note)
        st.caption("Durée de trajet estimative. L’attente dépend de la disponibilité des chauffeurs; le prix est à confirmer avant le départ.")
        st.write("")
        if st.button("🚕 Commander un taxi", type="primary", use_container_width=True):
            now = datetime.now().astimezone()
            st.session_state.receipt = {
                "id": "TX-" + uuid.uuid4().hex[:8].upper(),
                "route": route,
                "pickup_point": pickup_point,
                "dropoff_point": dropoff_point,
                "taxi_type": taxi_type,
                "passenger_count": passenger_count,
                "fare_mad": fare_mad,
                "fare_display": money(fx_fare, currency),
                "currency": currency,
                "payment": payment,
                "time": now.strftime("%d/%m/%Y · %H:%M"),
                "minutes": minutes,
                "distance_km": distance_km,
            }
            ride_request = {
                "id": st.session_state.receipt["id"],
                "traveller_user_id": st.session_state.get("active_user_id", "anonymous"),
                "origin_city": origin["name"],
                "destination_city": destination["name"],
                "pickup_point": pickup_point,
                "dropoff_point": dropoff_point,
                "taxi_type": taxi_type,
                "passenger_count": int(passenger_count),
                "fare_mad": float(fare_mad),
                "payment": payment,
                "status": "pending",
                "created_at": now.isoformat(),
                "accepted_at": None,
                "started_at": None,
                "completed_at": None,
                "cancelled_at": None,
            }
            st.session_state.traveller_ride_history = [
                item for item in st.session_state.traveller_ride_history
                if str(item.get("id")) != ride_request["id"]
            ] + [ride_request.copy()]
            st.session_state.receipt["ride_request_status"] = "memory"
            if supabase_storage_configured():
                try:
                    save_ride_request_cloud(ride_request)
                    st.session_state.receipt["ride_request_status"] = "cloud"
                except requests.RequestException:
                    st.session_state.receipt["ride_request_status"] = "memory"
            store = shared_ride_request_store()
            with store["lock"]:
                store["items"] = [item for item in store["items"] if item["id"] != ride_request["id"]]
                store["items"].append(ride_request.copy())
            st.session_state.rides += 1
            st.rerun()
    with right:
        st.markdown("<div id='traveller-map-panel'></div>", unsafe_allow_html=True)
        st.markdown('<div class="card-title">Votre carte</div>', unsafe_allow_html=True)
        st.caption("Repères de départ et d’arrivée · centre approximatif des villes")
        coords = pd.DataFrame({
            "latitude": [origin["lat"], destination["lat"]],
            "longitude": [origin["lon"], destination["lon"]],
        })
        st.map(coords, color="#a9d83c", size=150, use_container_width=True)
        st.markdown(f"<div class='fine'>📍 <b>{html.escape(origin['name'])}</b> → 🏁 <b>{html.escape(destination['name'])}</b></div>", unsafe_allow_html=True)

        with st.expander("🌍 Traduire vers la darija", expanded=False):
            st.caption("Choisissez la langue de votre message. La traduction en darija est approximative et peut apparaître en arabe standard.")
            with st.form("traveller_darija_translate_form"):
                source_label = st.selectbox(
                    "Langue de votre message",
                    list(TRAVELLER_LANGUAGES),
                    key="traveller_translation_source_language",
                )
                source_text = st.text_area(
                    "Votre message",
                    placeholder="Écrivez une phrase à montrer au chauffeur…",
                    max_chars=500,
                    key="traveller_translation_source_text",
                )
                translate_traveller = st.form_submit_button("Traduire en darija", type="primary", use_container_width=True)
            if translate_traveller:
                if not source_text.strip():
                    st.warning("Écrivez une phrase à traduire.")
                else:
                    try:
                        translated, provider = translate_darija_text(
                            source_text.strip(), "ar", source_language=TRAVELLER_LANGUAGES[source_label][0]
                        )
                        st.session_state.traveller_translation_result = {
                            "source": source_text.strip(),
                            "translation": translated,
                            "language": source_label,
                            "provider": provider,
                        }
                    except (TranslationUnavailable, ValueError):
                        st.warning("Traduction indisponible pour le moment. Votre texte est conservé; réessayez dans un instant.")
            translation_result = st.session_state.get("traveller_translation_result")
            if translation_result:
                st.markdown("**Votre message**")
                st.write(translation_result["source"])
                st.markdown("**À montrer au chauffeur · دارجة تقريبية**")
                st.markdown(
                    f"<div class='card' dir='rtl' style='font-size:1.45rem;min-height:4.5rem'>{html.escape(translation_result['translation'])}</div>",
                    unsafe_allow_html=True,
                )
                audio_player(translation_result["translation"], "ar", "🔊 Écouter la traduction")

    receipt = st.session_state.receipt
    if receipt:
        @st.fragment(run_every="12s")
        def render_traveller_ride_status(traveller_user_id):
            visible_requests = []
            cloud_error = False
            if supabase_storage_configured():
                try:
                    visible_requests = [
                        {**item, "_storage": "cloud"}
                        for item in load_traveller_ride_requests_cloud(traveller_user_id)
                    ]
                except requests.RequestException:
                    cloud_error = True
            store = shared_ride_request_store()
            with store["lock"]:
                local_requests = [
                    item.copy() for item in store["items"]
                    if item.get("traveller_user_id") == traveller_user_id
                ]
            known_ids = {str(item.get("id")) for item in visible_requests}
            visible_requests.extend(
                {**item, "_storage": "memory"}
                for item in local_requests if str(item.get("id")) not in known_ids
            )
            for item in st.session_state.traveller_ride_history:
                if item.get("traveller_user_id") == traveller_user_id and str(item.get("id")) not in {
                    str(row.get("id")) for row in visible_requests
                }:
                    visible_requests.append({**item, "_storage": "session"})
            visible_requests.sort(key=lambda item: item.get("created_at", ""), reverse=True)
            with st.container(border=True):
                st.markdown("### Suivi de vos courses")
                if cloud_error:
                    st.caption("Connexion momentanément indisponible · dernier état de session affiché.")
                if not visible_requests:
                    st.caption("Aucune demande pour le moment.")
                status_labels = {
                    "pending": "🟠 En attente",
                    "accepted": "🟢 Acceptée",
                    "in_progress": "🔵 En cours",
                    "completed": "✅ Terminée",
                    "cancelled": "⚪ Annulée",
                    "open": "🟠 En attente",
                }
                for ride in visible_requests[:5]:
                    request_id = str(ride["id"])
                    status = ride.get("status", "pending")
                    ride_col, cancel_col = st.columns([4, 1])
                    with ride_col:
                        st.markdown(
                            f"<div class='card' style='padding:.9rem 1rem;margin:.3rem 0'>"
                            f"<b>{html.escape(ride.get('origin_city', ''))} → {html.escape(ride.get('destination_city', ''))}</b>"
                            f"<span style='float:right;font-weight:750'>{html.escape(status_labels.get(status, status))}</span><br>"
                            f"<span class='fine'>{html.escape(ride.get('pickup_point', ''))} · {money(float(ride.get('fare_mad', 0) or 0))}</span>"
                            f"</div>",
                            unsafe_allow_html=True,
                        )
                    with cancel_col:
                        if status in {"pending", "open"} and st.button("Annuler", key=f"cancel_ride_{request_id}", use_container_width=True):
                            try:
                                if ride.get("_storage") == "cloud":
                                    changed = cancel_ride_request_cloud(request_id, traveller_user_id)
                                else:
                                    changed = False
                                    with store["lock"]:
                                        for stored in store["items"]:
                                            if str(stored.get("id")) == request_id and stored.get("status") in {"pending", "open"}:
                                                stored["status"] = "cancelled"
                                                stored["cancelled_at"] = datetime.now().astimezone().isoformat()
                                                changed = True
                                                break
                                if changed:
                                    for saved in st.session_state.traveller_ride_history:
                                        if str(saved.get("id")) == request_id:
                                            saved["status"] = "cancelled"
                                            saved["cancelled_at"] = datetime.now().astimezone().isoformat()
                                    st.rerun()
                                else:
                                    st.warning("La course a déjà été prise ou annulée.")
                            except requests.RequestException:
                                st.warning("Réseau indisponible : la course n’a pas été annulée.")
        render_traveller_ride_status(st.session_state.get("active_user_id", "anonymous"))
        st.write("")
        st.markdown("### Votre reçu numérique")
        rc1, rc2 = st.columns([1.2, .8], gap="large")
        with rc1:
            st.markdown(
                f"<div class='receipt'><span class='pill'>Commande · {receipt['id']}</span>"
                f"<div style='margin:1rem 0 .25rem;font-weight:700;font-size:1.15rem'>{html.escape(receipt['route'])}</div>"
                f"<div class='fine'>Départ : {html.escape(receipt.get('pickup_point', ''))}<br>Arrivée : {html.escape(receipt.get('dropoff_point', ''))}</div>"
                f"<div class='fine'>{html.escape(receipt.get('taxi_type', 'Taxi'))} · {receipt.get('passenger_count', 1)} voyageur(s)</div>"
                f"<div class='fine'>{receipt['time']}</div><hr>"
                f"<div style='display:flex;justify-content:space-between'><span>Prix estimatif</span><b>{receipt['fare_display']}</b></div>"
                f"<div style='display:flex;justify-content:space-between;margin-top:.45rem'><span>Paiement choisi</span><b>{receipt['payment']}</b></div>"
                f"<div class='fine' style='margin-top:.8rem'>Montant chauffeur : {money(receipt['fare_mad'])}</div></div>",
                unsafe_allow_html=True,
            )
        with rc2:
            receipt_text = (
                f"TAXIYA — Reçu de démonstration\nRéférence : {receipt['id']}\n"
                f"Trajet : {receipt['route']}\nDate : {receipt['time']}\n"
                f"Départ : {receipt.get('pickup_point', '')}\nArrivée : {receipt.get('dropoff_point', '')}\n"
                f"Taxi : {receipt.get('taxi_type', 'Taxi')}\nVoyageurs : {receipt.get('passenger_count', 1)}\n"
                f"Payé : {receipt['fare_display']} ({receipt['currency']})\n"
                f"Montant chauffeur : {money(receipt['fare_mad'])}\nPaiement : {receipt['payment']}\n"
            )
            st.download_button("Télécharger le reçu", receipt_text, file_name=f"recu-{receipt['id']}.txt", mime="text/plain", use_container_width=True)
            if receipt.get("ride_request_status") == "cloud":
                st.success("Votre demande a été envoyée aux chauffeurs disponibles pour cette destination.")
            elif receipt.get("ride_request_status") == "memory":
                st.info("Votre demande est visible aux chauffeurs sur ce serveur. Configurez Supabase et la table ride_requests pour la partager entre serveurs et la conserver après redémarrage.")
            st.caption("Le prix est estimatif. Le paiement reste à confirmer avec le chauffeur.")

        with st.expander("⭐ Donner un avis", expanded=False):
            if st.session_state.get("last_review_id") == receipt["id"]:
                st.success("Merci pour votre avis.")
            with st.form(f"driver_review_{receipt['id']}"):
                stars = st.radio(
                    "Votre note",
                    [1, 2, 3, 4, 5],
                    index=4,
                    format_func=lambda value: "★" * value + "☆" * (5 - value),
                    horizontal=True,
                )
                review_comment = st.text_area("Votre commentaire", max_chars=500, placeholder="Votre avis sur le trajet…")
                review_submit = st.form_submit_button("Envoyer mon avis", type="primary")
            if review_submit:
                if not review_comment.strip():
                    st.warning("Ajoutez un commentaire pour envoyer votre avis.")
                else:
                    st.session_state.reviews.append({
                        "ride_id": receipt["id"],
                        "stars": stars,
                        "comment": review_comment.strip(),
                    })
                    st.session_state.last_review_id = receipt["id"]
                    st.rerun()

        with st.expander("⚠️ Signaler un problème", expanded=False):
            if st.session_state.get("last_report_id") != receipt["id"]:
                with st.form(f"traveller_report_{receipt['id']}"):
                    report_kind = st.selectbox(
                        "Motif",
                        ["Retard · تأخير", "Prix · الثمن", "Conduite · السياقة", "Sécurité · السلامة", "Autre · شي حاجة أخرى"],
                        key=f"traveller_report_kind_{receipt['id']}",
                    )
                    report_note = st.text_input("Détail facultatif", max_chars=240, key=f"traveller_report_note_{receipt['id']}")
                    report_submit = st.form_submit_button("Envoyer le signalement · صيفط البلاغ")
                if report_submit:
                    st.session_state.ride_reports.append({
                        "ride_id": receipt["id"], "by": "traveller", "kind": report_kind,
                        "note": report_note.strip(), "created_at": datetime.now().astimezone().isoformat(),
                    })
                    st.session_state.last_report_id = receipt["id"]
                    st.rerun()
            else:
                st.success("Signalement enregistré · البلاغ تسجل")

elif mode == "🚕 Chauffeur":
    is_darija = st.session_state.get("driver_interface_language", "Français") == "Darija"
    t = lambda french, darija: darija if is_darija else french
    if is_real_user and supabase_storage_configured() and not st.session_state.get("driver_history_loaded"):
        if not st.session_state.get("driver_history_attempted"):
            st.session_state.driver_history_attempted = True
            try:
                cloud_entries = load_driver_entries_cloud(st.session_state.active_user_id)
            except (requests.RequestException, ValueError, KeyError, TypeError):
                st.session_state.driver_history_unavailable = True
            else:
                current_ids = {entry["id"] for entry in st.session_state.driver_voice_entries}
                st.session_state.driver_voice_entries = [
                    entry for entry in cloud_entries if entry["id"] not in current_ids
                ] + st.session_state.driver_voice_entries
                st.session_state.driver_history_loaded = True
                st.session_state.driver_history_unavailable = False
        if st.session_state.get("driver_history_unavailable"):
            st.warning(t("Vos dernières saisies ne sont pas disponibles pour le moment.", "آخر التسجيلات ما باينينش دابا."))
            if st.button(t("🔁 Réessayer", "🔁 عاود"), key="retry_driver_history"):
                st.session_state.driver_history_attempted = False
                st.rerun()

    finance_user_id = st.session_state.get("active_user_id", "demo")
    if st.session_state.get("driver_finance_user_id") != finance_user_id:
        st.session_state.driver_finance_records = []
        st.session_state.driver_finance_user_id = finance_user_id
        st.session_state.driver_finance_loaded = False
        st.session_state.driver_finance_attempted = False
        st.session_state.driver_finance_unavailable = False
    if is_real_user and supabase_storage_configured() and not st.session_state.get("driver_finance_loaded"):
        if not st.session_state.get("driver_finance_attempted"):
            st.session_state.driver_finance_attempted = True
            try:
                cloud_finance = load_driver_finance_cloud(finance_user_id)
            except (requests.RequestException, ValueError, KeyError, TypeError):
                st.session_state.driver_finance_unavailable = True
            else:
                queued = [record for record in st.session_state.driver_finance_records if not record.get("saved")]
                queued_ids = {record["id"] for record in queued}
                st.session_state.driver_finance_records = [record for record in cloud_finance if record["id"] not in queued_ids] + queued
                st.session_state.driver_finance_loaded = True
                st.session_state.driver_finance_unavailable = False

    header("", t("Espace chauffeur", "فضاء السائق"), "")
    driver_notice = st.session_state.pop("driver_action_notice", None)
    if driver_notice:
        notice_type, notice_text = driver_notice
        getattr(st, notice_type)(notice_text)
    top_language_col, top_status_col, top_earnings_col = st.columns([1.05, 1.15, 1.2])
    with top_language_col:
        driver_language = st.selectbox(
            t("Langue", "اللغة"), ["Français", "Darija"],
            format_func=lambda value: "FR" if value == "Français" else "عربي",
            key="driver_interface_language",
        )
    is_darija = driver_language == "Darija"
    t = lambda french, darija: darija if is_darija else french
    active_ride = None
    driver_user_id = st.session_state.get("active_user_id", "driver")
    if st.session_state.get("accepted_ride_request_id"):
        store = shared_ride_request_store()
        with store["lock"]:
            active_ride = next(
                (item.copy() for item in store["items"]
                 if str(item.get("id")) == str(st.session_state.accepted_ride_request_id)
                 and item.get("status") == "in_progress"),
                None,
            )
    if active_ride is None and supabase_storage_configured():
        try:
            active_ride = load_driver_active_ride_cloud(driver_user_id)
            if active_ride:
                st.session_state.accepted_ride_request_id = str(active_ride["id"])
        except requests.RequestException:
            pass
    with top_status_col:
        if st.session_state.pop("driver_mark_occupied", False):
            st.session_state.driver_available = False
        if st.session_state.pop("driver_mark_available", False):
            st.session_state.driver_available = True
        if active_ride:
            st.session_state.driver_available = False
        available = st.toggle(t("Libre pour une course", "متاح للكورسات"), value=True, key="driver_available")
        if active_ride:
            available = False
        status_label = t("EN LIGNE", "متصل") if available else t("HORS LIGNE", "ما متصلش")
        status_note = t("Les demandes de course sont visibles.", "طلبات الكورسات باينين ليك.") if available else t("Vous ne recevez pas de demandes.", "ما غاديش يوصلك طلب دابا.")
        status_class = "is-online" if available else "is-offline"
        st.markdown(
            f"<div class='driver-status {status_class}'><span class='driver-status-dot'></span>"
            f"<div><b>{status_label}</b><small>{status_note}</small></div></div>",
            unsafe_allow_html=True,
        )
    if active_ride:
        st.markdown(
            f"<div class='card' style='margin:.5rem 0'><b>{t('Course en cours', 'الكورسة خدامة')}</b><br>"
            f"{html.escape(active_ride.get('origin_city', ''))} → {html.escape(active_ride.get('destination_city', ''))} · "
            f"<span class='fare'>{money(float(active_ride.get('fare_mad', 0) or 0))}</span></div>",
            unsafe_allow_html=True,
        )
        if st.button(t("✅ Terminer la course", "✅ ساليت الكورسة"), key="finish_accepted_ride", type="primary", use_container_width=True):
            ride_id = str(active_ride["id"])
            fare = float(active_ride.get("fare_mad", 0) or 0)
            finance_status = record_driver_finance(
                "revenue", "course", fare, date.today().isoformat(),
                note=f"Course {active_ride.get('origin_city', '')} → {active_ride.get('destination_city', '')}",
                record_id=f"ride-{ride_id}",
            )
            record_driver_activity_entry(
                "ride_completed",
                f"Course terminée · {active_ride.get('origin_city', '')} → {active_ride.get('destination_city', '')} · {money(fare)}",
                record_id=f"ride-done-{ride_id}",
            )
            try:
                if active_ride.get("_storage") == "cloud" or (is_real_user and supabase_storage_configured()):
                    completed = complete_ride_request_cloud(ride_id, driver_user_id)
                else:
                    completed = False
                    store = shared_ride_request_store()
                    with store["lock"]:
                        for item in store["items"]:
                            if str(item.get("id")) == ride_id and item.get("status") == "in_progress" and item.get("driver_user_id") == driver_user_id:
                                item["status"] = "completed"
                                item["completed_at"] = datetime.now().astimezone().isoformat()
                                completed = True
                                break
            except requests.RequestException:
                completed = False
            if completed:
                st.session_state.pop("accepted_ride_request_id", None)
                st.session_state.driver_mark_available = True
                st.session_state.driver_action_notice = ("success", t("Course terminée · gains ajoutés automatiquement.", "سالّيتي الكورسة · تزادو الفلوس بوحدهم."))
                st.rerun()
            else:
                st.warning(t("La course reste en cours : vérifiez la connexion puis réessayez.", "الكورسة باقية خدامة: تأكد من الريزو وعاود."))
    top_today = date.today().isoformat()
    top_today_rows = [row for row in st.session_state.driver_finance_records if row.get("day") == top_today]
    top_net = sum(float(row["amount"]) if row["record_type"] == "revenue" else -float(row["amount"]) for row in top_today_rows)
    with top_earnings_col:
        st.metric(t("Gains nets du jour", "الصافي اليوم"), money(top_net))
    driver_courses_tab, driver_gains_tab, driver_translator_tab = st.tabs([
        t("🚕 Courses", "🚕 الكورسات"),
        t("💰 Mes gains", "💰 فلوسي"),
        t("🗣️ Traducteur", "🗣️ الترجمة"),
    ])
    with driver_courses_tab:
        driver_vehicle_type = st.radio(
            t("Mon taxi", "نوع الطاكسي"),
            ["Petit taxi", "Grand taxi"],
            format_func=lambda value: t(value, "طاكسي صغير" if value == "Petit taxi" else "طاكسي كبير"),
            horizontal=True,
            key="driver_vehicle_type",
        )
        avoid_tolls = st.toggle(
            t("Éviter les péages dans Waze", "بلا أوطروط فـ Waze"),
            value=False,
            key="driver_waze_avoid_tolls",
        )

        try:
            driver_city_data = load_cities()
            driver_city_names = sorted({city["name"] for city in driver_city_data.values()}, key=str.casefold)
        except (requests.RequestException, ValueError, KeyError):
            driver_city_data = {
                name: {"name": name, "lat": point[0], "lon": point[1]}
                for name, point in FALLBACK_CITIES.items()
            }
            driver_city_names = sorted(driver_city_data, key=str.casefold)
        if not driver_city_names:
            driver_city_names = ["Casablanca", "Rabat"]
        default_city_index = next((index for index, name in enumerate(driver_city_names) if name.casefold() == "casablanca"), 0)
        current_city_col, target_city_col = st.columns(2) if driver_vehicle_type == "Grand taxi" else (st.container(), None)
        with current_city_col:
            driver_current_city = st.selectbox(
                t("Ma ville", "المدينة ديالي"), driver_city_names,
                index=default_city_index, key="driver_current_city",
            )
        if target_city_col is not None:
            with target_city_col:
                driver_target_city = st.selectbox(
                    t("Ma ligne · destination", "الخط · الوجهة"), driver_city_names,
                    index=min(default_city_index + 1, len(driver_city_names) - 1),
                    key="driver_target_city",
                    help=t("Les commandes de cette ligne s’affichent.", "غادي يبانوا طلبات هاد الخط."),
                )
        else:
            driver_target_city = None
        st.caption(t("Les nouvelles commandes s’actualisent automatiquement.", "الطلبات الجديدة كيتحدّثو بوحدهم."))
        st.markdown("<div id='driver-rides'></div>", unsafe_allow_html=True)

        @st.fragment(run_every="15s")
        def render_driver_ride_requests(origin_city, destination_city, taxi_kind, avoid_tolls):
            available_ride_requests = []
            cloud_error = False
            if supabase_storage_configured():
                try:
                    available_ride_requests.extend(
                        {**item, "_storage": "cloud"} for item in load_open_ride_requests_cloud()
                    )
                except requests.RequestException:
                    cloud_error = True
            store = shared_ride_request_store()
            with store["lock"]:
                local_requests = [item.copy() for item in store["items"] if item.get("status") in {"pending", "open"}]
            cloud_ids = {str(item["id"]) for item in available_ride_requests}
            available_ride_requests.extend(
                {**item, "_storage": "memory"}
                for item in local_requests if str(item["id"]) not in cloud_ids
            )
            if cloud_error and not local_requests:
                st.warning(t("Les commandes ne sont pas disponibles. Vérifiez la connexion.", "الطلبات ما بايناش دابا. تأكد من الريزو."))
            matching_requests = [
                request for request in available_ride_requests
                if request.get("origin_city", "").casefold() == origin_city.casefold()
                and (
                    destination_city is None
                    or request.get("destination_city", "").casefold() == destination_city.casefold()
                )
                and request.get("taxi_type") == taxi_kind
                and str(request.get("id")) not in st.session_state.setdefault("ignored_ride_request_ids", [])
            ]
            matching_requests.sort(key=lambda request: request.get("created_at", ""), reverse=True)
            with st.container(border=True):
                list_title = t("Demandes dans ma ville", "طلبات فالمدينة ديالي") if destination_city is None else t("Demandes sur ma ligne", "طلبات فالخط ديالي")
                st.markdown(f"### 🛎️ {list_title} · {len(matching_requests)}")
                if not matching_requests:
                    st.caption(t("Aucune demande ouverte ne correspond à votre ville/ligne et à votre taxi.", "ما كاين حتى طلب مفتوح مناسب للمدينة ولا الخط ديالك والطاكسي."))
                for ride_request in matching_requests:
                    request_id = str(ride_request["id"])
                    city_lookup = {item["name"].casefold(): item for item in driver_city_data.values()}
                    origin_data = city_lookup.get(ride_request["origin_city"].casefold())
                    destination_data = city_lookup.get(ride_request["destination_city"].casefold())
                    route_estimate = ""
                    if origin_data and destination_data:
                        estimated_km = max(3, haversine_km(origin_data, destination_data) * 1.25)
                        estimated_minutes = max(10, round(estimated_km * 2.5))
                        route_estimate = f" · {estimated_km:.0f} km · {estimated_minutes} min"
                    card_col, waze_col, accept_col, ignore_col = st.columns([3, 1.1, 1, 1])
                    with card_col:
                        st.markdown(
                            f"<div class='card' style='padding:1rem;margin-bottom:.4rem'>"
                            f"<div style='font-size:1.45rem;font-weight:800'>{html.escape(ride_request['origin_city'])} · {html.escape(ride_request['pickup_point'])}</div>"
                            f"<div style='font-size:1.2rem'>🏁 {html.escape(ride_request['destination_city'])} · {html.escape(ride_request['dropoff_point'])}</div>"
                            f"<div style='font-size:1.05rem'>👥 {int(ride_request['passenger_count'])} · 🚕 {html.escape(ride_request['taxi_type'])}{html.escape(route_estimate)}</div>"
                            f"<div class='fare' style='font-size:2rem;margin-top:.2rem'>{money(float(ride_request['fare_mad']))}</div></div>",
                            unsafe_allow_html=True,
                        )
                    with waze_col:
                        pickup_destination = f"{ride_request['pickup_point']}, {ride_request['origin_city']}, Maroc"
                        st.link_button(
                            "🧭 Waze",
                            waze_deep_link(pickup_destination, avoid_tolls),
                            use_container_width=True,
                        )
                    with accept_col:
                        if st.button(t("Accepter", "قبل"), key=f"accept_ride_{request_id}", type="primary", use_container_width=True):
                            try:
                                if ride_request.get("_storage") == "cloud":
                                    accepted = accept_ride_request_cloud(request_id, st.session_state.get("active_user_id", "driver"))
                                else:
                                    accepted = False
                                    store = shared_ride_request_store()
                                    with store["lock"]:
                                        for stored_request in store["items"]:
                                            if stored_request["id"] == request_id and stored_request.get("status") in {"pending", "open"}:
                                                stored_request["status"] = "in_progress"
                                                stored_request["driver_user_id"] = st.session_state.get("active_user_id", "driver")
                                                stored_request["accepted_at"] = datetime.now().astimezone().isoformat()
                                                stored_request["started_at"] = stored_request["accepted_at"]
                                                accepted = True
                                                break
                            except requests.RequestException:
                                accepted = False
                            if accepted:
                                st.session_state.accepted_ride_request_id = request_id
                                st.session_state.driver_mark_occupied = True
                                st.rerun()
                            else:
                                st.warning(t("Cette commande a déjà été prise ou la connexion a échoué.", "شي سائق آخر قبل الطلب ولا الريزو مقطوع."))
                    with ignore_col:
                        if st.button(t("Ignorer", "تجاوز"), key=f"ignore_ride_{request_id}", use_container_width=True):
                            ignored_ids = st.session_state.setdefault("ignored_ride_request_ids", [])
                            if request_id not in ignored_ids:
                                ignored_ids.append(request_id)
                            st.rerun()
                if not supabase_storage_configured():
                    st.caption(t("Mode démonstration : commandes partagées entre les sessions ouvertes sur ce serveur.", "نسخة تجريبية: الطلبات كيتشاركو بين الجلسات المفتوحة فهاد السيرفر."))

        if available:
            render_driver_ride_requests(driver_current_city, driver_target_city, driver_vehicle_type, avoid_tolls)
        else:
            st.info(t("Passez en mode Disponible pour recevoir les commandes.", "خاصك تكون متاح باش يبانولك الطلبات."))

        if driver_vehicle_type == "Petit taxi":
            st.markdown("<div id='driver-radar'></div>", unsafe_allow_html=True)
            st.markdown(f"## 📡 {t('Radar de demande', 'فين كاين الطلب')}")
            st.caption(t(
                "3 repères conseillés autour de vous. Indications estimatives, sans données de trafic en direct.",
            "3 بلايص مقترحة فالمدينة. غير مؤشرات، ماشي معلومات مباشرة على الزحام."
            ))
            signal_labels = {
                "Heure de pointe matin": t("Pointe du matin", "الزحام ديال الصباح"),
                "Heure de pointe soir": t("Pointe du soir", "الزحام ديال العشية"),
                "Pluie": t("Pluie", "الشتا"), "Gare": t("Gare", "المحطة"),
                "Événement": t("Événement", "شي تظاهرة"),
            }
            demand_signals = st.multiselect(
                t("Autour de moi", "شنو كاين حدّاك؟"),
                list(signal_labels),
                format_func=lambda value: signal_labels[value],
                default=["Heure de pointe matin", "Gare"],
                key="small_taxi_demand_signals",
            )
            recommended_zones = [
                (zone, details, len(set(details["signals"]).intersection(demand_signals)))
                for zone, details in SMALL_TAXI_DEMAND_ZONES.items()
                if SMALL_TAXI_ZONE_CITIES.get(zone) == driver_current_city
                and set(details["signals"]).intersection(demand_signals)
            ]
            recommended_zones.sort(key=lambda item: item[2], reverse=True)
            if not recommended_zones:
                generic_points = points_for_city(driver_current_city)
                recommended_zones = [
                    (point, {"reason": t("Repère officiel ou central de la ville.", "بلاصة معروفة ولا وسط المدينة.")}, 0)
                    for point in generic_points[:3]
                ]
            else:
                known_zone_names = {zone for zone, _details, _score in recommended_zones}
                for point in points_for_city(driver_current_city):
                    if len(recommended_zones) >= 3:
                        break
                    if point not in known_zone_names:
                        recommended_zones.append((
                            point,
                            {"reason": t("Repère central à proximité.", "بلاصة معروفة قريبة." )},
                            0,
                        ))
            for zone, details, score in recommended_zones[:3]:
                zone_name, darija_reason = SMALL_TAXI_DEMAND_ZONES_DARIJA.get(zone, (zone, details["reason"]))
                zone_reason = darija_reason if is_darija else details["reason"]
                badge = t("Demande estimée forte", "الطلب متوقع يكون طالع") if score >= 2 else t("Repère utile", "بلاصة معروفة")
                st.markdown(
                    f"<div class='card' style='margin:.4rem 0'><b>📍 {html.escape(zone_name)}</b> · {html.escape(badge)}<br>"
                    f"{html.escape(zone_reason)}</div>",
                    unsafe_allow_html=True,
                )
            gps_destination = recommended_zones[0][0] if recommended_zones else "taxi " + driver_current_city
            gps_url = waze_deep_link(f"{gps_destination}, {driver_current_city}, Maroc", avoid_tolls)
            st.link_button(t("🧭 Ouvrir dans Waze", "🧭 حلّ Waze"), gps_url, use_container_width=True)
        else:
            st.markdown(f"## 🚕 {t('Ligne et places', 'الخط والبلايص')}")
            pending_seats = st.session_state.pop("driver_grand_taxi_seats_pending", None)
            if pending_seats is not None:
                st.session_state.grand_taxi_available_seats = pending_seats
            grand_line_label = lambda value: GRAND_TAXI_LINES_DARIJA[value] if is_darija else value
            line_col, departure_col = st.columns(2)
            with line_col:
                grand_line = st.selectbox(t("Ligne", "الخط"), GRAND_TAXI_LINES, format_func=grand_line_label, key="grand_taxi_line")
                route_fares = {
                    "Casablanca ↔ Rabat": 40, "Rabat ↔ Kénitra": 25,
                    "Tanger ↔ Tétouan": 30, "Fès ↔ Meknès": 25,
                    "Marrakech ↔ Essaouira": 80,
                }
                if st.session_state.get("grand_taxi_last_line") != grand_line:
                    st.session_state.grand_taxi_last_line = grand_line
                    st.session_state.grand_taxi_fare_per_passenger = float(route_fares.get(grand_line, 30))
                    st.session_state.grand_taxi_available_seats = 6
                if grand_line == "Autre ligne fixe":
                    grand_line = st.text_input(t("Nom de la ligne", "سمية الخط"), key="grand_taxi_custom_line").strip() or t("Ligne à préciser", "خط للتحديد")
            with departure_col:
                grand_departure = st.time_input(
                    t("Départ", "وقت الخروج"),
                    value=datetime.now().time().replace(second=0, microsecond=0),
                    key="grand_taxi_departure_time",
                )
            capacity_col, seats_col, fare_col = st.columns(3)
            with capacity_col:
                vehicle_capacity = st.number_input(t("Places au total", "البلايص كاملين"), min_value=1, max_value=8, value=6, step=1, key="grand_taxi_capacity")
            with seats_col:
                if st.session_state.get("grand_taxi_available_seats", 6) > int(vehicle_capacity):
                    st.session_state.grand_taxi_available_seats = int(vehicle_capacity)
                available_seats = st.number_input(t("Places libres", "البلايص الخاويين"), min_value=0, max_value=int(vehicle_capacity), value=min(6, int(vehicle_capacity)), step=1, key="grand_taxi_available_seats")
            with fare_col:
                fare_per_passenger = st.number_input(t("Prix par personne (MAD)", "الثمن لكل راكب (درهم)"), min_value=0.0, step=5.0, key="grand_taxi_fare_per_passenger")
            open_seat_revenue = available_seats * fare_per_passenger
            st.metric(t("Recette des places libres", "مدخول البلايص الخاويين"), money(open_seat_revenue))
            if st.button(t("Enregistrer les places", "سجل البلايص"), key="update_grand_taxi_departure", type="primary", use_container_width=True):
                departure_record = {
                    "line": grand_line,
                    "departure": grand_departure.strftime("%H:%M"),
                    "capacity": int(vehicle_capacity),
                    "available_seats": int(available_seats),
                    "fare_per_passenger": float(fare_per_passenger),
                }
                st.session_state.driver_grand_departures = [
                    record for record in st.session_state.driver_grand_departures
                    if not (record["line"] == grand_line and record["departure"] == departure_record["departure"])
                ] + [departure_record]
                st.success(t("Départ enregistré.", "الخروج تسجل."))
            if st.session_state.driver_grand_departures:
                with st.expander(t("Départs enregistrés", "الخروجات المسجلة")):
                    for record in st.session_state.driver_grand_departures[-5:]:
                        st.markdown(
                            f"**{html.escape(grand_line_label(record['line']))} · {record['departure']}** — "
                            f"{record['available_seats']}/{record['capacity']} {t('places libres', 'بلاصة خاوية')} · "
                            f"{money(record['fare_per_passenger'])} {t('par personne', 'لكل راكب')}"
                        )
            st.caption(t("Confirmez le départ et le prix avant de partir.", "تأكد من وقت الخروج والثمن قبل ما تمشي."))

        st.markdown(f"### 🗺️ {t('Carte Waze et trafic', 'خريطة Waze والزحام')}")
        show_waze_map = st.toggle(
            t("Afficher la carte trafic", "بين الخريطة ديال الزحام"),
            value=False,
            key="driver_show_waze_map",
            help=t("La carte est chargée seulement à la demande pour économiser les données mobiles.", "الخريطة كتتحمل غير ملي كتطلبها باش نوفروا الأنترنت."),
        )
        if show_waze_map:
            city_data_for_map = next(
                (city for city in driver_city_data.values() if city["name"].casefold() == driver_current_city.casefold()),
                None,
            )
            if city_data_for_map:
                waze_map_url = (
                    "https://embed.waze.com/iframe?zoom=12"
                    f"&lat={float(city_data_for_map['lat']):.6f}&lon={float(city_data_for_map['lon']):.6f}&pin=1"
                )
                st.components.v1.iframe(waze_map_url, height=420, scrolling=False)
                st.caption(t(
                    "Trafic Waze indicatif pour le centre de la ville. Touchez Waze sur une course pour lancer l’itinéraire et la navigation vocale dans l’application Waze.",
                    "الزحام تقريبي فوسط المدينة. ضغط على Waze حدّ الطلب باش تبدا الطريق والصوت فالتطبيق.",
                ))
            else:
                st.info(t("Carte momentanément indisponible.", "الخريطة ما متوفراش دابا."))

        st.markdown(f"## 🎙️ {t('Parlez, je m’occupe du reste', 'هضر وأنا نسجل')}")
        st.caption(t(
            "Dites une recette, une dépense, une course, une destination ou le nombre de places libres. Ex. : « gasoil 200 dirhams », « recette 100 dirhams », « destination Rabat ».",
            "قول المدخول ولا المصروف ولا الكورسة ولا الوجهة ولا عدد البلايص الخاويين. مثال: « مازوط ميتين درهم »، « مدخول مية درهم »، « الوجهة الرباط »، « جوج بلايص خاويين »."
        ))

        def show_driver_voice_status(status):
            if status in {"saved", "session_only"}:
                action = st.session_state.get("driver_last_voice_action", {})
                kind = action.get("kind")
                amount = action.get("amount")
                if kind in {"expense", "revenue", "trip"} and amount is not None:
                    st.success(f"{t('Enregistré', 'تسجل')}: {money(amount)}")
                elif kind == "destination":
                    st.success(t("Destination reconnue. Vérifiez-la juste en dessous.", "تسمعات الوجهة. تأكد منها لتحت."))
                else:
                    st.success(t("C’est enregistré.", "تسجل."))
            elif status in {"pending", "pending_save"}:
                st.warning(t(
                    "Réseau faible : la saisie reste sur cet écran. Touchez « Réessayer l’envoi » quand la connexion revient.",
                    "الريزو ضعيف: التسجيل باقي فهاد الشاشة. ضغط على « عاود صيفط » ملي يرجع الريزو."
                ))
            elif status == "amount_missing":
                st.warning(t("J’ai reconnu la dépense ou la recette, mais pas le montant. Redites la phrase avec le prix.", "فهمت المصروف ولا المدخول، ولكن ما فهمتش الثمن. عاود الجملة وذكر المبلغ."))
            elif status == "unclassified":
                st.info(t("Je n’ai pas compris l’opération. Dites par exemple : « recette 100 dirhams », « gasoil 200 dirhams » ou « destination Rabat ».", "ما فهمتش العملية. قول مثلا: « مدخول مية درهم »، « مازوط ميتين درهم »، ولا « الوجهة الرباط »."))
            elif status == "seats_updated":
                st.success(t("Nombre de places libres mis à jour.", "تحدّث عدد البلايص الخاويين."))
            elif status == "network_error":
                st.warning(t("Connexion faible. Votre enregistrement reste prêt : réessayez.", "الريزو ضعيف. التسجيل باقي واجد: عاود."))
            elif status == "not_understood":
                st.warning(t("Je n’ai pas entendu. Rapprochez le téléphone et réessayez.", "ما سمعتش مزيان. قرب التليفون وعاود."))
            elif status == "bad_audio":
                st.warning(t("L’enregistrement n’est pas clair. Essayez encore.", "التسجيل ما واضحش. عاود."))

        voice_input_generation = st.session_state.get("driver_voice_input_generation", 0)
        if st.session_state.get("driver_pending_audio"):
            st.info(t("Votre phrase est gardée. Réessayez l’écoute quand le réseau revient.", "الجملة باقية محفوظة. عاود ملي يرجع الريزو."))
            retry_col, redo_col = st.columns(2)
            with retry_col:
                retry_voice_command = st.button(t("🔁 Réessayer", "🔁 عاود"), key="retry_driver_voice_command", type="primary", use_container_width=True)
            with redo_col:
                redo_voice_command = st.button(t("🎙️ Refaire", "🎙️ عاود التسجيل"), key="redo_driver_voice_command", use_container_width=True)
            if redo_voice_command:
                st.session_state.driver_pending_audio = None
                st.session_state.driver_pending_kind = None
                st.rerun()
            if retry_voice_command:
                with st.spinner(t("Écoute…", "كنسمع…")):
                    command_status = transcribe_pending_driver_command()
                show_driver_voice_status(command_status)
                if command_status == "seats_updated":
                    st.rerun()
        else:
            with st.form("driver_voice_command_form"):
                voice_command_audio = st.audio_input(
                    t("🎙️ Appuyez et dites votre opération", "🎙️ ضغط وهضر على العملية"),
                    sample_rate=16000,
                    key=f"driver_voice_command_audio_{voice_input_generation}",
                )
                save_voice_command = st.form_submit_button(
                    t("Enregistrer automatiquement", "سجل أوتوماتيكيا"),
                    type="primary",
                    use_container_width=True,
                )
            if save_voice_command:
                if voice_command_audio is None:
                    st.warning(t("Appuyez sur le micro et dites une phrase.", "ضغط على الميكرو وهضر."))
                else:
                    st.session_state.driver_pending_audio = voice_command_audio.getvalue()
                    st.session_state.driver_pending_kind = "AUTO"
                    st.session_state.driver_voice_input_generation = voice_input_generation + 1
                    with st.spinner(t("Je reconnais votre phrase…", "كنفهم الجملة ديالك…")):
                        command_status = transcribe_pending_driver_command()
                    show_driver_voice_status(command_status)
                    if command_status == "seats_updated":
                        st.rerun()

        last_voice_action = st.session_state.get("driver_last_voice_action", {})
        if last_voice_action:
            last_kind = last_voice_action.get("kind")
            last_text = last_voice_action.get("text", "")
            if last_kind == "destination" and st.session_state.get("driver_destination"):
                st.markdown(
                    f"<div class='card' style='font-size:1.1rem'>📍 {t('Destination', 'الوجهة')}: {html.escape(st.session_state.driver_destination)}</div>",
                    unsafe_allow_html=True,
                )
                if st.button(t("Confirmer la destination", "أكد الوجهة"), key="confirm_driver_destination", type="primary", use_container_width=True):
                    st.session_state.driver_destination_confirmed = True
                if st.session_state.get("driver_destination_confirmed"):
                    st.success(t("Destination confirmée.", "الوجهة تأكدات."))
            elif last_kind == "trip" and st.session_state.get("driver_course_draft"):
                st.markdown(
                    f"<div class='card' style='font-size:1.1rem'>🚕 {t('Course reconnue', 'الكورسة اللي تسمعات')}: {html.escape(last_text)}</div>",
                    unsafe_allow_html=True,
                )
                if st.button(t("Confirmer la course", "أكد الكورسة"), key="start_dictated_driver_course", type="primary", use_container_width=True):
                    st.session_state.driver_course_confirmed = True
                if st.session_state.get("driver_course_confirmed"):
                    st.success(t("Course confirmée et ajoutée au compteur.", "الكورسة تأكدات وتزادت فالعداد."))
            elif last_kind == "seats":
                st.success(t(
                    f"{last_voice_action.get('amount', 0)} place(s) libre(s) enregistrée(s).",
                    f"تسجلو {last_voice_action.get('amount', 0)} بلاصة خاوية."
                ))

        with st.container(border=True):
            st.markdown(f"### 🆘 {t('Aide et signalement', 'المساعدة والتبليغ')}")
            with st.form("driver_ride_report_form"):
                report_type = st.selectbox(
                    t("Que s’est-il passé ?", "شنو وقع؟"),
                    [t("Problème avec un client", "مشكل مع الراكب"), t("Problème de tarif", "مشكل فالثمن"), t("Sécurité", "السلامة"), t("Autre", "شي حاجة أخرى")],
                    key="driver_report_type",
                )
                report_detail = st.text_input(t("Détail facultatif", "تفاصيل (اختياري)"), max_chars=240, key="driver_report_detail")
                send_driver_report = st.form_submit_button(t("Envoyer", "صيفط"), type="primary", use_container_width=True)
            if send_driver_report:
                st.session_state.ride_reports.append({
                    "ride_id": "chauffeur-" + uuid.uuid4().hex[:8], "by": "driver", "kind": report_type,
                    "note": report_detail.strip(), "created_at": datetime.now().astimezone().isoformat(),
                })
                st.success(t("Votre signalement est enregistré.", "البلاغ ديالك تسجل."))

        unsaved_entries = [entry for entry in st.session_state.driver_voice_entries if not entry.get("saved")]
        if unsaved_entries and supabase_storage_configured() and is_real_user:
            if st.button(t("Réessayer l’envoi", "عاود صيفط"), key="sync_driver_entries", type="primary", use_container_width=True):
                try:
                    for entry in unsaved_entries:
                        save_driver_entry_cloud(entry)
                        entry["saved"] = True
                except (requests.RequestException, RuntimeError):
                    st.warning(t("Réseau indisponible. Réessayez plus tard.", "الريزو مقطوع. عاود من بعد."))
                else:
                    st.success(t("Les saisies sont enregistrées.", "التسجيلات تسجلو."))
        if st.session_state.driver_voice_entries:
            voice_kind_label = lambda kind: (
                t("Destination", "الوجهة") if kind.startswith("📍")
                else t("Course", "كورسة") if kind.startswith("🚕")
                else t("Dépense", "مصروف") if kind.startswith("💸")
                else kind
            )
            with st.expander(f"📋 {t('Historique vocal', 'التسجيلات')} · {len(st.session_state.driver_voice_entries)}"):
                for voice_entry in reversed(st.session_state.driver_voice_entries[-5:]):
                    save_state = t("Enregistrée", "تسجلات") if voice_entry.get("saved") else t("À synchroniser", "خاصها تترفع")
                    st.markdown(
                        f"<div class='card' style='font-size:1rem;margin-bottom:.5rem'>"
                        f"{html.escape(voice_kind_label(voice_entry['kind']))} · {voice_entry['time']} · {save_state}<br>"
                        f"{html.escape(voice_entry['text'])}</div>",
                        unsafe_allow_html=True,
                    )


    with driver_gains_tab:
        st.markdown("<div id='driver-gains'></div>", unsafe_allow_html=True)
        st.markdown(f"## 💰 {t('Mes gains', 'فلوسي')}")
        today_iso = date.today().isoformat()
        today_finance = [record for record in st.session_state.driver_finance_records if record.get("day") == today_iso]
        sample_finance = [record for record in today_finance if record.get("sample")]
        if sample_finance:
            if st.button(t("Retirer l’exemple", "حيد المثال"), key="remove_driver_finance_example"):
                st.session_state.driver_finance_records = [record for record in st.session_state.driver_finance_records if not record.get("sample")]
                st.rerun()
            st.caption(t("Exemple affiché", "مثال توضيحي"))
        elif not today_finance:
            if st.button(t("Charger un exemple de journée", "ورّيني نهار كمثال"), key="load_driver_finance_example", use_container_width=True):
                sample_rows = [
                    ("revenue", "cash", 420.0), ("revenue", "digital", 80.0),
                    ("expense", "fuel_diesel", 120.0), ("expense", "wash", 20.0),
                    ("revenue", "trip", 0.0), ("revenue", "trip", 0.0),
                ]
                for sample_index, (record_type, category, amount) in enumerate(sample_rows):
                    st.session_state.driver_finance_records.append({
                        "id": "sample-" + record_type + "-" + category + "-" + str(sample_index), "user_id": finance_user_id,
                        "record_type": record_type, "category": category, "amount": amount,
                        "day": today_iso, "note": "course: Exemple" if category == "trip" else "", "created_at": datetime.now().astimezone().isoformat(),
                        "saved": True, "sample": True,
                    })
                st.rerun()

        gross_today = sum(float(record["amount"]) for record in today_finance if record["record_type"] == "revenue")
        expenses_today = sum(float(record["amount"]) for record in today_finance if record["record_type"] == "expense")
        cash_today = sum(float(record["amount"]) for record in today_finance if record["record_type"] == "revenue" and record["category"] == "cash")
        trips_today = sum(
            1 for record in today_finance
            if record["record_type"] == "revenue" and (record["category"] == "trip" or record.get("note", "").startswith("course:"))
        )
        net_today = gross_today - expenses_today
        finance_cols = st.columns(4)
        finance_cols[0].metric(t("Recettes", "المداخيل"), money(gross_today), f"{t('Cash', 'كاش')} : {money(cash_today)}")
        finance_cols[1].metric(t("Frais", "المصاريف"), money(expenses_today))
        finance_cols[2].metric(t("Net en poche", "الصافي"), money(net_today))
        finance_cols[3].metric(t("Courses", "الكورسات"), str(trips_today))
        benefit_cols = st.columns(3)
        benefit_cols[0].metric(t("Commission TAXIYA · démo", "عمولة TAXIYA · تجريبية"), "0 %")
        benefit_cols[1].metric(t("Visibilité", "الظهور"), t("Demandes filtrées", "طلبات مناسبة"))
        benefit_cols[2].metric(t("Réductions carburant/entretien", "تخفيضات المازوط والصيانة"), t("Pas encore actives", "مازال ما كايناش"))
        st.caption(t(
            "La démo n’applique aucune commission. Les offres carburant et entretien seront ajoutées après accord avec des partenaires; aucune réduction n’est active actuellement.",
            "فالنسخة التجريبية ما كايناش عمولة. تخفيضات المازوط والصيانة غادي تزيد من بعد الاتفاق مع الشركاء؛ دابا ما كاين حتى تخفيض خدام."
        ))

        finance_generation = st.session_state.get("driver_finance_input_generation", 0)
        with st.expander(t("Saisie manuelle de secours", "الإدخال باليد إلا تعذر الصوت")):
            st.caption(t("Normalement, dictez simplement votre opération dans le micro.", "فالغالب غير هضر فالميكرو باش تسجل العملية."))
            with st.form(f"driver_quick_finance_form_{finance_generation}"):
                quick_amount = st.number_input(
                    t("Montant en dirhams", "المبلغ بالدرهم"), min_value=0.0, step=10.0,
                    key=f"driver_quick_amount_{finance_generation}",
                )
                quick_cols = st.columns(2)
                with quick_cols[0]:
                    add_cash = st.form_submit_button(t("＋ Recette cash", "＋ مدخول كاش"), use_container_width=True)
                    add_gasoil = st.form_submit_button(t("＋ Gasoil", "＋ مازوط"), use_container_width=True)
                    add_wash = st.form_submit_button(t("＋ Lavage", "＋ غسل الطاكسي"), use_container_width=True)
                    add_other = st.form_submit_button(t("＋ Autre frais", "＋ مصروف آخر"), use_container_width=True)
                with quick_cols[1]:
                    add_digital = st.form_submit_button(t("＋ Recette carte/mobile", "＋ مدخول بالكارت/التليفون"), use_container_width=True)
                    add_petrol = st.form_submit_button(t("＋ Essence", "＋ ليسانس"), use_container_width=True)
                    add_repair = st.form_submit_button(t("＋ Réparation", "＋ تصليح"), use_container_width=True)

        quick_action = None
        if add_cash:
            quick_action = ("revenue", "cash")
        elif add_digital:
            quick_action = ("revenue", "digital")
        elif add_gasoil:
            quick_action = ("expense", "fuel_diesel")
        elif add_petrol:
            quick_action = ("expense", "fuel_petrol")
        elif add_wash:
            quick_action = ("expense", "wash")
        elif add_repair:
            quick_action = ("expense", "repair")
        elif add_other:
            quick_action = ("expense", "other")
        if quick_action:
            if quick_amount <= 0:
                st.warning(t("Saisissez un montant supérieur à zéro.", "دخل مبلغ صحيح.") )
            else:
                record_type, category = quick_action
                record_status = record_driver_finance(record_type, category, quick_amount, today_iso)
                st.session_state.driver_finance_notice = (t("Enregistré", "تسجل"), record_status)
                st.session_state.driver_finance_input_generation = finance_generation + 1
                st.rerun()

        finance_notice = st.session_state.pop("driver_finance_notice", None)
        if finance_notice:
            notice_text, notice_status = finance_notice
            if notice_status == "saved":
                st.success(notice_text)
            elif notice_status == "pending":
                st.warning(f"{notice_text}. {t('Réseau faible : réessayez plus tard.', 'الريزو ضعيف: عاود من بعد.')}")
            else:
                st.success(notice_text)
        if st.session_state.get("driver_finance_unavailable"):
            st.warning(t("Les opérations précédentes ne sont pas disponibles pour le moment.", "العمليات اللي دازو ما باينينش دابا."))
            if st.button(t("Réessayer", "عاود"), key="retry_driver_finance"):
                st.session_state.driver_finance_attempted = False
                st.rerun()
        unsaved_finance = [record for record in st.session_state.driver_finance_records if not record.get("saved")]
        if unsaved_finance and supabase_storage_configured() and is_real_user:
            if st.button(t("Réessayer l’envoi", "عاود صيفط"), key="sync_driver_finance"):
                try:
                    for record in unsaved_finance:
                        save_driver_finance_cloud(record)
                        record["saved"] = True
                except requests.RequestException:
                    st.warning(t("Réseau indisponible : réessayez plus tard.", "الريزو مقطوع: عاود من بعد."))
                else:
                    st.success(t("Les montants sont enregistrés.", "المبالغ تسجلو."))
        if today_finance:
            with st.expander(t("📋 Dernières opérations", "📋 آخر العمليات")):
                for record in reversed(today_finance[-8:]):
                    if record["record_type"] == "revenue":
                        if record["category"] == "trip":
                            label = t("Course", "كورسة")
                        else:
                            method = t("cash", "كاش") if record["category"] == "cash" else t("carte/mobile", "كارت/التليفون")
                            label = t("Recette", "مدخول") + " · " + method
                    else:
                        expense_fr = {
                            "fuel_diesel": "Gasoil", "fuel_petrol": "Essence", "wash": "Lavage",
                            "repair": "Réparation", "other": "Autre frais",
                        }
                        expense_darija = {
                            "fuel_diesel": "مازوط", "fuel_petrol": "ليسانس", "wash": "غسل الطاكسي",
                            "repair": "تصليح", "other": "مصروف آخر",
                        }
                        label = t(expense_fr.get(record["category"], "Dépense"), expense_darija.get(record["category"], "مصروف"))
                    pending = " · " + t("Pas encore envoyé", "مازال ما تصيفطش") if not record.get("saved") and is_real_user and supabase_storage_configured() else ""
                    st.write(f"{label} — {money(record['amount'])}{pending}")

    with driver_translator_tab:
        st.markdown("<div id='driver-translator'></div>", unsafe_allow_html=True)
        st.write("")
        st.markdown(f"## 🌍 {t('Traduire pour le passager', 'ترجم للراكب')}")
        with st.form("driver_interpreter_form"):
            traveller_language = st.selectbox(
                t("Langue du passager", "لغة الراكب"), list(TRAVELLER_LANGUAGES.keys()),
                format_func=lambda value: TRAVELLER_LANGUAGES_DARIJA[value] if is_darija else value,
                key="traveller_language",
            )
            audio_clip = st.audio_input(t("🎙️ Appuyez et dites une phrase en darija", "🎙️ ضغط وهضر بالدارجة"), sample_rate=16000, key="driver_darija_audio")
            translate_now = st.form_submit_button(t("Traduire", "ترجم"), type="primary", use_container_width=True)

        if translate_now:
            st.session_state.pop("driver_interpreter_result", None)
            if audio_clip is None:
                st.warning(t("Enregistrez d’abord une phrase.", "سجل شي جملة اللول."))
            else:
                with st.spinner(t("Écoute et traduction…", "كنسمع ونترجم…")):
                    try:
                        spoken_darija = transcribe_darija_audio(audio_clip)
                        target_code, target_voice = TRAVELLER_LANGUAGES[traveller_language]
                        st.session_state.driver_interpreter_result = {
                            "source": spoken_darija,
                            "translation": "",
                            "language": traveller_language,
                            "voice": target_voice,
                            "target_code": target_code,
                        }
                    except sr.UnknownValueError:
                        st.error(t("Je n’ai pas compris. Parlez près du téléphone et réessayez.", "ما فهمتش. قرب للتليفون وعاود."))
                    except sr.RequestError:
                        st.error(t("Réseau indisponible. Réessayez dans un instant.", "الريزو مقطوع. عاود من بعد."))
                    else:
                        try:
                            translated_text, provider_name = translate_darija_text(spoken_darija, target_code)
                            st.session_state.driver_interpreter_result["translation"] = translated_text
                            st.session_state.driver_interpreter_result["provider"] = provider_name
                        except (TranslationUnavailable, ValueError) as error:
                            st.session_state.driver_translation_tech_error = str(error)
                            st.warning(t("Traduction indisponible pour le moment. Réessayez dans un instant.", "الترجمة ما خداماش دابا. عاود من بعد شوية."))

        result = st.session_state.get("driver_interpreter_result")
        if result:
            st.markdown(f"### 🗣️ {t('Phrase reconnue', 'الجملة اللي تسمعات')}")
            st.markdown(f"<div class='card' dir='rtl' style='font-size:1.35rem'>{html.escape(result['source'])}</div>", unsafe_allow_html=True)
            st.markdown(f"### 🌍 {html.escape(result['language'])}")
            if result["translation"]:
                direction = "rtl" if result["target_code"] == "ar" else "ltr"
                st.markdown(f"<div class='card' dir='{direction}' style='font-size:1.35rem;min-height:4.5rem'>{html.escape(result['translation'])}</div>", unsafe_allow_html=True)
                audio_player(result["translation"], result["target_code"], t("🔊 Faire écouter", "🔊 سمعو الترجمة"))
            else:
                st.markdown(
                    "<div class='card' style='font-size:1.1rem;min-height:4.5rem;color:#333'>"
                    f"{html.escape(t('La traduction apparaîtra ici.', 'الترجمة غادي تبان هنا.'))}</div>",
                    unsafe_allow_html=True,
                )
                if st.button(t("Réessayer", "عاود"), key="retry_driver_translation"):
                    try:
                        translated_text, provider_name = translate_darija_text(result["source"], result["target_code"])
                        result["translation"] = translated_text
                        result["provider"] = provider_name
                        st.rerun()
                    except (TranslationUnavailable, ValueError) as error:
                        st.session_state.driver_translation_tech_error = str(error)
                        st.warning(t("Traduction indisponible pour le moment. Réessayez dans un instant.", "الترجمة ما خداماش دابا. عاود من بعد شوية."))
        st.caption(t("Vérifiez la traduction avec le passager.", "تأكد من الترجمة مع الراكب."))

        with st.expander(t("Infos développeur", "معلومات تقنية")):
            st.caption("Les indices de demande sont indicatifs et ne sont pas reliés aux données météo, au trafic ou aux événements en direct.")
            st.caption("Les recettes et dépenses sont conservées après la session si Supabase est configuré et si la table driver_finance est créée. Les commandes vocales demandent aussi les tables d’historique prévues dans supabase_driver_entries.sql.")
            if st.session_state.get("driver_translation_tech_error"):
                st.code(st.session_state.driver_translation_tech_error)


else:
    if is_real_user and supabase_storage_configured() and not st.session_state.get("owner_history_loaded"):
        if not st.session_state.get("owner_history_attempted"):
            st.session_state.owner_history_attempted = True
            try:
                owner_cloud_records = load_owner_records_cloud(st.session_state.active_user_id)
            except (requests.RequestException, ValueError, KeyError, TypeError):
                st.session_state.owner_history_unavailable = True
            else:
                known_ids = {record["id"] for record in st.session_state.owner_records}
                st.session_state.owner_records = [
                    record for record in owner_cloud_records if record["id"] not in known_ids
                ] + st.session_state.owner_records
                st.session_state.owner_history_loaded = True
                st.session_state.owner_history_unavailable = False
        if st.session_state.get("owner_history_unavailable"):
            st.warning("Les données propriétaire n’ont pas pu être chargées. Réessayez quand le réseau revient.")
            if st.button("Recharger les données", key="retry_owner_history"):
                st.session_state.owner_history_attempted = False
                st.rerun()

    header("", "Vue d’ensemble", "Votre flotte, ses recettes et les prochaines alertes.")
    today = datetime.now().date()
    owner_notice = st.session_state.pop("owner_action_notice", None)
    if owner_notice:
        notice_type, notice_text = owner_notice
        getattr(st, notice_type)(notice_text)

    owner_data_view = st.radio(
        "Quelles données afficher ?",
        ["Mes données", "Exemple"],
        index=0 if is_real_user else 1,
        horizontal=True,
        format_func=lambda value: "Mes données enregistrées" if value == "Mes données" else "Exemple fictif",
        key="owner_data_source",
    )
    owner_demo_mode = owner_data_view == "Exemple"
    if owner_demo_mode and not st.session_state.owner_demo_records:
        st.session_state.owner_demo_records = build_owner_demo_records(today, st.session_state.get("active_user_id", "exemple"))
    owner_data = st.session_state.owner_demo_records if owner_demo_mode else st.session_state.owner_records
    if owner_demo_mode:
        st.info("Exemple fictif : vous pouvez essayer les écrans sans toucher à vos données enregistrées.")
    elif not is_real_user:
        st.info("Vos saisies restent dans cette session tant que la sauvegarde sécurisée n’est pas activée.")

    period_label = st.selectbox("Période du bilan", ["Aujourd’hui", "Cette semaine", "Ce mois"], key="owner_period")
    if period_label == "Aujourd’hui":
        period_start = today
    elif period_label == "Cette semaine":
        period_start = today - timedelta(days=today.weekday())
    else:
        period_start = today.replace(day=1)

    def owner_day(record, payload):
        value = payload.get("date") or payload.get("last_date")
        if not value:
            value = str(record.get("created_at", ""))[:10]
        try:
            return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()
        except ValueError:
            return None

    driver_profiles = {}
    for record in owner_data:
        payload = record.get("payload", {})
        if record.get("record_type") == "driver_profile":
            profile_id = payload.get("driver_id") or record["id"]
            driver_profiles[profile_id] = {**payload, "driver_id": profile_id}
    for record in owner_data:
        payload = record.get("payload", {})
        if record.get("record_type") != "driver_daily" or not payload.get("driver"):
            continue
        driver_name = payload["driver"].strip()
        vehicle = payload.get("vehicle", "").strip()
        profile_id = payload.get("driver_id") or uuid.uuid5(
            uuid.NAMESPACE_URL, f"driver:{driver_name.casefold()}:{vehicle.casefold()}"
        ).hex
        driver_profiles.setdefault(profile_id, {
            "driver_id": profile_id, "driver": driver_name, "vehicle": vehicle,
            "settlement_type": payload.get("settlement_type", "percentage"),
            "settlement_value": float(payload.get("settlement_value", 0) or 0),
        })
    sorted_driver_ids = sorted(driver_profiles, key=lambda key: driver_profiles[key].get("driver", "").casefold())

    linked_driver_finance = {}
    linked_driver_entries = {}
    finance_store = shared_driver_finance_store()
    entry_store = shared_driver_entry_store()
    for driver_id in sorted_driver_ids:
        profile = driver_profiles[driver_id]
        phone_value = profile.get("driver_phone", "")
        if not phone_value:
            continue
        try:
            normalized_phone = normalize_phone_number(phone_value)
        except ValueError:
            continue
        candidate_user_ids = ["phone:" + normalized_phone, "demo:" + normalized_phone]
        finance_rows = []
        entry_rows = []
        if owner_demo_mode or not is_real_user:
            with finance_store["lock"]:
                finance_rows = [row.copy() for row in finance_store["items"] if row.get("user_id") in candidate_user_ids]
            with entry_store["lock"]:
                entry_rows = [row.copy() for row in entry_store["items"] if row.get("user_id") in candidate_user_ids]
        elif supabase_storage_configured():
            for linked_user_id in candidate_user_ids:
                try:
                    finance_rows.extend(load_driver_finance_cloud(linked_user_id))
                    entry_rows.extend(load_driver_entries_cloud(linked_user_id))
                except (requests.RequestException, ValueError, KeyError, TypeError):
                    continue
        linked_driver_finance[driver_id] = finance_rows
        linked_driver_entries[driver_id] = entry_rows

    driver_daily_records = [record for record in owner_data if record.get("record_type") == "driver_daily"]
    maintenance_records = [record for record in owner_data if record.get("record_type") == "maintenance"]
    period_driver_records = [
        record for record in driver_daily_records
        if (owner_day(record, record.get("payload", {})) or date.min) >= period_start
        and (owner_day(record, record.get("payload", {})) or date.max) <= today
    ]
    period_maintenance_records = [
        record for record in maintenance_records
        if (owner_day(record, record.get("payload", {})) or date.min) >= period_start
        and (owner_day(record, record.get("payload", {})) or date.max) <= today
    ]
    manual_driver_days = {
        (str(record.get("payload", {}).get("driver_id") or ""), owner_day(record, record.get("payload", {})))
        for record in period_driver_records
    }
    linked_revenue_records = []
    for driver_id, rows in linked_driver_finance.items():
        profile = driver_profiles[driver_id]
        for row in rows:
            row_day = None
            try:
                row_day = datetime.strptime(str(row.get("day", ""))[:10], "%Y-%m-%d").date()
            except ValueError:
                continue
            if row.get("record_type") != "revenue" or not (period_start <= row_day <= today):
                continue
            if (str(driver_id), row_day) in manual_driver_days:
                continue
            linked_revenue_records.append((driver_id, row))
    period_revenue = (
        sum(float(record["payload"].get("amount", 0) or 0) for record in period_driver_records)
        + sum(float(row.get("amount", 0) or 0) for _driver_id, row in linked_revenue_records)
    )
    period_maintenance_cost = sum(float(record["payload"].get("cost", 0) or 0) for record in period_maintenance_records)
    linked_owner_share = 0.0
    for driver_id, row in linked_revenue_records:
        profile = driver_profiles[driver_id]
        amount = float(row.get("amount", 0) or 0)
        settlement_type = profile.get("settlement_type", "percentage")
        settlement_value = float(profile.get("settlement_value", 0) or 0)
        linked_owner_share += amount * settlement_value / 100 if settlement_type == "percentage" else min(amount, settlement_value)
    period_owner_share = (
        sum(float(record["payload"].get("owner_share", 0) or 0) for record in period_driver_records)
        + linked_owner_share
    )
    period_owner_paid = sum(
        float(record["payload"].get("owner_paid", record["payload"].get("owner_share", 0)) or 0)
        for record in period_driver_records
    )
    period_owner_due = max(0.0, period_owner_share - period_owner_paid)
    net_period = period_owner_paid - period_maintenance_cost
    vehicles_tracked = {
        profile.get("vehicle", "").strip() for profile in driver_profiles.values()
        if profile.get("vehicle", "").strip()
    } | {
        record.get("payload", {}).get("vehicle", "").strip() for record in maintenance_records
        if record.get("payload", {}).get("vehicle", "").strip()
    }
    latest_maintenance = {}
    latest_vehicle_km = {}
    for record in owner_data:
        payload = record.get("payload", {})
        vehicle = payload.get("vehicle", "").strip()
        if not vehicle:
            continue
        if record.get("record_type") == "maintenance":
            previous = latest_maintenance.get(vehicle)
            if previous is None or record.get("created_at", "") >= previous.get("created_at", ""):
                latest_maintenance[vehicle] = record
        elif record.get("record_type") == "vehicle_odometer" and payload.get("current_km") is not None:
            previous = latest_vehicle_km.get(vehicle)
            if previous is None or record.get("created_at", "") >= previous.get("created_at", ""):
                latest_vehicle_km[vehicle] = int(payload["current_km"])
    maintenance_alert_count = 0
    for vehicle, record in latest_maintenance.items():
        payload = record.get("payload", {})
        try:
            due_date = datetime.strptime(str(payload.get("next_due") or ""), "%Y-%m-%d").date()
        except ValueError:
            due_date = None
        current_km = latest_vehicle_km.get(vehicle, payload.get("current_km"))
        next_due_km = int(payload.get("next_due_km", 0) or 0)
        km_left = next_due_km - int(current_km) if next_due_km and current_km is not None else None
        if (due_date is not None and due_date <= today + timedelta(days=30)) or (km_left is not None and km_left <= 500):
            maintenance_alert_count += 1
    linked_user_to_driver = {}
    for driver_id, profile in driver_profiles.items():
        try:
            phone = normalize_phone_number(profile.get("driver_phone", ""))
        except ValueError:
            continue
        for linked_user_id in ("phone:" + phone, "demo:" + phone):
            linked_user_to_driver[linked_user_id] = driver_id
    active_driver_ids = set()
    ride_store = shared_ride_request_store()
    with ride_store["lock"]:
        for ride in ride_store["items"]:
            linked_driver = linked_user_to_driver.get(ride.get("driver_user_id"))
            if linked_driver and ride.get("status") == "in_progress":
                active_driver_ids.add(linked_driver)
    if is_real_user and supabase_storage_configured():
        for linked_user_id, linked_driver in linked_user_to_driver.items():
            try:
                if load_driver_active_ride_cloud(linked_user_id):
                    active_driver_ids.add(linked_driver)
            except requests.RequestException:
                continue
    dashboard_metrics = [
        ("Véhicules suivis", str(len(vehicles_tracked))),
        ("Taxis en course", str(len(active_driver_ids))),
        ("Recettes taxis", money(period_revenue)),
        ("Net propriétaire", money(net_period)),
        ("Entretien", money(period_maintenance_cost)),
        ("Alertes entretien", str(maintenance_alert_count)),
    ]
    dashboard_html = "".join(
        f"<div class='dashboard-kpi'><span>{html.escape(label)}</span><strong>{html.escape(value)}</strong></div>"
        for label, value in dashboard_metrics
    )
    st.markdown(f"<div class='dashboard-grid'>{dashboard_html}</div>", unsafe_allow_html=True)
    st.caption(
        f"Part prévue : {money(period_owner_share)} · À recevoir : {money(period_owner_due)}. "
        "Le net correspond au montant reçu par le propriétaire moins l’entretien."
    )

    def driver_id_for_payload(payload):
        name = payload.get("driver", "").strip()
        vehicle = payload.get("vehicle", "").strip()
        return payload.get("driver_id") or uuid.uuid5(
            uuid.NAMESPACE_URL, f"driver:{name.casefold()}:{vehicle.casefold()}"
        ).hex

    today_by_driver = {}
    week_by_driver = {}
    month_by_driver = {}
    period_share_by_driver = {}
    for record in driver_daily_records:
        payload = record.get("payload", {})
        driver_id = driver_id_for_payload(payload)
        record_day = owner_day(record, payload)
        amount = float(payload.get("amount", 0) or 0)
        if record_day == today:
            current = today_by_driver.setdefault(driver_id, {"amount": 0.0, "rides": 0})
            current["amount"] += amount
            current["rides"] += int(payload.get("rides", 0) or 0)
        if record_day and today - timedelta(days=today.weekday()) <= record_day <= today:
            week_by_driver[driver_id] = week_by_driver.get(driver_id, 0.0) + amount
        if record_day and record_day.replace(day=1) == today.replace(day=1):
            month_by_driver[driver_id] = month_by_driver.get(driver_id, 0.0) + amount
        if record_day and period_start <= record_day <= today:
            period_share_by_driver[driver_id] = period_share_by_driver.get(driver_id, 0.0) + float(payload.get("owner_share", 0) or 0)

    for profile_id, rows in linked_driver_finance.items():
        profile = driver_profiles[profile_id]
        for row in rows:
            try:
                record_day = datetime.strptime(str(row.get("day", ""))[:10], "%Y-%m-%d").date()
            except ValueError:
                continue
            if row.get("record_type") != "revenue":
                continue
            amount = float(row.get("amount", 0) or 0)
            if (profile_id, record_day) in manual_driver_days:
                continue
            if record_day == today:
                current = today_by_driver.setdefault(profile_id, {"amount": 0.0, "rides": 0})
                current["amount"] += amount
                if row.get("category", "").casefold() in {"course", "trip"}:
                    current["rides"] += 1
            if today - timedelta(days=today.weekday()) <= record_day <= today:
                week_by_driver[profile_id] = week_by_driver.get(profile_id, 0.0) + amount
            if record_day.replace(day=1) == today.replace(day=1):
                month_by_driver[profile_id] = month_by_driver.get(profile_id, 0.0) + amount
            if period_start <= record_day <= today:
                settlement_type = profile.get("settlement_type", "percentage")
                settlement_value = float(profile.get("settlement_value", 0) or 0)
                owner_share = amount * settlement_value / 100 if settlement_type == "percentage" else min(amount, settlement_value)
                period_share_by_driver[profile_id] = period_share_by_driver.get(profile_id, 0.0) + owner_share

    st.markdown("## 👥 Chauffeurs et recettes")
    st.caption("Ajoutez chaque chauffeur une fois, puis choisissez son nom pour enregistrer sa journée.")
    with st.expander("＋ Ajouter un chauffeur", expanded=not bool(driver_profiles)):
        settlement_type = st.selectbox(
            "Accord propriétaire / chauffeur",
            ["percentage", "fixed_daily"],
            format_func=lambda value: "Part de recette (%)" if value == "percentage" else "Montant fixe par jour (MAD)",
            key="owner_new_settlement_type",
        )
        with st.form("owner_add_driver_profile_form"):
            new_driver_name = st.text_input("Nom du chauffeur", key="owner_new_driver_name")
            new_driver_vehicle = st.text_input("Véhicule / matricule", key="owner_new_driver_vehicle")
            new_driver_phone = st.text_input("Téléphone du compte chauffeur (pour relier ses courses)", placeholder="+212 6 12 34 56 78", key="owner_new_driver_phone")
            settlement_value = st.number_input(
                "Pourcentage de la recette" if settlement_type == "percentage" else "Montant journalier (MAD)",
                min_value=0.0, max_value=100.0 if settlement_type == "percentage" else 10000.0,
                step=1.0 if settlement_type == "percentage" else 50.0,
                key=f"owner_new_settlement_value_{settlement_type}",
            )
            save_new_driver = st.form_submit_button("Ajouter le chauffeur", type="primary", use_container_width=True)
        if save_new_driver:
            if not new_driver_name.strip() or not new_driver_vehicle.strip():
                st.warning("Renseignez le nom et le véhicule.")
            else:
                normalized_driver_phone = ""
                if new_driver_phone.strip():
                    try:
                        normalized_driver_phone = normalize_phone_number(new_driver_phone)
                    except ValueError as error:
                        st.warning(str(error))
                        st.stop()
                profile_id = uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"driver:{new_driver_name.strip().casefold()}:{new_driver_vehicle.strip().casefold()}",
                ).hex
                profile_record_id = uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"{st.session_state.get('active_user_id', 'demo')}:driver-profile:{profile_id}",
                ).hex
                status = record_owner_action(
                    "driver_profile",
                    {
                        "driver_id": profile_id, "driver": new_driver_name.strip(),
                        "vehicle": new_driver_vehicle.strip(), "settlement_type": settlement_type,
                        "settlement_value": float(settlement_value), "driver_phone": normalized_driver_phone,
                    },
                    record_id=profile_record_id, demo=owner_demo_mode,
                )
                st.session_state.owner_action_notice = (
                    "success" if status in {"saved", "session_only"} else "warning",
                    "Chauffeur ajouté à la liste." if status != "pending" else "Réseau indisponible : réessayez l’enregistrement.",
                )
                st.rerun()

    if sorted_driver_ids:
        with st.form("owner_driver_daily_form"):
            selected_driver_id = st.selectbox(
                "Chauffeur · véhicule", sorted_driver_ids,
                format_func=lambda value: f"{driver_profiles[value].get('driver', '')} · {driver_profiles[value].get('vehicle', '')}",
                key="owner_selected_driver_id_demo" if owner_demo_mode else "owner_selected_driver_id_real",
            )
            selected_profile = driver_profiles[selected_driver_id]
            owner_driver_amount = st.number_input("Recette du jour (MAD)", min_value=0.0, step=50.0, key="owner_driver_amount")
            owner_driver_rides = st.number_input("Courses du jour", min_value=0, step=1, key="owner_driver_rides")
            owner_paid_amount = st.number_input("Déjà versé au propriétaire (MAD)", min_value=0.0, step=50.0, key="owner_driver_paid")
            save_driver_daily = st.form_submit_button("Enregistrer la journée", type="primary", use_container_width=True)
        if save_driver_daily:
            if owner_driver_amount <= 0:
                st.warning("Saisissez une recette supérieure à zéro.")
            else:
                share_type = selected_profile.get("settlement_type", "percentage")
                share_value = float(selected_profile.get("settlement_value", 0) or 0)
                owner_share = owner_driver_amount * share_value / 100 if share_type == "percentage" else min(owner_driver_amount, share_value)
                owner_record_id = uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"{st.session_state.get('active_user_id', 'demo')}:{today.isoformat()}:{selected_driver_id}",
                ).hex
                status = record_owner_action(
                    "driver_daily",
                    {
                        "date": today.isoformat(), "driver_id": selected_driver_id,
                        "driver": selected_profile.get("driver", ""), "vehicle": selected_profile.get("vehicle", ""),
                        "amount": float(owner_driver_amount), "rides": int(owner_driver_rides),
                        "settlement_type": share_type, "settlement_value": share_value,
                        "owner_share": owner_share, "owner_paid": float(owner_paid_amount),
                    },
                    record_id=owner_record_id, demo=owner_demo_mode,
                )
                st.session_state.owner_action_notice = (
                    "success" if status in {"saved", "session_only"} else "warning",
                    f"Journée enregistrée. Part propriétaire : {money(owner_share)}" if status != "pending" else "Réseau indisponible : réessayez l’enregistrement.",
                )
                st.rerun()

        comparison_rows = []
        for driver_id in sorted_driver_ids:
            profile = driver_profiles[driver_id]
            today_data = today_by_driver.get(driver_id, {"amount": 0.0, "rides": 0})
            period_driver_rows = [
                record for record in period_driver_records
                if driver_id_for_payload(record.get("payload", {})) == driver_id
            ]
            driver_share = period_share_by_driver.get(driver_id, 0.0)
            driver_paid = sum(
                float(record["payload"].get("owner_paid", record["payload"].get("owner_share", 0)) or 0)
                for record in period_driver_rows
            )
            comparison_rows.append({
                "Chauffeur": profile.get("driver", ""), "Véhicule": profile.get("vehicle", ""),
                "Recette aujourd’hui (MAD)": today_data["amount"], "Courses aujourd’hui": today_data["rides"],
                "Cette semaine (MAD)": week_by_driver.get(driver_id, 0.0),
                "Ce mois (MAD)": month_by_driver.get(driver_id, 0.0),
                "Part propriétaire (MAD)": period_share_by_driver.get(driver_id, 0.0),
                "Versé (MAD)": driver_paid,
                "Reste à verser (MAD)": max(0.0, driver_share - driver_paid),
            })
        comparison_df = pd.DataFrame(comparison_rows)
        st.dataframe(comparison_df, hide_index=True, use_container_width=True)
        export_df = comparison_df.copy()
        export_df["Période"] = period_label
        export_df["Recettes totales taxis (MAD)"] = period_revenue
        export_df["Encaissé propriétaire (MAD)"] = period_owner_paid
        export_df["Entretien total période (MAD)"] = period_maintenance_cost
        export_df["Résultat net propriétaire (MAD)"] = net_period
        export_df["À recevoir (MAD)"] = period_owner_due
        export_col, whatsapp_col = st.columns(2)
        with export_col:
            st.download_button(
                "Télécharger le bilan CSV", export_df.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"bilan-chauffeurs-{today.isoformat()}.csv", mime="text/csv", use_container_width=True,
            )
        with whatsapp_col:
            whatsapp_text = (
                f"Bilan TAXIYA — {period_label}\nRecettes taxis (brut) : {money(period_revenue)}\n"
                f"Encaissé propriétaire : {money(period_owner_paid)}\nEntretien : {money(period_maintenance_cost)}\n"
                f"Net propriétaire : {money(net_period)}\nPart propriétaire : {money(period_owner_share)}\n"
                f"À recevoir : {money(period_owner_due)}"
            )
            st.link_button("Partager le résumé WhatsApp", f"https://wa.me/?text={quote(whatsapp_text)}", use_container_width=True)

    recent_linked_activity = []
    for driver_id, rows in linked_driver_entries.items():
        profile = driver_profiles[driver_id]
        for row in rows:
            recent_linked_activity.append({
                "Chauffeur": profile.get("driver", ""),
                "Véhicule": profile.get("vehicle", ""),
                "Activité": row.get("text", ""),
                "Heure": row.get("created_at", ""),
            })
    if recent_linked_activity:
        st.markdown("### Activité récente des chauffeurs")
        activity_df = pd.DataFrame(recent_linked_activity).sort_values("Heure", ascending=False).head(12)
        st.dataframe(activity_df, hide_index=True, use_container_width=True)

    st.markdown("## 🛠️ Entretien et kilométrage")
    st.caption("Choisissez la voiture, notez le kilométrage et la prochaine date ou distance d’entretien.")
    vehicle_names = sorted({
        profile.get("vehicle", "").strip() for profile in driver_profiles.values() if profile.get("vehicle", "").strip()
    } | {
        record.get("payload", {}).get("vehicle", "").strip() for record in owner_data
        if record.get("record_type") == "maintenance" and record.get("payload", {}).get("vehicle", "").strip()
    })
    vehicle_choice = st.selectbox("Véhicule", ["Saisir un véhicule"] + vehicle_names, key="owner_maintenance_vehicle_choice")
    if vehicle_choice == "Saisir un véhicule":
        maintenance_vehicle = st.text_input("Véhicule / matricule", key="owner_maintenance_vehicle_manual").strip()
    else:
        maintenance_vehicle = vehicle_choice

    latest_odometer = {}
    for record in owner_data:
        payload = record.get("payload", {})
        if record.get("record_type") not in {"vehicle_odometer", "maintenance"} or not payload.get("vehicle"):
            continue
        vehicle_key = payload["vehicle"].strip()
        mileage = payload.get("current_km")
        if mileage is None:
            continue
        previous = latest_odometer.get(vehicle_key)
        if previous is None or record.get("created_at", "") >= previous["created_at"]:
            latest_odometer[vehicle_key] = {"current_km": int(mileage), "created_at": record.get("created_at", "")}

    maintenance_type = st.selectbox(
        "Intervention",
        ["Vidange", "Pneus", "Freins", "Visite technique / contrôle", "Assurance", "Carte grise / agrément", "Autre"],
        key="owner_maintenance_type",
    )
    with st.form("owner_maintenance_form"):
        maintenance_last_date = st.date_input("Date de la dernière intervention", value=today, key="owner_maintenance_last_date")
        maintenance_next_due = st.date_input("Prochaine échéance (date)", value=today + timedelta(days=30), key="owner_maintenance_next_date")
        maintenance_current_km = st.number_input(
            "Kilométrage actuel", min_value=0, step=1000,
            value=latest_odometer.get(maintenance_vehicle, {}).get("current_km", 0),
            key=f"owner_maintenance_current_km_{uuid.uuid5(uuid.NAMESPACE_URL, maintenance_vehicle or 'vehicle').hex[:10]}",
        )
        maintenance_interval_km = st.number_input(
            "Intervalle avant prochain entretien (km)", min_value=0, step=1000,
            value=10000 if maintenance_type == "Vidange" else 0,
            key=f"owner_maintenance_interval_km_{maintenance_type}",
            help="Pour une vidange, choisissez souvent 8 000 ou 10 000 km selon le véhicule.",
        )
        maintenance_cost = st.number_input("Coût (MAD)", min_value=0.0, step=50.0, key="owner_maintenance_cost")
        maintenance_note = st.text_input("Note (facultatif)", placeholder="Ex. pneus avant à surveiller", key="owner_maintenance_note")
        save_maintenance = st.form_submit_button("Enregistrer l’entretien", type="primary", use_container_width=True)
    if save_maintenance:
        if not maintenance_vehicle:
            st.warning("Choisissez ou renseignez le véhicule.")
        else:
            next_km = int(maintenance_current_km + maintenance_interval_km) if maintenance_interval_km else 0
            status = record_owner_action(
                "maintenance",
                {
                    "vehicle": maintenance_vehicle, "maintenance": maintenance_type,
                    "last_date": maintenance_last_date.isoformat(), "next_due": maintenance_next_due.isoformat(),
                    "cost": float(maintenance_cost), "current_km": int(maintenance_current_km),
                    "interval_km": int(maintenance_interval_km), "next_due_km": next_km,
                    "note": maintenance_note.strip(),
                },
                demo=owner_demo_mode,
            )
            if status in {"saved", "session_only"}:
                st.session_state.owner_action_notice = ("success", f"Entretien enregistré. Prochaine alerte à {next_km:,} km." if next_km else "Entretien enregistré.")
            else:
                st.session_state.owner_action_notice = ("warning", "Réseau indisponible : réessayez l’enregistrement.")
            st.rerun()

    if vehicle_names:
        with st.expander("Actualiser le kilométrage d’un véhicule"):
            with st.form("owner_odometer_form"):
                odometer_vehicle = st.selectbox("Véhicule", vehicle_names, key="owner_odometer_vehicle")
                odometer_value = st.number_input(
                    "Kilométrage actuel", min_value=0, step=1000,
                    value=latest_odometer.get(odometer_vehicle, {}).get("current_km", 0),
                    key=f"owner_odometer_value_{uuid.uuid5(uuid.NAMESPACE_URL, 'odo:' + odometer_vehicle).hex[:10]}",
                )
                save_odometer = st.form_submit_button("Mettre à jour le kilométrage", use_container_width=True)
            if save_odometer:
                profile_for_vehicle = next((profile for profile in driver_profiles.values() if profile.get("vehicle") == odometer_vehicle), {})
                status = record_owner_action(
                    "vehicle_odometer",
                    {"vehicle": odometer_vehicle, "driver_id": profile_for_vehicle.get("driver_id"),
                     "driver": profile_for_vehicle.get("driver", ""), "current_km": int(odometer_value)},
                    demo=owner_demo_mode,
                )
                st.session_state.owner_action_notice = (
                    "success" if status in {"saved", "session_only"} else "warning",
                    "Kilométrage mis à jour." if status != "pending" else "Réseau indisponible : réessayez plus tard.",
                )
                st.rerun()

    maintenance_by_vehicle = {}
    for record in maintenance_records:
        vehicle = record.get("payload", {}).get("vehicle", "").strip()
        if vehicle:
            maintenance_by_vehicle.setdefault(vehicle, []).append(record)
    alerts = []
    maintenance_schedule = {}
    for vehicle, records in maintenance_by_vehicle.items():
        latest = max(records, key=lambda item: item.get("created_at", ""))
        payload = latest.get("payload", {})
        due_date = None
        if payload.get("next_due"):
            try:
                due_date = datetime.strptime(payload["next_due"], "%Y-%m-%d").date()
            except ValueError:
                due_date = None
        current_km = latest_odometer.get(vehicle, {}).get("current_km", payload.get("current_km"))
        next_due_km = int(payload.get("next_due_km", 0) or 0)
        km_left = next_due_km - int(current_km) if next_due_km and current_km is not None else None
        maintenance_schedule[vehicle] = {
            "maintenance": payload.get("maintenance", "Entretien"), "due_date": due_date,
            "current_km": current_km, "next_due_km": next_due_km, "km_left": km_left,
        }
        date_near = due_date is not None and due_date <= today + timedelta(days=30)
        km_near = km_left is not None and km_left <= 500
        if date_near or km_near:
            overdue = (due_date is not None and due_date <= today) or (km_left is not None and km_left <= 0)
            alerts.append({"vehicle": vehicle, "maintenance": payload.get("maintenance", "Entretien"),
                           "due_date": due_date, "km_left": km_left, "overdue": overdue})
    if alerts:
        st.markdown("### ⚠️ Entretiens à surveiller")
        for alert in sorted(alerts, key=lambda item: not item["overdue"]):
            message_parts = [f"**{html.escape(alert['vehicle'])}** · {html.escape(alert['maintenance'])}"]
            if alert["due_date"]:
                message_parts.append(f"date {alert['due_date'].strftime('%d/%m/%Y')}")
            if alert["km_left"] is not None:
                message_parts.append(f"prochain à {maintenance_schedule[alert['vehicle']]['next_due_km']:,} km ({alert['km_left']:,} restants)")
            alert_record = max(maintenance_by_vehicle[alert["vehicle"]], key=lambda item: item.get("created_at", ""))
            note = alert_record.get("payload", {}).get("note", "").strip()
            if note:
                message_parts.append(html.escape(note))
            (st.error if alert["overdue"] else st.warning)(" · ".join(message_parts))
    elif maintenance_records:
        st.success("Aucune échéance proche.")

    total_cost_by_vehicle = {}
    period_cost_by_vehicle = {}
    for record in maintenance_records:
        payload = record.get("payload", {})
        vehicle = payload.get("vehicle", "Véhicule à préciser")
        cost = float(payload.get("cost", 0) or 0)
        total_cost_by_vehicle[vehicle] = total_cost_by_vehicle.get(vehicle, 0.0) + cost
    for record in period_maintenance_records:
        payload = record.get("payload", {})
        vehicle = payload.get("vehicle", "Véhicule à préciser")
        cost = float(payload.get("cost", 0) or 0)
        period_cost_by_vehicle[vehicle] = period_cost_by_vehicle.get(vehicle, 0.0) + cost
    if total_cost_by_vehicle:
        st.markdown("### Coût d’entretien par véhicule")
        maintenance_cost_df = pd.DataFrame([
            {
                "Véhicule": vehicle,
                "Intervention": maintenance_schedule.get(vehicle, {}).get("maintenance", "—"),
                "Km actuel": maintenance_schedule.get(vehicle, {}).get("current_km") or "—",
                "Prochain entretien (km)": maintenance_schedule.get(vehicle, {}).get("next_due_km") or "—",
                "Échéance": maintenance_schedule.get(vehicle, {}).get("due_date").strftime("%d/%m/%Y")
                if maintenance_schedule.get(vehicle, {}).get("due_date") else "—",
                "Cumul entretien (MAD)": total,
                f"Période · {period_label} (MAD)": period_cost_by_vehicle.get(vehicle, 0.0),
            }
            for vehicle, total in sorted(total_cost_by_vehicle.items())
        ])
        st.dataframe(maintenance_cost_df, hide_index=True, use_container_width=True)

    unsaved_owner_records = [record for record in st.session_state.owner_records if not record.get("saved")]
    if unsaved_owner_records and supabase_storage_configured() and is_real_user:
        if st.button(f"Réessayer l’envoi ({len(unsaved_owner_records)})", key="sync_owner_records", type="primary"):
            try:
                for record in unsaved_owner_records:
                    save_owner_record_cloud(record)
                    record["saved"] = True
            except requests.RequestException:
                st.warning("Réseau indisponible : certaines données restent à envoyer.")
            else:
                st.success("Les données sont enregistrées.")
    elif not owner_demo_mode and not supabase_storage_configured():
        st.caption("Pour retrouver vos données après déconnexion, configurez Supabase dans les paramètres du projet.")
