# Jawaban Tugas Praktikum Minggu 12

NIM saya `124140041`. Untuk studi kasus Bagian 4 saya lanjutkan tema **Oda-Ading Mini POS** dari proyek Pertemuan 1.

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

Saya menguji persistensi memakai PostgreSQL 17.12 lokal. Setelah migrasi diterapkan dan item `ODA-001` tersedia, saya mengambil respons `GET /items` dari `/docs`, menghentikan lalu menjalankan kembali proses API, dan mengulang request. Respons sesudah restart tetap memuat `ODA-001`, sehingga data terbukti tersimpan di PostgreSQL, bukan hanya di memori proses API.

## Bagian 4 — Studi kasus Oda-Ading Mini POS

### 1. Tabel kategori dan item

Tema yang saya pakai adalah Mini POS toko Oda-Ading. Tabel `kategori` menyimpan nama kategori yang unik. Tabel `item` menyimpan kode unik, nama barang, harga, stok, keterangan, dan `kategori_id` sebagai foreign key. Harga dan stok tidak boleh negatif; kategori yang masih dipakai barang tidak bisa dihapus.

```text
kategori (1) ---< (banyak) item
kategori.id  PK     item.kategori_id  FK
```

### 2. Endpoint API

API POS dibuat dengan FastAPI dan SQLAlchemy. Data disimpan ke database dan perubahan ditangani dengan commit.

| Endpoint | Fungsi | Status utama |
|---|---|---|
| `GET /categories` | Daftar kategori | 200 |
| `POST /categories` | Tambah kategori | 201, 409 jika nama duplikat |
| `GET /items` | Daftar barang | 200 |
| `GET /items/{id}` | Detail barang | 200 atau 404 |
| `POST /items` | Tambah barang | 201, 409 jika kode duplikat |
| `PUT /items/{id}` | Ubah barang | 200 atau 404 |
| `DELETE /items/{id}` | Hapus barang | 204 atau 404 |

### 3. Website memakai `fetch`

Halaman web Oda-Ading ada di folder `web`. Daftar barang dimuat dengan `fetch` dari API; tambah, ubah, dan hapus juga dikirim ke API. Tidak ada lagi penyimpanan data di `localStorage`. Untuk mencobanya, halaman bisa disajikan di `http://localhost:3000`, origin yang sudah diizinkan oleh CORS.

### 4. Lampiran

Repository latihan: [Adyoras/Tugas_PAW_124140041](https://github.com/Adyoras/Tugas_PAW_124140041). Diagram relasi kategori-item ditampilkan di atas. Lampiran PDF ini memuat tangkapan `/docs` saat `GET /items` mengembalikan `ODA-001` sebelum dan sesudah API direstart, serta halaman Mini POS yang memuat data dari PostgreSQL.

## Catatan pengujian

Tes otomatis API lulus (5 tes). Migrasi Alembic dan skenario `coba.py` juga sudah diuji. Sebagai tambahan, migrasi diterapkan pada PostgreSQL 17.12 lokal, UI Mini POS mengambil kategori dan barang melalui API, dan `GET /items` melalui `/docs` mengembalikan `ODA-001` baik sebelum maupun sesudah proses API direstart. Bukti visual ketiga langkah tersebut dilampirkan pada PDF.
