import streamlit as st
import os
import shutil
import database as db
from ui_style import terapkan_desain_web, tampilkan_header_web
import json

db.init_db()

if not st.session_state.get("user_id"):
    st.warning("🔒 Silakan login terlebih dahulu melalui halaman utama.")
    st.stop()

st.set_page_config(page_title="Detail & Progres SP2DK", page_icon="🔍", layout="wide")
terapkan_desain_web()
tampilkan_header_web("🔍 Detail & Progres SP2DK", "Detail informasi SP2DK dan progres pembahasan")

# Pengaman: Pastikan ada SP2DK yang dipilih dari Page 2
no_sp2dk = st.session_state.get("selected_sp2dk")

if not no_sp2dk:
    st.warning("⚠️ Belum ada data SP2DK yang dipilih. Silakan pilih klien dari halaman Timeline Tracking.")
    if st.button("⬅️ Ke Timeline Tracking"):
        st.switch_page("pages/timeline_tracking.py")
    st.stop()

# Ambil detail data dari SQLite
data = db.ambil_detail_sp2dk(no_sp2dk)

if not data:
    st.error("Data SP2DK tidak ditemukan di database.")
    st.stop()

# Header & Tombol Kembali
col_head, col_back = st.columns([5, 1])
with col_head:
    nama = data.get("nama_klien") or "Klien Tanpa Nama"
    st.title(f"🔍 Detail Kasus: {data['no_sp2dk']} — {nama}")
    st.markdown(f"**Nomor SP2DK:** {data['no_sp2dk']} | **KPP Penerbit:** {data['kpp_penerbit']} | **Jenis Pajak:** {data['jenis_pajak']}")
with col_back:
    if st.button("⬅️ Kembali", use_container_width=True):
        st.switch_page("pages/timeline_tracking.py")

st.divider()

# 1. Informasi Detail SP2DK & 2. Daftar 4 Berkas
col_info, col_berkas = st.columns(2)

with col_info:
    st.subheader("📋 Informasi Surat")
    st.write(f"**KPP Penerbit:** {data['kpp_penerbit']}")
    st.write(f"**Jenis Pajak:** {data['jenis_pajak']}")
    st.write(f"**Tanggal Terbit:** {data['tgl_terbit']}")
    st.write(f"**Tanggal Diterima:** {data['tgl_diterima']}")
    st.write(f"**Jatuh Tempo:** {data['tgl_jatuh_tempo']}")
    st.write(f"**Kelengkapan:** {data['persentase_kelengkapan']}% ({data['status_berkas']})")

with col_berkas:
    st.subheader("📂 Berkas Terupload")
    folder = data["folder_klien"]
    if folder and os.path.exists(folder):
        files = os.listdir(folder)
        if files:
            for nama_file in files:
                file_path = os.path.join(folder, nama_file)
                with open(file_path, "rb") as f:
                    st.download_button(
                        label=f"⬇️ Unduh {nama_file}",
                        data=f.read(),
                        file_name=nama_file,
                        key=f"dl_{nama_file}"
                    )
        else:
            st.info("Folder kosong.")
    else:
        st.error("Folder berkas tidak ditemukan.")

st.divider()

st.subheader("Histori Diskusi & Catatan Pembahasan dengan AR")

# Form tambah catatan baru
with st.form("form_histori_ar", clear_on_submit=True):
    col_tgl, col_next = st.columns([1, 2])
    with col_tgl:
        tanggal_diskusi = st.date_input("Tanggal Diskusi")
    with col_next:
        tindak_lanjut = st.text_input("Tindak Lanjut / Next Action", placeholder="Contoh: Kirim rekap PPN Masa Jan-Mar sebelum Jumat")
    
    catatan_diskusi = st.text_area("Hasil Diskusi", placeholder="Tuliskan poin-poin pembahasan dengan AR...")
    dokumen = st.file_uploader("Lampiran Dokumen (Opsional)", type=["pdf", "docx", "xlsx", "jpg", "png"], accept_multiple_files=True, label_visibility="collapsed")
    
    if st.form_submit_button("💾 Simpan Catatan Diskusi"):
        if catatan_diskusi.strip():
            daftar_nama = []
            daftar_bytes = []

            if dokumen:
                for doc in dokumen:
                    daftar_nama.append(doc.name)
                    daftar_bytes.append(doc.read())

            db.tambah_histori_diskusi(
            no_sp2dk, tanggal_diskusi, catatan_diskusi, tindak_lanjut,
            daftar_nama, daftar_bytes, user_id=st.session_state.get("user_id", "umum")
            )
        else:
            st.warning("Hasil diskusi gagal disimpan.")


riwayat = db.ambil_histori_diskusi(no_sp2dk)
if riwayat:
    for item in riwayat:
        with st.container(border=True):
            st.markdown(f"**🗓️ {item['tanggal_diskusi']}**")
            st.write(item['catatan'])
            if item['tindak_lanjut']:
                st.info(f"**Next Action:** {item['tindak_lanjut']}")
        if item.get("file_path") and item.get("nama_file"):
            try:
                list_nama = json.loads(item["nama_file"])
                list_path = json.loads(item["file_path"])
            except json.JSONDecodeError:
                list_nama = [item["nama_file"]]
                list_path = [item["file_path"]]
            for idx, (nama_file, file_path) in enumerate(zip(list_nama, list_path)):
                try:
                    file_bytes = db.unduh_file_histori(file_path)
                    if nama_file.lower().endswith((".png", ".jpg", ".jpeg")):
                        st.image(file_bytes, caption=f"📷 {nama_file}", width=350)
                    else:
                        st.download_button(
                            label=f"📄 Unduh Dokumen ({nama_file})",
                            data=file_bytes,
                            file_name=nama_file,
                            key=f"dl_hist_{item['id']}_{idx}"
                        )
                except Exception:
                    st.warning(f"⚠️ File tidak ditemukan di server: {nama_file}")
else:
    st.caption("Belum ada catatan diskusi untuk berkas SP2DK ini.")

# 3. Pembaruan Status & 4. Catatan Ringkasan Pembahasan
st.subheader("📝 Progres & Hasil Pembahasan dengan AR")

opsi_diskusi = ["Belum Pembahasan", "Dalam Proses Klarifikasi", "Sepakat", "Tidak Sepakat (Lanjut Pemeriksaan)", "Selesai / SP2DK Ditutup"]
index_default = opsi_diskusi.index(data["hasil_diskusi"]) if data["hasil_diskusi"] in opsi_diskusi else 0

status_baru = st.selectbox("Status Hasil Diskusi", opsi_diskusi, index=index_default)
catatan_baru = st.text_area(
    "Catatan Ringkasan Pembahasan",
    value=data.get("catatan_pembahasan", ""),
    height=150,
    placeholder="Tuliskan poin-poin hasil pembahasan bersama Account Representative (AR)..."
)

# 5. Tombol Simpan & Hapus Permanen
col_simpan, col_spacer, col_hapus = st.columns([2, 3, 2])

with col_simpan:
    if st.button("💾 Simpan Perubahan", type="primary", use_container_width=True):
        db.update_progres_sp2dk(no_sp2dk, status_baru, catatan_baru)
        st.success("✅ Status dan catatan pembahasan berhasil diperbarui!")

with col_hapus:
    konfirmasi_hapus = st.checkbox("Konfirmasi hapus permanen")
    if st.button("🗑️ Hapus Data SP2DK", disabled=not konfirmasi_hapus, use_container_width=True):
        # Hapus folder fisik beserta isinya
        if folder and os.path.exists(folder):
            shutil.rmtree(folder)
        # Hapus baris data di SQLite
        db.hapus_sp2dk(no_sp2dk)
        del st.session_state["selected_sp2dk"]
        st.switch_page("pages/timeline_tracking.py")