import sqlite3
import hashlib

DB_NAME = "sp2dk_tracker.db"

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def get_connection():
    # check_same_thread=False wajib agar aman diakses antar-halaman Streamlit
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS sp2dk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            no_sp2dk TEXT UNIQUE,
            tgl_terbit TEXT,
            tgl_diterima TEXT,
            tgl_jatuh_tempo TEXT,
            jenis_pajak TEXT,
            potensi_pajak INTEGER,
            kpp_penerbit TEXT,
            persentase_kelengkapan INTEGER,
            status_berkas TEXT,
            tahap_proses TEXT,
            hasil_diskusi TEXT,
            folder_klien TEXT
        )
    """)

    try:
        c.execute("ALTER TABLE sp2dk ADD COLUMN catatan_pembahasan TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass

    try:
        c.execute("ALTER TABLE sp2dk ADD COLUMN nama_klien TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass  

    try:
        c.execute("""
                    CREATE TABLE IF NOT EXISTS histori_diskusi (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        no_sp2dk TEXT,
                        tanggal_diskusi TEXT,
                        catatan TEXT,
                        tindak_lanjut TEXT
                    )
                    """)
        c.execute("ALTER TABLE histori_diskusi ADD COLUMN nama_file TEXT")
        c.execute("ALTER TABLE histori_diskusi ADD COLUMN file_data BLOB")
    except sqlite3.OperationalError:
        pass

        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
        )
        """)
    try:
        c.execute("ALTER TABLE sp2dk ADD COLUMN user_id INTEGER")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


def cek_duplikat(no_sp2dk):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM sp2dk WHERE no_sp2dk = ?", (no_sp2dk,))
    data = c.fetchone()
    conn.close()
    return data is not None

def simpan_sp2dk(user_id, data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO sp2dk (
            user_id, no_sp2dk, tgl_terbit, tgl_diterima, tgl_jatuh_tempo, jenis_pajak, potensi_pajak, kpp_penerbit, persentase_kelengkapan, status_berkas, tahap_proses, hasil_diskusi, folder_klien, catatan_pembahasan, nama_klien
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        user_id, data["no_sp2dk"], str(data["tgl_terbit"]), str(data["tgl_diterima"]), str(data["tgl_jatuh_tempo"]), data["jenis_pajak"], data["potensi_pajak"], data["kpp_penerbit"], data["persentase_kelengkapan"], data["status_berkas"], data["tahap_proses"], data["hasil_diskusi"], data["folder_klien"], data["catatan_pembahasan"], data["nama_klien"]
    ))
    conn.commit()
    conn.close()

def timpa_sp2dk(data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE sp2dk SET
            tgl_terbit = ?, tgl_diterima = ?, tgl_jatuh_tempo = ?,
            jenis_pajak = ?, potensi_pajak = ?, kpp_penerbit = ?,
            persentase_kelengkapan = ?, status_berkas = ?,
            tahap_proses = ?, hasil_diskusi = ?, folder_klien = ?, catatan_pembahasan = ?, nama_klien = ?
        WHERE no_sp2dk = ?
    """, (
        str(data["tgl_terbit"]), str(data["tgl_diterima"]), str(data["tgl_jatuh_tempo"]),
        data["jenis_pajak"], data["potensi_pajak"], data["kpp_penerbit"],
        data["persentase_kelengkapan"], data["status_berkas"], data["tahap_proses"],
        data["hasil_diskusi"], data["folder_klien"], data["no_sp2dk"]
    ))
    conn.commit()
    conn.close()

def ambil_semua_sp2dk(user_id):
    conn = get_connection()
    conn.row_factory = sqlite3.Row  
    c = conn.cursor()
    c.execute("SELECT * FROM sp2dk WHERE user_id = ? ORDER BY tgl_jatuh_tempo ASC", (user_id,))
    rows = [dict(row) for row in c.fetchall()]
    conn.close()
    return rows

def ambil_detail_sp2dk(no_sp2dk):
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM sp2dk WHERE no_sp2dk = ?", (no_sp2dk,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def update_progres_sp2dk(no_sp2dk, hasil_diskusi, catatan_pembahasan):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE sp2dk 
        SET hasil_diskusi = ?, catatan_pembahasan = ?
        WHERE no_sp2dk = ?
    """, (hasil_diskusi, catatan_pembahasan, no_sp2dk))
    conn.commit()
    conn.close()

def hapus_sp2dk(no_sp2dk):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM sp2dk WHERE no_sp2dk = ?", (no_sp2dk,))
    conn.commit()
    conn.close()

def tandai_selesai(no_sp2dk):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        UPDATE sp2dk 
        SET status_berkas = 'Selesai', hasil_diskusi = 'Selesai / SP2DK Ditutup'
        WHERE no_sp2dk = ?
    """, (no_sp2dk,))
    conn.commit()
    conn.close()

def tambah_histori_diskusi(no_sp2dk, tanggal_diskusi, catatan, tindak_lanjut, nama_file, file_data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO histori_diskusi (no_sp2dk, tanggal_diskusi, catatan, tindak_lanjut, nama_file, file_data)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (no_sp2dk, tanggal_diskusi, catatan, tindak_lanjut, nama_file, file_data))
    conn.commit()
    conn.close()

def ambil_histori_diskusi(no_sp2dk):
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM histori_diskusi 
        WHERE no_sp2dk = ? 
        ORDER BY tanggal_diskusi DESC, id DESC
    """, (no_sp2dk,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def register_user(username, password):
    conn = sqlite3.connect("sp2dk_tracker.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hash_password(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Username sudah terpakai
    finally:
        conn.close()

def login_user(username, password):
    conn = sqlite3.connect("sp2dk_tracker.db")
    c = conn.cursor()
    c.execute("SELECT id, username FROM users WHERE username = ? AND password_hash = ?", (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user  # Mengembalikan (id, username) jika cocok