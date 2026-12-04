import streamlit as st
import libsql_client
import hashlib

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def get_connection():
    url = st.secrets["TURSO_DATABASE_URL"].replace("libsql://", "https://")
    auth_token = st.secrets["TURSO_AUTH_TOKEN"]
    return libsql_client.create_client_sync(url=url, auth_token=auth_token)

def _rows_to_dicts(rs):
    if not rs.rows:
        return []
    return [dict(zip(rs.columns, row)) for row in rs.rows]

def init_db():
    client = get_connection()
    
    client.execute("""
        CREATE TABLE IF NOT EXISTS sp2dk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            no_sp2dk TEXT UNIQUE,
            tgl_terbit TEXT,
            tgl_diterima TEXT,
            tgl_jatuh_tempo TEXT,
            jenis_pajak TEXT,
            kpp_penerbit TEXT,
            persentase_kelengkapan INTEGER,
            status_berkas TEXT,
            tahap_proses TEXT,
            hasil_diskusi TEXT,
            folder_klien TEXT,
            catatan_pembahasan TEXT DEFAULT '',
            nama_klien TEXT DEFAULT '',
            user_id INTEGER
        )
    """)

    client.execute("""
        CREATE TABLE IF NOT EXISTS histori_diskusi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            no_sp2dk TEXT,
            tanggal_diskusi TEXT,
            catatan TEXT,
            tindak_lanjut TEXT,
            nama_file TEXT,
            file_data BLOB
        )
    """)

    client.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    kolom_tambahan = [
        "ALTER TABLE sp2dk ADD COLUMN catatan_pembahasan TEXT DEFAULT ''",
        "ALTER TABLE sp2dk ADD COLUMN nama_klien TEXT DEFAULT ''",
        "ALTER TABLE sp2dk ADD COLUMN user_id INTEGER",
        "ALTER TABLE histori_diskusi ADD COLUMN nama_file TEXT",
        "ALTER TABLE histori_diskusi ADD COLUMN file_data BLOB"
    ]
    for sql in kolom_tambahan:
        try:
            client.execute(sql)
        except Exception:
            pass

    client.close()

def cek_duplikat(no_sp2dk):
    client = get_connection()
    rs = client.execute("SELECT id FROM sp2dk WHERE no_sp2dk = ?", [no_sp2dk])
    client.close()
    return len(rs.rows) > 0

def simpan_sp2dk(user_id, data):
    client = get_connection()
    client.execute("""
        INSERT INTO sp2dk (
            user_id, no_sp2dk, tgl_terbit, tgl_diterima, tgl_jatuh_tempo, 
            jenis_pajak, kpp_penerbit, persentase_kelengkapan, status_berkas, 
            tahap_proses, hasil_diskusi, folder_klien, catatan_pembahasan, nama_klien
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [
        user_id, data["no_sp2dk"], str(data["tgl_terbit"]), str(data["tgl_diterima"]), 
        str(data["tgl_jatuh_tempo"]), data["jenis_pajak"], data["kpp_penerbit"], 
        data["persentase_kelengkapan"], data["status_berkas"], data["tahap_proses"], 
        data["hasil_diskusi"], data["folder_klien"], data["catatan_pembahasan"], data["nama_klien"]
    ])
    client.close()

def timpa_sp2dk(data):
    client = get_connection()
    client.execute("""
        UPDATE sp2dk SET
            tgl_terbit = ?, tgl_diterima = ?, tgl_jatuh_tempo = ?,
            jenis_pajak = ?, kpp_penerbit = ?,
            persentase_kelengkapan = ?, status_berkas = ?,
            tahap_proses = ?, hasil_diskusi = ?, folder_klien = ?, 
            catatan_pembahasan = ?, nama_klien = ?
        WHERE no_sp2dk = ?
    """, [
        str(data["tgl_terbit"]), str(data["tgl_diterima"]), str(data["tgl_jatuh_tempo"]),
        data["jenis_pajak"], data["kpp_penerbit"],
        data["persentase_kelengkapan"], data["status_berkas"], data["tahap_proses"],
        data["hasil_diskusi"], data["folder_klien"], 
        data.get("catatan_pembahasan", ""), data.get("nama_klien", ""), 
        data["no_sp2dk"]
    ])
    client.close()

def ambil_semua_sp2dk(user_id):
    client = get_connection()
    rs = client.execute("SELECT * FROM sp2dk WHERE user_id = ? ORDER BY tgl_jatuh_tempo ASC", [user_id])
    rows = _rows_to_dicts(rs)
    client.close()
    return rows

def ambil_detail_sp2dk(no_sp2dk):
    client = get_connection()
    rs = client.execute("SELECT * FROM sp2dk WHERE no_sp2dk = ?", [no_sp2dk])
    rows = _rows_to_dicts(rs)
    client.close()
    return rows[0] if rows else None

def update_progres_sp2dk(no_sp2dk, hasil_diskusi, catatan_pembahasan):
    client = get_connection()
    client.execute("""
        UPDATE sp2dk 
        SET hasil_diskusi = ?, catatan_pembahasan = ?
        WHERE no_sp2dk = ?
    """, [hasil_diskusi, catatan_pembahasan, no_sp2dk])
    client.close()

def hapus_sp2dk(no_sp2dk):
    client = get_connection()
    client.execute("DELETE FROM sp2dk WHERE no_sp2dk = ?", [no_sp2dk])
    client.close()

def tandai_selesai(no_sp2dk):
    client = get_connection()
    client.execute("""
        UPDATE sp2dk 
        SET status_berkas = 'Selesai', hasil_diskusi = 'Selesai / SP2DK Ditutup'
        WHERE no_sp2dk = ?
    """, [no_sp2dk])
    client.close()

def tambah_histori_diskusi(no_sp2dk, tanggal_diskusi, catatan_diskusi, tindak_lanjut, nama_file, file_data):
    client = get_connection()
    try:
        client.execute("""
                INSERT INTO histori_diskusi (no_sp2dk, tanggal_diskusi, catatan_diskusi, tindak_lanjut, nama_file, file_data)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [no_sp2dk, str(tanggal_diskusi), catatan_diskusi, tindak_lanjut, nama_file, file_data])
    except Exception as e:
        print(f"Error occurred while adding discussion history: {e}")
    finally:
        client.close()

def ambil_histori_diskusi(no_sp2dk):
    client = get_connection()
    rs = client.execute("""
        SELECT * FROM histori_diskusi 
        WHERE no_sp2dk = ? 
        ORDER BY tanggal_diskusi DESC, id DESC
    """, [no_sp2dk])
    rows = _rows_to_dicts(rs)
    client.close()
    return rows

def register_user(username, password):
    client = get_connection()
    try:
        client.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", [username, hash_password(password)])
        return True
    except Exception:
        return False
    finally:
        client.close()

def login_user(username, password):
    client = get_connection()
    rs = client.execute("SELECT id, username FROM users WHERE username = ? AND password_hash = ?", [username, hash_password(password)])
    client.close()
    return tuple(rs.rows[0]) if rs.rows else None