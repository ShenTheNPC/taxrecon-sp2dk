# PRD TaxRecon: Sistem Informasi Timeline Berkas SP2DK

Draf v1.0 · 22 Desember 2026 · Disusun dari pembacaan kode prototipe (Beta v0.1)

## 1. Ringkasan

TaxRecon adalah aplikasi web untuk mencatat Surat Permintaan Penjelasan atas Data dan/atau Keterangan (SP2DK), memantau jatuh temponya, menyimpan berkas tanggapan, dan mendokumentasikan pembahasan dengan Account Representative (AR).

Prototipe sudah menjalankan alur utamanya. Sebelum dipakai dengan data klien sungguhan, ada tiga hal yang perlu dibereskan: pemisahan dua tenggat, pemisahan data antar pengguna, dan penyimpanan berkas beserta cadangannya.

## 2. Masalah dan tujuan

Bagian ini adalah rumusan yang disimpulkan dari fitur prototipe dan perlu divalidasi dengan calon pengguna.

**Masalah:** tenggat SP2DK pendek, sementara data surat, berkas, dan catatan diskusi mudah tercecer. Akibatnya tanggapan bisa terlambat dan riwayat kasus sulit ditelusuri.

**Tujuan:**

- Setiap kasus punya tenggat yang benar dan terlihat sisa harinya.
- Berkas dan riwayat pembahasan tersimpan di satu tempat per kasus.
- Pengguna hanya dapat mengakses data miliknya.

**Ukuran keberhasilan (usulan):** 100% kasus uji menghasilkan tanggal jatuh tempo yang benar; kasus dapat dicatat dalam waktu kurang dari 3 menit; tidak ada berkas hilang setelah aplikasi di-deploy ulang.

## 3. Pengguna dan ruang lingkup

| Pengguna | Kebutuhan |
| --- | --- |
| Staf atau konsultan pajak | Mencatat SP2DK, mengunggah berkas, mencatat hasil diskusi |
| Penanggung jawab kasus (usulan, belum ada di prototipe) | Melihat tenggat mendesak dan status seluruh kasus tim |

Saat ini hanya ada satu jenis akun. Peran dan akses tim belum tersedia.

**Termasuk:** akun, input SP2DK, unggah dokumen, timeline, detail kasus, histori diskusi, arsip, cadangan data.

**Di luar lingkup:** integrasi Coretax, pembuatan surat tanggapan otomatis, perhitungan pajak terutang, aplikasi mobile.

## 4. Alur utama

```mermaid
flowchart LR
  A[Masuk] --> B[Portal dan ringkasan]
  B --> C[Input SP2DK]
  C --> D[Timeline]
  D --> E[Detail dan diskusi AR]
  E --> F[Selesai, masuk arsip]
```

## 5. Kebutuhan fungsional

Kolom status menunjukkan kondisi di kode: **Ada**, **Sebagian** (perlu perbaikan), atau **Belum**.

| ID | Kebutuhan | Prioritas | Status |
| --- | --- | --- | --- |
| F01 | Daftar akun dan masuk dengan username serta password | Wajib | Ada |
| F02 | Keluar (logout) dari sesi | Wajib | Belum terlihat di halaman utama |
| F03 | Dashboard: kasus aktif, jatuh tempo 30 hari ke bawah, arsip selesai | Wajib | Sebagian: kasus terlambat ikut terhitung |
| F04 | Input nomor SP2DK (wajib), klien, tahun pajak, jenis pajak, KPP, tanggal terbit dan diterima | Wajib | Ada |
| F05 | Peringatan nomor ganda dengan konfirmasi timpa atau batal | Wajib | Sebagian: pengecekan lintas pengguna |
| F06 | Unggah Surat Tanggapan dan Surat Kuasa Khusus (PDF), dengan persentase kelengkapan | Wajib | Ada |
| F07 | Hitung tenggat tanggapan (14 hari) dan penyelesaian (90 + 7 hari) | Wajib | Sebagian: baru satu tenggat (bagian 6) |
| F08 | Daftar kasus urut jatuh tempo, sisa hari, tanda terlambat, pencarian nomor atau klien | Wajib | Sebagian: metrik Mendesak selalu 0 |
| F09 | Tab kasus aktif dan arsip selesai, tombol Tandai Selesai | Wajib | Ada |
| F10 | Detail kasus dan unduh berkas | Wajib | Ada |
| F11 | Histori diskusi AR: tanggal, hasil, tindak lanjut, lampiran PDF, DOCX, XLSX, JPG, PNG | Wajib | Ada |
| F12 | Status hasil diskusi dan catatan ringkasan | Wajib | Ada |
| F13 | Hapus kasus permanen dengan konfirmasi, termasuk seluruh berkasnya | Wajib | Sebagian: lampiran di storage tidak terhapus |
| F14 | Cadangan dan pemulihan data | Wajib | Sebagian: tidak sesuai dengan database saat ini |
| F15 | Ubah data kasus tanpa mengunggah ulang | Sebaiknya | Belum |
| F16 | Catat perpanjangan waktu tanggapan | Wajib | Belum |
| F17 | Pengingat otomatis H-7, H-3, H-1 | Sebaiknya | Belum |

Status hasil diskusi yang tersedia: Belum Pembahasan, Dalam Proses Klarifikasi, Sepakat, Tidak Sepakat (Lanjut Pemeriksaan), dan Selesai / SP2DK Ditutup.

## 6. Aturan bisnis

### Jatuh tempo

Ada **dua tenggat** yang berurutan dan disimpan terpisah. Sesuai arahan pembimbing, 14 hari hanya berlaku untuk menanggapi SP2DK. Angka 97 hari (90 + 7) adalah batas keseluruhan, dari penanggapan surat sampai kasus selesai.

Aturan perhitungan:

1. **Tenggat tanggapan** = tanggal acuan + 14 hari kalender, dapat diperpanjang paling lama 7 hari dengan pemberitahuan tertulis ke KPP sebelum tenggat awal berakhir ([ulasan Ortax atas PMK 111/2025](https://ortax.org/djp-atur-ulang-pengawasan-wajib-pajak-melalui-pmk-111-2025)).
2. Tanggal acuan bergantung pada saluran penyampaian SP2DK, sehingga tidak selalu sama dengan tanggal diterima.
3. **Tenggat penyelesaian** = tanggal tanggapan disampaikan + 97 hari (90 + 7).
4. Sebelum ditanggapi, timeline menampilkan tenggat tanggapan. Setelah itu, timeline menampilkan tenggat penyelesaian.

Prototipe saat ini menghitung tanggal diterima + 97 hari, sehingga titik awalnya perlu diganti menjadi tanggal tanggapan. Rumusan tanggal acuan perlu dicocokkan dengan Pasal 6 PMK 111/2025.

### Status

Prototipe memakai satu kolom untuk kelengkapan (Lengkap, Belum Lengkap) dan penyelesaian (Selesai). Pisahkan menjadi:

- **Kelengkapan berkas:** dihitung dari dokumen wajib yang ada.
- **Tahap kasus:** Diterima, Tanggapan Disiapkan, Tanggapan Terkirim, Pembahasan, Selesai.
- **Hasil diskusi:** nilai pada bagian 5.

## 7. Data dan teknologi

Teknologi saat ini: Python, Streamlit, Supabase (PostgreSQL dan private bucket `doksli-sp2dk`). Skema berikut disimpulkan dari kode karena zip tidak menyertakan file SQL.

| Entitas | Atribut utama |
| --- | --- |
| users | id, username, password\_hash |
| sp2dk | id, user\_id, no\_sp2dk, nama\_klien, tahun\_pajak, jenis\_pajak, kpp\_penerbit, tgl\_terbit, tgl\_diterima, tgl\_jatuh\_tempo, persentase\_kelengkapan, status\_berkas, tahap\_proses, hasil\_diskusi, catatan\_pembahasan, folder\_klien |
| histori\_diskusi | id, no\_sp2dk, tanggal\_diskusi, catatan, tindak\_lanjut, nama\_file, file\_path |

Usulan tambahan: kolom saluran, tanggal acuan, tenggat tanggapan, tanggal tanggapan, tanggal perpanjangan, tenggat penyelesaian; tabel dokumen untuk menggantikan folder lokal.

## 8. Kebutuhan non-fungsional

- **Otorisasi:** setiap baca, ubah, timpa, dan hapus difilter berdasarkan pemilik, diperkuat Row Level Security.
- **Password:** minimal 8 karakter, disimpan dengan bcrypt atau Argon2.
- **Kerahasiaan:** berkas hanya di private storage; kunci disimpan di secrets dan tidak masuk repositori.
- **Keandalan:** tidak bergantung pada disk lokal server; kegagalan simpan menampilkan pesan yang jelas.
- **Kemudahan pakai:** antarmuka berbahasa Indonesia dan format tanggal konsisten.
- **Pemeliharaan:** sertakan `requirements.txt`, skema SQL, dan README.

## 9. Rancangan perbaikan dan penambahan fitur

Bagian ini adalah rancangan pengembangan berikutnya. Temuan perbaikan berasal dari pembacaan kode; aplikasi belum dijalankan.

| Tingkat | Temuan | Perbaikan |
| --- | --- | --- |
| Kritis | Cek duplikat, detail, timpa, dan hapus tidak memfilter pemilik, sehingga pengguna dapat menimpa data pengguna lain | Filter dengan user\_id dan aktifkan RLS |
| Kritis | Hanya satu tenggat, dihitung 97 hari sejak surat diterima | Pisahkan dua tenggat (bagian 6) |
| Kritis | Dokumen wajib disimpan di folder lokal `uploads`, bisa hilang saat deploy ulang di hosting sementara | Pindahkan ke Supabase Storage |
| Tinggi | Backup mencari `sp2dk_tracker.db` yang tidak lagi dipakai; restore akan menolak cadangan tanpa file itu | Ekspor data dari Supabase beserta berkasnya |
| Tinggi | Cadangan mengambil seluruh folder `uploads` semua pengguna; restore mengekstrak ke folder aplikasi dan dapat menimpa file program | Batasi per pemilik dan validasi isi ZIP |
| Tinggi | Password di-hash SHA-256 tanpa salt; username dan password kosong tidak ditolak | bcrypt atau Argon2, validasi input |
| Sedang | `file_path` disimpan sebagai teks JSON tetapi tidak diurai saat hapus, sehingga lampiran tertinggal | Urai sebelum menghapus |
| Sedang | Metrik Mendesak membaca `sisa_hari` yang tidak ada di data | Hitung dari tanggal jatuh tempo |
| Sedang | Timpa data mengatur ulang hasil diskusi dan catatan, serta tidak memperbarui tahun pajak | Perbarui hanya kolom yang diubah |

### Penambahan fitur

- Tombol keluar (logout).
- Ubah data kasus tanpa mengunggah ulang berkas.
- Pencatatan tanggal tanggapan dan perpanjangan waktu.
- Pengingat otomatis H-7, H-3, dan H-1 untuk kedua tenggat.
- Ambang Mendesak 7 hari untuk tenggat tanggapan, tetap 30 hari untuk tenggat penyelesaian.

## 10. Kriteria penerimaan

- Tanggal acuan 1 Desember menghasilkan jatuh tempo 15 Desember; dengan perpanjangan penuh menjadi 22 Desember. Tanggapan yang disampaikan 10 Desember 2026 menghasilkan tenggat penyelesaian 17 Maret 2027.
- Pengguna A tidak dapat melihat, menimpa, atau menghapus kasus pengguna B.
- Menyimpan tanpa nomor SP2DK ditolak.
- Berkas masih dapat diunduh setelah aplikasi di-restart atau di-deploy ulang.
- Menghapus kasus juga menghapus semua berkasnya.
- Cadangan yang baru diunduh dapat dipulihkan dan datanya sama.

## 11. Rencana rilis dan pertanyaan terbuka

| Tahap | Isi |
| --- | --- |
| v0.2 Keamanan dan ketepatan | Semua temuan Kritis, F16, pemisahan status |
| v0.3 Kelengkapan | Temuan Tinggi dan Sedang, F02, F15 |
| v1.0 Siap pakai | F17, pengujian dengan pengguna |

Pertanyaan yang perlu dijawab pemilik proyek:

1. Apakah 97 hari dihitung sejak tanggal tanggapan disampaikan, dan dalam kondisi apa tambahan 7 hari berlaku?
2. Apakah dokumen wajib hanya dua? Penomoran 1 dan 4 di layar mengisyaratkan pernah ada empat.
3. Apakah satu tim perlu berbagi kasus?
4. Apakah nomor SP2DK unik secara global atau per pengguna?
