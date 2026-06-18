import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

from modules.ahp import buat_matriks_perbandingan, hitung_bobot_ahp, hitung_konsistensi, SKALA_AHP
from modules.topsis import topsis

# Page Config
st.set_page_config(page_title="DSS Sparepart Motor", layout="wide", page_icon="⚙️")

# Initialize Session State
if 'bobot_kriteria' not in st.session_state:
    st.session_state['bobot_kriteria'] = np.array([0.15, 0.35, 0.25, 0.15, 0.10])
if 'ahp_konsisten' not in st.session_state:
    st.session_state['ahp_konsisten'] = True

# Load Data
def load_data():
    file_path = os.path.join(os.path.dirname(__file__), "data", "sparepart.csv")
    if os.path.exists(file_path):
        return pd.read_csv(file_path)
    else:
        st.error(f"Dataset tidak ditemukan di {file_path}")
        return pd.DataFrame()

df = load_data()

# Criteria Configuration
KRITERIA = ['harga', 'kualitas', 'daya_tahan', 'rating', 'stok']
TIPE_KRITERIA = ['cost', 'benefit', 'benefit', 'benefit', 'benefit']

# Inject Premium Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
    }
    section[data-testid="stSidebar"] h1 {
        color: #F8FAFC !important;
        font-weight: 700;
        font-size: 1.5rem;
        letter-spacing: -0.025em;
    }
    section[data-testid="stSidebar"] label {
        color: #94A3B8 !important;
    }
    
    /* Metrics Styling */
    .metric-card {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #3B82F6;
    }
    .metric-title {
        color: #94A3B8;
        font-size: 0.875rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .metric-value {
        color: #F8FAFC;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.03em;
    }
    
     /* Recommendation Card Styling (Dark Mode Friendly) */
    .rec-card {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -4px rgba(0, 0, 0, 0.3);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .rec-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.4), 0 8px 10px -6px rgba(0, 0, 0, 0.4);
        border-color: #3B82F6;
    }
    .rec-badge {
        position: absolute;
        top: 24px;
        right: 24px;
        background-color: #1E3A8A;
        color: #93C5FD;
        font-weight: 600;
        font-size: 0.75rem;
        padding: 4px 12px;
        border-radius: 9999px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .rec-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #F8FAFC !important;
        margin-top: 0;
        margin-bottom: 4px;
    }
    .rec-subtitle {
        color: #94A3B8;
        font-size: 0.875rem;
        margin-bottom: 16px;
    }
    .rec-price {
        font-size: 1.75rem;
        font-weight: 700;
        color: #10B981;
        margin-bottom: 16px;
    }
    .rec-stats {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 12px;
        font-size: 0.875rem;
        color: #CBD5E1;
        border-top: 1px solid #334155;
        padding-top: 16px;
    }
    .rec-stat-item b {
        color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)

# Premium Color Palette for Plotly Charts
COLOR_PALETTE = ["#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899", "#64748B"]

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("<h1>DSS SPAREPART</h1>", unsafe_allow_html=True)
    st.markdown("Sistem Pendukung Keputusan Pemilihan Sparepart Motor")
    st.markdown("---")
    menu = st.radio(
        "Navigasi", 
        [
            "Dashboard", 
            "Data Sparepart", 
            "Input Bobot AHP", 
            "Perhitungan TOPSIS", 
            "Ranking & Rekomendasi"
        ]
    )
    st.markdown("---")
    st.caption("Metode Analytical Hierarchy Process & TOPSIS")

# --- MENU 1: DASHBOARD ---
if menu == "Dashboard":
    st.title("Dashboard Analitis")
    st.markdown("Visualisasi deskriptif dan statistik data sparepart yang terdaftar dalam sistem keputusan.")
    
    if not df.empty:
        # Custom Metric Row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Total Produk</div>
                <div class="metric-value">{len(df)}</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Kategori</div>
                <div class="metric-value">{df['kategori'].nunique()}</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Kriteria Evaluasi</div>
                <div class="metric-value">{len(KRITERIA)}</div>
            </div>
            """, unsafe_allow_html=True)
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">Kompabilitas Motor</div>
                <div class="metric-value">{df['jenis_motor'].nunique()}</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.subheader("Komposisi Produk Berdasarkan Kategori")
            fig_pie = px.pie(df, names='kategori', hole=0.5, color_discrete_sequence=COLOR_PALETTE)
            fig_pie.update_layout(
                margin=dict(t=20, b=20, l=20, r=20),
                legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col_chart2:
            st.subheader("Sebaran Harga Berdasarkan Kategori")
            fig_box = px.box(df, x="kategori", y="harga", color="kategori", color_discrete_sequence=COLOR_PALETTE)
            fig_box.update_layout(
                margin=dict(t=20, b=20, l=20, r=20),
                showlegend=False,
                xaxis_title="Kategori",
                yaxis_title="Harga (Rupiah)"
            )
            st.plotly_chart(fig_box, use_container_width=True)

# --- MENU 2: DATA SPAREPART ---
elif menu == "Data Sparepart":
    st.title("Data Sparepart")
    st.markdown("Seluruh dataset alternatif sparepart motor beserta skor kriteria masing-masing.")
    
    if not df.empty:
        col1, col2 = st.columns(2)
        with col1:
            filter_kategori = st.multiselect("Filter Kategori", options=df['kategori'].unique(), default=df['kategori'].unique())
        with col2:
            filter_motor = st.multiselect("Filter Jenis Motor", options=df['jenis_motor'].unique(), default=df['jenis_motor'].unique())
            
        df_filtered = df[(df['kategori'].isin(filter_kategori)) & (df['jenis_motor'].isin(filter_motor))]
        
        st.dataframe(df_filtered.reset_index(drop=True), use_container_width=True, height=450)

# --- MENU 3: INPUT BOBOT AHP ---
elif menu == "Input Bobot AHP":
    st.title("Bobot Kriteria (AHP)")
    st.markdown("Bandingkan tingkat kepentingan relatif antar kriteria untuk menghitung bobot prioritas secara konsisten.")
    
    with st.expander("Skala Penilaian Kriteria", expanded=False):
        st.markdown("""
        * **1**: Kedua kriteria sama penting
        * **3**: Kriteria kiri sedikit lebih penting dibanding kriteria kanan
        * **5**: Kriteria kiri lebih penting dibanding kriteria kanan
        * **7**: Kriteria kiri sangat penting dibanding kriteria kanan
        * **9**: Kriteria kiri mutlak lebih penting dibanding kriteria kanan
        * *Nilai genap (2, 4, 6, 8) merupakan nilai antara.*
        * *Jika memilih Kanan, nilai perbandingan merupakan kebalikannya.*
        """)
    
    nilai_perbandingan = {}
    
    with st.form("form_ahp"):
        st.markdown("### Bandingkan Kriteria")
        for i in range(len(KRITERIA)):
            for j in range(i + 1, len(KRITERIA)):
                col1, col2, col3 = st.columns([3, 4, 3])
                
                with col1:
                    st.markdown(f"<div style='text-align: right; padding-top: 10px;'><b>{KRITERIA[i].upper()}</b></div>", unsafe_allow_html=True)
                
                with col2:
                    skala = st.selectbox(
                        "Skala Perbandingan", 
                        options=[9, 8, 7, 6, 5, 4, 3, 2, 1, -2, -3, -4, -5, -6, -7, -8, -9],
                        index=8, # Default 1
                        key=f"skala_{i}_{j}",
                        label_visibility="collapsed",
                        format_func=lambda x: f"{abs(x)} - Lebih Penting Kiri" if x > 1 else (f"{abs(x)} - Lebih Penting Kanan" if x < -1 else "1 - Sama Penting")
                    )
                
                with col3:
                    st.markdown(f"<div style='padding-top: 10px;'><b>{KRITERIA[j].upper()}</b></div>", unsafe_allow_html=True)
                
                if skala > 0:
                    nilai_perbandingan[(i, j)] = float(skala)
                else:
                    nilai_perbandingan[(i, j)] = 1.0 / abs(skala)
                    
        submitted = st.form_submit_button("Analisis dan Hitung Bobot", type="primary", use_container_width=True)
        
        if submitted:
            matriks = buat_matriks_perbandingan(nilai_perbandingan, KRITERIA)
            bobot = hitung_bobot_ahp(matriks)
            konsistensi = hitung_konsistensi(matriks, bobot)
            
            st.session_state['bobot_kriteria'] = bobot
            st.session_state['ahp_konsisten'] = konsistensi['konsisten']
            
            st.markdown("### Hasil Analisis AHP")
            
            col_res1, col_res2 = st.columns([2, 1])
            with col_res1:
                df_bobot = pd.DataFrame({
                    'Kriteria': [k.upper() for k in KRITERIA],
                    'Bobot Prioritas': np.round(bobot, 4)
                }).sort_values('Bobot Prioritas', ascending=False)
                
                st.dataframe(df_bobot.reset_index(drop=True), use_container_width=True)
                
                # Plotly Bar Chart for Weights
                fig_bobot = px.bar(df_bobot, x='Bobot Prioritas', y='Kriteria', orientation='h', color_discrete_sequence=['#3B82F6'])
                fig_bobot.update_layout(margin=dict(t=10, b=10, l=10, r=10), yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig_bobot, use_container_width=True)
            
            with col_res2:
                st.markdown("#### Validasi Konsistensi")
                if konsistensi['konsisten']:
                    st.success(konsistensi['status'])
                else:
                    st.error(konsistensi['status'])
                
                st.write(f"**Consistency Ratio (CR):** {konsistensi['CR']}")
                st.write(f"**Consistency Index (CI):** {konsistensi['CI']}")
                st.write(f"**Random Index (RI):** {konsistensi['RI']}")

# --- MENU 4: PERHITUNGAN TOPSIS ---
elif menu == "Perhitungan TOPSIS":
    st.title("Perhitungan TOPSIS")
    
    if not st.session_state.get('ahp_konsisten', True):
        st.warning("Bobot kriteria dari AHP tidak konsisten. Direkomendasikan untuk meninjau kembali perbandingan berpasangan.")
    
    st.markdown("Proses matematis penentuan alternatif terbaik menggunakan metode TOPSIS berdasarkan bobot saat ini.")
    
    if not df.empty:
        hasil, detail = topsis(df, KRITERIA, st.session_state['bobot_kriteria'], TIPE_KRITERIA)
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "Normalisasi Matriks", 
            "Matriks Terbobot", 
            "Solusi Ideal & Jarak", 
            "Nilai Kedekatan Preferensi"
        ])
        
        with tab1:
            st.subheader("1. Matriks Keputusan Ternormalisasi (R)")
            df_norm = pd.DataFrame(detail['normalisasi'], columns=KRITERIA)
            df_norm.insert(0, 'Produk', df['produk'])
            st.dataframe(df_norm, use_container_width=True)
            
        with tab2:
            st.subheader("2. Matriks Keputusan Ternormalisasi Terbobot (Y)")
            df_terbobot = pd.DataFrame(detail['terbobot'], columns=KRITERIA)
            df_terbobot.insert(0, 'Produk', df['produk'])
            st.dataframe(df_terbobot, use_container_width=True)
            
        with tab3:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Solusi Ideal Positif (A+)")
                st.dataframe(pd.DataFrame([detail['solusi_ideal_positif']], columns=KRITERIA), use_container_width=True)
            with col2:
                st.subheader("Solusi Ideal Negatif (A-)")
                st.dataframe(pd.DataFrame([detail['solusi_ideal_negatif']], columns=KRITERIA), use_container_width=True)
                
            st.subheader("Jarak Alternatif ke Solusi Ideal (D+ dan D-)")
            df_jarak = pd.DataFrame({
                'Produk': df['produk'],
                'Jarak Positif (D+)': detail['D_positif'],
                'Jarak Negatif (D-)': detail['D_negatif']
            })
            st.dataframe(df_jarak, use_container_width=True)
            
        with tab4:
            st.subheader("Nilai Preferensi Akhir (V)")
            df_pref = pd.DataFrame({
                'Produk': df['produk'],
                'Skor Kedekatan': detail['skor']
            }).sort_values('Skor Kedekatan', ascending=False).reset_index(drop=True)
            st.dataframe(df_pref, use_container_width=True)

# --- MENU 5: RANKING & REKOMENDASI ---
elif menu == "Ranking & Rekomendasi":
    st.title("Hasil Rekomendasi")
    st.markdown("Rekomendasi sparepart terbaik berdasarkan kalkulasi DSS terintegrasi dengan filter pencarian cerdas.")
    
    if not df.empty:
        # Filters Form
        st.markdown("### Filter Kebutuhan")
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            max_budget = st.number_input("Budget Maksimum (Rupiah)", min_value=0, value=500000, step=10000)
        with col_f2:
            pil_kategori = st.selectbox("Pilih Kategori", options=["Semua Kategori"] + list(df['kategori'].unique()))
        with col_f3:
            pil_motor = st.selectbox("Kesesuaian Jenis Motor", options=["Semua Jenis Motor"] + list(df['jenis_motor'].unique()))
        
        # Calculate fresh TOPSIS
        hasil, _ = topsis(df, KRITERIA, st.session_state['bobot_kriteria'], TIPE_KRITERIA)
        
        # Apply Filters
        df_rek = hasil[hasil['harga'] <= max_budget]
        if pil_kategori != "Semua Kategori":
            df_rek = df_rek[df_rek['kategori'] == pil_kategori]
        if pil_motor != "Semua Jenis Motor":
            df_rek = df_rek[df_rek['jenis_motor'] == pil_motor]
            
        df_rek = df_rek.reset_index(drop=True)
        df_rek['Peringkat'] = range(1, len(df_rek) + 1)
        
        st.markdown("---")
        
        if df_rek.empty:
            st.warning("Tidak ditemukan produk yang memenuhi seluruh kriteria filter.")
        else:
            # Cards for Top Recommendations
            st.subheader("Rekomendasi Utama")
            top_n = min(3, len(df_rek))
            cols = st.columns(top_n)
            
            labels = ["Rekomendasi 1", "Rekomendasi 2", "Rekomendasi 3"]
            for i in range(top_n):
                with cols[i]:
                    prod = df_rek.iloc[i]
                    st.markdown(f"""
                    <div class="rec-card">
                        <div class="rec-badge">{labels[i]}</div>
                        <h3 class="rec-title">{prod['produk']}</h3>
                        <div class="rec-subtitle">{prod['kategori']} | {prod['jenis_motor']}</div>
                        <div class="rec-price">Rp {prod['harga']:,}</div>
                        <div class="rec-stats">
                            <div class="rec-stat-item">Skor: <b>{prod['skor']:.4f}</b></div>
                            <div class="rec-stat-item">Rating: <b>{prod['rating']} / 5.0</b></div>
                            <div class="rec-stat-item">Kualitas: <b>{prod['kualitas']}/10</b></div>
                            <div class="rec-stat-item">Stok: <b>{int(prod['stok'])} unit</b></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Detailed ranking list
            st.subheader("Daftar Urutan Rekomendasi Lengkap")
            cols_to_show = ['Peringkat', 'produk', 'kategori', 'harga', 'rating', 'skor']
            df_show = df_rek[cols_to_show].copy()
            df_show.columns = ['Peringkat', 'Nama Produk', 'Kategori', 'Harga', 'Rating', 'Skor Preferensi']
            st.dataframe(df_show, use_container_width=True)
            
            # Radar chart
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("Komparasi Profil Kriteria Rekomendasi Utama")
            
            df_radar = df_rek.head(top_n).copy()
            for col in KRITERIA:
                max_val = df[col].max()
                df_radar[col] = df_radar[col] / max_val
                if TIPE_KRITERIA[KRITERIA.index(col)] == 'cost':
                    # Inverse price so higher point is better (cheaper)
                    df_radar[col] = 1.0 - df_radar[col]
            
            fig_radar = go.Figure()
            for i in range(top_n):
                fig_radar.add_trace(go.Scatterpolar(
                    r=df_radar.iloc[i][KRITERIA].values.tolist() + [df_radar.iloc[i][KRITERIA].values[0]],
                    theta=[k.upper() for k in KRITERIA] + [KRITERIA[0].upper()],
                    fill='toself',
                    name=df_radar.iloc[i]['produk']
                ))

            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                showlegend=True,
                margin=dict(t=30, b=30, l=30, r=30),
                legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
            )
            
            st.plotly_chart(fig_radar, use_container_width=True)
            st.caption("Catatan: Nilai pada grafik laba-laba ini telah dinormalisasi ke skala 0-1. Khusus untuk kriteria harga (cost), nilai yang lebih tinggi merepresentasikan harga yang lebih ekonomis (baik).")
