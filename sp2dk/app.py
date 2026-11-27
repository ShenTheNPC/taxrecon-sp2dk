import streamlit as st
from datetime import datetime
import database as db
from ui_style import terapkan_desain_web, tampilkan_header_web

db.init_db()   

st.set_page_config(page_title="TaxRecon - Portal Utama", page_icon="⚖️", layout="wide")
terapkan_desain_web(tampilkan_sidebar=False)
tampilkan_header_web("⚖️ TaxRecon - Portal Utama", "Selamat Datang di TaxRecon, sistem informasi dan manajemen berkas SP2DK berbasis web.")

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

if st.session_state["user_id"] is None:
    # Sembunyikan sidebar & header agar tampil bersih sebagai halaman login tunggal
    st.markdown("""
        <style>
            [data-testid="stSidebar"] {display: none;}
            [data-testid="collapsedControl"] {display: none;}
        </style>
    """, unsafe_allow_html=True)

    col_kiri, col_tengah, col_kanan = st.columns([1, 1.5, 1])
    with col_tengah:
        st.title("🔐 Masuk ke TaxRecon")
        tab_login, tab_reg = st.tabs(["🔑 Masuk", "📝 Daftar Akun"])

        with tab_login:
            with st.form("form_login"):
                user_in = st.text_input("Username")
                pass_in = st.text_input("Password", type="password")
                if st.form_submit_button("Masuk", use_container_width=True):
                    akun = db.login_user(user_in, pass_in)
                    if akun:
                        st.session_state["user_id"] = akun[0]
                        st.session_state["username"] = akun[1]
                        st.rerun()
                    else:
                        st.error("Username atau password salah.")

        with tab_reg:
            with st.form("form_register"):
                user_reg = st.text_input("Username")
                pass_reg = st.text_input("Password", type="password")
                if st.form_submit_button("Daftar", use_container_width=True):
                    if db.register_user(user_reg, pass_reg):
                        st.success("Akun berhasil dibuat. Silakan masuk.")
                    else:
                        st.error("Username sudah terpakai. Silakan pilih yang lain.")
    st.stop()

    akun = db.login_user(user_in, pass_in)
    if akun:
        st.session_state["user_id"] = akun[0] 


st.markdown("Dashboard Utama: Ringkasan dan navigasi cepat ke fitur-fitur utama sistem.")
st.markdown("---")

# 2. Ambil data & hitung KPI secara real-time
data_mentah = db.ambil_semua_sp2dk(st.session_state["user_id"])
total_aktif, segera_tempo, total_selesai = 0, 0, 0

if data_mentah:
    total_selesai = len([row for row in data_mentah if row["status_berkas"] == "Selesai"])
    df_aktif = [row for row in data_mentah if row["status_berkas"] != "Selesai"]
    total_aktif = len(df_aktif)
    
    hari_ini = datetime.now().date()
    for _, row in enumerate(df_aktif):
        tgl_jt = datetime.strptime(str(row["tgl_jatuh_tempo"]), "%Y-%m-%d").date()
        if (tgl_jt - hari_ini).days <= 7:
            segera_tempo += 1

col_kiri, col_kanan = st.columns([1, 2.3], gap="large")
# Tampilkan Live KPI Strip
with col_kiri:
    st.markdown("### 📊 Ringkasan Status SP2DK")
    st.metric("📂 Kasus Aktif", f"{total_aktif} Berkas")
    st.metric("⚠️ Jatuh Tempo ≤ 7 Hari", f"{segera_tempo} Berkas")
    st.metric("✅ Arsip Selesai", f"{total_selesai} Berkas")


with col_kanan:
    st.markdown("### 🧭 Menu Navigasi Utama")
    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.subheader("⏳ Timeline Tracking")
            st.write("Pantau sisa hari jatuh tempo, progres penyelesaian, dan arsip berkas klien.")
            st.page_link("pages/timeline_tracking.py", label="Timeline Tracking →", use_container_width=True)

    with c2:
        with st.container(border=True):
            st.subheader("📝 Input & Check SP2DK")
            st.write("Tambahkan surat SP2DK baru, periksa kelengkapan dokumen")
            st.page_link("pages/input_&_check.py", label="Input & Check →", use_container_width=True)

    with c3:
        with st.container(border=True):
            st.subheader("💾 Backup & Restore")
            st.write("Unduh cadangan database SQLite atau pulihkan data sistem secara aman.")
            st.page_link("pages/backup_restore.py", label="Backup & Restore →", use_container_width=True)