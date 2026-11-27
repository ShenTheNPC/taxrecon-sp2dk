import streamlit as st
import datetime
import os
import database as db 
from database import ambil_semua_sp2dk
from ui_style import terapkan_desain_web, tampilkan_header_web

db.init_db()

if not st.session_state.get("user_id"):
    st.warning("🔒 Silakan login terlebih dahulu melalui halaman utama.")
    st.stop()

st.set_page_config(page_title="Timeline Tracking SP2DK", page_icon="⏳", layout="wide")
terapkan_desain_web()
tampilkan_header_web("⏳ Monitoring & Timeline SP2DK", "Lacak dan kelola timeline kasus SP2DK")

daftar_sp2dk = db.ambil_semua_sp2dk(st.session_state["user_id"])
cari_klien = st.text_input("🔍 Cari Nomor SP2DK atau Nama Klien", placeholder="Masukkan nomor SP2DK atau nama klien")

if cari_klien:
    daftar_sp2dk = [row for row in daftar_sp2dk if cari_klien.lower() in row["no_sp2dk"].lower() or cari_klien.lower() in row["nama_klien"].lower()]

kasus_aktif = []
kasus_selesai = []

for row in daftar_sp2dk:
    status_kasus = str(row.get("status_berkas") or row.get("status_sp2dk") or row.get("status") or "")
    if "Selesai" in status_kasus:
        kasus_selesai.append(row)
    else:
        kasus_aktif.append(row)


 # --- 1. KARTU RINGKASAN (METRICS) ---
total_kasus = len(daftar_sp2dk)
total_selesai = len(kasus_selesai)
# Hitung yang sisa harinya <= 3 dari kasus_aktif
total_mendesak = sum(1 for r in kasus_aktif if r.get("sisa_hari", 99) <= 3)

col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("📁 Total Kasus SP2DK", f"{total_kasus} Berkas")
col_m2.metric("🚨 Mendesak (≤ 3 Hari)", f"{total_mendesak} Kasus")
col_m3.metric("✅ Kasus Selesai", f"{total_selesai} Kasus")

st.divider()

 # --- 2. PEMISAHAN TAB ---
# 1. Buat satu fungsi khusus untuk menggambar daftar kartu
def tampilkan_daftar_kartu(daftar_data):
    if not daftar_data:
        st.info("Belum ada data kasus pada kategori ini.")
        return

    for row in daftar_data:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 2, 2])

            with col1:
                nama = row.get("nama_klien") or "Klien Tanpa Nama"
                st.subheader(f"🏢 {nama}")
                st.caption(f"No. SP2DK: **{row['no_sp2dk']}** | KPP: {row['kpp_penerbit']}")
                st.write(f"Jenis Pajak: **{row['jenis_pajak']}** — Potensi: Rp {row['potensi_pajak']:,.0f}")

            with col2:
               tgl_jatuh_tempo = row.get("tgl_jatuh_tempo")
            if tgl_jatuh_tempo:
                    tgl_jatuh_tempo_dt = datetime.datetime.strptime(tgl_jatuh_tempo, "%Y-%m-%d").date()
                    sisa_hari = (tgl_jatuh_tempo_dt - datetime.date.today()).days
                    st.write(f"📅 Jatuh Tempo: **{tgl_jatuh_tempo_dt.strftime('%Y/%m/%d')}**")
                    st.write(f"⏳ Sisa Hari: **{sisa_hari} hari**")
            status_teks = row.get("status_sp2dk") or row.get("status_berkas") or "Dalam Proses"
            st.write(f"**Status:** {status_teks}")
            if "Selesai" not in str(status_teks):
                if sisa_hari < 0:
                    st.error(f"⏰ Terlambat: {-sisa_hari} hari")
                elif sisa_hari <= 3:
                    st.warning(f"Sisa waktu: {sisa_hari} hari")
                else:
                    st.success(f"Sisa waktu: {sisa_hari} hari")

            with col3:
                st.write(f"💬 **Hasil Diskusi:** {row['hasil_diskusi']}")
                
                # Panel Detail untuk mengecek file di dalam folder klien
                with st.expander("📂 Lihat Berkas Terupload"):
                    folder = row["folder_klien"]
                    if folder and os.path.exists(folder):
                        daftar_file = os.listdir(folder)
                        if daftar_file:
                            for nama_file in daftar_file:
                                st.write(f"📄 `{nama_file}`")
                        else:
                            st.warning("Folder ditemukan, tetapi belum ada file di dalamnya.")
                    else:
                        st.error("Folder berkas tidak ditemukan di penyimpanan lokal.")

            if st.button("🔍 Buka Detail & Progres", key=f"detail_{row['no_sp2dk']}"):
                st.session_state["selected_sp2dk"] = row["no_sp2dk"]
                st.switch_page("pages/client_detail.py")
            if "Selesai" not in str(row.get("status_berkas", "")):
                if st.button("✅ Tandai Selesai", key=f"done_{row['id']}", use_container_width=True):
                    db.tandai_selesai(row["no_sp2dk"])  # Fungsi update status di database.py
                    st.rerun()
            pass

tab_aktif, tab_selesai = st.tabs([
f"⏳ Kasus Aktif ({len(kasus_aktif)})", 
f"✅ Arsip Selesai ({len(kasus_selesai)})"
])
with tab_aktif:
    tampilkan_daftar_kartu(kasus_aktif)

with tab_selesai:
    tampilkan_daftar_kartu(kasus_selesai)