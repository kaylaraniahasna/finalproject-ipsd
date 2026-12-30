import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

# ==================================
# 1. KONFIGURASI HALAMAN
# ==================================

st.set_page_config(
    page_title="Earthquake Analytics",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Earthquake Analytics Dashboard")
st.caption("Analisis Data Gempa Bumi Menggunakan USGS API")

# ==================================
# 2. KONEKSI DATABASE
# ==================================

@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host=st.secrets["database"]["host"],
        port=st.secrets["database"]["port"],
        dbname=st.secrets["database"]["dbname"],
        user=st.secrets["database"]["user"],
        password=st.secrets["database"]["password"],
        sslmode="require"
    )

# ==================================
# 3. MENGAMBIL DATA
# ==================================

@st.cache_data(ttl=60)
def load_data():
    conn = get_connection()

    earthquake = pd.read_sql_query(
        """
        SELECT *
        FROM earthquake_fact
        ORDER BY event_time DESC
        """,
        conn
    )

    magnitude = pd.read_sql_query(
        "SELECT * FROM summary_magnitude",
        conn
    )

    depth = pd.read_sql_query(
        "SELECT * FROM summary_depth",
        conn
    )

    daily = pd.read_sql_query(
        """
        SELECT *
        FROM summary_daily
        ORDER BY event_date_utc
        """,
        conn
    )

    region = pd.read_sql_query(
        """
        SELECT *
        FROM summary_region
        ORDER BY total_events DESC
        """,
        conn
    )

    audit = pd.read_sql_query(
        """
        SELECT *
        FROM pipeline_audit
        ORDER BY window_start_utc DESC
        """,
        conn
    )

    return earthquake, magnitude, depth, daily, region, audit

try:
    earthquake, magnitude, depth, daily, region, audit = load_data()

except Exception as e:
    st.error(f"Gagal mengambil data database: {e}")
    st.stop()

# ==================================
# 4. FILTER DATA
# ==================================

st.sidebar.header("Filter Dashboard")

earthquake["event_time"] = pd.to_datetime(
    earthquake["event_time"], utc=True
)

min_date = earthquake["event_time"].min().date()
max_date = earthquake["event_time"].max().date()

date_range = st.sidebar.date_input(
    "Rentang tanggal",
    value=(min_date, max_date)
)

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered = earthquake[
        (earthquake["event_time"].dt.date >= start_date) &
        (earthquake["event_time"].dt.date <= end_date)
    ].copy()
else:
    filtered = earthquake.copy()

regions = sorted(
    filtered["location_region"].dropna().unique().tolist()
)

selected_regions = st.sidebar.multiselect(
    "Pilih wilayah",
    regions,
    default=regions
)

filtered = filtered[
    filtered["location_region"].isin(selected_regions)
]

categories = sorted(
    filtered["magnitude_category"].dropna().unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Kategori magnitudo",
    categories,
    default=categories
)

filtered = filtered[
    filtered["magnitude_category"].isin(selected_categories)
]

# ==================================
# 5. KPI DASHBOARD
# ==================================

st.subheader("Ringkasan Data Gempa")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Gempa",
    f"{len(filtered):,}"
)

col2.metric(
    "Rata-rata Magnitudo",
    f"{filtered['magnitude'].mean():.2f}"
    if not filtered.empty else "0"
)

col3.metric(
    "Magnitudo Tertinggi",
    f"{filtered['magnitude'].max():.2f}"
    if not filtered.empty else "0"
)

col4.metric(
    "Gempa Tsunami",
    int(filtered["tsunami"].fillna(False).astype(bool).sum())
)

st.divider()

# ==================================
# 6. GRAFIK MAGNITUDO
# ==================================

st.subheader("Distribusi Magnitudo Gempa")

if not filtered.empty:
    fig_magnitude = px.histogram(
        filtered,
        x="magnitude",
        nbins=20,
        title="Distribusi Magnitudo"
    )

    st.plotly_chart(
        fig_magnitude,
        use_container_width=True
    )

# ==================================
# 7. GRAFIK KEDALAMAN
# ==================================

st.subheader("Distribusi Kedalaman Gempa")

depth_chart = filtered["depth_category"].value_counts().reset_index()
depth_chart.columns = ["Kategori", "Jumlah"]

fig_depth = px.pie(
    depth_chart,
    names="Kategori",
    values="Jumlah",
    title="Kategori Kedalaman Gempa"
)

st.plotly_chart(
    fig_depth,
    use_container_width=True
)

# ==================================
# 8. GRAFIK TREN HARIAN
# ==================================

st.subheader("Tren Gempa Harian")

daily_chart = filtered.groupby(
    filtered["event_time"].dt.date
).size().reset_index(name="total_events")

daily_chart.columns = ["tanggal", "total_events"]

fig_daily = px.line(
    daily_chart,
    x="tanggal",
    y="total_events",
    markers=True,
    title="Jumlah Gempa per Hari"
)

st.plotly_chart(
    fig_daily,
    use_container_width=True
)

# ==================================
# 9. GRAFIK WILAYAH
# ==================================

st.subheader("10 Wilayah dengan Gempa Terbanyak")

region_chart = (
    filtered.groupby("location_region")
    .size()
    .reset_index(name="total_events")
    .sort_values("total_events", ascending=False)
    .head(10)
)

fig_region = px.bar(
    region_chart,
    x="location_region",
    y="total_events",
    title="Jumlah Gempa Berdasarkan Wilayah"
)

st.plotly_chart(
    fig_region,
    use_container_width=True
)

# ==================================
# 10. PETA GEMPA
# ==================================

st.subheader("Peta Sebaran Gempa")

map_data = filtered.dropna(
    subset=["latitude", "longitude"]
)[["latitude", "longitude"]]

if not map_data.empty:
    st.map(map_data)

# ==================================
# 11. DATA EXPLORER
# ==================================

st.subheader("Data Gempa")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

# ==================================
# 12. PIPELINE AUDIT
# ==================================

st.subheader("Riwayat Pipeline")

st.dataframe(
    audit,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Earthquake Analytics | Final Project"
)