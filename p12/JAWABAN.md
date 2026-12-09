# Jawaban Tugas Praktikum Minggu 12

NIM saya `124140041`. Untuk studi kasus Bagian 4 saya memakai proyek UTS **Resep Masakan Nusantara**: [Adyoras/uts-paw](https://github.com/Adyoras/uts-paw).

## Bagian 1 — Basis data dan PostgreSQL

### 1. Membuat database dan menjalankan SQL

Database latihan saya bernama `krs_124140041`. Urutan yang saya pakai untuk menyiapkan tabel dan data contoh:

```sh
createdb krs_124140041
psql -d krs_124140041 -f p12/sql/schema.sql
psql -d krs_124140041 -f p12/sql/seed.sql
```

### 2. Menambahkan mahasiswa dan tiga mata kuliah ke KRS

Saya menambahkan NIM sendiri ke `mahasiswa`, lalu memilih tiga kode mata kuliah untuk KRS semester 3. `ON CONFLICT DO NOTHING` membuat query aman dijalankan ulang tanpa memasukkan KRS yang sama dua kali:

```sql
INSERT INTO mahasiswa (nim, nama)
VALUES ('124140041', 'Muhammad Aditya Dhani Putra')
ON CONFLICT (nim) DO UPDATE SET nama = EXCLUDED.nama;

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, c.id, 3
FROM mahasiswa AS m
CROSS JOIN matkul AS c
WHERE m.nim = '124140041'
  AND c.kode IN ('IF25-22014', 'IF25-22017', 'IF25-21012')
ON CONFLICT DO NOTHING;
```

### 3. Query KRS semester 3

Untuk menampilkan nama mahasiswa, nama mata kuliah, dan SKS, saya menggabungkan tiga tabel lewat foreign key:

```sql
SELECT m.nama AS mahasiswa, c.nama AS mata_kuliah, c.sks
FROM krs AS k
JOIN mahasiswa AS m ON m.id = k.mahasiswa_id
JOIN matkul AS c ON c.id = k.matkul_id
WHERE k.semester = 3
ORDER BY m.nama, c.nama;
```

### 4. Total SKS di atas 6

Saya menjumlahkan SKS untuk setiap mahasiswa. `HAVING` dipakai karena kondisi diterapkan setelah `SUM` dan `GROUP BY`:

```sql
SELECT m.nim, m.nama, SUM(c.sks) AS total_sks
FROM mahasiswa AS m
JOIN krs AS k ON k.mahasiswa_id = m.id
JOIN matkul AS c ON c.id = k.matkul_id
GROUP BY m.nim, m.nama
HAVING SUM(c.sks) > 6
ORDER BY total_sks DESC;
```

## Bagian 2 — SQLAlchemy

### 1. `database.py` dan model `Matkul`

`database.py` membaca `DATABASE_URL` dari `.env`, membuat SQLAlchemy `engine`, dan menyediakan session lewat `get_db()`. Model `Matkul` memetakan kolom tabel `matkul`: `id`, `kode`, `nama`, `sks`, dan `deskripsi`.

### 2. Mata kuliah 3 SKS urut nama

Saya membuat `coba.py` untuk mencari mata kuliah dengan SKS 3 lalu mengurutkannya berdasarkan nama. Perintahnya dari folder `p12/api` adalah `python coba.py`.

### 3. Menambah data dan menjalankan ulang

Saya menjalankan `python coba.py --insert-demo` untuk menambah mata kuliah contoh. Data ditulis dengan `session.commit()`. Saat perintah dijalankan lagi, skrip menemukan kode yang sama dan tidak membuat baris duplikat. Datanya tetap ada karena commit menyimpan transaksi ke database, bukan hanya ke memori program.

### 4. Jika `db.commit()` dihapus

Untuk membandingkan, `python coba.py --insert-demo --without-commit` menjalankan insert tanpa commit. Perubahan hanya terlihat dalam transaksi tersebut. Setelah session ditutup, transaksi dibatalkan; skrip membuka session baru dan mencetak `Ditemukan setelah sesi ditutup: False`.

## Bagian 3 — Alembic dan API KRS

### 1. Migrasi pertama

Saya menambahkan migrasi `20261208_00_buat_matkul.py` untuk membuat tabel `matkul` beserta primary key, kode unik, dan constraint SKS 1–6. Migrasi dijalankan dengan `alembic upgrade head`.

### 2. Kolom deskripsi

Migrasi berikutnya menambahkan kolom nullable `deskripsi` dan tabel umpan balik. File migrasinya bisa dibaca di `api/alembic/versions/20261209_01_perluas_matkul_dan_feedback.py`; perubahan diterapkan dengan `alembic upgrade head`.

### 3. API KRS memakai database

`GET /matkul` membaca data dari session SQLAlchemy dan bisa memfilter berdasarkan `sks`. `POST /matkul` menambahkan data ke database, membalas 201, dan membalas 409 jika kode sudah dipakai. Saya juga melengkapi `PUT` dan `DELETE`; keduanya membalas 404 jika kode tidak ditemukan.

### 4. Data setelah server dimulai ulang

Saya mengirim `POST /matkul` dengan kode `IF25-99991`, lalu menghentikan dan menjalankan ulang API pada PostgreSQL yang sama. Sesudah restart, `GET /matkul` tetap menampilkan kode tersebut. Ini membuktikan perubahan yang di-commit tersimpan di database, bukan di memori proses.

## Bagian 4 — Studi kasus UTS Resep Masakan Nusantara

### 1. Tabel kategori dan resep

Saya memakai tema dan bentuk data dari repo UTS. Data resep memuat `judul`, `kategori`, `daerahAsal`, `waktuMasak`, dan `tingkatKesulitan`, seperti pada [app/public/data/koleksi.json](https://github.com/Adyoras/uts-paw/blob/main/app/public/data/koleksi.json). Saya memisahkan kategori ke tabel `kategori_resep` agar satu kategori dapat dipakai banyak resep. Tabel `resep` menyimpan foreign key `kategori_id`, waktu memasak positif, dan tingkat kesulitan yang dibatasi menjadi Mudah, Sedang, atau Sulit.

```text
kategori_resep (1) ---< (banyak) resep
kategori_resep.id PK       resep.kategori_id FK
```

Migrasi `20261211_03_resep_nusantara.py` menambahkan tabel tersebut dan mengisi 10 data awal yang diambil dari koleksi UTS: Pempek, Rendang, Tekwan, Gulai Ikan Patin, Ayam Pop, Seruit, Tempoyak Ikan Patin, Mie Aceh, Soto Medan, dan Bika Ambon.

### 2. Endpoint API

API menggunakan FastAPI dan SQLAlchemy. Perubahan disimpan dengan commit. Daftar resep bisa dicari berdasarkan judul serta difilter menurut kategori atau tingkat kesulitan.

| Endpoint | Fungsi | Status utama |
|---|---|---|
| `GET /categories` | Daftar kategori resep | 200 |
| `POST /categories` | Tambah kategori | 201, 409 jika nama duplikat |
| `GET /recipes` | Daftar, cari, dan filter resep | 200 |
| `GET /recipes/{id}` | Detail resep | 200 atau 404 |
| `POST /recipes` | Tambah resep | 201, 404 jika kategori tidak ada |
| `PUT /recipes/{id}` | Ubah resep | 200 atau 404 |
| `DELETE /recipes/{id}` | Hapus resep | 204 atau 404 |

### 3. Website memakai `fetch`

Website di `p12/web` memakai data dari API PostgreSQL, bukan `localStorage`. Halaman menyediakan koleksi resep, pencarian judul, filter kategori dan kesulitan, detail resep, serta formulir tambah, ubah, dan hapus. Field resep mengikuti UTS: judul, kategori, daerah asal, waktu memasak, dan tingkat kesulitan.

### 4. Lampiran

Repository UTS: [Adyoras/uts-paw](https://github.com/Adyoras/uts-paw). PDF ini memuat bukti `/docs` untuk daftar resep sebelum dan sesudah API direstart serta halaman koleksi resep yang datanya berasal dari PostgreSQL.

## Catatan pengujian

Tes otomatis API lulus. Migrasi Alembic dan skenario `coba.py` juga sudah diuji. Migrasi resep diuji pada SQLite dan PostgreSQL; UI koleksi resep mengambil data melalui API dan `/docs` tetap menampilkan resep UTS setelah API direstart. Bukti visual dilampirkan pada PDF.
