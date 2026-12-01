
# ==========================================
# APLIKASI AUSTRALIAN TEMPERATURE EXPLORER
# ==========================================

# Memanggil library yang dibutuhkan
import streamlit as st  # Streamlit: membuat tampilan aplikasi web
import pandas as pd     # Pandas: membaca dan mengolah data berbentuk tabel


# ==========================================
# PENGATURAN HALAMAN APLIKASI
# ==========================================

st.set_page_config(
    page_title="Australian Temperature Explorer",  # Judul pada tab browser
    page_icon="🌏",                                 # Ikon aplikasi
    layout="wide"                                   # Tampilan halaman lebih lebar
)


# ==========================================
# JUDUL DAN DESKRIPSI APLIKASI
# ==========================================

st.title("🌏 Australian Temperature Explorer")
# st.title() digunakan untuk menampilkan judul utama aplikasi

st.write(
    "Visualisasi perubahan suhu maksimum Australia "
    "berdasarkan tahun dan lokasi."
)
# st.write() digunakan untuk menampilkan teks atau keterangan aplikasi

# ==========================================
# MEMBACA DATASET
# ==========================================

# Membaca file CSV menggunakan Pandas
# File CSV harus berada satu folder dengan app.py
df = pd.read_csv("AustralianAverageMaxTemp.csv")

# Menampilkan pemberitahuan bahwa dataset berhasil dimuat
st.success("Dataset berhasil dimuat!")

# Menampilkan jumlah baris dan kolom dataset
st.write("Jumlah baris dan kolom:", df.shape)

# Menampilkan 5 baris pertama dataset
st.subheader("Data Suhu Australia")
st.dataframe(df.head())

# ==========================================
# RINGKASAN DATA SUHU
# ==========================================

st.subheader("Ringkasan Data Suhu")

# Menghitung rata-rata suhu dari seluruh data
rata_rata = df["Temp"].mean()

# Mencari suhu tertinggi dari seluruh data
suhu_tertinggi = df["Temp"].max()

# Mencari suhu terendah dari seluruh data
suhu_terendah = df["Temp"].min()

# Menampilkan tiga informasi dalam kolom
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Rata-rata Suhu", f"{rata_rata:.2f} °C")

with col2:
    st.metric("Suhu Tertinggi", f"{suhu_tertinggi:.2f} °C")

with col3:
    st.metric("Suhu Terendah", f"{suhu_terendah:.2f} °C")
import plotly.express as px  # Plotly: membuat grafik interaktif

# ==========================================
# VISUALISASI SUHU BERDASARKAN LOKASI
# ==========================================

st.subheader("Perubahan Suhu Berdasarkan Lokasi")

# Mengambil daftar nama lokasi tanpa duplikat
daftar_lokasi = sorted(df["name"].unique())

# Membuat pilihan lokasi yang dapat dipilih pengguna
lokasi_pilihan = st.selectbox(
    "Pilih Lokasi Australia:",
    daftar_lokasi
)

# Memfilter data sesuai lokasi yang dipilih
data_lokasi = df[df["name"] == lokasi_pilihan]

# Mengurutkan data berdasarkan tahun
data_lokasi = data_lokasi.sort_values("Year")

# Membuat grafik garis perubahan suhu
grafik = px.line(
    data_lokasi,
    x="Year",              # Sumbu X: tahun
    y="Temp",              # Sumbu Y: suhu
    markers=True,          # Menampilkan titik pada grafik
    title=f"Perubahan Suhu di {lokasi_pilihan}",
    labels={
        "Year": "Tahun",
        "Temp": "Suhu Maksimum (°C)"
    }
)

# Menampilkan grafik pada aplikasi Streamlit
st.plotly_chart(grafik, use_container_width=True)

# ==========================================
# PERBANDINGAN SUHU BEBERAPA LOKASI
# ==========================================

st.subheader("Perbandingan Suhu Antar Lokasi")

# Membuat pilihan beberapa lokasi sekaligus
lokasi_dipilih = st.multiselect(
    "Pilih lokasi yang ingin dibandingkan:",
    daftar_lokasi,
    default=daftar_lokasi[:3]  # Pilihan awal 3 lokasi pertama
)

# Memfilter data berdasarkan lokasi yang dipilih
data_perbandingan = df[
    df["name"].isin(lokasi_dipilih)
]

# Membuat grafik garis untuk membandingkan suhu
grafik_banding = px.line(
    data_perbandingan,
    x="Year",       # Sumbu X: tahun
    y="Temp",       # Sumbu Y: suhu maksimum
    color="name",   # Warna berbeda untuk setiap lokasi
    markers=True,
    title="Perbandingan Suhu Maksimum Antar Lokasi",
    labels={
        "Year": "Tahun",
        "Temp": "Suhu Maksimum (°C)",
        "name": "Lokasi"
    }
)

# Menampilkan grafik perbandingan
st.plotly_chart(grafik_banding, use_container_width=True)

# ==========================================
# FILTER RENTANG TAHUN
# ==========================================

st.subheader("Filter Rentang Tahun")

# Mengambil tahun paling awal dan paling akhir
tahun_min = int(df["Year"].min())
tahun_max = int(df["Year"].max())

# Membuat slider untuk memilih rentang tahun
rentang_tahun = st.slider(
    "Pilih rentang tahun:",
    min_value=tahun_min,
    max_value=tahun_max,
    value=(tahun_min, tahun_max)
)

# Memfilter data berdasarkan tahun yang dipilih
data_filter = df[
    (df["Year"] >= rentang_tahun[0]) &
    (df["Year"] <= rentang_tahun[1])
]

# Menampilkan informasi rentang tahun
st.write(
    f"Data tahun {rentang_tahun[0]} sampai {rentang_tahun[1]}"
)

# Menampilkan tabel hasil filter
st.dataframe(data_filter)

# ==========================================
# PETA PERSEBARAN LOKASI AUSTRALIA
# ==========================================

st.subheader("Peta Persebaran Lokasi Pengamatan")

# Mengambil nama lokasi dan koordinat geografis
peta_lokasi = df[["name", "lat", "long"]].drop_duplicates()

# Mengubah nama kolom long menjadi lon
# agar sesuai dengan format peta Streamlit
peta_lokasi = peta_lokasi.rename(
    columns={"long": "lon"}
)

# Menampilkan jumlah lokasi unik
st.write(
    f"Jumlah lokasi pengamatan: {len(peta_lokasi)} lokasi"
)

# Menampilkan seluruh lokasi pada peta
st.map(
    peta_lokasi,
    latitude="lat",
    longitude="lon"
)

# Menampilkan daftar lokasi dan koordinatnya
with st.expander("Lihat daftar lokasi pengamatan"):
    st.dataframe(peta_lokasi)
