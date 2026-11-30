import uuid
import math
import html
import io
import re
from datetime import date, datetime, timedelta

import pandas as pd
import requests
import speech_recognition as sr
import streamlit as st
from gtts import gTTS


st.set_page_config(
    page_title="TAXIYA · Mobilité au Maroc",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded",
)

selected_mode_for_style = st.session_state.get("app_mode", "🧳 Voyageur")
driver_night_mode = selected_mode_for_style == "🚕 Chauffeur" and st.session_state.get("driver_night_mode", True)
DRIVER_DARK_CSS = """
[data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stSidebar"], [data-testid="stSidebarContent"], .stApp {
    background:#101820 !important; color:#fff !important;
}
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color:#fff !important; }
.hero p, .eyebrow, .fine, .metric-label, .metric-note, .stop small { color:#e7edf2 !important; }
.card, .receipt { background:#19232d !important; color:#fff !important; border-color:#d9e2ec !important; }
input, textarea, [data-baseweb="input"] > div, [data-baseweb="select"] > div,
[data-baseweb="popover"], [data-baseweb="menu"] {
    background:#263441 !important; color:#fff !important;
}
[data-baseweb="select"] *, [data-baseweb="menu"] *, [role="option"] { color:#fff !important; }
[data-testid="stAlert"] { background:#263441 !important; color:#fff !important; border-color:#d9e2ec !important; }
div.stButton > button, [data-testid="stFormSubmitButton"] button {
    min-height:4.2rem !important; font-size:1.2rem !important; font-weight:800 !important;
    border-radius:14px !important; border:2px solid #f5c542 !important;
    background:#f5c542 !important; color:#111 !important; -webkit-text-fill-color:#111 !important;
}
div.stButton > button *, [data-testid="stFormSubmitButton"] button * {
    color:#111 !important; -webkit-text-fill-color:#111 !important;
}
[data-testid="stToggle"] label { color:#fff !important; }
hr { border-color:#667788 !important; }
"""

st.markdown(
    """
    <style>
    :root { --ink:#111111; --muted:#333333; --line:#222222; }
    html, body, [class*="css"] { font-family:Arial,sans-serif; color:var(--ink); }
    .stApp, [data-testid="stSidebar"] { background:#fff; color:#111; }
    [data-testid="stSidebar"] { border-right:2px solid var(--line); }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#111; }
    [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stSidebarContent"] { background:#fff !important; color:#111 !important; }
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, label, label * { color:#111 !important; opacity:1 !important; }
    [data-baseweb="select"] > div, [data-baseweb="popover"], [data-baseweb="menu"] { background:#fff !important; color:#111 !important; }
    [data-baseweb="select"] *, [data-baseweb="menu"] *, [role="option"] { color:#111 !important; }
    input, textarea, [data-baseweb="input"] > div { background:#fff !important; color:#111 !important; }
    [data-testid="stRadio"] label, [data-testid="stCheckbox"] label, [data-testid="stToggle"] label { color:#111 !important; }
    h1,h2,h3 { font-family:Arial,sans-serif !important; letter-spacing:-.025em; color:#111 !important; }
    h1 { font-size:2.5rem !important; }
    .eyebrow { color:#111; text-transform:uppercase; font-size:.78rem; letter-spacing:.12em; font-weight:700; }
    .hero { padding:1.5rem 0 1rem; }
    .hero h1 { margin:.35rem 0 .45rem; }
    .hero p { color:#222; font-size:1.08rem; max-width:700px; }
    .card { background:#fff; border:2px solid #111; border-radius:14px; padding:1.2rem 1.35rem; }
    .card-title { font-family:Arial,sans-serif; font-weight:700; font-size:1.15rem; margin-bottom:.8rem; }
    .metric-label { color:#222; font-size:.95rem; margin-bottom:.2rem; }
    .metric-value { font-family:Arial,sans-serif; font-weight:800; font-size:1.8rem; }
    .metric-note { color:#222; font-size:.9rem; margin-top:.15rem; }
    .fare { font-family:Arial,sans-serif; font-size:2.3rem; font-weight:800; }
    .pill { display:inline-block; background:#fff; color:#111; border:1px solid #111; border-radius:99px; padding:.3rem .65rem; font-size:.82rem; font-weight:700; }
    .stop { border-left:2px solid #111; padding:0 0 .9rem 1rem; margin-left:.4rem; position:relative; }
    .stop:before { content:''; position:absolute; width:9px;height:9px;left:-5.5px;top:4px;border-radius:50%;background:#111; }
    .stop small { color:#222; }
    .receipt { background:#fff; border:2px dashed #111; border-radius:14px; padding:1.2rem; }
    div.stButton > button[kind="primary"], div.stButton > button[kind="primary"] *,
    [data-testid="stFormSubmitButton"] button, [data-testid="stFormSubmitButton"] button * {
        background:#111; color:#fff !important; -webkit-text-fill-color:#fff !important; border-color:#111;
    }
    div.stButton > button[kind="primary"] { border:2px solid #111; border-radius:10px; min-height:3.2rem; font-size:1.05rem; font-weight:700; }
    div.stButton > button { border:2px solid #111; border-radius:10px; color:#111; min-height:2.8rem; font-weight:600; }
    .fine { font-size:.9rem; color:#222; }
    [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p { color:#111; }
    hr { border-color:#111; }
    [data-testid="stMetricValue"] { color:#111; }
    [data-testid="stAlert"] { background:#fff; color:#111; border:2px solid #111; }
    </style>
    """,
    unsafe_allow_html=True,
)
if driver_night_mode:
    st.markdown(f"<style>{DRIVER_DARK_CSS}</style>", unsafe_allow_html=True)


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

GRAND_TAXI_LINES = [
    "Casablanca ↔ Rabat", "Rabat ↔ Kénitra", "Tanger ↔ Tétouan",
    "Fès ↔ Meknès", "Marrakech ↔ Essaouira", "Autre ligne fixe",
]

DRIVER_EXPENSES = {
    "fuel_diesel": "Gasoil · مازوط",
    "fuel_petrol": "Essence · ليسانس",
    "wash": "Lavage · الغسيل",
    "repair": "Réparation · تصليح",
    "other": "Autre · مصروف آخر",
}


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
            "limit": "200",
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
    if supabase_storage_configured() and st.session_state.get("is_real_user", False):
        try:
            save_driver_finance_cloud(record)
            record["saved"] = True
            return "saved"
        except requests.RequestException:
            return "pending"
    return "session_only"


def record_owner_action(record_type, payload, record_id=None):
    record = {
        "id": record_id or uuid.uuid4().hex,
        "user_id": st.session_state.get("active_user_id", ""),
        "record_type": record_type,
        "payload": payload,
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": False,
    }
    existing_index = next(
        (index for index, current in enumerate(st.session_state.owner_records) if current["id"] == record["id"]),
        None,
    )
    if existing_index is None:
        st.session_state.owner_records.append(record)
    else:
        st.session_state.owner_records[existing_index] = record

    if supabase_storage_configured() and st.session_state.get("is_real_user", False):
        try:
            save_owner_record_cloud(record)
            record["saved"] = True
            return "saved"
        except requests.RequestException:
            return "pending"
    return "session_only"


class TranslationUnavailable(Exception):
    pass


@st.cache_data(ttl=1800, max_entries=256, show_spinner=False)
def translate_darija_text(text, target_language):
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
                    json={"q": text, "source": "ar", "target": target_language, "format": "text"},
                    timeout=8,
                )
                response.raise_for_status()
                translated = response.json().get("translatedText", "").strip()
            elif provider_type == "google":
                response = requests.post(
                    endpoint,
                    params={"key": google_key},
                    json={"q": text, "source": "ar", "target": target_language, "format": "text"},
                    timeout=12,
                )
                response.raise_for_status()
                translated = response.json()["data"]["translations"][0]["translatedText"].strip()
            elif provider_type == "google_web":
                response = requests.get(
                    endpoint,
                    params={
                        "client": "gtx",
                        "sl": "ar",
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
                memory_params = {"q": text, "langpair": f"ar|{target_language}"}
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

    entry = {
        "id": uuid.uuid4().hex,
        "user_id": st.session_state.get("active_user_id", "demo"),
        "kind": command_kind,
        "text": command_text,
        "time": datetime.now().astimezone().strftime("%H:%M"),
        "created_at": datetime.now().astimezone().isoformat(),
        "saved": False,
    }
    st.session_state.driver_voice_entries.append(entry)
    st.session_state.driver_voice_entries = st.session_state.driver_voice_entries[-30:]
    st.session_state.driver_pending_audio = None
    st.session_state.driver_pending_kind = None
    if command_kind.startswith("📍"):
        st.session_state.driver_destination = command_text

    if supabase_storage_configured() and st.session_state.get("is_real_user", False):
        try:
            save_driver_entry_cloud(entry)
            entry["saved"] = True
            return "saved"
        except (requests.RequestException, RuntimeError):
            return "pending_save"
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
if "driver_grand_departures" not in st.session_state:
    st.session_state.driver_grand_departures = []
if st.session_state.get("demo_access_version") != "phone-required-v2":
    st.session_state.demo_access = False
    st.session_state.pop("demo_phone", None)
    st.session_state.demo_access_version = "phone-required-v2"
st.session_state.setdefault("driver_night_mode", True)


# Écran de connexion avant l'affichage des espaces.
oidc_enabled = auth_is_configured()
phone_auth_enabled = twilio_auth_configured()
oidc_logged_in = oidc_enabled and bool(getattr(st.user, "is_logged_in", False))
verified_phone = st.session_state.get("verified_phone")
phone_logged_in = bool(verified_phone)
is_real_user = oidc_logged_in or phone_logged_in

if not is_real_user and (oidc_enabled or phone_auth_enabled):
    st.markdown("## 🚕 TAXIYA")
    login_subtitle = "Un code SMS suffit pour accéder à l’application." if phone_auth_enabled else "Connectez-vous pour accéder à l’application."
    header("", "Connexion rapide", login_subtitle)
    if oidc_enabled and st.button("Se connecter avec mon compte", type="primary", use_container_width=True):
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
                            st.session_state.pop("pending_login_phone", None)
                            st.session_state.pop("otp_attempts", None)
                            st.rerun()
                        else:
                            st.session_state.otp_attempts = st.session_state.get("otp_attempts", 0) + 1
                            st.warning("Code incorrect ou expiré. Vérifiez le SMS et réessayez.")
    st.stop()

if not is_real_user:
    if not st.session_state.get("demo_access", False) or not st.session_state.get("demo_phone"):
        st.markdown("## 🚕 TAXIYA")
        header("", "Connexion", "Entrez votre numéro pour accéder à la démonstration.")
        st.info("Le numéro est demandé en mode démo, mais n’est pas confirmé par SMS. Configurez Twilio Verify pour activer la vérification.")
        with st.form("demo_phone_entry_form"):
            demo_phone_input = st.text_input("📱 Numéro de téléphone · رقم الهاتف", placeholder="+212 6 12 34 56 78")
            enter_demo = st.form_submit_button("Entrer dans l’application", type="primary", use_container_width=True)
        if enter_demo:
            try:
                st.session_state.demo_phone = normalize_phone_number(demo_phone_input)
            except ValueError as error:
                st.warning(str(error))
            else:
                st.session_state.demo_access = True
                st.rerun()
        st.stop()
    st.session_state.setdefault("active_user_id", "demo:" + uuid.uuid4().hex)
else:
    if phone_logged_in:
        st.session_state.active_user_id = "phone:" + verified_phone
    else:
        st.session_state.active_user_id = "oidc:" + (
            getattr(st.user, "sub", "") or getattr(st.user, "email", "authenticated")
        )
st.session_state.is_real_user = is_real_user

with st.sidebar:
    st.markdown("## 🚕 TAXIYA")
    if is_real_user:
        account_name = verified_phone or getattr(st.user, "name", "") or getattr(st.user, "email", "")
        if account_name:
            st.caption(account_name)
        if st.button("Se déconnecter", use_container_width=True):
            if oidc_logged_in:
                st.logout()
            st.session_state.pop("verified_phone", None)
            st.session_state.pop("active_user_id", None)
            st.session_state.driver_voice_entries = []
            st.session_state.driver_finance_records = []
            st.session_state.owner_records = []
            st.session_state.driver_grand_departures = []
            st.session_state.driver_pending_audio = None
            st.session_state.driver_pending_kind = None
            st.session_state.driver_history_loaded = False
            st.session_state.driver_history_attempted = False
            st.session_state.driver_finance_loaded = False
            st.session_state.driver_finance_attempted = False
            st.session_state.owner_history_loaded = False
            st.session_state.owner_history_attempted = False
            st.session_state.pop("driver_destination", None)
            st.rerun()
    else:
        st.caption(f"Démo · {st.session_state.get('demo_phone', '')}")
        if st.button("Quitter la démonstration", use_container_width=True):
            st.session_state.demo_access = False
            st.session_state.pop("demo_phone", None)
            st.session_state.pop("active_user_id", None)
            st.session_state.driver_voice_entries = []
            st.session_state.owner_records = []
            st.session_state.driver_grand_departures = []
            st.session_state.driver_pending_audio = None
            st.session_state.driver_pending_kind = None
            st.session_state.pop("driver_destination", None)
            st.rerun()
    st.divider()
    mode = st.radio(
        "Choisir l’espace",
        ["🧳 Voyageur", "🚕 Chauffeur", "🧾 Propriétaire", "🏨 Partenaires"],
        label_visibility="collapsed",
        key="app_mode",
        format_func=lambda item: {
            "🧳 Voyageur": "🧳 Voyageur · المسافر",
            "🚕 Chauffeur": "🚕 Chauffeur · السائق",
            "🧾 Propriétaire": "🧾 Propriétaire · مول الطوموبيل",
            "🏨 Partenaires": "🏨 Partenaires · الشركاء",
        }[item],
    )
    if mode == "🚕 Chauffeur":
        st.toggle("🌙 الوضع الليلي · Mode nuit", key="driver_night_mode")


if mode == "🧳 Voyageur":
    header("", "Réserver un taxi", "Choisissez le trajet, le véhicule et le nombre de voyageurs.")

    st.write("")
    left, right = st.columns([1.12, .88], gap="large")
    with left:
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
            destination_key = st.selectbox("🏁 Ville d’arrivée", city_options, index=rabat_option, key="destination_city")
        origin, destination = city_data[origin_key], city_data[destination_key]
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
        route = f"{origin['name']} → {destination['name']}"
        distance_km = haversine_km(origin, destination) * 1.25
        distance_km = max(3, distance_km)
        base_fare, rate_per_km = (12, 5.5) if taxi_type == "Petit taxi" else (25, 7)
        fare_mad = round(base_fare + distance_km * rate_per_km)
        minutes = max(10, round(distance_km * 2.5))
        currencies = list(RATES.keys())
        c1, c2 = st.columns([1, 1])
        with c1:
            currency = st.selectbox("Afficher le prix en", currencies, format_func=lambda c: f"{c} · {CURRENCY_NAMES[c]}")
        with c2:
            payment = st.selectbox("Moyen de paiement", ["Espèces · Cash", "Carte bancaire", "Apple Pay / Google Pay", "Portefeuille mobile"])
        fx_fare = fare_mad / RATES[currency]
        st.markdown(
            f'<div class="card" style="margin:.8rem 0">'
            f'<div class="metric-label">🚕 Compteur estimatif · {taxi_type}</div>'
            f'<div class="fare">{money(fx_fare, currency)}</div>'
            f'<div class="fine">≈ {money(fare_mad)} · {distance_km:.0f} km · {minutes} min</div>'
            f'<div class="fine">{passenger_count} voyageur(s)</div></div>',
            unsafe_allow_html=True,
        )
        if city_source_note:
            st.caption(city_source_note)
        st.caption("Compteur simulé selon le trajet et le type de taxi. Le tarif réel est à confirmer avec le chauffeur; les places affichées sont indicatives.")
        st.write("")
        if st.button("Réserver ce taxi", type="primary", use_container_width=True):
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
            st.session_state.rides += 1
            st.rerun()
    with right:
        st.markdown('<div class="card-title">Carte</div>', unsafe_allow_html=True)
        st.caption("La carte indique les villes. Les points sélectionnés sont affichés dans le reçu.")
        coords = pd.DataFrame({
            "latitude": [origin["lat"], destination["lat"]],
            "longitude": [origin["lon"], destination["lon"]],
        })
        st.map(coords, color="#111111", size=110, use_container_width=True)
        st.markdown(f"<div class='fine'>📍 <b>{origin['name']}</b>　→　🏁 <b>{destination['name']}</b></div>", unsafe_allow_html=True)

    receipt = st.session_state.receipt
    if receipt:
        st.write("")
        st.markdown("### Votre reçu numérique")
        rc1, rc2 = st.columns([1.2, .8], gap="large")
        with rc1:
            st.markdown(
                f"<div class='receipt'><span class='pill'>Simulation · {receipt['id']}</span>"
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
            st.caption("Réservation et paiement simulés. Aucune carte n’est débitée.")

        st.write("")
        st.markdown("### Donner un avis sur le chauffeur")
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
            review_comment = st.text_area("Votre commentaire", max_chars=500, placeholder="Écrivez votre avis sur le trajet…")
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
        st.caption("Avis de démonstration : ils sont conservés uniquement pendant cette session.")

        if st.session_state.get("last_report_id") != receipt["id"]:
            with st.form(f"traveller_report_{receipt['id']}"):
                st.markdown("### Signaler un problème · بلّغ على مشكل")
                report_kind = st.selectbox(
                    "Motif · السبب",
                    ["Retard · تأخير", "Prix · الثمن", "Conduite · السياقة", "Sécurité · السلامة", "Autre · شي حاجة أخرى"],
                    key=f"traveller_report_kind_{receipt['id']}",
                )
                report_note = st.text_input("Détail (facultatif) · شرح صغير", max_chars=240, key=f"traveller_report_note_{receipt['id']}")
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
            st.warning("Historique non chargé : vos saisies en attente restent conservées dans la session.")
            if st.button("🔁 Recharger l’historique", key="retry_driver_history"):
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

    header("", "لوحة السائق · Chauffeur", "تكلم بدل ما تكتب · Parlez au lieu d’écrire.")
    available = st.toggle("🟢 أنا متاح · Disponible pour une course", value=True, key="driver_available")
    st.markdown(f"### {'✅ متاح · Disponible' if available else '⏸️ مرتاح · En pause'}")
    driver_vehicle_type = st.radio(
        "Type de taxi · نوع الطاكسي",
        ["Petit taxi", "Grand taxi"],
        horizontal=True,
        key="driver_vehicle_type",
    )

    if driver_vehicle_type == "Petit taxi":
        st.markdown("## 📍 Zones porteuses · نقص من الدوران خاوي")
        demand_signals = st.multiselect(
            "Qu’est-ce qui se passe autour de vous ?",
            ["Heure de pointe matin", "Heure de pointe soir", "Pluie", "Gare", "Événement"],
            default=["Heure de pointe matin", "Gare"],
            key="small_taxi_demand_signals",
        )
        if demand_signals:
            recommended_zones = [
                (zone, details)
                for zone, details in SMALL_TAXI_DEMAND_ZONES.items()
                if set(details["signals"]).intersection(demand_signals)
            ]
            if recommended_zones:
                for zone, details in recommended_zones[:4]:
                    st.markdown(
                        f"<div class='card' style='margin:.4rem 0'><b>📍 {html.escape(zone)}</b><br>"
                        f"{html.escape(details['reason'])}</div>",
                        unsafe_allow_html=True,
                    )
            else:
                st.info("Aucun repère connu pour ce choix. Restez près d’une gare ou d’un point de prise en charge officiel.")
        else:
            st.info("Choisissez une situation pour afficher les zones à surveiller.")
        st.caption("Repères indicatifs basés sur les lieux choisis, sans données météo ni événements en temps réel.")

        st.markdown("## 💰 حاسب الصافي · Calcul rapide du gain net")
        calc_cols = st.columns(4)
        with calc_cols[0]:
            gross_daily = st.number_input("Recette brute (MAD)", min_value=0.0, step=50.0, key="small_gross_daily")
        with calc_cols[1]:
            fuel_daily = st.number_input("Carburant (MAD)", min_value=0.0, step=10.0, key="small_fuel_daily")
        with calc_cols[2]:
            upkeep_daily = st.number_input("Réserve entretien (MAD)", min_value=0.0, step=10.0, key="small_upkeep_daily")
        with calc_cols[3]:
            empty_km_daily = st.number_input("Dawran khawi (km)", min_value=0.0, step=1.0, key="small_empty_km")
        other_daily = st.number_input("Autres frais (MAD)", min_value=0.0, step=10.0, key="small_other_daily")
        net_daily = gross_daily - fuel_daily - upkeep_daily - other_daily
        net_col, empty_col = st.columns(2)
        net_col.metric("Gain net estimé اليوم · Net estimé", money(net_daily))
        empty_col.metric("Kilomètres à vide · Dawran khawi", f"{empty_km_daily:.0f} km")
        if net_daily < 0:
            st.warning("Les dépenses dépassent la recette saisie.")
    else:
        st.markdown("## 🚕 Grand taxi · البلايص والخطوط")
        line_col, departure_col = st.columns(2)
        with line_col:
            grand_line = st.selectbox("Ligne fixe", GRAND_TAXI_LINES, key="grand_taxi_line")
            if grand_line == "Autre ligne fixe":
                grand_line = st.text_input("Nom de la ligne", key="grand_taxi_custom_line").strip() or "Ligne à préciser"
        with departure_col:
            grand_departure = st.time_input(
                "Heure de départ",
                value=datetime.now().time().replace(second=0, microsecond=0),
                key="grand_taxi_departure_time",
            )
        capacity_col, seats_col, fare_col = st.columns(3)
        with capacity_col:
            vehicle_capacity = st.number_input("Places du véhicule", min_value=1, max_value=8, value=6, step=1, key="grand_taxi_capacity")
        with seats_col:
            if st.session_state.get("grand_taxi_available_seats", 6) > int(vehicle_capacity):
                st.session_state.grand_taxi_available_seats = int(vehicle_capacity)
            available_seats = st.number_input("Places libres · blassa", min_value=0, max_value=int(vehicle_capacity), value=min(6, int(vehicle_capacity)), step=1, key="grand_taxi_available_seats")
        with fare_col:
            fare_per_passenger = st.number_input("Tarif par passager (MAD)", min_value=0.0, step=5.0, key="grand_taxi_fare_per_passenger")
        open_seat_revenue = available_seats * fare_per_passenger
        st.metric("Recette potentielle des places libres", money(open_seat_revenue))
        if st.button("Mettre à jour les places", key="update_grand_taxi_departure", type="primary", use_container_width=True):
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
            st.success("Départ mis à jour · départ et places conservés dans cette session.")
        if st.session_state.driver_grand_departures:
            with st.expander("Départs enregistrés"):
                for record in st.session_state.driver_grand_departures[-5:]:
                    st.markdown(
                        f"**{html.escape(record['line'])} · {record['departure']}** — "
                        f"{record['available_seats']}/{record['capacity']} place(s) libres · "
                        f"{money(record['fare_per_passenger'])} par passager"
                    )
        st.caption("Les lignes et tarifs sont à confirmer localement. La capacité dépend du véhicule; aucune place n’est publiée en direct aux voyageurs.")

    st.markdown("## 💰 فلوس اليوم · Recette et dépenses du jour")
    today_iso = date.today().isoformat()
    today_finance = [record for record in st.session_state.driver_finance_records if record.get("day") == today_iso]
    gross_today = sum(float(record["amount"]) for record in today_finance if record["record_type"] == "revenue")
    expenses_today = sum(float(record["amount"]) for record in today_finance if record["record_type"] == "expense")
    cash_today = sum(float(record["amount"]) for record in today_finance if record["record_type"] == "revenue" and record["category"] == "cash")
    net_today = gross_today - expenses_today
    finance_cols = st.columns(3)
    finance_cols[0].metric("Recette brute · المداخيل", money(gross_today), f"Espèces · كاش : {money(cash_today)}")
    finance_cols[1].metric("Dépenses · المصاريف", money(expenses_today))
    finance_cols[2].metric("Reste en poche · الصافي", money(net_today))

    with st.expander("➕ Ajouter une recette · زيد المدخول", expanded=False):
        with st.form("driver_add_revenue_form"):
            rev_col1, rev_col2 = st.columns(2)
            with rev_col1:
                revenue_amount = st.number_input("Montant reçu (MAD) · شحال خديتي؟", min_value=0.0, step=10.0, key="driver_revenue_amount")
            with rev_col2:
                revenue_method = st.selectbox("Paiement · كيفاش خلص؟", ["cash", "digital"], format_func=lambda value: "Espèces · كاش" if value == "cash" else "Carte/mobile · كارت/تليفون", key="driver_revenue_method")
            revenue_note = st.text_input("Note (facultatif) · ملاحظة", max_chars=100, key="driver_revenue_note")
            save_revenue = st.form_submit_button("Enregistrer la recette · سجل المدخول", type="primary", use_container_width=True)
        if save_revenue:
            if revenue_amount <= 0:
                st.warning("Saisissez un montant supérieur à zéro · دخل مبلغ صحيح.")
            else:
                record_status = record_driver_finance("revenue", revenue_method, revenue_amount, today_iso, revenue_note)
                st.session_state.driver_finance_notice = ("Recette enregistrée · المدخول تسجل", record_status)
                st.rerun()

    with st.expander("⚡ Ajouter une dépense · زيد المصروف", expanded=True):
        with st.form("driver_add_expense_form"):
            expense_kind = st.selectbox("Dépense · المصروف", list(DRIVER_EXPENSES), format_func=lambda value: DRIVER_EXPENSES[value], key="driver_expense_kind")
            expense_amount = st.number_input("Montant (MAD) · شحال خلصتي؟", min_value=0.0, step=10.0, key="driver_expense_amount")
            expense_note = st.text_input("Note (facultatif) · ملاحظة", max_chars=100, placeholder="مثلا تبديل roue", key="driver_expense_note")
            save_expense = st.form_submit_button("Enregistrer la dépense · سجل المصروف", type="primary", use_container_width=True)
        if save_expense:
            if expense_amount <= 0:
                st.warning("Saisissez un montant supérieur à zéro · دخل مبلغ صحيح.")
            else:
                record_status = record_driver_finance("expense", expense_kind, expense_amount, today_iso, expense_note)
                st.session_state.driver_finance_notice = ("Dépense enregistrée · المصروف تسجل", record_status)
                st.rerun()

    finance_notice = st.session_state.pop("driver_finance_notice", None)
    if finance_notice:
        notice_text, notice_status = finance_notice
        if notice_status == "saved":
            st.success(f"{notice_text} · محفوظ")
        elif notice_status == "pending":
            st.warning(f"{notice_text}. Réseau coupé : gardé ici, synchronisez au retour du réseau. · باقي محفوظ هنا")
        else:
            st.info(f"{notice_text}. Démo : gardé pendant cette session. · محفوظ فهاد الحصة")

    if st.session_state.get("driver_finance_unavailable"):
        st.warning("Historique financier non chargé. Vos nouvelles saisies restent gardées dans la session.")
        if st.button("Recharger les finances · عاود حمّل", key="retry_driver_finance"):
            st.session_state.driver_finance_attempted = False
            st.rerun()
    unsaved_finance = [record for record in st.session_state.driver_finance_records if not record.get("saved")]
    if unsaved_finance and supabase_storage_configured() and is_real_user:
        if st.button(f"☁️ Synchroniser {len(unsaved_finance)} saisie(s) financières", key="sync_driver_finance"):
            try:
                for record in unsaved_finance:
                    save_driver_finance_cloud(record)
                    record["saved"] = True
            except requests.RequestException:
                st.warning("Connexion indisponible : les saisies restent en attente.")
            else:
                st.success("Les saisies financières sont sauvegardées.")
    elif not supabase_storage_configured():
        st.caption("Pour garder les recettes et dépenses après déconnexion, configurez Supabase et créez la table driver_finance.")
    if today_finance:
        with st.expander("📋 Dernières opérations · آخر العمليات"):
            for record in reversed(today_finance[-8:]):
                if record["record_type"] == "revenue":
                    label = "Recette · مدخول" + (" cash · كاش" if record["category"] == "cash" else " carte/mobile · كارت")
                else:
                    label = DRIVER_EXPENSES.get(record["category"], "Dépense · مصروف")
                pending = " · en attente" if not record.get("saved") and is_real_user and supabase_storage_configured() else ""
                st.write(f"{label} — {money(record['amount'])}{pending} {('· ' + record['note']) if record.get('note') else ''}")

    st.markdown("## 🆘 Signaler un problème · بلّغ على مشكل")
    with st.form("driver_ride_report_form"):
        report_type = st.selectbox("Motif · السبب", ["Client · الراكب", "Tarif · الثمن", "Sécurité · السلامة", "Autre · شي حاجة أخرى"], key="driver_report_type")
        report_detail = st.text_input("Détail (facultatif) · شرح صغير", max_chars=240, key="driver_report_detail")
        send_driver_report = st.form_submit_button("Enregistrer le signalement · سجل البلاغ")
    if send_driver_report:
        st.session_state.ride_reports.append({
            "ride_id": "chauffeur-" + uuid.uuid4().hex[:8], "by": "driver", "kind": report_type,
            "note": report_detail.strip(), "created_at": datetime.now().astimezone().isoformat(),
        })
        st.success("Signalement enregistré dans cette session · البلاغ تسجل.")

    st.markdown("## 🎙️ قول شنو بغيتي · Dicter une commande")
    voice_input_generation = st.session_state.get("driver_voice_input_generation", 0)
    if st.session_state.get("driver_pending_audio"):
        st.info("Terminez ou réessayez la saisie en attente avant d’enregistrer la suivante.")
    else:
        with st.form("driver_voice_command_form"):
            voice_command_type = st.selectbox(
                "اختار الأمر · Choisir",
                ["📍 Destination · الوجهة", "🚕 Course · رحلة", "💸 Dépense · مصروف"],
            )
            voice_command_audio = st.audio_input(
                "سجّل صوتك · Enregistrer une phrase courte",
                sample_rate=16000,
                key=f"driver_voice_command_audio_{voice_input_generation}",
            )
            save_voice_command = st.form_submit_button(
                "🎙️ Enregistrer la commande · سجل الأمر",
                type="primary",
                use_container_width=True,
            )

        if save_voice_command:
            if voice_command_audio is None:
                st.warning("سجّل صوتك أولا · Enregistrez une phrase d’abord.")
            else:
                st.session_state.driver_pending_audio = voice_command_audio.getvalue()
                st.session_state.driver_pending_kind = voice_command_type.split(" · ", 1)[0]
                st.session_state.driver_voice_input_generation = voice_input_generation + 1
                with st.spinner("كنسمع · Reconnaissance vocale…"):
                    command_status = transcribe_pending_driver_command()
                if command_status == "saved":
                    st.success("تحفظات بأمان · Commande sauvegardée.")
                elif command_status == "session_only":
                    st.info("Commande gardée dans cette session. Configurez la sauvegarde cloud pour la conserver après déconnexion.")
                elif command_status == "pending_save":
                    st.warning("Réseau coupé : la commande est gardée ici. Réessayez la sauvegarde quand la connexion revient.")
                elif command_status == "network_error":
                    st.warning("Connexion coupée : l’enregistrement vocal est conservé. Réessayez la transcription quand le réseau revient.")
                elif command_status == "not_understood":
                    st.warning("Je n’ai pas compris, mais l’enregistrement est conservé. Réessayez ou enregistrez une phrase plus courte.")
                elif command_status == "bad_audio":
                    st.warning("L’enregistrement n’a pas pu être lu. Réenregistrez une phrase courte.")

    if st.session_state.get("driver_pending_audio"):
        retry_col, redo_col = st.columns(2)
        with retry_col:
            retry_voice_command = st.button("🔁 Réessayer · عاود", key="retry_driver_voice_command", type="primary", use_container_width=True)
        with redo_col:
            redo_voice_command = st.button("🎙️ Refaire", key="redo_driver_voice_command", use_container_width=True)
        if redo_voice_command:
            st.session_state.driver_pending_audio = None
            st.session_state.driver_pending_kind = None
            st.rerun()
        if retry_voice_command:
            with st.spinner("كنسمع · Reconnaissance vocale…"):
                command_status = transcribe_pending_driver_command()
            if command_status == "saved":
                st.success("تحفظات بأمان · Commande sauvegardée.")
            elif command_status == "session_only":
                st.info("Commande gardée dans cette session. Configurez la sauvegarde cloud pour la conserver après déconnexion.")
            elif command_status == "pending_save":
                st.warning("Réseau coupé : la commande est gardée ici. Réessayez la sauvegarde quand la connexion revient.")
            elif command_status == "network_error":
                st.warning("Connexion toujours indisponible. L’enregistrement reste conservé.")
            elif command_status == "not_understood":
                st.warning("Je n’ai pas compris. L’enregistrement est toujours conservé.")
            elif command_status == "bad_audio":
                st.warning("L’enregistrement n’a pas pu être lu. Réenregistrez une phrase courte.")

    unsaved_entries = [entry for entry in st.session_state.driver_voice_entries if not entry.get("saved")]
    if unsaved_entries and supabase_storage_configured() and is_real_user:
        if st.button(f"☁️ Synchroniser {len(unsaved_entries)} saisie(s)", key="sync_driver_entries", type="primary", use_container_width=True):
            try:
                for entry in unsaved_entries:
                    save_driver_entry_cloud(entry)
                    entry["saved"] = True
            except (requests.RequestException, RuntimeError):
                st.warning("Certaines saisies restent en attente. Elles sont conservées; réessayez quand le réseau revient.")
            else:
                st.success("Toutes les saisies sont sauvegardées.")
    elif not supabase_storage_configured():
        st.caption("Sauvegarde cloud sécurisée à configurer pour garder les saisies après la fin de la session.")
    if st.session_state.get("driver_destination"):
        st.markdown(
            f"<div class='card' style='font-size:1.25rem'>📍 الوجهة · Destination : "
            f"{html.escape(st.session_state.driver_destination)}</div>",
            unsafe_allow_html=True,
        )
    if st.session_state.driver_voice_entries:
        with st.expander(f"📋 Dernières saisies · {len(st.session_state.driver_voice_entries)}"):
            for voice_entry in reversed(st.session_state.driver_voice_entries[-5:]):
                save_state = "☁️ Sauvegardée" if voice_entry.get("saved") else "⏳ En attente"
                st.markdown(
                    f"<div class='card' style='font-size:1rem;margin-bottom:.5rem'>"
                    f"{html.escape(voice_entry['kind'])} · {voice_entry['time']} · {save_state}<br>"
                    f"{html.escape(voice_entry['text'])}</div>",
                    unsafe_allow_html=True,
                )

    st.write("")
    st.markdown("## 🎙️ Traduire une phrase")
    with st.form("driver_interpreter_form"):
        traveller_language = st.selectbox("Langue du voyageur", list(TRAVELLER_LANGUAGES.keys()), key="traveller_language")
        audio_clip = st.audio_input("Appuyez pour enregistrer votre phrase en darija", sample_rate=16000, key="driver_darija_audio")
        translate_now = st.form_submit_button("Traduire pour le voyageur", type="primary", use_container_width=True)

    if translate_now:
        st.session_state.pop("driver_interpreter_result", None)
        if audio_clip is None:
            st.warning("Enregistrez d’abord une phrase en darija.")
        else:
            with st.spinner("Écoute et traduction en cours…"):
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
                    st.error("La phrase n’a pas été comprise. Parlez près du téléphone et réessayez.")
                except sr.RequestError:
                    st.error("La reconnaissance vocale est indisponible. Vérifiez la connexion Internet.")
                else:
                    try:
                        translated_text, provider_name = translate_darija_text(spoken_darija, target_code)
                        st.session_state.driver_interpreter_result["translation"] = translated_text
                        st.session_state.driver_interpreter_result["provider"] = provider_name
                    except (TranslationUnavailable, ValueError) as error:
                        st.warning(str(error))

    result = st.session_state.get("driver_interpreter_result")
    if result:
        st.markdown("### 🗣️ Phrase reconnue en darija")
        st.markdown(f"<div class='card' dir='rtl' style='font-size:1.35rem'>{html.escape(result['source'])}</div>", unsafe_allow_html=True)
        st.markdown(f"### 🌍 Traduction · {html.escape(result['language'])}")
        if result["translation"]:
            direction = "rtl" if result["target_code"] == "ar" else "ltr"
            st.markdown(f"<div class='card' dir='{direction}' style='font-size:1.35rem;min-height:4.5rem'>{html.escape(result['translation'])}</div>", unsafe_allow_html=True)
            audio_player(result["translation"], result["target_code"], "Faire écouter la traduction au voyageur")
        else:
            st.markdown(
                "<div class='card' style='font-size:1.1rem;min-height:4.5rem;color:#333'>"
                "La traduction dans la langue choisie apparaîtra ici.</div>",
                unsafe_allow_html=True,
            )
            if st.button("Réessayer la traduction", key="retry_driver_translation"):
                try:
                    translated_text, provider_name = translate_darija_text(result["source"], result["target_code"])
                    result["translation"] = translated_text
                    result["provider"] = provider_name
                    st.rerun()
                except (TranslationUnavailable, ValueError) as error:
                    st.warning(str(error))
    st.caption("L’audio et le texte sont traités par des services en ligne. N’enregistrez pas d’informations personnelles.")

elif mode == "🏨 Partenaires":
    header("", "Pré-réserver un transfert", "")
    hotel = st.selectbox("Établissement", ["Hôtel Atlas · Casablanca", "Riad Medina · Casablanca", "Hôtel partenaire · Centre-ville", "Autre partenaire"])
    transfer = st.selectbox("Trajet", ["Aéroport Mohammed V → Hôtel", "Hôtel → Stade Mohammed V", "Hôtel → Gare Casa-Voyageurs"])
    guest_count = st.number_input("Nombre de voyageurs", min_value=1, max_value=8, value=2)
    travel_date = st.date_input("Date")
    if st.button("Pré-réserver", type="primary", use_container_width=True):
        st.success(f"Demande simulée · {hotel} · {transfer} · {travel_date.strftime('%d/%m/%Y')} · {guest_count} voyageur(s).")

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

    header("", "Espace propriétaire · مول الطوموبيل", "Recettes, entretien et suivi par chauffeur.")
    owner_notice = st.session_state.pop("owner_action_notice", None)
    if owner_notice:
        notice_type, notice_text = owner_notice
        getattr(st, notice_type)(notice_text)
    today = datetime.now().date()
    daily_col, maintenance_col, driver_col = st.columns(3)
    today_receipts = [
        record for record in st.session_state.owner_records
        if record.get("record_type") == "driver_daily"
        and record.get("payload", {}).get("date") == today.isoformat()
    ]
    daily_total = sum(float(record["payload"].get("amount", 0)) for record in today_receipts)
    maintenance_due = []
    for record in st.session_state.owner_records:
        payload = record.get("payload", {})
        if record.get("record_type") != "maintenance" or not payload.get("next_due"):
            continue
        try:
            due_date = datetime.strptime(payload["next_due"], "%Y-%m-%d").date()
        except ValueError:
            continue
        if due_date <= today + timedelta(days=30):
            maintenance_due.append((due_date, payload))
    daily_col.metric("Recette du jour", money(daily_total))
    maintenance_col.metric("Entretiens à surveiller", len(maintenance_due))
    driver_col.metric("Chauffeurs suivis", len({record["payload"].get("driver", "") for record in today_receipts}))

    driver_panel, maintenance_panel = st.columns(2, gap="large")
    with driver_panel:
        st.markdown("## 👥 Recette par chauffeur")
        with st.form("owner_driver_daily_form"):
            owner_driver_name = st.text_input("Nom du chauffeur")
            owner_vehicle = st.text_input("Véhicule / matricule")
            owner_driver_amount = st.number_input("Recette du jour (MAD)", min_value=0.0, step=50.0)
            owner_driver_rides = st.number_input("Courses du jour", min_value=0, step=1)
            save_driver_daily = st.form_submit_button("Enregistrer la recette", type="primary", use_container_width=True)
        if save_driver_daily:
            if not owner_driver_name.strip():
                st.warning("Ajoutez le nom du chauffeur.")
            else:
                driver_name = owner_driver_name.strip()
                owner_record_id = uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"{st.session_state.active_user_id}:{today.isoformat()}:{driver_name.casefold()}:{owner_vehicle.strip().casefold()}",
                ).hex
                save_status = record_owner_action(
                    "driver_daily",
                    {
                        "date": today.isoformat(),
                        "driver": driver_name,
                        "vehicle": owner_vehicle.strip(),
                        "amount": float(owner_driver_amount),
                        "rides": int(owner_driver_rides),
                    },
                    record_id=owner_record_id,
                )
                if save_status == "saved":
                    st.session_state.owner_action_notice = ("success", "Recette enregistrée dans le suivi sécurisé.")
                elif save_status == "pending":
                    st.session_state.owner_action_notice = ("warning", "Réseau indisponible : la recette reste en attente de synchronisation.")
                else:
                    st.session_state.owner_action_notice = ("info", "Recette conservée dans cette session. Configurez Supabase pour la garder après déconnexion.")
                st.rerun()

        if today_receipts:
            st.dataframe(
                pd.DataFrame([
                    {
                        "Chauffeur": record["payload"].get("driver", ""),
                        "Véhicule": record["payload"].get("vehicle", ""),
                        "Courses": record["payload"].get("rides", 0),
                        "Recette MAD": record["payload"].get("amount", 0),
                        "Sauvegarde": "Cloud" if record.get("saved") else "En attente",
                    }
                    for record in today_receipts
                ]),
                hide_index=True,
                use_container_width=True,
            )

    with maintenance_panel:
        st.markdown("## 🛠️ Entretien")
        with st.form("owner_maintenance_form"):
            maintenance_vehicle = st.text_input("Véhicule / matricule", key="owner_maintenance_vehicle")
            maintenance_type = st.selectbox("Intervention", ["Vidange", "Pneus", "Visite technique", "Autre"])
            maintenance_last_date = st.date_input("Dernière intervention", value=today, key="owner_maintenance_last_date")
            maintenance_next_due = st.date_input("Prochaine échéance", value=today + timedelta(days=30), key="owner_maintenance_next_date")
            maintenance_cost = st.number_input("Coût (MAD)", min_value=0.0, step=50.0, key="owner_maintenance_cost")
            save_maintenance = st.form_submit_button("Enregistrer l’entretien", type="primary", use_container_width=True)
        if save_maintenance:
            status = record_owner_action(
                "maintenance",
                {
                    "vehicle": maintenance_vehicle.strip(),
                    "maintenance": maintenance_type,
                    "last_date": maintenance_last_date.isoformat(),
                    "next_due": maintenance_next_due.isoformat(),
                    "cost": float(maintenance_cost),
                },
            )
            if status == "saved":
                st.session_state.owner_action_notice = ("success", "Entretien enregistré.")
            elif status == "pending":
                st.session_state.owner_action_notice = ("warning", "Réseau indisponible : l’entretien reste en attente de synchronisation.")
            else:
                st.session_state.owner_action_notice = ("info", "Entretien conservé dans cette session. Configurez Supabase pour le garder après déconnexion.")
            st.rerun()

        if maintenance_due:
            st.markdown("### Échéances proches")
            for due_date, payload in sorted(maintenance_due, key=lambda item: item[0])[:5]:
                st.markdown(
                    f"- **{html.escape(payload.get('maintenance', 'Entretien'))}** · "
                    f"{html.escape(payload.get('vehicle') or 'Véhicule à préciser')} · "
                    f"{due_date.strftime('%d/%m/%Y')}"
                )
        elif any(record.get("record_type") == "maintenance" for record in st.session_state.owner_records):
            st.success("Aucune échéance dans les 30 prochains jours.")

    unsaved_owner_records = [record for record in st.session_state.owner_records if not record.get("saved")]
    if unsaved_owner_records and supabase_storage_configured():
        if st.button(f"☁️ Synchroniser {len(unsaved_owner_records)} donnée(s)", key="sync_owner_records", type="primary"):
            try:
                for record in unsaved_owner_records:
                    save_owner_record_cloud(record)
                    record["saved"] = True
            except requests.RequestException:
                st.warning("Certaines données restent en attente. Réessayez quand le réseau revient.")
            else:
                st.success("Les données propriétaire sont sauvegardées.")
    if not supabase_storage_configured():
        st.caption("Les données restent dans cette session sans Supabase configuré.")
