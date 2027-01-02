import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import time
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# ==================================================
# 1. KONFIGURASI HALAMAN
# ==================================================

st.set_page_config(
    page_title="Global Earthquake Monitoring Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# 1B. REFINED OBSERVATORY UI STYLING (UI ONLY)
# ==================================================

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

        :root {
            --bg-canvas: #090d16;
            --bg-surface: #0f1623;
            --bg-surface-elevated: #141d2e;
            --border-subtle: rgba(148, 163, 184, 0.14);
            --border-accent: rgba(251, 146, 60, 0.36);
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --accent-amber: #fb923c;
            --accent-crimson: #f43f5e;
            --accent-sky: #38bdf8;
            --accent-emerald: #34d399;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 0%, rgba(56, 189, 248, 0.08), transparent 36%),
                radial-gradient(circle at 88% 8%, rgba(251, 146, 60, 0.08), transparent 38%),
                var(--bg-canvas);
        }

        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.6rem;
            max-width: 1440px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0c121d 0%, #090d16 100%);
            border-right: 1px solid var(--border-subtle);
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.2rem;
        }

        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            font-size: 0.86rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #cbd5e1 !important;
            margin-top: 0.9rem !important;
            margin-bottom: 0.45rem !important;
        }

        [data-testid="stSidebar"] [data-baseweb="tag"] {
            background-color: rgba(251, 146, 60, 0.14) !important;
            border: 1px solid rgba(251, 146, 60, 0.32) !important;
            color: #fed7aa !important;
            border-radius: 999px !important;
        }

        /* Hero Header */
        .hero-card {
            position: relative;
            background: linear-gradient(135deg, rgba(15, 22, 35, 0.96) 0%, rgba(20, 29, 46, 0.88) 60%, rgba(30, 27, 46, 0.82) 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 20px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1.35rem;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.32);
            overflow: hidden;
        }

        .hero-card::after {
            content: "";
            position: absolute;
            top: -80px;
            right: -60px;
            width: 240px;
            height: 240px;
            background: radial-gradient(circle, rgba(251, 146, 60, 0.16) 0%, transparent 70%);
            pointer-events: none;
        }

        .hero-top {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.65rem;
            margin-bottom: 0.75rem;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #fdba74;
            background: rgba(251, 146, 60, 0.12);
            border: 1px solid rgba(251, 146, 60, 0.28);
            padding: 0.28rem 0.72rem;
            border-radius: 999px;
        }

        .hero-dot {
            width: 7px;
            height: 7px;
            border-radius: 999px;
            background: #34d399;
            box-shadow: 0 0 10px rgba(52, 211, 153, 0.85);
        }

        .hero-meta {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            color: var(--text-secondary);
            background: rgba(9, 13, 22, 0.55);
            border: 1px solid var(--border-subtle);
            padding: 0.28rem 0.7rem;
            border-radius: 999px;
        }

        .hero-title {
            font-size: clamp(1.5rem, 2.6vw, 2.2rem);
            font-weight: 700;
            letter-spacing: -0.025em;
            line-height: 1.15;
            color: var(--text-primary);
            margin: 0 0 0.4rem 0;
        }

        .hero-subtitle {
            font-size: 0.94rem;
            color: var(--text-secondary);
            margin: 0;
            max-width: 68ch;
        }

        /* Section Header */
        .section-header {
            display: flex;
            align-items: center;
            gap: 0.55rem;
            font-size: 1.02rem;
            font-weight: 600;
            letter-spacing: -0.01em;
            color: var(--text-primary);
            margin: 0.4rem 0 0.85rem 0;
        }

        .section-header::after {
            content: "";
            flex: 1;
            height: 1px;
            background: linear-gradient(90deg, rgba(148, 163, 184, 0.22), transparent);
            margin-left: 0.4rem;
        }

        /* KPI Grid */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(6, minmax(0, 1fr));
            gap: 0.8rem;
            margin-bottom: 1.35rem;
        }

        @media (max-width: 1280px) {
            .kpi-grid {
                grid-template-columns: repeat(3, minmax(0, 1fr));
            }
        }

        @media (max-width: 640px) {
            .kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .hero-card {
                padding: 1.1rem 1.15rem;
                border-radius: 16px;
            }
        }

        .kpi-card {
            position: relative;
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 1rem 1.05rem;
            transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
        }

        .kpi-card:hover {
            transform: translateY(-2px);
            border-color: var(--border-accent);
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.25);
        }

        .kpi-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 16px;
            right: 16px;
            height: 2px;
            border-radius: 0 0 999px 999px;
            background: rgba(148, 163, 184, 0.35);
        }

        .kpi-card.accent-info::before {
            background: linear-gradient(90deg, #38bdf8, #818cf8);
        }

        .kpi-card.accent-warn::before {
            background: linear-gradient(90deg, #fb923c, #fbbf24);
        }

        .kpi-card.accent-alert::before {
            background: linear-gradient(90deg, #f43f5e, #fb923c);
        }

        .kpi-label {
            font-size: 0.74rem;
            font-weight: 500;
            letter-spacing: 0.02em;
            color: var(--text-secondary);
            margin-bottom: 0.5rem;
        }

        .kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: clamp(1.25rem, 1.75vw, 1.65rem);
            font-weight: 600;
            color: var(--text-primary);
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
        }

        /* Charts & Tables */
        [data-testid="stPlotlyChart"] > div {
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            overflow: hidden;
            background: var(--bg-surface);
            padding: 0.3rem;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            overflow: hidden;
            background: var(--bg-surface);
        }

        [data-testid="stExpander"] {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            margin-bottom: 0.65rem;
        }

        hr {
            border-color: var(--border-subtle) !important;
            margin: 1.25rem 0 !important;
        }

        .footer-box {
            margin-top: 1.8rem;
            padding: 0.95rem 1.2rem;
            border-radius: 14px;
            background: rgba(15, 22, 35, 0.72);
            border: 1px solid var(--border-subtle);
            color: var(--text-secondary);
            font-size: 0.82rem;
            text-align: center;
            letter-spacing: 0.01em;
        }
    </style>
    """,
    unsafe_allow_html=True
)


def style_plotly_chart(fig, height=None, show_legend=None):
    layout_kwargs = {
        "template": "plotly_dark",
        "paper_bgcolor": "rgba(0, 0, 0, 0)",
        "plot_bgcolor": "rgba(0, 0, 0, 0)",
        "font": {"color": "#e2e8f0", "family": "Inter, system-ui, sans-serif", "size": 12},
        "title": {
            "font": {"size": 14, "color": "#f8fafc"},
            "x": 0.02,
            "xanchor": "left"
        },
        "margin": {"l": 46, "r": 22, "t": 52, "b": 44},
        "hoverlabel": {
            "bgcolor": "#0f1623",
            "bordercolor": "rgba(251, 146, 60, 0.45)",
            "font": {"color": "#f8fafc", "family": "Inter, sans-serif"}
        },
    }
    if height is not None:
        layout_kwargs["height"] = height
    if show_legend is not None:
        layout_kwargs["showlegend"] = show_legend
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(gridcolor="rgba(148, 163, 184, 0.10)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.10)", zeroline=False)
    return fig


st.markdown(
    """
    <div class="hero-card">
        <div class="hero-top">
            <div class="hero-badge"><span class="hero-dot"></span>USGS Telemetry</div>
            <div class="hero-meta">Supabase Warehouse · UTC</div>
        </div>
        <h1 class="hero-title">🌍 Global Earthquake Monitoring Dashboard</h1>
        <p class="hero-subtitle">
            Analisis dan Monitoring Data Gempa Bumi Global Menggunakan USGS API
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ==================================================
# 2. KONEKSI SUPABASE POSTGRESQL
# ==================================================

@st.cache_resource
def get_engine():

    db = st.secrets["database"]

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=db["user"],
        password=db["password"],
        host=db["host"],
        port=int(db["port"]),
        database=db["dbname"]
    )

    engine = create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={
            "sslmode": "require",
            "connect_timeout": 15
        }
    )

    return engine


# ==================================================
# 3. MENGAMBIL DATA WAREHOUSE
# ==================================================

@st.cache_data(ttl=60)
def load_data():

    engine = get_engine()

    queries = {
        "earthquake": """
            SELECT *
            FROM earthquake_fact
            ORDER BY event_time DESC
        """,

        "magnitude": """
            SELECT * FROM summary_magnitude
        """,

        "depth": """
            SELECT * FROM summary_depth
        """,

        "daily": """
            SELECT *
            FROM summary_daily
            ORDER BY event_date_utc
        """,

        "region": """
            SELECT *
            FROM summary_region
            ORDER BY event_count DESC
        """,

        "audit": """
            SELECT *
            FROM pipeline_audit
            ORDER BY window_start_utc DESC
        """,

        "total": """
            SELECT COUNT(*) AS total
            FROM earthquake_fact
        """
    }

    with engine.connect() as conn:

        earthquake = pd.read_sql_query(
            text(queries["earthquake"]), conn
        )

        magnitude = pd.read_sql_query(
            text(queries["magnitude"]), conn
        )

        depth = pd.read_sql_query(
            text(queries["depth"]), conn
        )

        daily = pd.read_sql_query(
            text(queries["daily"]), conn
        )

        region = pd.read_sql_query(
            text(queries["region"]), conn
        )

        audit = pd.read_sql_query(
            text(queries["audit"]), conn
        )

        total_database = pd.read_sql_query(
            text(queries["total"]), conn
        ).iloc[0]["total"]

    return (
        earthquake,
        magnitude,
        depth,
        daily,
        region,
        audit,
        total_database
    )


try:

    (
        earthquake,
        magnitude,
        depth,
        daily,
        region,
        audit,
        total_database
    ) = load_data()

except Exception as e:

    st.error(
        "Koneksi ke Supabase gagal. "
        "Periksa konfigurasi Secrets dan database."
    )

    with st.expander("Detail error"):
        st.exception(e)

    st.stop()


if earthquake.empty:
    st.warning("Belum terdapat data gempa di database.")
    st.stop()


# ==================================================
# 4. PERSIAPAN DATA
# ==================================================

earthquake["event_time"] = pd.to_datetime(
    earthquake["event_time"],
    utc=True,
    errors="coerce"
)

earthquake["magnitude"] = pd.to_numeric(
    earthquake["magnitude"],
    errors="coerce"
)

earthquake["depth"] = pd.to_numeric(
    earthquake["depth"],
    errors="coerce"
)

earthquake = earthquake.dropna(
    subset=["event_time"]
).copy()


def get_options(data, column):

    if column not in data.columns:
        return []

    return sorted(
        data[column]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )


def is_tsunami(value):

    if pd.isna(value):
        return False

    return str(value).strip().lower() in [
        "true", "1", "yes", "ya", "tsunami"
    ]


# ==================================================
# 5. FILTER DASHBOARD
# ==================================================

st.sidebar.header("🎛️ Filter Dashboard")

st.sidebar.caption(
    "Gunakan filter untuk menganalisis data gempa."
)

# FILTER TANGGAL UTC

min_date = earthquake["event_time"].min().date()
max_date = earthquake["event_time"].max().date()

date_range = st.sidebar.date_input(
    "Rentang tanggal UTC",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

filtered = earthquake.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    start_date, end_date = date_range

    filtered = filtered[
        (filtered["event_time"].dt.date >= start_date) &
        (filtered["event_time"].dt.date <= end_date)
    ].copy()


# FILTER JAM UTC

st.sidebar.subheader("Waktu UTC")

time_col1, time_col2 = st.sidebar.columns(2)

with time_col1:
    start_time = st.time_input(
        "Waktu mulai",
        value=time(0, 0)
    )

with time_col2:
    end_time = st.time_input(
        "Waktu akhir",
        value=time(23, 59)
    )

if start_time <= end_time:

    event_clock = filtered["event_time"].dt.time

    filtered = filtered[
        (event_clock >= start_time) &
        (event_clock <= end_time)
    ].copy()

else:
    st.sidebar.warning(
        "Waktu mulai tidak boleh melebihi waktu akhir."
    )


# FILTER NEGARA

st.sidebar.subheader("🌎 Negara")

countries = get_options(filtered, "country")

if countries:

    selected_countries = st.sidebar.multiselect(
        "Pilih negara",
        countries,
        default=countries
    )

    if selected_countries:
        filtered = filtered[
            filtered["country"].astype(str).isin(
                selected_countries
            )
        ].copy()
    else:
        filtered = filtered.iloc[0:0]


# FILTER WILAYAH

st.sidebar.subheader("📍 Wilayah")

regions = get_options(filtered, "location_region")

if regions:

    selected_regions = st.sidebar.multiselect(
        "Pilih wilayah",
        regions,
        default=regions
    )

    if selected_regions:
        filtered = filtered[
            filtered["location_region"].astype(str).isin(
                selected_regions
            )
        ].copy()
    else:
        filtered = filtered.iloc[0:0]


# FILTER MAGNITUDO NUMERIK

st.sidebar.subheader("📊 Magnitudo")

mag_data = filtered["magnitude"].dropna()

if not mag_data.empty:

    mag_min = float(mag_data.min())
    mag_max = float(mag_data.max())

    if mag_min < mag_max:

        mag_range = st.sidebar.slider(
            "Rentang magnitudo",
            min_value=mag_min,
            max_value=mag_max,
            value=(mag_min, mag_max)
        )

        filtered = filtered[
            filtered["magnitude"].between(
                mag_range[0],
                mag_range[1]
            )
        ].copy()


# FILTER KATEGORI MAGNITUDO

mag_categories = get_options(
    filtered,
    "magnitude_category"
)

if mag_categories:

    selected_mag = st.sidebar.multiselect(
        "Kategori magnitudo",
        mag_categories,
        default=mag_categories
    )

    if selected_mag:
        filtered = filtered[
            filtered["magnitude_category"].astype(str).isin(
                selected_mag
            )
        ].copy()
    else:
        filtered = filtered.iloc[0:0]


# FILTER KEDALAMAN NUMERIK

st.sidebar.subheader("🌊 Kedalaman")

depth_data = filtered["depth"].dropna()

if not depth_data.empty:

    depth_min = float(depth_data.min())
    depth_max = float(depth_data.max())

    if depth_min < depth_max:

        depth_range = st.sidebar.slider(
            "Rentang kedalaman (km)",
            min_value=depth_min,
            max_value=depth_max,
            value=(depth_min, depth_max)
        )

        filtered = filtered[
            filtered["depth"].between(
                depth_range[0],
                depth_range[1]
            )
        ].copy()


# FILTER KATEGORI KEDALAMAN

depth_categories = get_options(
    filtered,
    "depth_category"
)

if depth_categories:

    selected_depth = st.sidebar.multiselect(
        "Kategori kedalaman",
        depth_categories,
        default=depth_categories
    )

    if selected_depth:
        filtered = filtered[
            filtered["depth_category"].astype(str).isin(
                selected_depth
            )
        ].copy()
    else:
        filtered = filtered.iloc[0:0]


# ==================================================
# 6. FILTER RISIKO DOMAIN
# ==================================================

st.sidebar.subheader("⚠️ Filter Risiko Domain")

# TSUNAMI

if "tsunami" in filtered.columns:

    tsunami_options = st.sidebar.multiselect(
        "Status tsunami",
        ["Tsunami", "Bukan Tsunami"],
        default=["Tsunami", "Bukan Tsunami"]
    )

    tsunami_mask = filtered["tsunami"].apply(is_tsunami)

    selected_mask = pd.Series(
        False,
        index=filtered.index
    )

    if "Tsunami" in tsunami_options:
        selected_mask |= tsunami_mask

    if "Bukan Tsunami" in tsunami_options:
        selected_mask |= ~tsunami_mask

    filtered = filtered[selected_mask].copy()


# ALERT

if "alert" in filtered.columns:

    alert_options = get_options(
        filtered,
        "alert"
    )

    if alert_options:

        selected_alert = st.sidebar.multiselect(
            "Level alert",
            alert_options,
            default=alert_options
        )

        if selected_alert:
            filtered = filtered[
                filtered["alert"].astype(str).isin(
                    selected_alert
                )
            ].copy()
        else:
            filtered = filtered.iloc[0:0]


# EVENT TYPE

if "event_type" in filtered.columns:

    event_options = get_options(
        filtered,
        "event_type"
    )

    if event_options:

        selected_event = st.sidebar.multiselect(
            "Tipe event",
            event_options,
            default=event_options
        )

        if selected_event:
            filtered = filtered[
                filtered["event_type"].astype(str).isin(
                    selected_event
                )
            ].copy()
        else:
            filtered = filtered.iloc[0:0]


# ==================================================
# 7. KPI DASHBOARD
# ==================================================

st.markdown(
    '<div class="section-header">📌 Ringkasan Data Gempa</div>',
    unsafe_allow_html=True
)

avg_mag = f"{filtered['magnitude'].mean():.2f}" if not filtered.empty else "0"
max_mag = f"{filtered['magnitude'].max():.2f}" if not filtered.empty else "0"

tsunami_total = (
    int(filtered["tsunami"].apply(is_tsunami).sum())
    if "tsunami" in filtered.columns else 0
)

affected_regions = (
    f"{filtered['location_region'].nunique():,}"
    if "location_region" in filtered.columns else "0"
)

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card accent-info">
            <div class="kpi-label">Hasil Filter</div>
            <div class="kpi-value">{len(filtered):,}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Total Database</div>
            <div class="kpi-value">{int(total_database):,}</div>
        </div>
        <div class="kpi-card accent-warn">
            <div class="kpi-label">Rata-rata Magnitudo</div>
            <div class="kpi-value">{avg_mag}</div>
        </div>
        <div class="kpi-card accent-alert">
            <div class="kpi-label">Magnitudo Tertinggi</div>
            <div class="kpi-value">{max_mag}</div>
        </div>
        <div class="kpi-card accent-alert">
            <div class="kpi-label">Gempa Tsunami</div>
            <div class="kpi-value">{tsunami_total:,}</div>
        </div>
        <div class="kpi-card accent-info">
            <div class="kpi-label">Wilayah Terdampak</div>
            <div class="kpi-value">{affected_regions}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 8 & 9. DISTRIBUSI MAGNITUDO & KEDALAMAN
# ==================================================

dist_col1, dist_col2 = st.columns([1.35, 1], gap="medium")

with dist_col1:
    st.markdown(
        '<div class="section-header">📊 Distribusi Magnitudo Gempa</div>',
        unsafe_allow_html=True
    )

    if not filtered.empty:

        fig_magnitude = px.histogram(
            filtered,
            x="magnitude",
            nbins=20,
            title="Distribusi Magnitudo Gempa",
            labels={
                "magnitude": "Magnitudo",
                "count": "Jumlah Gempa"
            },
            color_discrete_sequence=["#fb923c"]
        )
        style_plotly_chart(fig_magnitude, height=360)

        st.plotly_chart(
            fig_magnitude,
            use_container_width=True
        )

    else:
        st.info("Tidak ada data untuk ditampilkan.")

with dist_col2:
    st.markdown(
        '<div class="section-header">🌊 Distribusi Kedalaman Gempa</div>',
        unsafe_allow_html=True
    )

    if not filtered.empty and "depth_category" in filtered.columns:

        depth_chart = (
            filtered["depth_category"]
            .value_counts()
            .reset_index()
        )

        depth_chart.columns = [
            "Kategori",
            "Jumlah"
        ]

        fig_depth = px.pie(
            depth_chart,
            names="Kategori",
            values="Jumlah",
            title="Kategori Kedalaman Gempa",
            hole=0.52,
            color_discrete_sequence=[
                "#38bdf8", "#fb923c", "#f43f5e", "#818cf8", "#34d399"
            ]
        )
        style_plotly_chart(fig_depth, height=360)

        st.plotly_chart(
            fig_depth,
            use_container_width=True
        )


# ==================================================
# 10 & 11. TREN HARIAN & PER JAM UTC
# ==================================================

trend_col1, trend_col2 = st.columns(2, gap="medium")

with trend_col1:
    st.markdown(
        '<div class="section-header">📈 Tren Gempa Harian</div>',
        unsafe_allow_html=True
    )

    if not filtered.empty:

        daily_chart = (
            filtered.groupby(
                filtered["event_time"].dt.date
            )
            .size()
            .reset_index(name="total_events")
        )

        daily_chart.columns = [
            "tanggal",
            "total_events"
        ]

        fig_daily = px.area(
            daily_chart,
            x="tanggal",
            y="total_events",
            markers=True,
            title="Jumlah Gempa per Hari",
            color_discrete_sequence=["#38bdf8"]
        )
        fig_daily.update_traces(
            fillcolor="rgba(56, 189, 248, 0.14)",
            line={"width": 2.4}
        )
        style_plotly_chart(fig_daily, height=350)

        st.plotly_chart(
            fig_daily,
            use_container_width=True
        )

with trend_col2:
    st.markdown(
        '<div class="section-header">🕒 Tren Gempa Per Jam UTC</div>',
        unsafe_allow_html=True
    )

    if not filtered.empty:

        hourly_chart = (
            filtered.groupby(
                filtered["event_time"].dt.hour
            )
            .size()
            .reset_index(name="total_events")
        )

        hourly_chart.columns = [
            "jam_utc",
            "total_events"
        ]

        fig_hourly = px.bar(
            hourly_chart,
            x="jam_utc",
            y="total_events",
            title="Jumlah Gempa Berdasarkan Jam UTC",
            labels={
                "jam_utc": "Jam UTC",
                "total_events": "Jumlah Gempa"
            },
            color_discrete_sequence=["#f59e0b"]
        )
        style_plotly_chart(fig_hourly, height=350)

        st.plotly_chart(
            fig_hourly,
            use_container_width=True
        )


# ==================================================
# 12. ANALISIS WILAYAH
# ==================================================

st.markdown(
    '<div class="section-header">🌎 10 Wilayah dengan Gempa Terbanyak</div>',
    unsafe_allow_html=True
)

if not filtered.empty:

    region_chart = (
        filtered.groupby("location_region")
        .size()
        .reset_index(name="total_events")
        .sort_values(
            "total_events",
            ascending=False
        )
        .head(10)
    )

    fig_region = px.bar(
        region_chart,
        x="location_region",
        y="total_events",
        title="Jumlah Gempa Berdasarkan Wilayah",
        labels={
            "location_region": "Wilayah",
            "total_events": "Jumlah Gempa"
        },
        color="total_events",
        color_continuous_scale=["#fb923c", "#f43f5e"]
    )
    style_plotly_chart(fig_region, height=380, show_legend=False)
    fig_region.update_coloraxes(showscale=False)

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )


# ==================================================
# 13. PETA EPISENTRUM INTERAKTIF
# ==================================================

st.markdown(
    '<div class="section-header">🗺️ Peta Sebaran Gempa</div>',
    unsafe_allow_html=True
)

map_data = filtered.dropna(
    subset=["latitude", "longitude"]
).copy()

if not map_data.empty:

    fig_map = px.scatter_map(
        map_data,
        lat="latitude",
        lon="longitude",
        color="magnitude",
        size="magnitude",
        hover_name="place",
        hover_data={
            "magnitude": True,
            "depth": True,
            "latitude": False,
            "longitude": False
        },
        zoom=1,
        height=550,
        color_continuous_scale="YlOrRd",
        title="Peta Episentrum Gempa Bumi"
    )

    fig_map.update_layout(
        map_style="carto-darkmatter",
        paper_bgcolor="rgba(0, 0, 0, 0)",
        font={"color": "#e2e8f0"},
        margin={
            "r": 0,
            "t": 44,
            "l": 0,
            "b": 0
        }
    )

    st.plotly_chart(
        fig_map,
        use_container_width=True
    )

else:
    st.info("Tidak terdapat koordinat gempa.")


# ==================================================
# 14. DATA EXPLORER
# ==================================================

st.markdown(
    '<div class="section-header">📋 Data Explorer</div>',
    unsafe_allow_html=True
)

search = st.text_input(
    "🔎 Cari data gempa",
    placeholder="Cari ID, lokasi, negara, atau wilayah..."
)

search_data = filtered.copy()

if search:

    searchable_columns = [
        col for col in [
            "id",
            "place",
            "country",
            "location_region"
        ]
        if col in search_data.columns
    ]

    mask = pd.Series(
        False,
        index=search_data.index
    )

    for column in searchable_columns:

        mask |= (
            search_data[column]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False
            )
        )

    search_data = search_data[mask]


st.caption(
    f"Jumlah data ditemukan: {len(search_data):,}"
)

st.dataframe(
    search_data,
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 15. SUMMARY TABLES
# ==================================================

st.markdown(
    '<div class="section-header">🗄️ Warehouse Summary Tables</div>',
    unsafe_allow_html=True
)

sum_col1, sum_col2 = st.columns(2, gap="medium")

with sum_col1:
    with st.expander("Summary Magnitude"):
        st.dataframe(
            magnitude,
            use_container_width=True,
            hide_index=True
        )

    with st.expander("Summary Daily"):
        st.dataframe(
            daily,
            use_container_width=True,
            hide_index=True
        )

with sum_col2:
    with st.expander("Summary Depth"):
        st.dataframe(
            depth,
            use_container_width=True,
            hide_index=True
        )

    with st.expander("Summary Region"):
        st.dataframe(
            region,
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# 16. PIPELINE AUDIT
# ==================================================

st.markdown(
    '<div class="section-header">⚙️ Riwayat Pipeline</div>',
    unsafe_allow_html=True
)

st.dataframe(
    audit,
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 17. FOOTER
# ==================================================

st.markdown(
    """
    <div class="footer-box">
        Global Earthquake Monitoring Dashboard &nbsp;|&nbsp;
        Final Project IPSD &nbsp;|&nbsp;
        Data Source: USGS API &nbsp;|&nbsp;
        Warehouse: Supabase PostgreSQL
    </div>
    """,
    unsafe_allow_html=True
)