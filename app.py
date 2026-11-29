import uuid
import math
import html
import io
from datetime import datetime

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
    div.stButton > button[kind="primary"] { background:#111; color:#fff; border:2px solid #111; border-radius:10px; min-height:3.2rem; font-size:1.05rem; font-weight:700; }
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


def optional_secret(name):
    try:
        return str(st.secrets.get(name, "")).strip()
    except Exception:
        return ""


class TranslationUnavailable(Exception):
    pass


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
    st.markdown(
        f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


if "receipt" not in st.session_state:
    st.session_state.receipt = None
if "rides" not in st.session_state:
    st.session_state.rides = 1

with st.sidebar:
    st.markdown("## 🚕 TAXIYA")
    st.markdown("**TAXI LICENCIÉ · MAROC**")
    st.divider()
    mode = st.radio("Choisir l’espace", ["🧳 Voyageur", "🚕 Chauffeur", "🏨 Partenaires"], label_visibility="collapsed")
    st.divider()
    st.markdown("<span class='pill'>MAROC · TAXIYA</span>", unsafe_allow_html=True)
    st.markdown("<br><span class='fine'>Maquette · données indicatives</span>", unsafe_allow_html=True)


if mode == "🧳 Voyageur":
    header("TAXI LICENCIÉ · MAROC 2030", "Le taxi marocain, en toute simplicité.", "Choisissez deux villes, voyez un tarif estimatif et payez dans votre devise.")
    top = st.columns(3)
    for col, label, value, note in zip(
        top,
        ["Prix annoncé", "Paiement", "Réseau local"],
        ["Avant le départ", "Carte ou mobile", "Taxis licenciés"],
        ["Pas de surprise à l’arrivée", "MAD ou votre devise", "Partenaires de confiance"],
    ):
        with col:
            st.markdown(f'<div class="card"><div class="metric-label">{label}</div><div style="font-weight:700;font-size:1.08rem">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.12, .88], gap="large")
    with left:
        st.markdown('<div class="card-title">Votre trajet</div>', unsafe_allow_html=True)
        try:
            city_data = load_cities()
            city_source_note = f"{len(city_data)} communes urbaines disponibles · recherche par nom"
        except (requests.RequestException, ValueError, KeyError) as error:
            city_data = {
                name: {"name": name, "lat": point[0], "lon": point[1]}
                for name, point in FALLBACK_CITIES.items()
            }
            city_source_note = "Liste de secours · vérifiez la disponibilité de la connexion pour charger toutes les communes"
        city_options = list(city_data.keys())
        casablanca_option = next((i for i, label in enumerate(city_options) if city_data[label]["name"].casefold() == "casablanca"), 0)
        rabat_option = next((i for i, label in enumerate(city_options) if city_data[label]["name"].casefold() == "rabat"), min(1, len(city_options) - 1))
        origin_col, destination_col = st.columns(2)
        with origin_col:
            origin_key = st.selectbox("📍 Ville de départ", city_options, index=casablanca_option, key="origin_city")
        with destination_col:
            destination_key = st.selectbox("🏁 Ville d’arrivée", city_options, index=rabat_option, key="destination_city")
        origin, destination = city_data[origin_key], city_data[destination_key]
        route = f"{origin['name']} → {destination['name']}"
        distance_km = haversine_km(origin, destination) * 1.25
        distance_km = max(3, distance_km)
        fare_mad = round(25 + distance_km * 7)
        minutes = max(10, round(distance_km * 2.5))
        currencies = list(RATES.keys())
        c1, c2 = st.columns([1, 1])
        with c1:
            currency = st.selectbox("Afficher le prix en", currencies, format_func=lambda c: f"{c} · {CURRENCY_NAMES[c]}")
        with c2:
            payment = st.selectbox("Moyen de paiement", ["Carte bancaire", "Apple Pay / Google Pay", "Portefeuille mobile"])
        fx_fare = fare_mad / RATES[currency]
        st.markdown(f'<div style="margin:.8rem 0 .15rem;color:#222">Prix estimatif</div><div class="fare">{money(fx_fare, currency)}</div><div class="fine">≈ {money(fare_mad)} · {distance_km:.0f} km estimés · {minutes} min estimées · Taux de démonstration</div>', unsafe_allow_html=True)
        st.caption(city_source_note)
        st.write("")
        st.markdown('<div class="fine">Estimation de démonstration calculée à partir des centres des villes. Le chauffeur reçoit son paiement en dirhams. Confirmez le tarif et la disponibilité avec un taxi licencié.</div>', unsafe_allow_html=True)
        st.write("")
        if st.button("Réserver ce taxi", type="primary", use_container_width=True):
            now = datetime.now().astimezone()
            st.session_state.receipt = {
                "id": "TX-" + uuid.uuid4().hex[:8].upper(),
                "route": route,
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
        st.markdown('<div class="card-title">Carte du trajet</div>', unsafe_allow_html=True)
        st.caption("Les marqueurs indiquent le centre approximatif de chaque commune.")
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
                f"<div class='receipt'><span class='pill'>Réservation confirmée · {receipt['id']}</span>"
                f"<div style='margin:1rem 0 .25rem;font-weight:700;font-size:1.15rem'>{receipt['route']}</div>"
                f"<div class='fine'>{receipt['time']} · Taxi licencié partenaire</div><hr>"
                f"<div style='display:flex;justify-content:space-between'><span>Montant réglé</span><b>{receipt['fare_display']}</b></div>"
                f"<div style='display:flex;justify-content:space-between;margin-top:.45rem'><span>Versé au chauffeur</span><b>{money(receipt['fare_mad'])}</b></div>"
                f"<div class='fine' style='margin-top:.8rem'>Paiement : {receipt['payment']} · Confirmation de démonstration</div></div>",
                unsafe_allow_html=True,
            )
        with rc2:
            receipt_text = (
                f"TAXIYA — Reçu de démonstration\nRéférence : {receipt['id']}\n"
                f"Trajet : {receipt['route']}\nDate : {receipt['time']}\n"
                f"Payé : {receipt['fare_display']} ({receipt['currency']})\n"
                f"Montant chauffeur : {money(receipt['fare_mad'])}\nPaiement : {receipt['payment']}\n"
            )
            st.download_button("Télécharger le reçu", receipt_text, file_name=f"recu-{receipt['id']}.txt", mime="text/plain", use_container_width=True)
            st.info("Le paiement est simulé dans cette démo. Aucune carte n’est débitée.")

    st.write("")
    with st.expander("Quelques mots utiles en darija"):
        phrases = pd.DataFrame(
            [
                ["Bonjour", "Salam"],
                ["Où est le point taxi ?", "Fin kayn blass dyal taxi ?"],
                ["Merci", "Shukran"],
                ["Voici mon reçu", "Hada huwa reçu dyali"],
            ], columns=["Français", "Darija · transcription"],
        )
        st.dataframe(phrases, hide_index=True, use_container_width=True)

elif mode == "🚕 Chauffeur":
    header("ساهل وبالصوت · SIMPLE ET AUDIO", "Espace chauffeur", "Gros chiffres, peu de texte. Appuyez sur le haut-parleur pour écouter en darija.")
    available = st.toggle("🟢 Je suis disponible pour une course", value=True, key="driver_available")
    st.markdown(f"### {'✅ Disponible' if available else '⏸️ En pause'}")
    st.write("")
    left_driver, right_driver = st.columns(2, gap="large")
    with left_driver:
        st.markdown("<div class='card'><div style='font-size:1.2rem;font-weight:700'>💰 فلوس اليوم · AUJOURD’HUI</div><div style='font-size:2.8rem;font-weight:800;margin:.5rem 0'>640 MAD</div><div style='font-size:1.15rem'>8 courses terminées</div></div>", unsafe_allow_html=True)
        audio_player("الربح ديالك اليوم 640 درهم. درتي 8 رحلات.", "ar", "Écouter mes gains")
    with right_driver:
        st.markdown("<div class='card'><div style='font-size:1.2rem;font-weight:700'>🧾 الفلوس اللي غادي توصلك · À RECEVOIR</div><div style='font-size:2.8rem;font-weight:800;margin:.5rem 0'>0 MAD</div><div style='font-size:1.15rem'>Tout est versé</div></div>", unsafe_allow_html=True)
        audio_player("ما كاين حتى مبلغ باقي. الفلوس ديالك تسيفطات.", "ar", "Écouter mes versements")

    st.write("")
    st.markdown("## 🎙️ تواصل مع المسافر · INTERPRÈTE")
    st.markdown("**1. Choisissez la langue du voyageur.　2. Enregistrez votre phrase en darija.　3. Faites écouter la traduction.**")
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
        if result["translation"]:
            st.markdown(f"### 🌍 Traduction · {result['language']}")
            st.markdown(f"<div class='card' style='font-size:1.35rem'>{html.escape(result['translation'])}</div>", unsafe_allow_html=True)
            st.caption(f"Traduction fournie par {result.get('provider', 'le service disponible')}.")
            audio_player(result["translation"], result["target_code"], "Faire écouter la traduction au voyageur")
        elif st.button("Réessayer la traduction", key="retry_driver_translation"):
            try:
                translated_text, provider_name = translate_darija_text(result["source"], result["target_code"])
                result["translation"] = translated_text
                result["provider"] = provider_name
                st.rerun()
            except (TranslationUnavailable, ValueError) as error:
                st.warning(str(error))
    st.markdown("<div class='card' style='font-size:.9rem;margin-top:.5rem'>L’audio est envoyé à un service en ligne pour la transcription. La phrase transcrite peut être envoyée à un service de traduction et de synthèse vocale. Évitez les informations personnelles. Vérifiez le sens de la traduction avant toute décision importante.</div>", unsafe_allow_html=True)
    st.write("")
    st.markdown("### 🚕 آخر الرحلات · DERNIÈRES COURSES")
    st.markdown("<div class='card'><div style='font-size:1.3rem;font-weight:700'>1　Casablanca → Centre-ville</div><div style='font-size:1.15rem'>65 MAD　 ·　 Payée ✅</div></div>", unsafe_allow_html=True)
    st.markdown("<div class='card'><div style='font-size:1.3rem;font-weight:700'>2　Hôtel → Stade</div><div style='font-size:1.15rem'>75 MAD　 ·　 Payée ✅</div></div>", unsafe_allow_html=True)
    st.caption("Données fictives de démonstration. Utilisez les lecteurs audio pour écouter les messages en darija.")

else:
    header("Services tourisme & événements", "La mobilité continue après 2030.", "Préparez les trajets de vos clients et proposez une expérience d’arrivée plus fluide, toute l’année.")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown('<div class="card-title">Pré-réserver un transfert</div>', unsafe_allow_html=True)
        hotel = st.selectbox("Établissement", ["Hôtel Atlas · Casablanca", "Riad Medina · Casablanca", "Hôtel partenaire · Centre-ville", "Autre partenaire"])
        transfer = st.selectbox("Trajet", ["Aéroport Mohammed V → Hôtel", "Hôtel → Stade Mohammed V", "Hôtel → Gare Casa-Voyageurs"])
        guest_count = st.number_input("Nombre de voyageurs", min_value=1, max_value=8, value=2)
        travel_date = st.date_input("Date souhaitée")
        if st.button("Créer une demande de pré-réservation", type="primary", use_container_width=True):
            st.success(f"Demande enregistrée pour {hotel} · {travel_date.strftime('%d/%m/%Y')} · {guest_count} voyageur(s). Confirmation partenaire à venir.")
    with c2:
        st.markdown('<div class="card-title">Pourquoi devenir partenaire ?</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="card" style="background:#fff">
        <div class="stop"><b>Un réseau local licencié</b><br><small>Les courses sont confiées aux taxis partenaires.</small></div>
        <div class="stop"><b>Des clients internationaux</b><br><small>Prix lisibles et parcours disponible en plusieurs langues.</small></div>
        <div class="stop"><b>Une activité toute l’année</b><br><small>Tourisme, transferts aéroport, hôtels et grands événements.</small></div>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        st.markdown("**Modèle envisagé**")
        st.caption("Petite commission par transaction et services dédiés aux partenaires, comme la pré-réservation. Paramètres commerciaux à définir avec le réseau.")
    st.markdown("<div class='card'>Cette maquette illustre les parcours. Elle ne traite pas de réservation réelle et n’est pas reliée à un opérateur de paiement.</div>", unsafe_allow_html=True)
