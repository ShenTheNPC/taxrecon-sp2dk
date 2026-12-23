import hashlib
import streamlit as st
from supabase import create_client, Client
import json
import time 

def baca_daftar_file(teks_db):
    if not teks_db:
        return []
    try:
        return json.loads(teks_db)
    except json.JSONDecodeError:
        return [teks_db]  # Data tunggal lama otomatis diubah menjadi list

BUCKET_NAME = "doksli-sp2dk"


def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()


@st.cache_resource
def get_supabase() -> Client:
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def init_db():
    # Tabel sudah dibuat langsung di PostgreSQL Supabase,
    # fungsi ini dipertahankan agar panggilan db.init_db() di app.py tidak error.
    pass


def cek_duplikat(no_sp2dk):
    res = (
        get_supabase()
        .table("sp2dk")
        .select("id")
        .eq("no_sp2dk", no_sp2dk)
        .execute()
    )
    return len(res.data) > 0


def simpan_sp2dk(user_id, data):
    payload = {
        "user_id": user_id,
        "no_sp2dk": data["no_sp2dk"],
        "tgl_terbit": str(data["tgl_terbit"]),
        "tgl_diterima": str(data["tgl_diterima"]),
        "tgl_jatuh_tempo": str(data["tgl_jatuh_tempo"]),
        "jenis_pajak": data["jenis_pajak"],
        "kpp_penerbit": data["kpp_penerbit"],
        "persentase_kelengkapan": data["persentase_kelengkapan"],
        "status_berkas": data["status_berkas"],
        "tahap_proses": data["tahap_proses"],
        "hasil_diskusi": data["hasil_diskusi"],
        "folder_klien": data["folder_klien"],
        "catatan_pembahasan": data.get("catatan_pembahasan", ""),
        "nama_klien": data.get("nama_klien", ""),
        "tahun_pajak": data.get("tahun_pajak", ""),
    }
    get_supabase().table("sp2dk").insert(payload).execute()


def timpa_sp2dk(data):
    payload = {
        "tgl_terbit": str(data["tgl_terbit"]),
        "tgl_diterima": str(data["tgl_diterima"]),
        "tgl_jatuh_tempo": str(data["tgl_jatuh_tempo"]),
        "jenis_pajak": data["jenis_pajak"],
        "kpp_penerbit": data["kpp_penerbit"],
        "persentase_kelengkapan": data["persentase_kelengkapan"],
        "status_berkas": data["status_berkas"],
        "tahap_proses": data["tahap_proses"],
        "hasil_diskusi": data["hasil_diskusi"],
        "folder_klien": data["folder_klien"],
        "catatan_pembahasan": data.get("catatan_pembahasan", ""),
        "nama_klien": data.get("nama_klien", ""),
    }
    get_supabase().table("sp2dk").update(payload).eq("no_sp2dk", data["no_sp2dk"]).execute()


def ambil_semua_sp2dk(user_id):
    res = (
        get_supabase()
        .table("sp2dk")
        .select("*")
        .eq("user_id", user_id)
        .order("tgl_jatuh_tempo", desc=False)
        .execute()
    )
    return res.data


def ambil_detail_sp2dk(no_sp2dk):
    res = (
        get_supabase()
        .table("sp2dk")
        .select("*")
        .eq("no_sp2dk", no_sp2dk)
        .execute()
    )
    return res.data[0] if res.data else None


def update_progres_sp2dk(no_sp2dk, hasil_diskusi, catatan_pembahasan):
    (
        get_supabase()
        .table("sp2dk")
        .update({
            "hasil_diskusi": hasil_diskusi,
            "catatan_pembahasan": catatan_pembahasan,
        })
        .eq("no_sp2dk", no_sp2dk)
        .execute()
    )


def hapus_sp2dk(no_sp2dk):
    supabase = get_supabase()
    # 1. Hapus dulu file fisik di Private Bucket agar tidak menumpuk
    hist = (
        supabase.table("histori_diskusi")
        .select("file_path")
        .eq("no_sp2dk", no_sp2dk)
        .execute()
    )
    paths = [row["file_path"] for row in hist.data if row.get("file_path")]
    if paths:
        supabase.storage.from_(BUCKET_NAME).remove(paths)

    # 2. Hapus data SP2DK (baris histori_diskusi otomatis terhapus via ON DELETE CASCADE)
    supabase.table("sp2dk").delete().eq("no_sp2dk", no_sp2dk).execute()


def tandai_selesai(no_sp2dk):
    (
        get_supabase()
        .table("sp2dk")
        .update({
            "status_berkas": "Selesai",
            "hasil_diskusi": "Selesai / SP2DK Ditutup",
        })
        .eq("no_sp2dk", no_sp2dk)
        .execute()
    )


def tambah_histori_diskusi(
    no_sp2dk, tanggal_diskusi, catatan, tindak_lanjut, daftar_nama=None, daftar_bytes=None, user_id="umum"
):
    supabase = get_supabase()
    daftar_path = [] 

    if daftar_nama and daftar_bytes:
        for nama_file, file_bytes in zip(daftar_nama, daftar_bytes):
            timestamp = int(time.time())
            file_path = f"{no_sp2dk}/{timestamp}_{nama_file}"
            supabase.storage.from_(BUCKET_NAME).upload(file_path, file_bytes)
            daftar_path.append(file_path)

    nama_file = json.dumps(daftar_nama) if daftar_nama else None
    file_path = json.dumps(daftar_path) if daftar_path else None

    supabase.table("histori_diskusi").insert({
        "no_sp2dk": no_sp2dk,
        "tanggal_diskusi": str(tanggal_diskusi),
        "catatan": catatan,
        "tindak_lanjut": tindak_lanjut,
        "nama_file": nama_file,
        "file_path": file_path,
    }).execute()


def ambil_histori_diskusi(no_sp2dk):
    res = (
        get_supabase()
        .table("histori_diskusi")
        .select("*")
        .eq("no_sp2dk", no_sp2dk)
        .order("tanggal_diskusi", desc=True)
        .order("id", desc=True)
        .execute()
    )
    return res.data


def unduh_file_histori(file_path):
    return get_supabase().storage.from_(BUCKET_NAME).download(file_path)


def register_user(username, password):
    supabase = get_supabase()
    cek = supabase.table("users").select("id").eq("username", username).execute()
    if cek.data:
        return False
    supabase.table("users").insert({
        "username": username,
        "password_hash": hash_password(password),
    }).execute()
    return True


def login_user(username, password):
    res = (
        get_supabase()
        .table("users")
        .select("id, username")
        .eq("username", username)
        .eq("password_hash", hash_password(password))
        .execute()
    )
    if res.data:
        return (res.data[0]["id"], res.data[0]["username"])
    return None

def update_sp2dk(no_sp2dk, user_id, data_baru):
    return (
        get_supabase()
        .table("sp2dk")
        .update(data_baru)
        .eq("no_sp2dk", no_sp2dk)
        .eq("user_id", user_id)
        .execute()
    )

def ekspor_data_user(user_id):
    res_sp2dk = get_supabase().table("sp2dk").select("*").eq("user_id", user_id).execute()
    data_sp2dk = res_sp2dk.data or []
    
    list_no_sp2dk = [item["no_sp2dk"] for item in data_sp2dk if "no_sp2dk" in item]
    
    data_histori = []
    if list_no_sp2dk:
        res_histori = get_supabase().table("histori_diskusi").select("*").in_("no_sp2dk", list_no_sp2dk).execute()
        data_histori = res_histori.data or []
        
    backup_dict = {
        "sp2dk": data_sp2dk,
        "histori_diskusi": data_histori
    }
    
    return json.dumps(backup_dict, indent=2, default=str)

def restore_data_user(user_id, json_string):
    data = json.loads(json_string)
    data_sp2dk = data.get("sp2dk", [])
    data_histori = data.get("histori_diskusi", [])
    
    for item in data_sp2dk:
        item["user_id"] = user_id
        
    if data_sp2dk:
        get_supabase().table("sp2dk").upsert(data_sp2dk).execute()
        
    if data_histori:
        get_supabase().table("histori_diskusi").upsert(data_histori).execute()
        
    return True