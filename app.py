# ================================================================
# BAGIAN 1 - IMPORT LIBRARY DAN PERSIAPAN APLIKASI
# Tujuan: Menghubungkan Pandas untuk pengolahan tabel,
#         Plotly untuk grafik/peta, dan Streamlit untuk halaman web.
# ================================================================
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Australia Temperature Atlas",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATA_FILE = Path(__file__).resolve().parent / "AustralianAverageMaxTemp.csv"
NEEDED = ["lat", "long", "elev", "name", "Year", "Temp"]
INK = "#153D42"
MUTED = "#617477"
TEAL = "#277C82"
CORAL = "#D36C4D"
GOLD = "#E6A852"
LINE = "#E5E8E3"
PALETTE = ["#277C82", "#D36C4D", "#B28B41", "#708D70", "#816BA4"]
HEAT_SCALE = [[0.0, "#246B7A"], [0.42, "#E9C985"], [1.0, "#D36C4D"]]

# ================================================================
# BAGIAN 2 - MEMBACA DAN MEMERIKSA DATASET
# Tujuan: Menyiapkan tabel yang konsisten untuk semua grafik.
# Cara: Validasi kolom, tipe data, koordinat, dan data ganda.
# Output: DataFrame yang sudah diperiksa dan ringkasan kualitas.
# Catatan: Data asli tidak diubah dan nilai ekstrem tidak dihapus.
# ================================================================
@st.cache_data(show_spinner=False)
def get_data():
    raw = pd.read_csv(DATA_FILE)
    missing_cols = [column for column in NEEDED if column not in raw.columns]
    if missing_cols:
        raise ValueError("Kolom dataset tidak ditemukan: " + ", ".join(missing_cols))

    count_before = len(raw)
    missing_before = int(raw[NEEDED].isna().sum().sum())
    duplicates_before = int(raw.duplicated().sum())

    data = raw[NEEDED].copy()
    data["name"] = data["name"].astype("string").str.strip().str.upper()
    data.loc[data["name"] == "", "name"] = pd.NA
    for column in ["lat", "long", "elev", "Year", "Temp"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data = data.dropna(subset=NEEDED)
    data = data[
        data["lat"].between(-90, 90)
        & data["long"].between(-180, 180)
        & (data["Year"] % 1 == 0)
    ].copy()
    data["Year"] = data["Year"].astype(int)
    data = data.drop_duplicates(subset=["name", "Year"], keep="first")
    data = data.sort_values(["name", "Year"]).reset_index(drop=True)
    if data.empty:
        raise ValueError("Tidak ada data yang valid setelah pemeriksaan.")

    years = range(int(data["Year"].min()), int(data["Year"].max()) + 1)
    possible_rows = len(data["name"].unique()) * len(years)
    report = {
        "baris_awal": count_before,
        "baris_digunakan": len(data),
        "sel_kosong_awal": missing_before,
        "duplikat_identik_awal": duplicates_before,
        "baris_tidak_digunakan": count_before - len(data),
        "kombinasi_lokasi_tahun_tidak_tersedia": possible_rows - len(data),
    }
    return data, report


# ================================================================
# BAGIAN 3 - GAYA VISUAL DAN FUNGSI GRAFIK
# Tujuan: Memberi identitas visual yang berbeda: editorial, terang,
#         krem, hijau laut, dan oranye. Semua grafik interaktif.
# ================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
    html, body, [class*="css"], [data-testid="stAppViewContainer"] {
        font-family: 'DM Sans', 'Segoe UI', sans-serif;
    }
    .stApp {background-color: #F7F6F1; color: #153D42;}
    .block-container {max-width: 1320px; padding-top: 1.35rem; padding-bottom: 3.5rem;}
    .brand-top {color: #277C82; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.22em;}
    .brand-title {font-family: 'Playfair Display', Georgia, serif; font-weight: 600;
        font-size: clamp(2.1rem, 4vw, 3.8rem); line-height: 1.1; color: #153D42;
        margin: .45rem 0 .55rem;}
    .brand-subtitle {font-size: 0.99rem; color: #617477; max-width: 760px; line-height: 1.7;}
    .brand-separator {height: 2px; background: linear-gradient(90deg,#277C82 0%,#D36C4D 55%,#E6A852 100%);
        border-radius: 2px; margin: 1.05rem 0 1.35rem;}
    .page-kicker {font-size: 0.76rem; color: #B76349; font-weight: 700; letter-spacing: .14em; margin-top: 1rem;}
    .page-title {font-family: 'Playfair Display', Georgia, serif; color: #153D42;
        font-size: 2.0rem; font-weight: 600; margin: .2rem 0 .55rem;}
    .page-desc {font-size: .95rem; color: #617477; line-height: 1.65; margin-bottom: 1.2rem;}
    .insight-card {background: #FFFFFF; border: 1px solid #E5E8E3; border-left: 4px solid #277C82;
        padding: 1rem 1.15rem; border-radius: 9px; line-height: 1.65; color: #425E62; margin: .8rem 0;}
    [data-testid="stMetric"] {background: white; border: 1px solid #E5E8E3;
        border-radius: 12px; padding: 16px 17px;}
    [data-testid="stMetricLabel"] {color: #607277;}
    [data-testid="stMetricValue"] {color: #153D42; font-size: 1.7rem;}
    [data-testid="stRadio"] [role="radiogroup"] {gap: .45rem; flex-wrap: wrap;}
    [data-testid="stRadio"] label {background: white; border: 1px solid #D8DFDC;
        padding: .50rem .85rem; border-radius: 9px;}
    div[data-testid="stVerticalBlockBorderWrapper"] > div {border-color: #E5E8E3 !important;}
    div[data-testid="stMarkdownContainer"] h3 {color: #153D42;}
    a {color:#277C82 !important;}
    </style>
    """,
    unsafe_allow_html=True,
)


def page_heading(number, name, description):
    st.markdown(
        f'<div class="page-kicker">BAGIAN {number} / CLIMATE ATLAS</div>'
        f'<div class="page-title">{name}</div>'
        f'<div class="page-desc">{description}</div>',
        unsafe_allow_html=True,
    )


def info_card(message):
    st.markdown(f'<div class="insight-card">{message}</div>', unsafe_allow_html=True)


def clean_chart(fig, height=370, legend=True):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, Segoe UI, sans-serif", color=INK, size=12),
        height=height,
        margin=dict(l=12, r=12, t=26, b=10),
        showlegend=legend,
        legend=dict(orientation="h", y=1.07, x=0, title_text=""),
    )
    fig.update_xaxes(showgrid=False, linecolor=LINE, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor=LINE, zeroline=False, tickfont=dict(color=MUTED))
    return fig


def map_locations(frame, selected=None, show_temperature=True):
    if selected is not None:
        spot = frame[frame["name"] == selected].iloc[0]
        map_df = pd.DataFrame([spot])
        fig = px.scatter_map(
            map_df, lat="lat", lon="long", hover_name="name",
            hover_data={"elev": ":.0f", "lat": ":.2f", "long": ":.2f"},
            zoom=6.0, center={"lat": float(spot["lat"]), "lon": float(spot["long"])},
            map_style="carto-positron",
        )
        fig.update_traces(marker=dict(size=20, color=CORAL, opacity=0.95))
    elif show_temperature:
        fig = px.scatter_map(
            frame, lat="lat", lon="long", color="Temp", hover_name="name",
            hover_data={"Temp": ":.2f", "Year": True, "elev": ":.0f"},
            color_continuous_scale=HEAT_SCALE,
            labels={"Temp": "Suhu (°C)"},
            map_style="carto-positron",
            center={"lat": -25.5, "lon": 134}, zoom=3.2,
        )
        fig.update_traces(marker=dict(size=12, opacity=0.92))
    else:
        raise ValueError("Parameter peta tidak valid.")
    fig.update_layout(height=495, margin=dict(l=0, r=0, t=0, b=0))
    return fig


# ================================================================
# BAGIAN 4 - MEMUAT DATA DAN NAVIGASI UTAMA
# Output: Lima halaman informasi berbasis data tanpa ML.
# ================================================================
try:
    df, quality = get_data()
except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
    st.error("Dataset belum dapat dibaca. Pastikan AustralianAverageMaxTemp.csv ada di folder yang sama dengan app.py.")
    st.code(str(error))
    st.stop()

locations = sorted(df["name"].unique().tolist())
start_year, end_year = int(df["Year"].min()), int(df["Year"].max())

st.markdown(
    '<div class="brand-top">DATA STORYTELLING / AUSTRALIA</div>'
    '<div class="brand-title">Australian Temperature Atlas</div>'
    '<div class="brand-subtitle">Jelajahi suhu maksimum rata-rata tahunan melalui peta, grafik historis, '
    'dan perbandingan lokasi. Dashboard ini menggunakan analisis deskriptif, tanpa model prediksi machine learning.</div>'
    '<div class="brand-separator"></div>',
    unsafe_allow_html=True,
)

menu = st.radio(
    "Pilih halaman",
    ["Peta Suhu", "Jelajah Lokasi", "Bandingkan Wilayah", "Tren Historis", "Data & Metode"],
    horizontal=True,
    label_visibility="collapsed",
)
st.markdown(" ")

# ================================================================
# BAGIAN 5 - PETA SUHU
# Tujuan: Melihat distribusi suhu pada satu tahun pengamatan.
# Output: Peta warna suhu, statistik, dan lokasi bersuhu tinggi.
# ================================================================
if menu == "Peta Suhu":
    page_heading("01", "Peta suhu Australia", "Pilih tahun untuk melihat persebaran suhu maksimum rata-rata di seluruh stasiun pengamatan.")
    year = st.slider("Tahun pengamatan", start_year, end_year, end_year)
    sample = df[df["Year"] == year].copy()
    average = float(sample["Temp"].mean())

    a, b, c, d = st.columns(4)
    a.metric("Tahun", str(year))
    b.metric("Lokasi tercatat", f"{sample['name'].nunique()}")
    c.metric("Rata-rata stasiun", f"{average:.2f} °C")
    d.metric("Rentang suhu", f"{sample['Temp'].min():.1f}–{sample['Temp'].max():.1f} °C")

    st.subheader("Peta lokasi dan suhu")
    st.plotly_chart(map_locations(sample), use_container_width=True)
    info_card("Warna titik menunjukkan suhu maksimum rata-rata tahunan yang tercatat di setiap stasiun. "
              "Nilai ini bukan suhu saat ini dan bukan rekor suhu harian.")

    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.subheader("Distribusi nilai suhu")
        fig = px.histogram(sample, x="Temp", nbins=18, color_discrete_sequence=[TEAL],
                           labels={"Temp": "Suhu maksimum rata-rata (°C)", "count": "Jumlah lokasi"})
        fig.update_layout(yaxis_title="Jumlah lokasi", bargap=0.08)
        st.plotly_chart(clean_chart(fig, height=370, legend=False), use_container_width=True)
    with right:
        st.subheader("10 lokasi dengan suhu tertinggi")
        hottest = sample.nlargest(10, "Temp").sort_values("Temp")
        fig = px.bar(hottest, x="Temp", y="name", orientation="h",
                     text="Temp", color_discrete_sequence=[CORAL],
                     labels={"Temp": "Suhu (°C)", "name": "Lokasi"})
        fig.update_traces(texttemplate="%{text:.1f}°", textposition="outside", cliponaxis=False)
        st.plotly_chart(clean_chart(fig, height=370, legend=False), use_container_width=True)

# ================================================================
# BAGIAN 6 - JELAJAH LOKASI
# Tujuan: Memilih/mengetik lokasi pada dropdown yang bisa dicari.
# Output: Koordinat, ketinggian, peta dan riwayat suhu lokasi.
# ================================================================
elif menu == "Jelajah Lokasi":
    page_heading("02", "Cerita di balik satu lokasi", "Klik daftar lokasi atau ketik namanya untuk menjelajahi catatan suhu dari tahun ke tahun.")
    left_input, right_input = st.columns([2, 1])
    with left_input:
        chosen = st.selectbox("Pilih atau ketik nama lokasi", locations, index=locations.index("KALUMBURU") if "KALUMBURU" in locations else 0)
    frame = df[df["name"] == chosen].sort_values("Year")
    with right_input:
        selected_year = st.selectbox("Tahun yang ingin dilihat", sorted(frame["Year"].unique(), reverse=True))
    record = frame[frame["Year"] == selected_year].iloc[0]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Suhu tahun dipilih", f"{record['Temp']:.2f} °C")
    m2.metric("Rata-rata historis lokasi", f"{frame['Temp'].mean():.2f} °C")
    m3.metric("Ketinggian", f"{record['elev']:.0f} m")
    m4.metric("Tahun tercatat", f"{frame['Year'].nunique()}")

    left, right = st.columns([1, 1.3], gap="large")
    with left:
        st.subheader(f"Peta {chosen.title()}")
        st.plotly_chart(map_locations(frame, selected=chosen), use_container_width=True)
        st.caption(f"Koordinat: {record['lat']:.2f}° lintang, {record['long']:.2f}° bujur.")
    with right:
        st.subheader("Perjalanan suhu tahunan")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=frame["Year"], y=frame["Temp"], mode="lines+markers",
                                 name="Suhu tercatat", line=dict(color=CORAL, width=2.5),
                                 marker=dict(size=4)))
        avg_5 = frame["Temp"].rolling(window=5, min_periods=5).mean()
        fig.add_trace(go.Scatter(x=frame["Year"], y=avg_5, mode="lines",
                                 name="Rata-rata bergerak 5 tahun", line=dict(color=TEAL, width=3)))
        fig.update_layout(xaxis_title="Tahun", yaxis_title="Suhu (°C)")
        st.plotly_chart(clean_chart(fig, height=490), use_container_width=True)
    info_card("Garis hijau laut menunjukkan rata-rata bergerak lima tahun, yaitu ringkasan dari lima catatan tahunan terakhir. "
              "Garis tersebut membantu membaca pola, bukan hasil prediksi masa depan.")

# ================================================================
# BAGIAN 7 - PERBANDINGAN LOKASI
# Tujuan: Melihat perbedaan suhu beberapa lokasi secara bersamaan.
# Output: Grafik garis, rerata periode pilihan, dan tabel ringkas.
# ================================================================
elif menu == "Bandingkan Wilayah":
    page_heading("03", "Bandingkan beberapa wilayah", "Pilih dua sampai lima lokasi dan lihat perbedaan pola suhu pada periode yang sama.")
    suggested = [x for x in ["KALUMBURU", "PERTH AIRPORT", "BROOME AIRPORT"] if x in locations]
    picked = st.multiselect("Pilih 2–5 lokasi (bisa diketik)", locations, default=suggested, max_selections=5)
    year_range = st.slider("Rentang tahun", start_year, end_year, (start_year, end_year))

    if len(picked) < 2:
        st.info("Pilih setidaknya dua lokasi untuk melakukan perbandingan.")
    else:
        subset = df[df["name"].isin(picked) & df["Year"].between(*year_range)].copy()
        st.subheader("Grafik suhu antar lokasi")
        fig = px.line(subset, x="Year", y="Temp", color="name", markers=False,
                      color_discrete_sequence=PALETTE,
                      labels={"Year": "Tahun", "Temp": "Suhu (°C)", "name": "Lokasi"})
        fig.update_traces(line=dict(width=2.5))
        st.plotly_chart(clean_chart(fig, height=430), use_container_width=True)

        summary = (subset.groupby("name", as_index=False)
                   .agg(rata_rata=("Temp", "mean"), terendah=("Temp", "min"),
                        tertinggi=("Temp", "max"), tahun_tersedia=("Year", "nunique")))
        lcol, rcol = st.columns([1.15, 1], gap="large")
        with lcol:
            st.subheader("Rata-rata pada periode terpilih")
            fig = px.bar(summary.sort_values("rata_rata"), x="rata_rata", y="name",
                         orientation="h", color="name", color_discrete_sequence=PALETTE,
                         labels={"rata_rata": "Suhu (°C)", "name": "Lokasi"})
            st.plotly_chart(clean_chart(fig, height=340, legend=False), use_container_width=True)
        with rcol:
            st.subheader("Ringkasan angka")
            show = summary.rename(columns={
                "name": "Lokasi", "rata_rata": "Rata-rata (°C)",
                "terendah": "Terendah (°C)", "tertinggi": "Tertinggi (°C)",
                "tahun_tersedia": "Jumlah tahun",
            })
            st.dataframe(show, hide_index=True, use_container_width=True,
                         column_config={
                             "Rata-rata (°C)": st.column_config.NumberColumn(format="%.2f"),
                             "Terendah (°C)": st.column_config.NumberColumn(format="%.2f"),
                             "Tertinggi (°C)": st.column_config.NumberColumn(format="%.2f"),
                         })
        info_card("Perbandingan menggunakan catatan suhu maksimum rata-rata tahunan. "
                  "Perbedaan lokasi dapat dipengaruhi banyak faktor geografis dan tidak menunjukkan hubungan sebab-akibat.")

# ================================================================
# BAGIAN 8 - TREN HISTORIS
# Tujuan: Merangkum perubahan angka rata-rata antarlokasi tiap tahun.
# Output: Tren tahunan dan hubungan deskriptif suhu-ketinggian.
# Catatan: Rerata stasiun bukan rerata suhu seluruh luas Australia.
# ================================================================
elif menu == "Tren Historis":
    page_heading("04", "Membaca 45 tahun data", "Pelajari perubahan suhu rata-rata antarstasiun dan hubungan karakteristik geografis dengan suhu.")
    annual = (df.groupby("Year", as_index=False)
              .agg(rata_rata_stasiun=("Temp", "mean"), jumlah_lokasi=("name", "nunique")))
    annual["bergerak_5_tahun"] = annual["rata_rata_stasiun"].rolling(5, min_periods=5).mean()
    first, last = annual.iloc[0], annual.iloc[-1]
    shift = last["rata_rata_stasiun"] - first["rata_rata_stasiun"]

    a, b, c = st.columns(3)
    a.metric(f"Rata-rata stasiun {int(first['Year'])}", f"{first['rata_rata_stasiun']:.2f} °C")
    b.metric(f"Rata-rata stasiun {int(last['Year'])}", f"{last['rata_rata_stasiun']:.2f} °C")
    c.metric("Selisih tahun awal–akhir", f"{shift:+.2f} °C")

    st.subheader("Rata-rata tahunan dari lokasi yang tercatat")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=annual["Year"], y=annual["rata_rata_stasiun"],
                            name="Rata-rata tahunan", mode="lines+markers",
                            line=dict(color=CORAL, width=2), marker=dict(size=4)))
    fig.add_trace(go.Scatter(x=annual["Year"], y=annual["bergerak_5_tahun"],
                            name="Rata-rata bergerak 5 tahun", mode="lines",
                            line=dict(color=TEAL, width=3.5)))
    fig.update_layout(xaxis_title="Tahun", yaxis_title="Suhu (°C)")
    st.plotly_chart(clean_chart(fig, height=400), use_container_width=True)
    info_card("Angka pada grafik adalah rata-rata sederhana dari stasiun yang tercatat pada tahun tersebut. "
              "Angka ini tidak dibobot berdasarkan luas wilayah, sehingga bukan estimasi resmi rata-rata iklim nasional Australia.")

    st.subheader("Ketinggian dan suhu historis setiap lokasi")
    station = (df.groupby("name", as_index=False)
               .agg(elev=("elev", "first"), lat=("lat", "first"),
                    rata_rata_suhu=("Temp", "mean"), total_tahun=("Year", "nunique")))
    fig = px.scatter(station, x="elev", y="rata_rata_suhu", color="lat",
                     hover_name="name", hover_data={"total_tahun": True},
                     color_continuous_scale=HEAT_SCALE,
                     labels={"elev": "Ketinggian (meter)",
                             "rata_rata_suhu": "Rata-rata historis (°C)",
                             "lat": "Latitude"})
    fig.update_traces(marker=dict(size=10, opacity=.82, line=dict(color="white", width=0.5)))
    st.plotly_chart(clean_chart(fig, height=410, legend=False), use_container_width=True)
    st.caption("Grafik ini menunjukkan hubungan deskriptif, bukan bukti bahwa satu variabel menjadi penyebab langsung suhu tertentu.")

# ================================================================
# BAGIAN 9 - DATA DAN METODOLOGI
# Tujuan: Menunjukkan data yang digunakan dan memudahkan unduhan.
# Output: Tabel interaktif, unduh CSV, deskripsi kolom dan batasan.
# ================================================================
else:
    page_heading("05", "Data & cara membaca hasil", "Lihat sumber data, istilah yang digunakan, dan unduh data yang sudah disiapkan untuk analisis.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Baris dataset", f"{len(df):,}".replace(",", "."))
    c2.metric("Lokasi unik", f"{len(locations)}")
    c3.metric("Rentang tahun", f"{start_year}–{end_year}")

    filter_years = st.slider("Filter tahun untuk melihat dan mengunduh data", start_year, end_year, (start_year, end_year), key="download_years")
    view = df[df["Year"].between(*filter_years)].copy()
    st.dataframe(view, hide_index=True, use_container_width=True, height=360)
    st.download_button(
        "Unduh data yang ditampilkan (.csv)",
        data=view.to_csv(index=False).encode("utf-8"),
        file_name="australia_temperature_atlas_filtered.csv",
        mime="text/csv",
    )

    st.subheader("Arti kolom dataset")
    definitions = pd.DataFrame([
        ["name", "Nama lokasi atau stasiun pengamatan"],
        ["lat", "Koordinat garis lintang dalam derajat"],
        ["long", "Koordinat garis bujur dalam derajat"],
        ["elev", "Ketinggian lokasi dalam meter"],
        ["Year", "Tahun pengamatan"],
        ["Temp", "Suhu maksimum rata-rata tahunan dalam °C"],
    ], columns=["Kolom", "Keterangan"])
    st.dataframe(definitions, hide_index=True, use_container_width=True)

    with st.expander("Ringkasan pemeriksaan kualitas data"):
        st.write("Pemeriksaan ini dilakukan otomatis di dalam app.py sebelum grafik dibuat.")
        st.dataframe(pd.DataFrame([
            ["Jumlah baris awal", quality["baris_awal"]],
            ["Jumlah baris digunakan", quality["baris_digunakan"]],
            ["Nilai kosong pada enam kolom utama (awal)", quality["sel_kosong_awal"]],
            ["Duplikat baris identik (awal)", quality["duplikat_identik_awal"]],
            ["Baris tidak digunakan setelah pemeriksaan", quality["baris_tidak_digunakan"]],
            ["Kombinasi lokasi-tahun tidak tersedia", quality["kombinasi_lokasi_tahun_tidak_tersedia"]],
        ], columns=["Pemeriksaan", "Hasil"]), hide_index=True, use_container_width=True)

    info_card("Batasan data: seluruh grafik berbasis data historis tahunan 1975–2019. "
              "Dashboard ini tidak memberikan suhu saat ini, prakiraan cuaca harian, atau prediksi suhu masa depan.")
    st.markdown("**Sumber dataset:** AustralianAverageMaxTemp.csv, dari materi Kaggle "
                "[Geospatial Data Visualisation | Australia](https://www.kaggle.com/code/shtrausslearning/geospatial-data-visualisation-australia).")

st.divider()
st.caption("AUSTRALIAN TEMPERATURE ATLAS | Visualisasi data historis untuk pembelajaran | Tanpa model machine learning")
