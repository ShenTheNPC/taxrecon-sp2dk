import streamlit as st
import datetime
import os
import shutil
import database as db  
from ui_style import terapkan_desain_web, tampilkan_header_web


db.init_db()

if not st.session_state.get("user_id"):
    st.warning("🔒 Silakan login terlebih dahulu melalui halaman utama.")
    st.stop()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

st.set_page_config(page_title="Input & Checklist SP2DK", page_icon="📝", layout="wide")
terapkan_desain_web()
tampilkan_header_web("📝 Input & Checklist Kelengkapan SP2DK", "Isi data dan unggah dokumen untuk SP2DK")

col1, col2 = st.columns(2)
with col1:
    no_sp2dk = st.text_input("Nomor SP2DK *", placeholder="Masukkan Nomor SP2DK (Contoh: 123/SP2DK/2024)")
    nama_klien = st.text_input("Nama Klien", placeholder="Nama Wajib Pajak/Klien")
    tgl_terbit = st.date_input("Tanggal Terbit SP2DK", datetime.date.today())
    tgl_diterima = st.date_input("Tanggal Diterima Wajib Pajak", datetime.date.today())

with col2:
    jenis_pajak = st.multiselect("Jenis Pajak", ["PPh Badan", "PPh Orang Pribadi", "PPN", "PPh Pasal 21", "PPh Pasal 23", "PPh Pasal 25", "PPh Pasal 4(2)", "Lainnya"])
    potensi_pajak = st.number_input("Nilai Potensi Pajak (Rp)", min_value=0, step=1000000)
    kpp_penerbit = st.text_input("KPP Penerbit", placeholder="Contoh: KPP Pratama Jakarta Setiabudi")

st.divider()
st.subheader("📂 Upload Dokumen Wajib")

c1, c2 = st.columns(2)
with c1:
    f_tanggapan = st.file_uploader("1. Surat Tanggapan SP2DK (PDF)", type=["pdf"])

with c2:
    f_kuasa = st.file_uploader("4. Surat Kuasa Khusus (PDF)", type=["pdf"])

uploaded_files = {
    "tanggapan": f_tanggapan,
    "kuasa": f_kuasa
}


jumlah_terupload = sum(1 for f in uploaded_files.values() if f is not None)
persentase = int((jumlah_terupload / 2) * 100)
status_berkas = "Lengkap" if persentase == 100 else "Belum Lengkap"
st.progress(persentase / 100, text=f"Kelengkapan Berkas: {persentase}% ({status_berkas})")


if st.button("💾 Simpan Data SP2DK", type="primary"):
    if not no_sp2dk.strip():
        st.error("⚠️ Nomor SP2DK wajib diisi!")
    else:
        folder_klien_name = no_sp2dk.strip().replace("/", "_").replace("\\", "_")
        klien_dir = os.path.join(UPLOAD_DIR, folder_klien_name)

        jenis_pajak_str = ", ".join(jenis_pajak)
        record_sp2dk = {
            "no_sp2dk": no_sp2dk.strip(),
            "tgl_terbit": tgl_terbit,
            "tgl_diterima": tgl_diterima,
            "tgl_jatuh_tempo": tgl_diterima + datetime.timedelta(days=97),
            "jenis_pajak": jenis_pajak_str,
            "potensi_pajak": potensi_pajak,
            "kpp_penerbit": kpp_penerbit,
            "persentase_kelengkapan": persentase,
            "status_berkas": status_berkas,
            "tahap_proses": "Tanggapan Disiapkan",
            "hasil_diskusi": "Belum Pembahasan",
            "folder_klien": klien_dir,
            "catatan_pembahasan": "",
            "nama_klien": nama_klien.strip()
        }

        # Cek apakah Nomor SP2DK sudah ada di SQLite
        if db.cek_duplikat(no_sp2dk.strip()):
            # Simpan file baru ke folder sementara (temp_)
            temp_dir = os.path.join(UPLOAD_DIR, f"temp_{folder_klien_name}")
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            os.makedirs(temp_dir)

            for file_obj in uploaded_files.values():
                if file_obj is not None:
                    with open(os.path.join(temp_dir, file_obj.name), "wb") as f:
                        f.write(file_obj.getbuffer())

            # Titipkan data pending di session_state
            st.session_state["pending_overwrite"] = {
                "record": record_sp2dk,
                "temp_dir": temp_dir,
                "target_dir": klien_dir
            }
        else:
            # Data baru: langsung simpan file & insert ke SQLite
            os.makedirs(klien_dir, exist_ok=True)
            for file_obj in uploaded_files.values():
                if file_obj is not None:
                    with open(os.path.join(klien_dir, file_obj.name), "wb") as f:
                        f.write(file_obj.getbuffer())
            
            db.simpan_sp2dk(st.session_state["user_id"], record_sp2dk)
            st.success(f"✅ Data `{no_sp2dk}` berhasil disimpan permanen ke database!")


if "pending_overwrite" in st.session_state:
    pending = st.session_state["pending_overwrite"]
    st.warning(f"⚠️ Nomor SP2DK **{pending['record']['no_sp2dk']}** sudah terdaftar! Apakah Anda ingin menimpa data dan berkas lama dengan yang baru?")
    
    col_ya, col_batal = st.columns([1, 4])
    with col_ya:
        if st.button("✅ Ya, Timpa Data Lama", type="primary"):
            if os.path.exists(pending["target_dir"]):
                shutil.rmtree(pending["target_dir"])
            os.rename(pending["temp_dir"], pending["target_dir"])
            
            db.timpa_sp2dk(pending["record"])
            del st.session_state["pending_overwrite"]
            st.rerun() 
    with col_batal:
        if st.button("❌ Batal"):
            if os.path.exists(pending["temp_dir"]):
                shutil.rmtree(pending["temp_dir"])
            del st.session_state["pending_overwrite"]
            st.rerun()
