import streamlit as st
import zipfile
import io
import os
import datetime
from ui_style import terapkan_desain_web, tampilkan_header_web

st.set_page_config(page_title="Backup and Restore", page_icon="💾", layout="wide")
terapkan_desain_web()
tampilkan_header_web("💾 Backup & Restore Data SP2DK", "Data tidak tersimpan di server, pastikan untuk backup secara berkala!")

FILE_LOG_BACKUP = "last_backup.txt"

def baca_waktu_backup():
    if os.path.exists(FILE_LOG_BACKUP):
        with open(FILE_LOG_BACKUP, "r") as f:
            return f.read().strip()
    return "Belum pernah backup"

def catat_waktu_backup():
    waktu_sekarang = datetime.datetime.now().strftime("%d/%m/%Y, %H:%M")
    with open(FILE_LOG_BACKUP, "w") as f:
        f.write(waktu_sekarang)

# --- BAGIAN 1: BACKUP ---
st.write("Backup semua datamu di sini!")

# Siapkan arsip ZIP di memori
zip_buffer = io.BytesIO()
with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
    if os.path.exists("sp2dk_tracker.db"):
        zip_file.write("sp2dk_tracker.db")
    if os.path.exists("uploads"):
        for root, dirs, files in os.walk("uploads"):
            for file in files:
                zip_file.write(os.path.join(root, file))

nama_file_zip = f"Backup_SP2DK_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.zip"

col_btn, col_info = st.columns([1.2, 4], vertical_alignment="center")
with col_btn:
    st.download_button(
        label="⬇️ Backup Data",
        data=zip_buffer.getvalue(),
        file_name=nama_file_zip,
        mime="application/zip",
        on_click=catat_waktu_backup,
        use_container_width=True
    )
with col_info:
    st.write(f"Backup terakhir: **{baca_waktu_backup()}**")

st.write("") # Spasi pemisah

# --- BAGIAN 2: RESTORE ---
st.write("Restore datamu yang sudah di-backup")

uploaded_zip = st.file_uploader("Pilih file Backup (.zip)", type=["zip"], label_visibility="collapsed")

if uploaded_zip is not None:
    if st.button("🔄 Restore Sekarang", type="primary"):
        try:
            with zipfile.ZipFile(uploaded_zip, "r") as zip_ref:
                if "sp2dk_tracker.db" not in zip_ref.namelist():
                    st.error("❌ File ZIP tidak valid! Tidak ditemukan 'sp2dk_tracker.db' di dalamnya.")
                else:
                    zip_ref.extractall(".")
                    st.success("✅ Data dan berkas berhasil dipulihkan!")
        except zipfile.BadZipFile:
            st.error("❌ File rusak atau bukan format ZIP yang valid.")