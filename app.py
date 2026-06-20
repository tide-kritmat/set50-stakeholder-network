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
[data-testid="stAppViewContainer"] { background-color: #0b0f1a; }
[data-testid="stSidebar"] { background-color: #111827; border-right: 1px solid #1e2d45; }

h1, h2, h3 { color: #e2f0fb; }
p, label, div { color: #94a3b8; }

.metric-card {
    background: linear-gradient(135deg, #111827 0%, #1a2744 100%);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    margin: 6px 0;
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
    "Banking": "#60a5fa",
    "Energy": "#fbbf24",
    "Technology": "#a78bfa",
    "Consumer": "#34d399",
    "Healthcare": "#f87171",
    "Property": "#fb923c",
    "Materials": "#94a3b8",
    "Transport": "#f472b6",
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

def plotly_network(G, selected_tickers, layout_algo):
    if layout_algo == "Spring":
        pos = nx.spring_layout(G, seed=42, k=2.5)
    elif layout_algo == "Kamada-Kawai":
        pos = nx.kamada_kawai_layout(G)
    else:
        pos = nx.circular_layout(G)

    edge_x, edge_y = [], []
    for u, v in G.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        mode='lines',
        line=dict(width=0.6, color='rgba(148,163,184,0.2)'),
        hoverinfo='none'
    )

    node_traces = []

    company_x, company_y, company_text, company_colors, company_sizes = [], [], [], [], []
    for node, attr in G.nodes(data=True):
        if attr.get("node_type") == "company":
            x, y = pos[node]
            company_x.append(x)
            company_y.append(y)
            d = SET50_DATA[node]
            company_text.append(f"<b>{node}</b><br>{d['name']}<br>Sector: {d['sector']}")
            company_colors.append(SECTOR_COLORS.get(d["sector"], "#94a3b8"))
            company_sizes.append(22)

    node_traces.append(go.Scatter(
        x=company_x, y=company_y,
        mode='markers+text',
        text=[n for n in G.nodes() if G.nodes[n].get("node_type") == "company"],
        textposition="top center",
        textfont=dict(size=9, color="#e2f0fb", family="IBM Plex Mono"),
        marker=dict(size=company_sizes, color=company_colors,
                    line=dict(width=2, color="#0b0f1a"),
                    symbol="circle"),
        hovertext=company_text,
        hoverinfo='text',
        name="Companies"
    ))

    for stype, color in STAKEHOLDER_COLORS.items():
        sx, sy, slabels, shover = [], [], [], []
        for node, attr in G.nodes(data=True):
            if attr.get("node_type") == stype:
                x, y = pos[node]
                sx.append(x)
                sy.append(y)
                label = attr.get("label", node)
                slabels.append(label[:20] + "…" if len(label) > 20 else label)
                shover.append(f"{label}<br>Type: {stype}")
        if sx:
            node_traces.append(go.Scatter(
                x=sx, y=sy,
                mode='markers',
                marker=dict(size=8, color=color,
                            line=dict(width=1, color="#0b0f1a"),
                            symbol="diamond"),
                hovertext=shover,
                hoverinfo='text',
                name=stype.capitalize()
            ))

    fig = go.Figure(data=[edge_trace] + node_traces)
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
        height=680,
        hovermode='closest',
        font=dict(family="IBM Plex Sans Thai")
    )
    return fig

# ─── LAYOUT ──────────────────────────────────────────────────────────────────

st.markdown("""
<div class="title-block">
  <div class="title-main">SET50 Stakeholder Network</div>
  <div class="title-sub">ความสัมพันธ์ระหว่างบริษัทใน SET50 กับ Stakeholders · Stock Exchange of Thailand</div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Sidebar
with st.sidebar:
    st.markdown("### 🎛️ ตั้งค่าการแสดงผล")

    sectors = sorted(set(v["sector"] for v in SET50_DATA.values()))
    selected_sectors = st.multiselect(
        "กรอง Sector",
        options=sectors,
        default=sectors[:3],
        help="เลือก sector ที่ต้องการดู"
    )

    filtered_tickers = [t for t, d in SET50_DATA.items() if d["sector"] in selected_sectors]

    selected_tickers = st.multiselect(
        "เลือกบริษัท (SET50)",
        options=sorted(filtered_tickers),
        default=sorted(filtered_tickers)[:10],
        help="เลือกบริษัทที่ต้องการแสดงใน network"
    )

    st.markdown("---")
    st.markdown("### 📌 ประเภท Stakeholder")
    col1, col2 = st.columns(2)
    with col1:
        show_shareholders = st.checkbox("Shareholders", value=True)
        show_executives = st.checkbox("Executives", value=True)
        show_subsidiaries = st.checkbox("Subsidiaries", value=False)
    with col2:
        show_institutional = st.checkbox("Institutional", value=True)
        show_regulators = st.checkbox("Regulators", value=False)

    max_stakeholders = st.slider("จำนวน stakeholder ต่อประเภท", 1, 5, 3)

    st.markdown("---")
    layout_algo = st.selectbox("Layout Algorithm", ["Spring", "Kamada-Kawai", "Circular"])

selected_types = []
if show_shareholders: selected_types.append("shareholders")
if show_executives: selected_types.append("executives")
if show_subsidiaries: selected_types.append("subsidiaries")
if show_institutional: selected_types.append("institutional")
if show_regulators: selected_types.append("regulators")

if not selected_tickers:
    st.warning("⚠️ กรุณาเลือกบริษัทอย่างน้อย 1 บริษัท")
    st.stop()

if not selected_types:
    st.warning("⚠️ กรุณาเลือก stakeholder อย่างน้อย 1 ประเภท")
    st.stop()

G = build_graph(selected_tickers, selected_types, max_stakeholders)

# Metrics
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'<div class="metric-card"><div class="metric-num">{len(selected_tickers)}</div><div class="metric-label">Companies</div></div>', unsafe_allow_html=True)
with col2:
    company_nodes = sum(1 for _, d in G.nodes(data=True) if d.get("node_type") == "company")
    stakeholder_nodes = G.number_of_nodes() - company_nodes
    st.markdown(f'<div class="metric-card"><div class="metric-num">{stakeholder_nodes}</div><div class="metric-label">Stakeholder Nodes</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="metric-card"><div class="metric-num">{G.number_of_edges()}</div><div class="metric-label">Connections</div></div>', unsafe_allow_html=True)
with col4:
    density = round(nx.density(G), 4)
    st.markdown(f'<div class="metric-card"><div class="metric-num">{density}</div><div class="metric-label">Network Density</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Legend
legend_html = '<div style="display:flex; gap:20px; flex-wrap:wrap; margin-bottom:12px;">'
for stype, color in STAKEHOLDER_COLORS.items():
    if stype in selected_types:
        legend_html += f'<div class="legend-item"><span class="legend-dot" style="background:{color}"></span><span style="color:#94a3b8;font-size:0.82rem">{stype.capitalize()}</span></div>'
legend_html += "</div>"
st.markdown(legend_html, unsafe_allow_html=True)

# Graph
fig = plotly_network(G, selected_tickers, layout_algo)
st.plotly_chart(fig, use_container_width=True)

# Company detail table
st.markdown("---")
st.markdown("### 📋 รายละเอียดบริษัทที่เลือก")
rows = []
for ticker in sorted(selected_tickers):
    d = SET50_DATA[ticker]
    rows.append({
        "Ticker": ticker,
        "Company": d["name"],
        "Sector": d["sector"],
        "Major Shareholders": ", ".join(d["shareholders"][:2]),
        "CEO/Executive": d["executives"][0] if d["executives"] else "-",
    })
df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)

# Network stats
st.markdown("---")
st.markdown("### 📊 Network Statistics")
col_a, col_b = st.columns(2)

with col_a:
    st.markdown("**Top 10 Nodes by Degree (Connections)**")
    degree_dict = dict(G.degree())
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
    df_sec = pd.DataFrame(list(sector_count.items()), columns=["Sector", "Count"]).sort_values("Count", ascending=False)
    st.dataframe(df_sec, use_container_width=True, hide_index=True)

st.markdown("---")
st.markdown('<p style="text-align:center;color:#334155;font-size:0.8rem">SET50 Social Network · Data for educational purposes · Built with Streamlit + NetworkX + Plotly</p>', unsafe_allow_html=True)