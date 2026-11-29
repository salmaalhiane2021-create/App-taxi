import uuid
from datetime import datetime

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="TAXIYA · Mobilité au Maroc",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --ink:#17251f; --muted:#68756e; --green:#176b4b; --mint:#e9f4ed; --line:#e6ebe7; --gold:#e7b64b; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
    .stApp { background:#f7f8f5; }
    [data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:var(--muted); }
    h1,h2,h3 { font-family:'Manrope',sans-serif !important; letter-spacing:-.035em; color:var(--ink); }
    h1 { font-size:2.5rem !important; }
    .eyebrow { color:var(--green); text-transform:uppercase; font-size:.72rem; letter-spacing:.15em; font-weight:700; }
    .hero { padding:1.5rem 0 1rem; }
    .hero h1 { margin:.35rem 0 .45rem; }
    .hero p { color:var(--muted); font-size:1.04rem; max-width:700px; }
    .card { background:#fff; border:1px solid var(--line); border-radius:18px; padding:1.2rem 1.35rem; box-shadow:0 4px 18px rgba(23,37,31,.035); }
    .card-title { font-family:'Manrope',sans-serif; font-weight:700; font-size:1.08rem; margin-bottom:.8rem; }
    .metric-label { color:var(--muted); font-size:.8rem; margin-bottom:.2rem; }
    .metric-value { font-family:'Manrope',sans-serif; font-weight:800; font-size:1.65rem; letter-spacing:-.04em; }
    .metric-note { color:var(--muted); font-size:.78rem; margin-top:.15rem; }
    .fare { font-family:'Manrope',sans-serif; font-size:2.2rem; font-weight:800; letter-spacing:-.06em; }
    .pill { display:inline-block; background:var(--mint); color:var(--green); border-radius:99px; padding:.3rem .65rem; font-size:.75rem; font-weight:700; }
    .stop { border-left:2px solid #d5e6db; padding:0 0 .9rem 1rem; margin-left:.4rem; position:relative; }
    .stop:before { content:''; position:absolute; width:9px;height:9px;left:-5.5px;top:4px;border-radius:50%;background:var(--green); }
    .stop small { color:var(--muted); }
    .receipt { background:#fff; border:1px dashed #bdcfc3; border-radius:16px; padding:1.2rem; }
    div.stButton > button[kind="primary"] { background:var(--green); border:0; border-radius:10px; min-height:2.8rem; font-weight:700; }
    div.stButton > button { border-radius:10px; }
    .fine { font-size:.78rem; color:var(--muted); }
    hr { border-color:var(--line); }
    </style>
    """,
    unsafe_allow_html=True,
)


RATES = {"EUR": 10.85, "USD": 10.02, "GBP": 12.75, "CHF": 11.35, "MAD": 1.0}
CURRENCY_NAMES = {"EUR": "Euro", "USD": "Dollar US", "GBP": "Livre sterling", "CHF": "Franc suisse", "MAD": "Dirham marocain"}
ROUTES = {
    "Stade Mohammed V · Centre-ville": {"fare": 65, "minutes": 18, "km": 6},
    "Stade Mohammed V · Aéroport Mohammed V": {"fare": 280, "minutes": 38, "km": 30},
    "Stade Mohammed V · Corniche Ain Diab": {"fare": 95, "minutes": 24, "km": 10},
    "Gare Casa-Voyageurs · Stade Mohammed V": {"fare": 55, "minutes": 16, "km": 5},
    "Hôtel · Stade Mohammed V": {"fare": 75, "minutes": 20, "km": 7},
}


def money(value, currency="MAD"):
    symbols = {"EUR": "€", "USD": "$", "GBP": "£", "CHF": "CHF", "MAD": "MAD"}
    symbol = symbols[currency]
    if currency in ("CHF", "MAD"):
        return f"{value:,.0f} {symbol}".replace(",", " ")
    return f"{symbol}{value:,.2f}"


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
    st.caption("La ville, sans friction.")
    st.divider()
    mode = st.radio("Espace", ["Voyageur", "Chauffeur", "Partenaires"], label_visibility="collapsed")
    st.divider()
    st.markdown("<span class='pill'>🇲🇦 Maroc · Casablanca</span>", unsafe_allow_html=True)
    st.markdown("<br><span class='fine'>Démo produit · Tarifs et taux indicatifs</span>", unsafe_allow_html=True)


if mode == "Voyageur":
    header("Mobilité officielle · Maroc 2030", "Le taxi marocain, en toute simplicité.", "Un prix clair avant de monter. Un paiement dans votre devise. Un chauffeur de taxi licencié.")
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
        route = st.selectbox("Itinéraire", list(ROUTES.keys()), label_visibility="collapsed")
        route_info = ROUTES[route]
        currencies = ["EUR", "USD", "GBP", "CHF", "MAD"]
        c1, c2 = st.columns([1, 1])
        with c1:
            currency = st.selectbox("Afficher le prix en", currencies, format_func=lambda c: f"{c} · {CURRENCY_NAMES[c]}")
        with c2:
            payment = st.selectbox("Moyen de paiement", ["Carte bancaire", "Apple Pay / Google Pay", "Portefeuille mobile"])
        fare_mad = route_info["fare"]
        fx_fare = fare_mad / RATES[currency]
        st.markdown(f'<div style="margin:.8rem 0 .15rem;color:#68756e">Prix fixe estimé</div><div class="fare">{money(fx_fare, currency)}</div><div class="fine">≈ {money(fare_mad)} · {route_info["km"]} km · {route_info["minutes"]} min · Taux de démonstration</div>', unsafe_allow_html=True)
        st.write("")
        st.markdown('<div class="fine">Le chauffeur partenaire reçoit son paiement en dirhams. Le tarif réel peut varier selon le véhicule et les conditions de circulation.</div>', unsafe_allow_html=True)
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
                "minutes": route_info["minutes"],
            }
            st.session_state.rides += 1
            st.rerun()
    with right:
        st.markdown('<div class="card-title">Points de prise en charge</div>', unsafe_allow_html=True)
        st.caption("Repérez les zones taxi prévues près des lieux clés.")
        pickup = st.selectbox("Lieu", ["Stade Mohammed V · Porte 3", "Stade Mohammed V · Porte 7", "Casa-Voyageurs · Sortie principale", "Aéroport · Zone taxis officiels"])
        coords = pd.DataFrame({
            "latitude": [33.5794, 33.5812, 33.5973, 33.3675],
            "longitude": [-7.6031, -7.6004, -7.5898, -7.5899],
        })
        st.map(coords, color="#176b4b", size=90, zoom=11, use_container_width=True)
        st.markdown(f"<div class='fine'>📍 Point sélectionné : <b>{pickup}</b></div>", unsafe_allow_html=True)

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

elif mode == "Chauffeur":
    header("Espace chauffeur partenaire", "Vos courses. Vos revenus. En clair.", "Un tableau de bord pensé pour les taxis licenciés : paiement en dirhams, suivi simple et visibilité auprès des visiteurs.")
    metrics = st.columns(4)
    for col, label, value, note in zip(
        metrics,
        ["Revenus aujourd’hui", "Courses terminées", "En attente de versement", "Note voyageurs"],
        ["640 MAD", "8", "0 MAD", "4,9 / 5"],
        ["+12 % cette semaine", "Toutes payées", "Versé en dirhams", "Sur 36 avis"],
    ):
        with col:
            st.markdown(f'<div class="card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)
    st.write("")
    a, b = st.columns([1.2, .8], gap="large")
    with a:
        st.markdown('<div class="card-title">Revenus de la semaine</div>', unsafe_allow_html=True)
        earnings = pd.DataFrame({"Jour": ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"], "Revenus (MAD)": [420, 510, 380, 645, 570, 720, 640]}).set_index("Jour")
        st.bar_chart(earnings, color="#176b4b", use_container_width=True)
    with b:
        st.markdown('<div class="card-title">Dernières courses</div>', unsafe_allow_html=True)
        trips = pd.DataFrame([
            ["Aujourd’hui · 16:42", "Stade → Centre-ville", "65 MAD", "Payée"],
            ["Aujourd’hui · 15:10", "Hôtel → Stade", "75 MAD", "Payée"],
            ["Aujourd’hui · 13:26", "Gare → Stade", "55 MAD", "Payée"],
            ["Aujourd’hui · 11:04", "Stade → Aéroport", "280 MAD", "Payée"],
        ], columns=["Heure", "Trajet", "Votre part", "Statut"])
        st.dataframe(trips, hide_index=True, use_container_width=True)
    st.write("")
    st.markdown('<div class="card"><span class="pill">Visibilité partenaire</span><div style="font-weight:700;margin:.65rem 0 .25rem">Profil chauffeur vérifié</div><div class="fine">Vos informations de licence et de véhicule rassurent les voyageurs et facilitent la prise en charge.</div></div>', unsafe_allow_html=True)
    st.caption("Indicateurs d’exemple pour la maquette · Versements et courses non connectés à un système réel.")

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
        <div class="card" style="background:#f1f7f2">
        <div class="stop"><b>Un réseau local licencié</b><br><small>Les courses sont confiées aux taxis partenaires.</small></div>
        <div class="stop"><b>Des clients internationaux</b><br><small>Prix lisibles et parcours disponible en plusieurs langues.</small></div>
        <div class="stop"><b>Une activité toute l’année</b><br><small>Tourisme, transferts aéroport, hôtels et grands événements.</small></div>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        st.markdown("**Modèle envisagé**")
        st.caption("Petite commission par transaction et services dédiés aux partenaires, comme la pré-réservation. Paramètres commerciaux à définir avec le réseau.")
    st.info("Cette maquette illustre les parcours. Elle ne traite pas de réservation réelle et n’est pas reliée à un opérateur de paiement.")
