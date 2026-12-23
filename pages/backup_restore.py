import streamlit as st
import database as db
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

json_data = db.ekspor_data_user(st.session_state["user_id"])

col_btn, col_info = st.columns([1.2, 4], vertical_alignment="center")
with col_btn:
    st.download_button(
        label="⬇️ Backup Data",
        data=json_data,
        file_name=f"backup_sp2dk_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M')}.json",
        mime="application/json",
        on_click=catat_waktu_backup,
        use_container_width=True
    )
with col_info:
    st.write(f"Backup terakhir: **{baca_waktu_backup()}**")

st.write("")

# --- BAGIAN 2: RESTORE ---
st.write("Restore datamu yang sudah di-backup")

uploaded_json = st.file_uploader("Pilih file Backup (.json)", type=["json"], label_visibility="collapsed")

if uploaded_json is not None:
    if st.button("🔄 Restore Sekarang", type="primary"):
        try:
            json_content = uploaded_json.read().decode("utf-8")
            db.restore_data_user(st.session_state["user_id"], json_content)
            st.success("✅ Data berhasil di-restore!")
        except Exception as e:
            st.error(f"❌ Terjadi kesalahan saat restore: {e}")