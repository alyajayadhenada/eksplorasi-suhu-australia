# Australian Temperature Atlas

**Dashboard visualisasi suhu maksimum rata-rata tahunan Australia berbasis Streamlit, tanpa algoritma machine learning.**

Proyek ini menggunakan dataset yang sama dengan proyek Australia Climate Intelligence, tetapi dibuat untuk kebutuhan eksplorasi dan komunikasi data, dengan desain baru bernuansa krem, hijau laut, dan oranye serta navigasi mendatar.

## Tujuan proyek

Mengubah dataset historis berbentuk tabel menjadi dashboard interaktif agar pengguna dapat melihat persebaran suhu, mencari lokasi pengamatan, membandingkan beberapa wilayah, membaca pola tahunan, dan mengunduh data. **Tidak ada Random Forest, XGBoost, K-Means, model prediksi, maupun proses training/testing.**

## Dataset

`AustralianAverageMaxTemp.csv`: 5.037 baris, enam kolom, 112 lokasi, periode 1975–2019.

| Kolom | Penjelasan |
| --- | --- |
| `name` | Nama lokasi atau stasiun pengamatan |
| `lat` | Latitude |
| `long` | Longitude |
| `elev` | Ketinggian dalam meter |
| `Year` | Tahun pengamatan |
| `Temp` | Suhu maksimum rata-rata tahunan (°C) |

Angka dalam dataset adalah suhu maksimum **rata-rata tahunan**, bukan suhu saat ini, rekor harian, atau prakiraan cuaca.

## Fitur aplikasi

1. **Peta Suhu:** filter tahun, peta interaktif, statistik dan lokasi dengan suhu maksimum rata-rata tertinggi.
2. **Jelajah Lokasi:** dropdown yang dapat diketik, peta titik, statistik historis, serta grafik suhu dan rata-rata bergerak lima tahun.
3. **Bandingkan Wilayah:** perbandingan dua sampai lima lokasi pada rentang tahun yang dipilih.
4. **Tren Historis:** rata-rata suhu antarstasiun per tahun dan hubungan deskriptif ketinggian–suhu.
5. **Data & Metode:** data berfilter, unduh CSV, kamus kolom, dan ringkasan kualitas dataset.

## Proses pengolahan data dalam `app.py`

- Membaca CSV dengan Pandas.
- Memeriksa nama kolom, tipe numerik, koordinat yang masuk akal, data kosong, dan duplikat lokasi-tahun.
- Menghitung statistik deskriptif serta rata-rata bergerak menggunakan Pandas.
- Membuat grafik dan peta interaktif dengan Plotly.
- Menyajikan semua hasil dengan Streamlit.

Data yang tidak biasa tidak otomatis dihapus. Tidak ada pelatihan model machine learning.

## Struktur file

```text
project/
├── app.py
├── AustralianAverageMaxTemp.csv
├── requirements.txt
└── README.md
```

## Menjalankan di VS Code

Dari terminal di folder proyek:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Buka alamat lokal yang muncul, biasanya `http://localhost:8501`.

## Publikasi melalui GitHub dan Streamlit Community Cloud

1. Buat repository GitHub untuk proyek temanmu.
2. Unggah **empat file hasil ekstrak ZIP** langsung ke root repository (bukan file ZIP-nya saja).
3. Pada Streamlit Community Cloud pilih repository, branch `main`, dan main file `app.py`.
4. Klik Deploy. Sistem akan membaca `requirements.txt` untuk memasang library.

## Catatan akademik

- Dashboard menggunakan statistik deskriptif dan visualisasi, **bukan prediksi berbasis machine learning**.
- Rata-rata antarstasiun bukan rata-rata nasional yang dibobot berdasarkan luas wilayah Australia.
- Perubahan grafik historis tidak dapat digunakan untuk menyimpulkan penyebab perubahan suhu.
- Sumber bahan dataset: [Geospatial Data Visualisation | Australia](https://www.kaggle.com/code/shtrausslearning/geospatial-data-visualisation-australia) di Kaggle. Periksa ketentuan izin penggunaan atau distribusi ulang CSV sebelum mempublikasikannya secara publik.

## Contoh penjelasan singkat saat presentasi

> Aplikasi ini dibuat untuk membantu pengguna menjelajahi data suhu maksimum rata-rata tahunan di Australia. Saya menggunakan Pandas untuk memeriksa dan merangkum data, Plotly untuk membuat peta dan grafik interaktif, serta Streamlit untuk membangun aplikasinya. Dashboard ini berfokus pada analisis deskriptif dan tidak menggunakan algoritma machine learning. Pengguna dapat memilih tahun atau lokasi dan membandingkan perubahan suhu berdasarkan data historis yang tersedia.
