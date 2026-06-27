import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib
import os

matplotlib.rcParams['font.family'] = 'DejaVu Sans'

# ── Konfigurasi halaman ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Survei SIAKAD UNJ",
    page_icon="📊",
    layout="wide"
)

# ── CSS kustom ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: #f0f4ff;
        border-radius: 12px;
        padding: 18px 24px;
        text-align: center;
        border-left: 5px solid #4C72B0;
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #4C72B0; }
    .metric-label { font-size: 0.9rem; color: #555; margin-top: 4px; }
    h1 { color: #1a2f5e; }
    h2, h3 { color: #2c4a8c; }
</style>
""", unsafe_allow_html=True)


# ── Load & cache data ─────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    csv_path = "processed_survey_data_clean.csv"
    db_path  = "survey_siakad.db"

    # Coba baca dari CSV bersih
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
    else:
        st.error("File processed_survey_data_clean.csv tidak ditemukan. "
                 "Pastikan file CSV sudah ada di folder yang sama.")
        st.stop()

    # Bersihkan ulang (jaga-jaga)
    df = df.dropna().drop_duplicates()
    df.columns = df.columns.str.strip()

    # Simpan ke SQLite jika belum ada
    conn = sqlite3.connect(db_path)

    # Tabel utama
    df.to_sql('survey_mahasiswa', conn, if_exists='replace', index=False)

    # Tabel referensi prodi (untuk JOIN)
    ref = pd.DataFrame({
        'Nama_Prodi': [
            'S1 - Bisnis Digital', 'S1- Manajemen',
            'D4 - Pemasaran Digital', 'Bisnis Digital - FEB'
        ],
        'Fakultas': [
            'Fak. Ekonomi & Bisnis', 'Fak. Ekonomi & Bisnis',
            'Fak. Vokasi', 'Fak. Ekonomi & Bisnis'
        ],
        'Jenjang': ['S1', 'S1', 'D4', 'S1']
    })
    ref.to_sql('ref_prodi', conn, if_exists='replace', index=False)
    conn.close()

    return df


@st.cache_data
def get_join_data(filter_gender="Semua"):
    conn = sqlite3.connect("survey_siakad.db")
    where = "" if filter_gender == "Semua" else f"WHERE sm.`Jenis Kelamin` = '{filter_gender}'"
    query = f"""
        SELECT
            sm.`Nama Lengkap`                        AS Nama,
            sm.`Jenis Kelamin`,
            sm.`Prodi (Khusus Rumpun Manajemen)`     AS Prodi,
            rp.Fakultas,
            rp.Jenjang,
            sm.`Seberapa sering menggunakan siakad?` AS Frekuensi_Siakad,
            sm.`Pernah mengalami kendala saat menggunakan SIAKAD?` AS Pernah_Kendala
        FROM survey_mahasiswa sm
        LEFT JOIN ref_prodi rp
            ON sm.`Prodi (Khusus Rumpun Manajemen)` = rp.Nama_Prodi
        {where}
        ORDER BY rp.Fakultas
    """
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result


# Mapping skor Likert
# ── Load data ─────────────────────────────────────────────────────────────────
df = load_data()

# Kolom pertanyaan: semua kolom setelah 'Pernah mengalami kendala...'
_batas = 'Pernah mengalami kendala saat menggunakan SIAKAD?'
_idx   = list(df.columns).index(_batas)
cols_p = df.columns[_idx + 1:].tolist()

df_scores = df[cols_p].apply(pd.to_numeric, errors='coerce')

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📊 Dashboard Survei SIAKAD UNJ")
st.markdown("Analisis kepuasan dan pengalaman mahasiswa dalam menggunakan SIAKAD UNJ — "
            "Rumpun Manajemen, Fakultas Ekonomi & Bisnis.")
st.divider()

# ── Sidebar: Filter interaktif ────────────────────────────────────────────────
with st.sidebar:
    st.header("🎛️ Filter Data")

    gender_options = ["Semua"] + sorted(df['Jenis Kelamin'].dropna().unique().tolist())
    filter_gender = st.selectbox("Jenis Kelamin", gender_options)

    prodi_options = ["Semua"] + sorted(
        df['Prodi (Khusus Rumpun Manajemen)'].dropna().unique().tolist()
    )
    filter_prodi = st.selectbox("Program Studi", prodi_options)

    frek_options = ["Semua"] + ['Sangat sering', 'Sering', 'Kadang-kadang', 'Jarang', 'Tidak pernah']
    filter_frek = st.selectbox("Frekuensi Penggunaan SIAKAD", frek_options)

    st.markdown("---")
    st.caption("💡 Gunakan filter di atas untuk mengeksplorasi data secara interaktif.")

# ── Terapkan filter ───────────────────────────────────────────────────────────
df_filtered = df.copy()
if filter_gender != "Semua":
    df_filtered = df_filtered[df_filtered['Jenis Kelamin'] == filter_gender]
if filter_prodi != "Semua":
    df_filtered = df_filtered[df_filtered['Prodi (Khusus Rumpun Manajemen)'] == filter_prodi]
if filter_frek != "Semua":
    df_filtered = df_filtered[df_filtered['Seberapa sering menggunakan siakad?'] == filter_frek]

df_scores_filtered = df_filtered[cols_p].apply(pd.to_numeric, errors='coerce')

# ── Kartu Metrik ──────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

def metric_card(col, value, label):
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)

avg_score = df_scores_filtered.mean().mean()
pernah_kendala = (df_filtered['Pernah mengalami kendala saat menggunakan SIAKAD?'] == 'Pernah').sum()
pct_kendala = f"{pernah_kendala / len(df_filtered) * 100:.0f}%" if len(df_filtered) > 0 else "0%"

metric_card(c1, len(df_filtered), "Total Responden")
metric_card(c2, df_filtered['Jenis Kelamin'].value_counts().get('Perempuan', 0), "Perempuan")
metric_card(c3, df_filtered['Jenis Kelamin'].value_counts().get('Laki-laki', 0), "Laki-laki")
metric_card(c4, f"{avg_score:.2f} / 5", "Rata-rata Skor")

st.markdown("<br>", unsafe_allow_html=True)

# ── Tab navigasi ──────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(
    ["👤 Profil Responden", "📈 Hasil Kuesioner", "🗄️ Data & JOIN", "📋 Tabel Data"]
)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — PROFIL RESPONDEN
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Profil Responden")

    col_a, col_b = st.columns(2)

    # Pie Chart — Jenis Kelamin
    with col_a:
        st.markdown("#### Distribusi Jenis Kelamin")
        jk = df_filtered['Jenis Kelamin'].value_counts()
        if len(jk) > 0:
            fig, ax = plt.subplots(figsize=(5, 5))
            colors = ['#4C72B0', '#DD8452']
            wedges, texts, autotexts = ax.pie(
                jk.values, labels=jk.index, autopct='%1.1f%%',
                colors=colors[:len(jk)], startangle=90,
                wedgeprops={'edgecolor': 'white', 'linewidth': 2}
            )
            for at in autotexts:
                at.set_fontsize(12); at.set_fontweight('bold')
            ax.set_title('Jenis Kelamin', fontsize=13, fontweight='bold')
            st.pyplot(fig)
            plt.close()
        else:
            st.info("Tidak ada data untuk filter ini.")

    # Pie Chart — Program Studi
    with col_b:
        st.markdown("#### Distribusi Program Studi")
        prodi = df_filtered['Prodi (Khusus Rumpun Manajemen)'].value_counts()
        if len(prodi) > 0:
            fig, ax = plt.subplots(figsize=(5, 5))
            colors_p = ['#4C72B0', '#DD8452', '#55A868', '#C44E52']
            wedges, texts, autotexts = ax.pie(
                prodi.values, labels=prodi.index, autopct='%1.1f%%',
                colors=colors_p[:len(prodi)], startangle=140,
                wedgeprops={'edgecolor': 'white', 'linewidth': 2}
            )
            for t in texts: t.set_fontsize(8)
            for at in autotexts: at.set_fontsize(10); at.set_fontweight('bold')
            ax.set_title('Program Studi', fontsize=13, fontweight='bold')
            st.pyplot(fig)
            plt.close()
        else:
            st.info("Tidak ada data untuk filter ini.")

    # Bar Chart — Frekuensi Penggunaan SIAKAD
    st.markdown("#### Frekuensi Penggunaan SIAKAD")
    urutan = ['Sangat sering', 'Sering', 'Kadang-kadang', 'Jarang', 'Tidak pernah']
    frek = df_filtered['Seberapa sering menggunakan siakad?'].value_counts()
    frek = frek.reindex([x for x in urutan if x in frek.index])

    if len(frek) > 0:
        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.bar(frek.index, frek.values, color='#4C72B0',
                      edgecolor='white', linewidth=1.5)
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.2,
                    str(int(h)), ha='center', va='bottom', fontsize=11, fontweight='bold')
        ax.set_xlabel('Frekuensi', fontsize=11)
        ax.set_ylabel('Jumlah Responden', fontsize=11)
        ax.set_ylim(0, frek.max() + 5)
        ax.spines[['top', 'right']].set_visible(False)
        st.pyplot(fig)
        plt.close()
    else:
        st.info("Tidak ada data untuk filter ini.")


# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 — HASIL KUESIONER
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Hasil Jawaban Kuesioner (P1 – P20)")

    col_x, col_y = st.columns([2, 1])

    with col_x:
        st.markdown("#### Rata-rata Skor per Pertanyaan")
        if len(df_scores_filtered) > 0:
            rata = df_scores_filtered.mean()
            label_singkat = [f"P{i+1}" for i in range(len(rata))]

            fig, ax = plt.subplots(figsize=(12, 4))
            colors_bar = ['#DD8452' if v >= 4 else '#4C72B0' for v in rata.values]
            bars = ax.bar(label_singkat, rata.values, color=colors_bar,
                          edgecolor='white', linewidth=1)
            ax.axhline(y=4, color='red', linestyle='--', linewidth=1.2,
                       label='Batas Setuju (4)')
            ax.set_ylabel('Rata-rata Skor (1–5)', fontsize=10)
            ax.set_ylim(1, 5.5)
            ax.legend(fontsize=9)
            ax.spines[['top', 'right']].set_visible(False)
            for bar, val in zip(bars, rata.values):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
                        f'{val:.2f}', ha='center', va='bottom', fontsize=7.5)
            st.pyplot(fig)
            plt.close()
        else:
            st.info("Tidak ada data untuk filter ini.")

    with col_y:
        st.markdown("#### Pilih Pertanyaan")
        label_map = {f"P{i+1}": c for i, c in enumerate(cols_p)}
        pilih_p = st.selectbox("Tampilkan distribusi untuk:", list(label_map.keys()))
        selected_col = label_map[pilih_p]

        st.markdown(f"**{pilih_p}:** _{selected_col}_")

        if len(df_filtered) > 0:
            dist = df_filtered[selected_col].apply(pd.to_numeric, errors='coerce').value_counts().sort_index()
            label_likert = {1: '1 - STS', 2: '2 - TS', 3: '3 - N', 4: '4 - S', 5: '5 - SS'}
            dist.index = [label_likert.get(int(i), str(i)) for i in dist.index]

            c_dist = ['#C44E52', '#DD8452', '#8172B2', '#4C72B0', '#55A868']
            fig2, ax2 = plt.subplots(figsize=(5, 3.5))
            ax2.barh(
                dist.index,
                dist.values,
                color=c_dist[:len(dist)],
                edgecolor='white'
            )
            ax2.set_xlabel('Jumlah', fontsize=9)
            ax2.spines[['top', 'right']].set_visible(False)
            st.pyplot(fig2)
            plt.close()


# ════════════════════════════════════════════════════════════════════════════════
# TAB 3 — DATA & JOIN
# ════════════════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("🗄️ Query SQL dengan JOIN")
    st.markdown(
        "Data di bawah dihasilkan dari **LEFT JOIN** antara tabel `survey_mahasiswa` "
        "dan `ref_prodi` menggunakan SQLite3."
    )

    join_gender = st.radio(
        "Filter jenis kelamin untuk tabel JOIN:",
        ["Semua", "Laki-laki", "Perempuan"],
        horizontal=True
    )
    df_join = get_join_data(join_gender)

    st.markdown(f"**{len(df_join)} baris ditemukan**")
    st.dataframe(df_join, use_container_width=True, height=400)

    # Ringkasan per fakultas
    st.markdown("#### Jumlah Responden per Fakultas")
    fak_count = df_join['Fakultas'].value_counts().reset_index()
    fak_count.columns = ['Fakultas', 'Jumlah']
    st.dataframe(fak_count, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 4 — TABEL DATA LENGKAP
# ════════════════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("Tabel Data Responden")

    col_search, col_dl = st.columns([3, 1])
    with col_search:
        keyword = st.text_input("🔍 Cari berdasarkan nama:", placeholder="Ketik nama...")
    with col_dl:
        st.markdown("<br>", unsafe_allow_html=True)
        csv_dl = df_filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            "⬇️ Download CSV",
            csv_dl,
            "data_filter.csv",
            "text/csv"
        )

    df_show = df_filtered.copy()
    if keyword:
        df_show = df_show[
            df_show['Nama Lengkap'].str.contains(keyword, case=False, na=False)
        ]

    cols_tampil = [
        'Nama Lengkap', 'Jenis Kelamin',
        'Prodi (Khusus Rumpun Manajemen)', 'Umur',
        'Seberapa sering menggunakan siakad?',
        'Pernah mengalami kendala saat menggunakan SIAKAD?'
    ]
    cols_tampil = [c for c in cols_tampil if c in df_show.columns]

    st.dataframe(df_show[cols_tampil], use_container_width=True, height=450)
    st.caption(f"Menampilkan {len(df_show)} dari {len(df_filtered)} responden (setelah filter).")

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("📌 Dashboard Survei SIAKAD UNJ · Data Engineering Project · Dibuat dengan Streamlit")