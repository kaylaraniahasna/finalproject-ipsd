import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

st.set_page_config(page_title="Earthquake Analytics", page_icon="🌍", layout="wide")
st.title("🌍 Earthquake Analytics Dashboard")
st.caption("Data gempa USGS, seluruh waktu dalam UTC")


@st.cache_data(ttl=300)
def load_data():
    conn = psycopg2.connect(**st.secrets["database"], sslmode="require", connect_timeout=15)
    try:
        fact = pd.read_sql_query("SELECT * FROM earthquake_fact ORDER BY event_time DESC", conn)
        audit = pd.read_sql_query("SELECT * FROM pipeline_audit ORDER BY window_end_utc DESC", conn)
    finally:
        conn.close()
    return fact, audit


try:
    df, audit = load_data()
except Exception:
    st.error("Gagal mengambil data dari database. Periksa Streamlit Secrets.")
    st.stop()

if df.empty:
    st.warning("Belum ada data di earthquake_fact.")
    st.stop()

df["event_time"] = pd.to_datetime(df["event_time"], utc=True)
df["location_region"] = df["location_region"].fillna("Unknown").replace({"CA": "California", "MX": "Mexico"})
df["alert"] = df["alert"].fillna("tanpa alert")
df["event_type"] = df["event_type"].fillna("unknown")
df["tsunami"] = df["tsunami"].fillna(False).astype(bool)

sb = st.sidebar
sb.header("Filter")
lo, hi = df["event_time"].min().date(), df["event_time"].max().date()
dates = sb.date_input("Rentang tanggal (UTC)", (lo, hi), min_value=lo, max_value=hi)
hours = sb.slider("Jam UTC", 0, 23, (0, 23))


def multi(label, col):
    # kosong berarti semua
    return sb.multiselect(label, sorted(df[col].dropna().unique()), placeholder="Semua")


def slider(label, col):
    a, b = float(df[col].min()), float(df[col].max())
    return sb.slider(label, a, b, (a, b)) if a < b else (a, b)


regions = multi("Negara / wilayah", "location_region")
mag = slider("Magnitudo", "magnitude")
mag_cat = multi("Kategori magnitudo", "magnitude_category")
dep = slider("Kedalaman (km)", "depth")
dep_cat = multi("Kategori kedalaman", "depth_category")
tsunami = sb.selectbox("Flag tsunami", ["Semua", "Ya", "Tidak"])
alerts = multi("Level alert", "alert")
types = multi("Tipe event", "event_type")

mask = (df["event_time"].dt.hour.between(*hours)
        & df["magnitude"].between(*mag) & df["depth"].between(*dep))
if len(dates) == 2:
    mask &= df["event_time"].dt.date.between(*dates)
for col, chosen in [("location_region", regions), ("magnitude_category", mag_cat),
                    ("depth_category", dep_cat), ("alert", alerts), ("event_type", types)]:
    if chosen:
        mask &= df[col].isin(chosen)
if tsunami != "Semua":
    mask &= df["tsunami"] == (tsunami == "Ya")
f = df[mask]

k = st.columns(4)
k[0].metric("Hasil filter / total di database", f"{len(f):,} / {len(df):,}")
k[1].metric("Rata-rata magnitudo", f"{f['magnitude'].mean():.2f}" if len(f) else "-")
k[2].metric("Magnitudo tertinggi", f"{f['magnitude'].max():.2f}" if len(f) else "-")
k[3].metric("Flag tsunami", int(f["tsunami"].sum()))

if f.empty:
    st.info("Tidak ada data untuk kombinasi filter ini.")
    st.stop()

t1, t2, t3, t4, t5 = st.tabs(["Tren", "Distribusi & risiko", "Geografi", "Data", "Riwayat pipeline"])
with t1:
    daily = f.groupby(f["event_time"].dt.date).size().reset_index(name="jumlah")
    st.plotly_chart(px.line(daily, x="event_time", y="jumlah", markers=True, title="Gempa per hari"))
    hourly = f.groupby(f["event_time"].dt.hour).size().reset_index(name="jumlah")
    st.plotly_chart(px.bar(hourly, x="event_time", y="jumlah", title="Gempa per jam UTC"))
with t2:
    st.plotly_chart(px.histogram(f, x="magnitude", nbins=30, title="Distribusi magnitudo"))
    st.plotly_chart(px.histogram(f, x="depth", nbins=40, title="Distribusi kedalaman (km)"))
    st.subheader("Kedalaman vs risiko")
    st.dataframe(f.groupby("depth_category").agg(
        jumlah=("id", "count"), rata_magnitudo=("magnitude", "mean"),
        rata_significance=("significance", "mean"), flag_tsunami=("tsunami", "sum")).round(2))
with t3:
    top = f["location_region"].value_counts().head(10).reset_index()
    top.columns = ["wilayah", "jumlah"]
    st.plotly_chart(px.bar(top, x="wilayah", y="jumlah", title="10 wilayah terbanyak"))
    fig = px.scatter_geo(f, lat="latitude", lon="longitude", color="depth_category",
                         hover_name="place", hover_data=["magnitude", "depth", "event_time"],
                         title="Peta episentrum")
    st.plotly_chart(fig)
with t4:
    q = st.text_input("Cari lokasi atau ID")
    view = f
    if q:
        view = f[f["place"].fillna("").str.contains(q, case=False, regex=False)
                 | f["id"].str.contains(q, case=False, regex=False)]
    st.dataframe(view, hide_index=True)
with t5:
    st.dataframe(audit, hide_index=True)
