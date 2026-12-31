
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
    layout="wide"
)

st.title("🌍 Global Earthquake Monitoring Dashboard")
st.caption(
    "Analisis dan Monitoring Data Gempa Bumi Global "
    "Menggunakan USGS API"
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
            ORDER BY total_events DESC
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

start_time = st.sidebar.time_input(
    "Waktu mulai",
    value=time(0, 0)
)

end_time = st.sidebar.time_input(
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

st.subheader("📌 Ringkasan Data Gempa")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Hasil Filter",
    f"{len(filtered):,}"
)

col2.metric(
    "Total Database",
    f"{int(total_database):,}"
)

col3.metric(
    "Rata-rata Magnitudo",
    f"{filtered['magnitude'].mean():.2f}"
    if not filtered.empty else "0"
)

col4.metric(
    "Magnitudo Tertinggi",
    f"{filtered['magnitude'].max():.2f}"
    if not filtered.empty else "0"
)

col5, col6 = st.columns(2)

tsunami_total = (
    int(filtered["tsunami"].apply(is_tsunami).sum())
    if "tsunami" in filtered.columns else 0
)

col5.metric(
    "Gempa Tsunami",
    f"{tsunami_total:,}"
)

col6.metric(
    "Wilayah Terdampak",
    f"{filtered['location_region'].nunique():,}"
    if "location_region" in filtered.columns else "0"
)

st.divider()


# ==================================================
# 8. DISTRIBUSI MAGNITUDO
# ==================================================

st.subheader("📊 Distribusi Magnitudo Gempa")

if not filtered.empty:

    fig_magnitude = px.histogram(
        filtered,
        x="magnitude",
        nbins=20,
        title="Distribusi Magnitudo Gempa",
        labels={
            "magnitude": "Magnitudo",
            "count": "Jumlah Gempa"
        }
    )

    st.plotly_chart(
        fig_magnitude,
        use_container_width=True
    )

else:
    st.info("Tidak ada data untuk ditampilkan.")


# ==================================================
# 9. DISTRIBUSI KEDALAMAN
# ==================================================

st.subheader("🌊 Distribusi Kedalaman Gempa")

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
        hole=0.35
    )

    st.plotly_chart(
        fig_depth,
        use_container_width=True
    )


# ==================================================
# 10. TREN GEMPA HARIAN
# ==================================================

st.subheader("📈 Tren Gempa Harian")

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


# ==================================================
# 11. TREN GEMPA PER JAM UTC
# ==================================================

st.subheader("🕒 Tren Gempa Per Jam UTC")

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
        }
    )

    st.plotly_chart(
        fig_hourly,
        use_container_width=True
    )


# ==================================================
# 12. ANALISIS WILAYAH
# ==================================================

st.subheader("🌎 10 Wilayah dengan Gempa Terbanyak")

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
        }
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )


# ==================================================
# 13. PETA EPISENTRUM INTERAKTIF
# ==================================================

st.subheader("🗺️ Peta Sebaran Gempa")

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
        color_continuous_scale="Reds",
        title="Peta Episentrum Gempa Bumi"
    )

    fig_map.update_layout(
        map_style="open-street-map",
        margin={
            "r": 0,
            "t": 40,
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

st.subheader("📋 Data Explorer")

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

st.subheader("🗄️ Warehouse Summary Tables")

with st.expander("Summary Magnitude"):
    st.dataframe(
        magnitude,
        use_container_width=True,
        hide_index=True
    )

with st.expander("Summary Depth"):
    st.dataframe(
        depth,
        use_container_width=True,
        hide_index=True
    )

with st.expander("Summary Daily"):
    st.dataframe(
        daily,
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

st.subheader("⚙️ Riwayat Pipeline")

st.dataframe(
    audit,
    use_container_width=True,
    hide_index=True
)


# ==================================================
# 17. FOOTER
# ==================================================

st.divider()

st.caption(
    "Global Earthquake Monitoring Dashboard | "
    "Final Project IPSD | "
    "Data Source: USGS API | "
    "Warehouse: Supabase PostgreSQL"
)
