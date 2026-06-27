# 📊 Dashboard Survei SIAKAD UNJ

Dashboard interaktif untuk menganalisis hasil survei kepuasan mahasiswa terhadap sistem SIAKAD UNJ, dibangun dengan **Python + Streamlit**.

## 🗂️ Struktur File

```
📁 repo/
├── app.py                          # Aplikasi Streamlit utama
├── processed_survey_data_clean.csv # Data survei (sudah dibersihkan)
├── requirements.txt                # Daftar library Python
└── README.md
```

## ✨ Fitur Dashboard

| Fitur | Keterangan |
|---|---|
| **Filter Sidebar** | Dropdown Jenis Kelamin, Prodi, Frekuensi Penggunaan |
| **Kartu Metrik** | Total responden, jumlah per gender, rata-rata skor |
| **Pie Chart** | Distribusi Jenis Kelamin & Program Studi |
| **Bar Chart** | Frekuensi penggunaan SIAKAD & rata-rata skor P1–P20 |
| **Distribusi per Pertanyaan** | Pilih P1–P20 dan lihat distribusi jawaban |
| **Tabel JOIN SQL** | Hasil LEFT JOIN `survey_mahasiswa` × `ref_prodi` |
| **Download CSV** | Unduh data yang sudah difilter |

## 🚀 Cara Menjalankan Lokal

```bash
# 1. Clone repo
git clone https://github.com/USERNAME/dashboard-siakad-unj.git
cd dashboard-siakad-unj

# 2. Install dependensi
pip install -r requirements.txt

# 3. Jalankan Streamlit
streamlit run app.py
```

Buka browser di **http://localhost:8501**

## ☁️ Deployment ke Streamlit Cloud

1. Push semua file ke GitHub (termasuk `processed_survey_data_clean.csv`)
2. Buka [share.streamlit.io](https://share.streamlit.io)
3. Klik **New app** → pilih repo → set **Main file path** ke `app.py`
4. Klik **Deploy**

---
*Data Engineering Project · Survei SIAKAD UNJ*
