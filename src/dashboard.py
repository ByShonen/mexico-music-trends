"""
dashboard.py
Premium dashboard — México Music Trends.
"""

import sqlite3
import json
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="México Music Trends",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── PREMIUM STYLESHEET ──────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root {
    --bg-primary: #0a0a0f;
    --bg-secondary: #12121a;
    --bg-card: rgba(255,255,255,0.03);
    --glass: rgba(255,255,255,0.05);
    --glass-border: rgba(255,255,255,0.08);
    --accent: #1db954;
    --accent-glow: rgba(29,185,84,0.3);
    --accent2: #e74c3c;
    --accent3: #8b5cf6;
    --text-primary: #f0f0f5;
    --text-secondary: rgba(240,240,245,0.55);
    --text-muted: rgba(240,240,245,0.3);
}

/* ── Animated gradient background ── */
.stApp {
    background: linear-gradient(-45deg, #0a0a0f, #0f0a1a, #0a1a0f, #1a0a0f);
    background-size: 400% 400%;
    animation: gradientShift 20s ease infinite;
}
@keyframes gradientShift {
    0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%}
}

/* ── Global typography ── */
* { font-family: 'Inter', -apple-system, sans-serif !important; }
html, body, [class*="css"] { color: var(--text-primary); }

h1 {
    font-size: 2.8rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em !important;
    background: linear-gradient(135deg, #1db954 0%, #1ed760 50%, #ffffff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.2rem !important;
}
h2 {
    font-size: 1.6rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
    color: var(--text-primary) !important;
}
h3 {
    font-size: 1.15rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em !important;
    color: var(--text-primary) !important;
}

/* ── Reduce Streamlit default padding ── */
.block-container {
    padding: 2rem 2rem 1rem !important;
    max-width: 1400px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--glass-border);
}

/* ── Glass metric cards ── */
[data-testid="stMetric"] {
    background: var(--glass);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--glass-border);
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}
[data-testid="stMetric"]::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--accent), var(--accent3), var(--accent2));
    opacity: 0.8;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: rgba(29,185,84,0.25);
    box-shadow: 0 8px 32px rgba(29,185,84,0.1);
}
[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em !important;
}
[data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, var(--text-primary), var(--accent));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
[data-testid="stMetricDelta"] {
    font-weight: 600 !important;
}

/* ── Divider as subtle gradient line ── */
hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent) !important;
    margin: 1.5rem 0 !important;
}
[data-testid="stDivider"] {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent) !important;
}

/* ── Tabs ── */
button[data-baseweb="tab"] {
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
    letter-spacing: 0.02em;
    transition: all 0.3s ease;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom-color: var(--accent) !important;
    font-weight: 700 !important;
}

/* ── Multiselect tags ── */
span[data-baseweb="tag"] {
    background: rgba(29,185,84,0.15) !important;
    border: 1px solid rgba(29,185,84,0.3) !important;
    border-radius: 8px !important;
}
span[data-baseweb="tag"] span {
    color: #1db954 !important;
}

/* ── Slider accent ── */
[data-testid="stSlider"] [data-baseweb="thumb"] {
    background: var(--accent) !important;
    box-shadow: 0 0 12px var(--accent-glow) !important;
}
[data-testid="stSlider"] [data-baseweb="track"] {
    background: var(--accent) !important;
}

/* ── Data table ── */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid var(--glass-border);
}

/* ── Expander (detail cards) ── */
[data-testid="stExpander"] {
    background: var(--glass);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--glass-border);
    border-radius: 12px;
    margin-bottom: 0.5rem;
    transition: all 0.3s ease;
}
[data-testid="stExpander"]:hover {
    border-color: rgba(29,185,84,0.2);
}
[data-testid="stExpander"] summary {
    font-weight: 600 !important;
}

/* ── Info/caption styling ── */
.stCaption, [data-testid="stCaption"] {
    color: var(--text-secondary) !important;
}

/* ── Plotly chart container glow ── */
[data-testid="stPlotlyChart"] {
    border-radius: 16px;
    border: 1px solid var(--glass-border);
    background: var(--glass);
    padding: 0.5rem;
}

/* ── Animated section headers ── */
.section-header {
    position: relative;
    display: inline-block;
}
.section-header::after {
    content: '';
    position: absolute;
    bottom: -4px; left: 0;
    width: 40px; height: 3px;
    background: var(--accent);
    border-radius: 2px;
    animation: expandLine 0.6s ease-out forwards;
}
@keyframes expandLine {
    from { width: 0; } to { width: 40px; }
}

/* ── Genre rank list ── */
.genre-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    border-radius: 10px;
    background: var(--glass);
    border: 1px solid transparent;
    margin-bottom: 6px;
    transition: all 0.3s ease;
    cursor: default;
}
.genre-row:hover {
    background: rgba(255,255,255,0.06);
    border-color: var(--glass-border);
    transform: translateX(4px);
}
.genre-rank {
    font-size: 0.7rem;
    font-weight: 700;
    color: var(--accent);
    min-width: 22px;
}
.genre-name {
    font-weight: 600;
    font-size: 0.92rem;
    flex: 1;
}
.genre-meta {
    font-size: 0.75rem;
    color: var(--text-secondary);
    text-align: right;
    white-space: nowrap;
}

/* ── Pulse animation for live dot ── */
.pulse-dot {
    display: inline-block;
    width: 8px; height: 8px;
    background: var(--accent);
    border-radius: 50%;
    margin-right: 8px;
    animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
    0%,100%{opacity:1;box-shadow:0 0 0 0 var(--accent-glow)}
    50%{opacity:0.7;box-shadow:0 0 0 8px rgba(29,185,84,0)}
}

/* ── Footer ── */
.footer-text {
    text-align: center;
    color: var(--text-muted);
    font-size: 0.78rem;
    letter-spacing: 0.04em;
    padding: 1rem 0 2rem;
}

/* ── Mobile stacking ── */
@media (max-width: 768px) {
    [data-testid="column"] { min-width: 100% !important; }
    h1 { font-size: 1.8rem !important; }
    .block-container { padding: 1rem 0.8rem !important; }
}

/* ── Hide Streamlit hamburger & footer ── */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""",
    unsafe_allow_html=True,
)


# ── LOAD DATA ───────────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    conn = sqlite3.connect("data/mexico.db")
    tracks = pd.read_sql("SELECT * FROM tracks ORDER BY rank ASC", conn)
    generos = pd.read_sql("SELECT * FROM generos ORDER BY total_oyentes DESC", conn)
    conn.close()

    tracks["generos"] = tracks["generos"].apply(json.loads)
    tracks["rank"] = tracks["rank"] + 1

    genres_exploded = tracks.explode("generos").rename(columns={"generos": "genero"})
    return tracks, generos, genres_exploded


tracks, generos, genres_exploded = cargar_datos()

TOTAL_LISTENERS = tracks["oyentes"].sum()

# ── PLOTLY THEME ────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#f0f0f5", size=13),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.04)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.04)"),
    hoverlabel=dict(
        bgcolor="#1a1a2e",
        bordercolor="rgba(29,185,84,0.3)",
        font=dict(color="#f0f0f5", size=13),
    ),
)


# ── HEADER ──────────────────────────────────────────────────────
st.markdown(
    '<h1><span class="pulse-dot"></span>México Music Trends</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p style="color:rgba(240,240,245,0.55); font-size:0.95rem; margin-top:-0.3rem;'
    ' letter-spacing:0.02em;">'
    "Top tracks y géneros · Last.fm · ETL Pipeline: Python · Pandas · SQLite</p>",
    unsafe_allow_html=True,
)
st.markdown("---")


# ── KPI STRIP ───────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("🎧 Tracks analizados", f"{len(tracks)}")
k2.metric("🎤 Artistas únicos", f"{tracks['artista'].nunique()}")
k3.metric("🎼 Géneros", f"{len(generos)}")
k4.metric("👂 Oyentes totales", f"{TOTAL_LISTENERS:,}")
st.markdown("---")


# ── GÉNEROS ─────────────────────────────────────────────────────
st.markdown('<h2 class="section-header">🎼 Géneros más populares</h2>', unsafe_allow_html=True)
st.markdown('<div style="height:0.6rem"></div>', unsafe_allow_html=True)

gcol1, gcol2 = st.columns([2, 1])

with gcol1:
    top_n = st.slider("Mostrar top:", min_value=5, max_value=20, value=10, key="genre_slider")
    top_generos = generos.head(top_n)

    fig_genres = go.Figure(data=[go.Pie(
        labels=top_generos["genero"],
        values=top_generos["total_oyentes"],
        hole=0.5,
        textinfo="percent",
        textfont=dict(size=12, color="#f0f0f5"),
        hovertemplate="<b>%{label}</b><br>Oyentes: %{value:,}<br>%{percent}<extra></extra>",
        marker=dict(
            colors=[f"rgba(29,185,84,{0.3 + 0.7 * (1 - i / len(top_generos))})" for i in range(len(top_generos))],
            line=dict(color="rgba(0,0,0,0.3)", width=1),
        ),
    )])
    fig_genres.update_layout(
        **PLOTLY_LAYOUT,
        title=dict(text="Oyentes por género", font=dict(size=16, color="rgba(240,240,245,0.7)")),
        height=400,
        showlegend=False,
    )
    st.plotly_chart(fig_genres, width="stretch", config={"displayModeBar": False})

with gcol2:
    st.markdown(f'<p style="font-weight:700; font-size:1rem; margin-bottom:0.8rem;">'
                f'Top {top_n} géneros</p>', unsafe_allow_html=True)
    for i, row in top_generos.iterrows():
        pct = row["total_oyentes"] / TOTAL_LISTENERS * 100
        st.markdown(
            f'<div class="genre-row">'
            f'<span class="genre-rank">#{i+1}</span>'
            f'<span class="genre-name">{row["genero"]}</span>'
            f'<span class="genre-meta">{pct:.1f}% · {row["total_artistas"]} art.</span>'
            f"</div>",
            unsafe_allow_html=True,
        )

st.markdown("---")


# ── TRACKS ──────────────────────────────────────────────────────
st.markdown(
    f'<h2 class="section-header">🎧 Los {len(tracks)} tracks más escuchados</h2>',
    unsafe_allow_html=True,
)
st.markdown('<div style="height:0.6rem"></div>', unsafe_allow_html=True)

fcol1, fcol2, fcol3 = st.columns(3)

with fcol1:
    artistas = sorted(tracks["artista"].unique())
    artista_sel = st.multiselect("Filtrar por artista:", artistas, default=None)

with fcol2:
    todos_generos = sorted(generos["genero"].tolist())
    genero_sel = st.multiselect("Filtrar por género:", todos_generos, default=None)

with fcol3:
    rank_range = st.slider(
        "Rango de rank:",
        min_value=1,
        max_value=len(tracks),
        value=(1, len(tracks)),
        key="rank_slider",
    )

filtered = tracks.copy()
if artista_sel:
    filtered = filtered[filtered["artista"].isin(artista_sel)]
if genero_sel:
    mask = filtered["generos"].apply(lambda gs: any(g in gs for g in genero_sel))
    filtered = filtered[mask]
filtered = filtered[
    (filtered["rank"] >= rank_range[0]) & (filtered["rank"] <= rank_range[1])
]

st.markdown(
    f'<p style="color:var(--text-secondary); font-size:0.88rem;">'
    f'Mostrando <strong style="color:var(--accent)">{len(filtered)}</strong> '
    f"de {len(tracks)} tracks</p>",
    unsafe_allow_html=True,
)

# ── OYENTES CHART ───────────────────────────────────────────────
if not filtered.empty:
    top_chart = filtered.head(25)
    fig_tracks = go.Figure()
    fig_tracks.add_trace(go.Bar(
        y=[f"#{r['rank']} {r['track'][:28]}" for _, r in top_chart.iloc[::-1].iterrows()],
        x=top_chart.iloc[::-1]["oyentes"],
        orientation="h",
        marker=dict(
            color=top_chart.iloc[::-1]["oyentes"],
            colorscale=[[0, "rgba(139,92,246,0.2)"], [0.5, "rgba(139,92,246,0.5)"], [1, "#8b5cf6"]],
            line=dict(width=0),
            cornerradius=4,
        ),
        hovertemplate="<b>%{y}</b><br>Oyentes: %{x:,}<extra></extra>",
        name="",
    ))
    tracks_layout = {**PLOTLY_LAYOUT}
    tracks_layout["yaxis"] = {**PLOTLY_LAYOUT["yaxis"], "tickfont": dict(size=11)}
    tracks_layout["margin"] = dict(l=200, r=20, t=50, b=30)
    fig_tracks.update_layout(
        **tracks_layout,
        title=dict(text="Oyentes por track (top 25 del filtro)", font=dict(size=15, color="rgba(240,240,245,0.7)")),
        height=max(350, len(top_chart) * 28 + 80),
        showlegend=False,
    )
    st.plotly_chart(fig_tracks, width="stretch", config={"displayModeBar": False})

st.markdown('<div style="height:0.4rem"></div>', unsafe_allow_html=True)

# ── TABS ────────────────────────────────────────────────────────
tab_tabla, tab_detalle = st.tabs(["📋 Tabla completa", "🔎 Detalle por track"])

with tab_tabla:
    st.dataframe(
        filtered[["rank", "track", "artista", "oyentes", "generos"]],
        column_config={
            "rank": st.column_config.NumberColumn("Rank", format="%d"),
            "track": "Canción",
            "artista": "Artista",
            "oyentes": st.column_config.NumberColumn("Oyentes", format="%d"),
            "generos": st.column_config.ListColumn("Géneros"),
        },
        hide_index=True,
        width="stretch",
        height=520,
    )

with tab_detalle:
    if filtered.empty:
        st.info("No hay tracks con los filtros seleccionados.")
    else:
        st.markdown(
            """
            <style>
            .track-list { list-style: none; padding: 0; margin: 0; }
            .track-item {
                display: flex;
                align-items: center;
                padding: 8px 12px;
                border-radius: 8px;
                margin-bottom: 4px;
                background: rgba(255,255,255,0.02);
                border: 1px solid rgba(255,255,255,0.04);
                transition: all 0.2s ease;
            }
            .track-item:hover {
                background: rgba(255,255,255,0.05);
                border-color: rgba(29,185,84,0.2);
            }
            .track-rank {
                font-size: 0.75rem;
                font-weight: 700;
                color: var(--accent);
                min-width: 32px;
            }
            .track-name {
                font-weight: 600;
                font-size: 0.88rem;
                flex: 1;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
            .track-meta {
                font-size: 0.78rem;
                color: var(--text-secondary);
                text-align: right;
                white-space: nowrap;
                margin-left: 12px;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        items_html = ""
        for _, row in filtered.head(50).iterrows():
            items_html += (
                f'<li class="track-item">'
                f'<span class="track-rank">#{row["rank"]}</span>'
                f'<span class="track-name">{row["track"]}</span>'
                f'<span class="track-meta">{row["artista"]} ({row["oyentes"]:,})</span>'
                f"</li>"
            )
        st.markdown(f'<ul class="track-list">{items_html}</ul>', unsafe_allow_html=True)


# ── FOOTER ──────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p class="footer-text">'
    "Proyecto de portafolio · Pipeline ETL con Python, Pandas, SQLite y Streamlit<br>"
    'Datos de <a href="https://www.last.fm" style="color:var(--accent);text-decoration:none;">'
    "Last.fm</a></p>",
    unsafe_allow_html=True,
)
