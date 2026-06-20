import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go
import json

st.set_page_config(
    page_title="SET50 Stakeholder Network",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@300;400;600&family=IBM+Plex+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans Thai', sans-serif;
}

.main { background-color: #0b0f1a; }
[data-testid="stAppViewContainer"] {
    background-color: #0b0f1a;
    background-image:
        radial-gradient(ellipse 900px 500px at 15% 0%, rgba(56,189,248,0.07), transparent 60%),
        radial-gradient(ellipse 900px 600px at 100% 30%, rgba(167,139,250,0.06), transparent 60%),
        linear-gradient(rgba(148,163,184,0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148,163,184,0.035) 1px, transparent 1px);
    background-size: auto, auto, 38px 38px, 38px 38px;
}
[data-testid="stSidebar"] {
    background-color: #0e1422;
    border-right: 1px solid #1e2d45;
    background-image: linear-gradient(180deg, rgba(56,189,248,0.04), transparent 30%);
}
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #38bdf8;
    font-size: 0.95rem;
    letter-spacing: 0.03em;
    margin-top: 4px;
    margin-bottom: 12px;
}
[data-testid="stSidebar"] hr {
    border-color: #1e2d45;
    margin: 20px 0;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] {
    background-color: #131c30;
    border-color: #233655;
    border-radius: 8px;
}
[data-testid="stSidebar"] .stSlider {
    padding-top: 4px;
}
[data-testid="stSidebar"] label {
    font-size: 0.84rem;
    color: #cbd5e1;
}
[data-testid="stSidebar"] [data-baseweb="tag"] {
    background-color: #1e3a5f !important;
    border-radius: 6px;
}

h1, h2, h3 { color: #e2f0fb; }
p, label, div { color: #94a3b8; }

.metric-card {
    background: linear-gradient(135deg, #111827 0%, #1a2744 100%);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    margin: 6px 0;
    position: relative;
    overflow: hidden;
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #38bdf8, transparent);
    opacity: 0.6;
}
.metric-card:hover {
    transform: translateY(-3px);
    border-color: #38bdf8;
    box-shadow: 0 8px 24px rgba(56,189,248,0.12);
}
.metric-icon {
    font-size: 1.1rem;
    opacity: 0.55;
    margin-bottom: 2px;
}
.metric-num {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2rem;
    font-weight: 600;
    color: #38bdf8;
}
.metric-label {
    font-size: 0.8rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 4px 0;
    font-size: 0.85rem;
}
.legend-dot {
    width: 12px; height: 12px;
    border-radius: 50%;
    display: inline-block;
}

.title-block {
    padding: 32px 0 8px 0;
}
.title-main {
    font-size: 2.2rem;
    font-weight: 600;
    color: #e2f0fb;
    letter-spacing: -0.02em;
    line-height: 1.2;
}
.title-sub {
    font-size: 0.95rem;
    color: #475569;
    margin-top: 6px;
    font-weight: 300;
}
.sector-tag {
    display: inline-block;
    background: #1e3a5f;
    color: #38bdf8;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 0.75rem;
    font-family: 'IBM Plex Mono', monospace;
    margin-bottom: 4px;
}

/* ── Motion: entrance + ambient life ───────────────────────────────────── */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes softGlow {
    0%, 100% { box-shadow: 0 0 0px rgba(56,189,248,0); }
    50%      { box-shadow: 0 0 22px rgba(56,189,248,0.10); }
}
@keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%      { transform: scale(1.35); opacity: 0.6; }
}

.metric-card {
    animation: fadeUp 0.6s ease-out both;
}
.metric-card:nth-of-type(1) { animation-delay: 0.02s; }
.metric-card:nth-of-type(2) { animation-delay: 0.10s; }
.metric-card:nth-of-type(3) { animation-delay: 0.18s; }
.metric-card:nth-of-type(4) { animation-delay: 0.26s; }

[data-testid="stPlotlyChart"] {
    animation: fadeUp 0.7s ease-out both, softGlow 5s ease-in-out infinite;
    animation-delay: 0.2s, 1s;
    border-radius: 14px;
    transition: transform 0.25s ease;
}
[data-testid="stPlotlyChart"]:hover {
    transform: scale(1.004);
}

[data-testid="stTabs"] {
    animation: fadeUp 0.5s ease-out both;
    animation-delay: 0.3s;
}
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 4px;
    border-bottom: 1px solid #1e2d45;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background-color: transparent;
    border-radius: 8px 8px 0 0;
    padding: 10px 18px;
    color: #64748b;
    font-weight: 500;
    transition: all 0.2s ease;
}
[data-testid="stTabs"] [data-baseweb="tab"]:hover {
    background-color: rgba(56,189,248,0.06);
    color: #cbd5e1;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background-color: rgba(56,189,248,0.08) !important;
    color: #38bdf8 !important;
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background-color: #38bdf8;
    height: 2.5px;
}

.legend-dot {
    position: relative;
}
.legend-dot::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background: inherit;
    animation: pulseDot 2.4s ease-in-out infinite;
}

[data-testid="stDataFrame"] {
    animation: fadeUp 0.5s ease-out both;
}
</style>
""", unsafe_allow_html=True)

# ─── DATA ────────────────────────────────────────────────────────────────────

SET50_DATA = {
    "ADVANC": {"name": "Advanced Info Service", "sector": "Technology", "shareholders": ["Intouch Holdings", "SingTel Strategic", "Thai NVDR", "AIA", "Vanguard"], "executives": ["Somchai Lertsutiwong (CEO)", "Prathet Tankuranun", "Tipchai Tangpiriyakorn"], "subsidiaries": ["AWN", "AIN", "ADVANC Tower"], "institutional": ["Kasikorn Asset", "BBL Asset", "Krungthai Asset"], "regulators": ["NBTC", "SEC Thailand"]},
    "AOT": {"name": "Airports of Thailand", "sector": "Transport", "shareholders": ["Ministry of Finance", "Thai NVDR", "Social Security Office", "Vanguard", "BlackRock"], "executives": ["Nitinai Sirismatthakarn (CEO)", "Kirati Kijmanawat"], "subsidiaries": ["Suvarnabhumi Airport", "Don Mueang Airport", "Phuket Airport"], "institutional": ["Government Pension Fund", "Krung Thai Asset"], "regulators": ["Civil Aviation Authority", "Ministry of Transport"]},
    "AWC": {"name": "Asset World Corp", "sector": "Property", "shareholders": ["TCC Group", "Thai NVDR", "Singapore GIC", "Norges Bank", "AIA"], "executives": ["Wallapa Traisorat (CEO)", "Panote Sirivadhanabhakdi"], "subsidiaries": ["Marriott Hotels TH", "Hilton TH", "Empire Tower"], "institutional": ["Krungthai Asset", "Kasikorn Asset"], "regulators": ["SEC Thailand", "BOT"]},
    "BANPU": {"name": "Banpu Public Co", "sector": "Energy", "shareholders": ["Banpu Holdings", "Thai NVDR", "AIA", "Vanguard", "Norges Bank"], "executives": ["Somruedee Chaimongkol (CEO)", "Chanin Vongkusolkit"], "subsidiaries": ["Banpu Power", "Banpu Minerals", "IPPI"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Energy Regulatory Commission", "SEC Thailand"]},
    "BBL": {"name": "Bangkok Bank", "sector": "Banking", "shareholders": ["Sophonpanich Family", "Thai NVDR", "Vanguard", "BlackRock", "Norges Bank"], "executives": ["Chartsiri Sophonpanich (CEO)", "Deja Tulananda"], "subsidiaries": ["BBL Asset Management", "Bualuang Securities", "BBL Insurance"], "institutional": ["Government Pension Fund", "Social Security Office"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "BCP": {"name": "Bangchak Corporation", "sector": "Energy", "shareholders": ["PTT", "Thai NVDR", "Social Security Office", "Kasikorn Asset", "AIA"], "executives": ["Chaiwat Kovavisarach (CEO)", "Naris Chaiyasoot"], "subsidiaries": ["Bangchak Refinery", "BCP Innovation", "Nido Petroleum"], "institutional": ["Krungthai Asset", "BBL Asset"], "regulators": ["Energy Regulatory Commission", "Ministry of Energy"]},
    "BDMS": {"name": "Bangkok Dusit Med", "sector": "Healthcare", "shareholders": ["Prasert Prasarttong-Osoth Family", "Thai NVDR", "GIC Singapore", "Norges Bank", "Vanguard"], "executives": ["Prasert Prasarttong-Osoth (Chairman)", "Chuladej Yossundara (CEO)"], "subsidiaries": ["Bangkok Hospital", "Samitivej Hospital", "BNH Hospital"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["FDA Thailand", "Ministry of Public Health"]},
    "BH": {"name": "Bumrungrad Hospital", "sector": "Healthcare", "shareholders": ["Kasikorn Asset", "Thai NVDR", "Vanguard", "BlackRock", "AIA"], "executives": ["Pradit Theekakul (CEO)", "John Doyle"], "subsidiaries": ["Bumrungrad International", "BH Wellness", "RAM-BH"], "institutional": ["BBL Asset", "Government Pension Fund"], "regulators": ["FDA Thailand", "Ministry of Public Health"]},
    "BTS": {"name": "BTS Group Holdings", "sector": "Transport", "shareholders": ["Keeree Kanjanapas Group", "Thai NVDR", "AIA", "Vanguard", "GIC Singapore"], "executives": ["Keeree Kanjanapas (Chairman)", "Surapong Laoha-Unya (CEO)"], "subsidiaries": ["BTS Skytrain", "VGI Global Media", "U City"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["Bangkok Metropolitan", "Ministry of Transport"]},
    "CBG": {"name": "Carabao Group", "sector": "Consumer", "shareholders": ["Sathien Setthasit", "Thai NVDR", "Krung Thai Asset", "AIA", "Norges Bank"], "executives": ["Sathien Setthasit (CEO)", "Yutti Osathanugrah"], "subsidiaries": ["Carabao Tawandang", "Est Cola TH", "Carabao UK"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["FDA Thailand", "Ministry of Commerce"]},
    "CENTEL": {"name": "Central Plaza Hotel", "sector": "Property", "shareholders": ["Central Group", "Thai NVDR", "GIC Singapore", "AIA", "Vanguard"], "executives": ["Thirayuth Chirathivat (CEO)", "Suthipong Chirathivat"], "subsidiaries": ["Centara Hotels", "Centara Food & Bev", "KFC Thailand"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["Tourism Authority", "Ministry of Commerce"]},
    "COM7": {"name": "COM7 Public Co", "sector": "Technology", "shareholders": ["Krisda Utamote", "Thai NVDR", "Kasikorn Asset", "AIA", "Norges Bank"], "executives": ["Krisda Utamote (CEO)", "Pattanapol Wimuktayon"], "subsidiaries": ["BaNANA IT", "iStudio Thailand", "Advice IT"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["Ministry of Commerce", "SEC Thailand"]},
    "CPALL": {"name": "CP All", "sector": "Consumer", "shareholders": ["Charoen Pokphand Group", "Thai NVDR", "Vanguard", "BlackRock", "AIA"], "executives": ["Korsak Chairasmisak (CEO)", "Piyawat Titasattavorakul"], "subsidiaries": ["7-Eleven Thailand", "Makro Thailand", "CP Fresh Mart"], "institutional": ["Kasikorn Asset", "Government Pension Fund"], "regulators": ["Ministry of Commerce", "FDA Thailand"]},
    "CPF": {"name": "Charoen Pokphand Foods", "sector": "Consumer", "shareholders": ["Charoen Pokphand Group", "Thai NVDR", "Vanguard", "Norges Bank", "GIC Singapore"], "executives": ["Prasit Boondoungprasert (CEO)", "Adirek Sripratak"], "subsidiaries": ["CP Foods Vietnam", "CP Foods China", "CPF Trading"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Ministry of Agriculture", "FDA Thailand"]},
    "CPN": {"name": "Central Pattana", "sector": "Property", "shareholders": ["Central Group", "Thai NVDR", "GIC Singapore", "Vanguard", "AIA"], "executives": ["Nattakit Tangpoonsinthana (CEO)", "Preecha Ekkunagul"], "subsidiaries": ["CentralWorld", "Central Westgate", "Central Festival"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["BOI Thailand", "Ministry of Commerce"]},
    "DELTA": {"name": "Delta Electronics TH", "sector": "Technology", "shareholders": ["Delta Electronics Taiwan", "Thai NVDR", "AIA", "Vanguard", "Norges Bank"], "executives": ["Chansin Treenuchagron (CEO)", "Khwanchai Phuvanitchit"], "subsidiaries": ["Delta Electronics Mfg", "Delta Power Solutions", "DET Energy Storage"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["BOI Thailand", "Ministry of Industry"]},
    "DTAC": {"name": "Total Access Comm", "sector": "Technology", "shareholders": ["Telenor ASA", "Thai NVDR", "AIA", "Vanguard", "Kasikorn Asset"], "executives": ["Sharad Mehrotra (CEO)", "Lars-Ake Norling"], "subsidiaries": ["DTAC Trinet", "DTAC TriNet Broadband", "PaySbuy"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["NBTC", "Ministry of Digital"]},
    "EA": {"name": "Energy Absolute", "sector": "Energy", "shareholders": ["Somphote Ahunai", "Thai NVDR", "Kasikorn Asset", "AIA", "Norges Bank"], "executives": ["Somphote Ahunai (CEO)", "Amorn Sapthaweekul"], "subsidiaries": ["EA Wind Power", "EA Solar", "Mine Mobility"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["Energy Regulatory Commission", "EGAT"]},
    "EGCO": {"name": "Electricity Gen Corp", "sector": "Energy", "shareholders": ["EGAT", "Thai NVDR", "Krungthai Asset", "AIA", "Social Security Office"], "executives": ["Jakgrich Pibulpairoj (CEO)", "Wisit Laohapoonrungsee"], "subsidiaries": ["KEGCO", "Quezon Power PH", "Kaeng Krachan Power"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Energy Regulatory Commission", "Ministry of Energy"]},
    "GLOBAL": {"name": "Siam Global House", "sector": "Consumer", "shareholders": ["Vittaya Tejapibul", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Vittaya Tejapibul (CEO)", "Supree Jarooncharsri"], "subsidiaries": ["Global House Stores", "GH Distribution", "GH Property"], "institutional": ["Krungthai Asset", "BBL Asset"], "regulators": ["Ministry of Commerce", "SEC Thailand"]},
    "GPSC": {"name": "Global Power Synergy", "sector": "Energy", "shareholders": ["PTT", "IRPC", "Thai NVDR", "Kasikorn Asset", "AIA"], "executives": ["Chawalit Tippawanich (CEO)", "Pichai Chunhavajira"], "subsidiaries": ["GPSC Wind", "Ichinoseki Solar JP", "GPSC IRPC"], "institutional": ["BBL Asset", "Government Pension Fund"], "regulators": ["Energy Regulatory Commission", "SEC Thailand"]},
    "GULF": {"name": "Gulf Energy Development", "sector": "Energy", "shareholders": ["Sarath Ratanavadi", "Thai NVDR", "GIC Singapore", "Vanguard", "AIA"], "executives": ["Sarath Ratanavadi (CEO)", "Yupapin Wangviwat"], "subsidiaries": ["Gulf MP", "INTEQ", "Gulf TP"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["Energy Regulatory Commission", "EGAT"]},
    "HMPRO": {"name": "Home Product Center", "sector": "Consumer", "shareholders": ["Land & Houses", "Thai NVDR", "AIA", "Vanguard", "Kasikorn Asset"], "executives": ["Wanchai Chirathivat (CEO)", "Khematat Phahulrat"], "subsidiaries": ["HomePro Stores", "HomePro Online", "Mega Home"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["Ministry of Commerce", "FDA Thailand"]},
    "INTUCH": {"name": "Intouch Holdings", "sector": "Technology", "shareholders": ["Shinawatra Family Trust", "Thai NVDR", "AIA", "Vanguard", "Norges Bank"], "executives": ["Tithiphan Chuerboonchai (CEO)", "Anant Kaewruamvongs"], "subsidiaries": ["ADVANC", "Thaicom", "CS Loxinfo"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["NBTC", "SEC Thailand"]},
    "IVL": {"name": "Indorama Ventures", "sector": "Materials", "shareholders": ["Lohia Family", "Thai NVDR", "Vanguard", "BlackRock", "GIC Singapore"], "executives": ["Aloke Lohia (CEO)", "D K Agarwal"], "subsidiaries": ["IVL Fibers", "IVL Packaging", "IVL Chemicals"], "institutional": ["Kasikorn Asset", "Norges Bank"], "regulators": ["Ministry of Industry", "BOI Thailand"]},
    "KBANK": {"name": "Kasikornbank", "sector": "Banking", "shareholders": ["Kasikorn Thai Family", "Thai NVDR", "Vanguard", "BlackRock", "Norges Bank"], "executives": ["Kattiya Indaravijaya (CEO)", "Pipit Aneaknithi"], "subsidiaries": ["Kasikorn Asset", "Kasikorn Factoring", "KBank Private Banking"], "institutional": ["Government Pension Fund", "Social Security Office"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "KCE": {"name": "KCE Electronics", "sector": "Technology", "shareholders": ["Chaovalit Ekabut", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Chaovalit Ekabut (CEO)", "Sansern Wongcha-um"], "subsidiaries": ["KCE PCB", "KCEA Austria", "KCE America"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["BOI Thailand", "Ministry of Industry"]},
    "KTB": {"name": "Krungthai Bank", "sector": "Banking", "shareholders": ["Financial Institutions Dev Fund", "Thai NVDR", "Social Security Office", "Vanguard", "AIA"], "executives": ["Payong Srivanich (CEO)", "Surapol Opasatien"], "subsidiaries": ["Krungthai Asset", "KTB Securities", "Krungthai Card"], "institutional": ["Government Pension Fund", "Kasikorn Asset"], "regulators": ["Bank of Thailand", "Ministry of Finance"]},
    "KTC": {"name": "Krungthai Card", "sector": "Banking", "shareholders": ["Krungthai Bank", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Ravipa Lertnuwat (CEO)", "Supat Jamsawang"], "subsidiaries": ["KTC Credit Card", "KTC Nano", "KTC Flexi"], "institutional": ["BBL Asset", "Government Pension Fund"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "LH": {"name": "Land and Houses", "sector": "Property", "shareholders": ["Anant Asavabhokhin", "Thai NVDR", "AIA", "Kasikorn Asset", "Vanguard"], "executives": ["Naporn Sunthornchitcharoen (CEO)", "Adisorn Thananun-narapool"], "subsidiaries": ["Land & Houses Bank", "LH Financial Group", "Quality Houses"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["BOI Thailand", "Ministry of Interior"]},
    "MINT": {"name": "Minor International", "sector": "Consumer", "shareholders": ["Minor Holdings", "Thai NVDR", "GIC Singapore", "Vanguard", "AIA"], "executives": ["Dillip Rajakarier (CEO)", "William Heinecke (Chairman)"], "subsidiaries": ["Minor Hotels", "The Pizza Company", "NH Hotels"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Tourism Authority", "Ministry of Commerce"]},
    "MTC": {"name": "Muangthai Capital", "sector": "Banking", "shareholders": ["Chuchat Petaumpai", "Thai NVDR", "AIA", "Vanguard", "Norges Bank"], "executives": ["Chuchat Petaumpai (CEO)", "Piyawat Pattanapiradeekul"], "subsidiaries": ["MTC Nano Finance", "MTC Leasing", "MTC Digital"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["Bank of Thailand", "Ministry of Finance"]},
    "OR": {"name": "PTT Oil & Retail", "sector": "Energy", "shareholders": ["PTT", "Thai NVDR", "GIC Singapore", "Vanguard", "AIA"], "executives": ["Jirawat Pantumrongkul (CEO)", "Supattra Paopiamsap"], "subsidiaries": ["PTT Station", "Cafe Amazon", "PTT Lubricants"], "institutional": ["Kasikorn Asset", "Government Pension Fund"], "regulators": ["Energy Regulatory Commission", "Ministry of Energy"]},
    "OSP": {"name": "Osotspa", "sector": "Consumer", "shareholders": ["Kanjanapas Family", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Adilek Kanjanapas (CEO)", "Panya Kanjanapas"], "subsidiaries": ["Shark Energy", "M150 Thailand", "OSP Vietnam"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["FDA Thailand", "Ministry of Commerce"]},
    "PTTEP": {"name": "PTT Exploration & Prod", "sector": "Energy", "shareholders": ["PTT", "Thai NVDR", "Vanguard", "BlackRock", "Norges Bank"], "executives": ["Montri Rawanchaikul (CEO)", "Phongsthorn Thavisin"], "subsidiaries": ["PTTEP Offshore", "PTTEP Algae", "PTTEP Int'l"], "institutional": ["Government Pension Fund", "Kasikorn Asset"], "regulators": ["Department of Mineral Fuels", "Ministry of Energy"]},
    "PTTGC": {"name": "PTT Global Chemical", "sector": "Materials", "shareholders": ["PTT", "Thai NVDR", "Vanguard", "Norges Bank", "AIA"], "executives": ["Kongkrapan Intarajang (CEO)", "Supattra Paopiamsap"], "subsidiaries": ["PTTGC Innovation", "Nouryon JV", "PTTGC America"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Ministry of Industry", "BOI Thailand"]},
    "PTT": {"name": "PTT Public Company", "sector": "Energy", "shareholders": ["Ministry of Finance", "Thai NVDR", "Vanguard", "BlackRock", "Norges Bank"], "executives": ["Auttapol Rerkpiboon (CEO)", "Buranin Rattanasombat"], "subsidiaries": ["PTTEP", "PTTGC", "PTT LNG"], "institutional": ["Government Pension Fund", "Social Security Office"], "regulators": ["Ministry of Energy", "Energy Regulatory Commission"]},
    "RATCH": {"name": "Ratch Group", "sector": "Energy", "shareholders": ["EGAT", "Thai NVDR", "AIA", "Kasikorn Asset", "Vanguard"], "executives": ["Sopon Pattanaphesaj (CEO)", "Kriengkrai Thiennukul"], "subsidiaries": ["Ratchaburi Power", "RATCH Australia", "Ratch-Lao Services"], "institutional": ["BBL Asset", "Government Pension Fund"], "regulators": ["Energy Regulatory Commission", "Ministry of Energy"]},
    "RS": {"name": "RS Public Company", "sector": "Technology", "shareholders": ["Surachai Chetchotisak", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Surachai Chetchotisak (CEO)", "Permsak Wongpattanakit"], "subsidiaries": ["RS Music", "Lifestar Health", "Shopping D"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["NBTC", "FDA Thailand"]},
    "SAWAD": {"name": "Srisawad Corporation", "sector": "Banking", "shareholders": ["Srisawad Family", "Thai NVDR", "AIA", "Norges Bank", "Kasikorn Asset"], "executives": ["Nopparat Rakthum (CEO)", "Chaloemsak Sirithanakarn"], "subsidiaries": ["Srisawad Finance", "Srisawad Leasing", "SAWAD Capital"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "SCB": {"name": "SCB X", "sector": "Banking", "shareholders": ["Crown Property Bureau", "Thai NVDR", "Vanguard", "BlackRock", "Norges Bank"], "executives": ["Arthid Nanthawithaya (CEO)", "Arak Sutivong"], "subsidiaries": ["Siam Commercial Bank", "SCB Securities", "Card X"], "institutional": ["Government Pension Fund", "Social Security Office"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "SCC": {"name": "Siam Cement Group", "sector": "Materials", "shareholders": ["Crown Property Bureau", "Thai NVDR", "Vanguard", "BlackRock", "AIA"], "executives": ["Roongrote Rangsiyopash (CEO)", "Thammasak Sethaudom"], "subsidiaries": ["SCG Cement", "SCG Packaging", "SCG Chemicals"], "institutional": ["Kasikorn Asset", "Government Pension Fund"], "regulators": ["Ministry of Industry", "BOI Thailand"]},
    "SCGP": {"name": "SCG Packaging", "sector": "Materials", "shareholders": ["Siam Cement Group", "Thai NVDR", "GIC Singapore", "Norges Bank", "AIA"], "executives": ["Wichan Jitpukdee (CEO)", "Nithipat Tongpun"], "subsidiaries": ["SCGP Fiber", "Fajar Surya Indonesia", "SCGP Packaging"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Ministry of Industry", "BOI Thailand"]},
    "SPALI": {"name": "Supalai Public Co", "sector": "Property", "shareholders": ["Prateep Tangmatitham", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Prateep Tangmatitham (CEO)", "Tritecha Tangmatitham"], "subsidiaries": ["Supalai Premier", "Supalai Orchard", "Supalai Lite"], "institutional": ["BBL Asset", "Krungthai Asset"], "regulators": ["BOI Thailand", "Ministry of Interior"]},
    "STGT": {"name": "Sri Trang Gloves TH", "sector": "Healthcare", "shareholders": ["Sri Trang Agro-Industry", "Thai NVDR", "Vanguard", "AIA", "Norges Bank"], "executives": ["Viyavood Sincharoenkul (CEO)", "Chaichana Chaiworaporn"], "subsidiaries": ["STGT Manufacturing", "Sri Trang USA", "STGT Trading"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["FDA Thailand", "Ministry of Industry"]},
    "STA": {"name": "Sri Trang Agro-Industry", "sector": "Materials", "shareholders": ["Viyavood Sincharoenkul Family", "Thai NVDR", "AIA", "Norges Bank", "Vanguard"], "executives": ["Viyavood Sincharoenkul (CEO)", "Chaichana Chaiworaporn"], "subsidiaries": ["STGT", "Sri Trang Latex", "STA Rubber"], "institutional": ["Kasikorn Asset", "Krungthai Asset"], "regulators": ["Ministry of Agriculture", "BOI Thailand"]},
    "TISCO": {"name": "TISCO Financial Group", "sector": "Banking", "shareholders": ["Sumitomo Mitsui Banking", "Thai NVDR", "AIA", "Kasikorn Asset", "Norges Bank"], "executives": ["Sakchai Peechapat (CEO)", "Somkiat Sirichatchai"], "subsidiaries": ["TISCO Bank", "TISCO Asset", "TISCO Securities"], "institutional": ["BBL Asset", "Government Pension Fund"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "TOP": {"name": "Thai Oil", "sector": "Energy", "shareholders": ["PTT", "Thai NVDR", "Vanguard", "Norges Bank", "AIA"], "executives": ["Veerasak Kositpaisal (CEO)", "Buranin Rattanasombat"], "subsidiaries": ["Thai Paraxylene", "Thai Lube Base", "Top Solvent"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["Ministry of Energy", "Energy Regulatory Commission"]},
    "TRUE": {"name": "True Corporation", "sector": "Technology", "shareholders": ["Charoen Pokphand Group", "Thai NVDR", "GIC Singapore", "AIA", "Norges Bank"], "executives": ["Manat Manavutiveth (CEO)", "Suphachai Chearavanont"], "subsidiaries": ["True Move H", "TrueVisions", "True Digital"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["NBTC", "Ministry of Digital"]},
    "TTB": {"name": "TMBThanachart Bank", "sector": "Banking", "shareholders": ["ING Group", "Thai NVDR", "Ministry of Finance", "AIA", "Norges Bank"], "executives": ["Piti Tantakasem (CEO)", "Rathian Srimongkol"], "subsidiaries": ["TTB Analytics", "TTB Leasing", "TTB Securities"], "institutional": ["Kasikorn Asset", "Government Pension Fund"], "regulators": ["Bank of Thailand", "SEC Thailand"]},
    "WHA": {"name": "WHA Corporation", "sector": "Property", "shareholders": ["Jareeporn Jarukijkanjana", "Thai NVDR", "GIC Singapore", "AIA", "Norges Bank"], "executives": ["Jareeporn Jarukijkanjana (CEO)", "David Nardone"], "subsidiaries": ["WHA Industrial Estate", "WHA Utilities", "WHA Premium Growth REIT"], "institutional": ["Kasikorn Asset", "BBL Asset"], "regulators": ["BOI Thailand", "Industrial Estate Authority"]},
}

STAKEHOLDER_COLORS = {
    "shareholders": "#38bdf8",
    "executives": "#a78bfa",
    "subsidiaries": "#34d399",
    "institutional": "#fb923c",
    "regulators": "#f472b6",
}

SECTOR_COLORS = {
    "Banking": "#3b82f6",
    "Energy": "#f59e0b",
    "Technology": "#a855f7",
    "Consumer": "#22d3ee",
    "Healthcare": "#ef4444",
    "Property": "#ec4899",
    "Materials": "#84cc16",
    "Transport": "#eab308",
}

def build_graph(selected_tickers, selected_types, max_stakeholders):
    G = nx.Graph()
    for ticker in selected_tickers:
        data = SET50_DATA[ticker]
        G.add_node(ticker, node_type="company", sector=data["sector"], label=ticker)
        for stype in selected_types:
            items = data.get(stype, [])[:max_stakeholders]
            for item in items:
                node_id = f"{stype}::{item}"
                if not G.has_node(node_id):
                    G.add_node(node_id, node_type=stype, label=item)
                G.add_edge(ticker, node_id, edge_type=stype)
    return G

STAKEHOLDER_SYMBOLS = {
    "shareholders": "diamond",
    "executives": "diamond-wide",
    "subsidiaries": "square",
    "institutional": "diamond-tall",
    "regulators": "hexagon",
}

def hex_to_rgba(hex_color, alpha):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"

def plotly_network(G, selected_tickers, layout_algo):
    if layout_algo == "Spring":
        pos = nx.spring_layout(G, seed=42, k=0.9, iterations=400)
    elif layout_algo == "Kamada-Kawai":
        pos = nx.kamada_kawai_layout(G)
    else:
        pos = nx.circular_layout(G)

    degree_dict = dict(G.degree())

    # Pull stakeholder nodes that connect to only one company in toward that
    # company's position — this is what stops single-link nodes from drifting
    # to the far edges of the canvas and creating long straggling edges.
    for node, attr in G.nodes(data=True):
        if attr.get("node_type") != "company":
            deg = degree_dict.get(node, 0)
            if deg == 1:
                neighbor = next(iter(G.neighbors(node)))
                nx_, ny_ = pos[neighbor]
                sx_, sy_ = pos[node]
                pos[node] = (nx_ + (sx_ - nx_) * 0.32, ny_ + (sy_ - ny_) * 0.32)
            elif deg >= 2:
                neighbors = list(G.neighbors(node))
                cx_ = sum(pos[nb][0] for nb in neighbors) / len(neighbors)
                cy_ = sum(pos[nb][1] for nb in neighbors) / len(neighbors)
                sx_, sy_ = pos[node]
                pos[node] = (cx_ + (sx_ - cx_) * 0.45, cy_ + (sy_ - cy_) * 0.45)

    node_traces = []

    def curved_edge_points(x0, y0, x1, y1, bend=0.12, steps=14):
        """Quadratic-bezier-style curve so long edges arc gently instead of
        cutting straight across the canvas — much calmer to look at."""
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        # perpendicular offset, scaled by edge length so short edges stay straight-ish
        length = (dx ** 2 + dy ** 2) ** 0.5
        px, py = -dy, dx
        norm = (px ** 2 + py ** 2) ** 0.5 or 1
        cx = mx + (px / norm) * length * bend
        cy = my + (py / norm) * length * bend
        xs, ys = [], []
        for i in range(steps + 1):
            t = i / steps
            xt = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1
            yt = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1
            xs.append(xt)
            ys.append(yt)
        return xs, ys

    # ── Edges, drawn per-stakeholder-type, as soft faded arcs rather than flat lines ──
    for stype, color in STAKEHOLDER_COLORS.items():
        ex, ey = [], []
        for u, v, edata in G.edges(data=True):
            if edata.get("edge_type") == stype:
                x0, y0 = pos[u]
                x1, y1 = pos[v]
                xs, ys = curved_edge_points(x0, y0, x1, y1)
                ex += xs + [None]
                ey += ys + [None]
        if ex:
            node_traces.append(go.Scatter(
                x=ex, y=ey,
                mode='lines',
                line=dict(width=0.7, color=hex_to_rgba(color, 0.14), shape='spline', smoothing=1.0),
                hoverinfo='none',
                showlegend=False
            ))

    # ── Company nodes: soft outer glow layer first, then crisp marker on top ──
    company_nodes_list = [n for n in G.nodes() if G.nodes[n].get("node_type") == "company"]
    company_x, company_y, company_text, company_colors, company_sizes = [], [], [], [], []
    for node in company_nodes_list:
        x, y = pos[node]
        company_x.append(x)
        company_y.append(y)
        d = SET50_DATA[node]
        deg = degree_dict.get(node, 1)
        company_text.append(f"<b>{node}</b><br>{d['name']}<br>Sector: {d['sector']}<br>Connections: {deg}")
        company_colors.append(SECTOR_COLORS.get(d["sector"], "#94a3b8"))
        company_sizes.append(18 + min(deg, 20) * 1.6)

    glow_colors = [hex_to_rgba(c, 0.16) for c in company_colors]
    node_traces.append(go.Scatter(
        x=company_x, y=company_y,
        mode='markers',
        marker=dict(size=[s * 1.9 for s in company_sizes], color=glow_colors,
                    line=dict(width=0)),
        hoverinfo='skip',
        showlegend=False
    ))

    node_traces.append(go.Scatter(
        x=company_x, y=company_y,
        mode='markers',
        marker=dict(size=company_sizes, color=company_colors,
                    line=dict(width=2.5, color="#f8fafc"),
                    opacity=0.97,
                    symbol="circle"),
        hovertext=company_text,
        hoverinfo='text',
        name="Companies"
    ))

    # Labels as their own trace, one per company, with position chosen by
    # whichever neighbor is closest — pointing the label away from its
    # nearest neighbor cuts down most of the overlap seen with "all top".
    label_positions = ["top center", "bottom center", "middle right", "middle left"]
    for i, node in enumerate(company_nodes_list):
        x0, y0 = pos[node]
        best_dir = "top center"
        if len(company_nodes_list) > 1:
            nearest_dx, nearest_dy, best_dist = 0, 1, float("inf")
            for j, other in enumerate(company_nodes_list):
                if i == j:
                    continue
                x1, y1 = pos[other]
                dist = (x1 - x0) ** 2 + (y1 - y0) ** 2
                if dist < best_dist:
                    best_dist = dist
                    nearest_dx, nearest_dy = x1 - x0, y1 - y0
            if abs(nearest_dx) > abs(nearest_dy):
                best_dir = "middle left" if nearest_dx > 0 else "middle right"
            else:
                best_dir = "bottom center" if nearest_dy > 0 else "top center"
        node_traces.append(go.Scatter(
            x=[x0], y=[y0],
            mode='text',
            text=[f"<b>{node}</b>"],
            textposition=best_dir,
            textfont=dict(size=12, color="#ffffff", family="IBM Plex Mono"),
            hoverinfo='skip',
            showlegend=False
        ))

    # ── Stakeholder nodes: distinct shape per type, sized by their own degree ──
    for stype, color in STAKEHOLDER_COLORS.items():
        sx, sy, ssize, shover = [], [], [], []
        for node, attr in G.nodes(data=True):
            if attr.get("node_type") == stype:
                x, y = pos[node]
                sx.append(x)
                sy.append(y)
                label = attr.get("label", node)
                deg = degree_dict.get(node, 1)
                ssize.append(7 + min(deg, 6) * 1.8)
                shover.append(f"<b>{label}</b><br>Type: {stype.capitalize()}<br>Linked companies: {deg}")
        if sx:
            node_traces.append(go.Scatter(
                x=sx, y=sy,
                mode='markers',
                marker=dict(size=ssize, color=hex_to_rgba(color, 0.85),
                            line=dict(width=1.2, color=color),
                            symbol=STAKEHOLDER_SYMBOLS.get(stype, "diamond")),
                hovertext=shover,
                hoverinfo='text',
                name=stype.capitalize()
            ))

    fig = go.Figure(data=node_traces)
    fig.update_layout(
        paper_bgcolor="#0b0f1a",
        plot_bgcolor="#0b0f1a",
        showlegend=True,
        legend=dict(
            bgcolor="#111827",
            bordercolor="#1e3a5f",
            borderwidth=1,
            font=dict(color="#94a3b8", size=11),
            x=0.01, y=0.99
        ),
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=760,
        hovermode='closest',
        hoverlabel=dict(
            bgcolor="#111827",
            bordercolor="#38bdf8",
            font=dict(color="#e2f0fb", size=13, family="IBM Plex Sans Thai")
        ),
        transition=dict(duration=400, easing="cubic-in-out"),
        font=dict(family="IBM Plex Sans Thai")
    )
    return fig

# ─── LAYOUT ──────────────────────────────────────────────────────────────────

st.markdown("""
<div class="title-block">
  <div class="title-main">SET50 Stakeholder Network</div>
  <div class="title-sub">Mapping relationships between SET50-listed companies and their stakeholders · Stock Exchange of Thailand</div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Sidebar
with st.sidebar:
    st.markdown("### 🎛️ Display Settings")

    sectors = sorted(set(v["sector"] for v in SET50_DATA.values()))
    selected_sectors = st.multiselect(
        "Filter by sector",
        options=sectors,
        default=sectors,
        help="Choose which sectors to include"
    )

    filtered_tickers = [t for t, d in SET50_DATA.items() if d["sector"] in selected_sectors]

    selected_tickers = st.multiselect(
        "Select companies (SET50)",
        options=sorted(filtered_tickers),
        default=sorted(filtered_tickers),
        help="Choose which companies to show in the network"
    )

    st.markdown("---")
    st.markdown("### 📌 Stakeholder Types")
    col1, col2 = st.columns(2)
    with col1:
        show_shareholders = st.checkbox("Shareholders", value=True)
        show_executives = st.checkbox("Executives", value=True)
        show_subsidiaries = st.checkbox("Subsidiaries", value=False)
    with col2:
        show_institutional = st.checkbox("Institutional", value=True)
        show_regulators = st.checkbox("Regulators", value=False)

    max_stakeholders = st.slider("Stakeholders shown per type", 1, 5, 3)

    st.markdown("---")
    layout_algo = st.selectbox("Layout algorithm", ["Kamada-Kawai", "Spring", "Circular"])

selected_types = []
if show_shareholders: selected_types.append("shareholders")
if show_executives: selected_types.append("executives")
if show_subsidiaries: selected_types.append("subsidiaries")
if show_institutional: selected_types.append("institutional")
if show_regulators: selected_types.append("regulators")

if not selected_tickers:
    st.warning("⚠️ Select at least one company to continue.")
    st.stop()

if not selected_types:
    st.warning("⚠️ Select at least one stakeholder type to continue.")
    st.stop()

G = build_graph(selected_tickers, selected_types, max_stakeholders)
degree_dict = dict(G.degree())

# Metrics — shown above the tabs so they stay visible regardless of view
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'<div class="metric-card"><div class="metric-icon">🏢</div><div class="metric-num">{len(selected_tickers)}</div><div class="metric-label">Companies</div></div>', unsafe_allow_html=True)
with col2:
    company_nodes = sum(1 for _, d in G.nodes(data=True) if d.get("node_type") == "company")
    stakeholder_nodes = G.number_of_nodes() - company_nodes
    st.markdown(f'<div class="metric-card"><div class="metric-icon">🔗</div><div class="metric-num">{stakeholder_nodes}</div><div class="metric-label">Stakeholder Nodes</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="metric-card"><div class="metric-icon">↔️</div><div class="metric-num">{G.number_of_edges()}</div><div class="metric-label">Connections</div></div>', unsafe_allow_html=True)
with col4:
    density = round(nx.density(G), 4)
    st.markdown(f'<div class="metric-card"><div class="metric-icon">📡</div><div class="metric-num">{density}</div><div class="metric-label">Network Density</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab_network, tab_table, tab_stats = st.tabs(["🕸️  Network", "📋  Company Table", "📊  Statistics"])

# ── Tab 1: Network graph ──────────────────────────────────────────────────
with tab_network:
    legend_html = '<div style="display:flex; gap:20px; flex-wrap:wrap; margin-bottom:12px;">'
    for stype, color in STAKEHOLDER_COLORS.items():
        if stype in selected_types:
            legend_html += f'<div class="legend-item"><span class="legend-dot" style="background:{color}"></span><span style="color:#94a3b8;font-size:0.82rem">{stype.capitalize()}</span></div>'
    legend_html += "</div>"
    st.markdown(legend_html, unsafe_allow_html=True)

    st.info("🔍 **Tip:** Scroll to zoom in, click-drag to pan. With all 50 companies shown, zoom into a cluster to read labels clearly — use the sidebar to narrow down companies for a cleaner view.")

    fig = plotly_network(G, selected_tickers, layout_algo)
    st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})

    st.caption("Node size scales with degree (number of connections). Hover any node for full details.")

# ── Tab 2: Company detail table ───────────────────────────────────────────
with tab_table:
    st.markdown("### Company Details")
    rows = []
    for ticker in sorted(selected_tickers):
        d = SET50_DATA[ticker]
        rows.append({
            "Ticker": ticker,
            "Company": d["name"],
            "Sector": d["sector"],
            "Major Shareholders": ", ".join(d["shareholders"][:2]),
            "CEO/Executive": d["executives"][0] if d["executives"] else "-",
            "Connections": degree_dict.get(ticker, 0),
        })
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download as CSV", csv, "set50_companies.csv", "text/csv")

# ── Tab 3: Network statistics ─────────────────────────────────────────────
with tab_stats:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Top 10 Nodes by Degree (Connections)**")
        top_nodes = sorted(degree_dict.items(), key=lambda x: x[1], reverse=True)[:10]
        df_deg = pd.DataFrame(top_nodes, columns=["Node", "Degree"])
        df_deg["Node"] = df_deg["Node"].apply(lambda x: x.split("::")[-1])
        st.dataframe(df_deg, use_container_width=True, hide_index=True)

    with col_b:
        st.markdown("**Sector Distribution**")
        sector_count = {}
        for t in selected_tickers:
            s = SET50_DATA[t]["sector"]
            sector_count[s] = sector_count.get(s, 0) + 1

        pie_fig = go.Figure(data=[go.Pie(
            labels=list(sector_count.keys()),
            values=list(sector_count.values()),
            hole=0.55,
            marker=dict(colors=[SECTOR_COLORS.get(s, "#94a3b8") for s in sector_count.keys()],
                        line=dict(color="#0b0f1a", width=2)),
            textfont=dict(color="#e2f0fb", size=12, family="IBM Plex Sans Thai"),
            hoverinfo='label+value+percent'
        )])
        pie_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
            legend=dict(font=dict(color="#94a3b8", size=11)),
            margin=dict(l=10, r=10, t=10, b=10),
            height=320,
        )
        st.plotly_chart(pie_fig, use_container_width=True)

    st.markdown("---")
    st.markdown("**Stakeholder Type Breakdown**")
    stype_count = {}
    for _, d in G.nodes(data=True):
        nt = d.get("node_type")
        if nt and nt != "company":
            stype_count[nt] = stype_count.get(nt, 0) + 1
    if stype_count:
        bar_fig = go.Figure(data=[go.Bar(
            x=list(stype_count.keys()),
            y=list(stype_count.values()),
            marker=dict(color=[STAKEHOLDER_COLORS.get(k, "#94a3b8") for k in stype_count.keys()]),
            text=list(stype_count.values()),
            textposition='outside'
        )])
        bar_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10),
            height=280,
            xaxis=dict(color="#94a3b8", showgrid=False),
            yaxis=dict(color="#94a3b8", showgrid=True, gridcolor="rgba(148,163,184,0.1)"),
            font=dict(family="IBM Plex Sans Thai")
        )
        st.plotly_chart(bar_fig, use_container_width=True)

st.markdown("---")
st.markdown('<p style="text-align:center;color:#334155;font-size:0.8rem">SET50 Social Network · Data for educational purposes · Built with Streamlit + NetworkX + Plotly</p>', unsafe_allow_html=True)