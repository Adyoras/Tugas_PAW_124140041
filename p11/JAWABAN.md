# Jawaban Tugas Praktikum Minggu 11

NIM saya `124140041`, digit terakhirnya 1, sehingga `A = 1` dan batas bawaan daftar mata kuliah adalah `5 + A = 6`.

## Bagian 1 — Mengenal FastAPI dan Server Pertama

### 1. Menjalankan server

Saya menjalankan API dari folder `p11`. Dependensi dipasang dengan `pip install -r api/requirements.txt`, lalu server dijalankan memakai `uvicorn api.main:app --reload`. Server tersedia di `http://localhost:8000`.

### 2. Membuka `/` dan `/docs`

Endpoint `GET /` mengembalikan `{"pesan":"API KRS berjalan"}` dengan status 200. Di `/docs`, saya dapat mencoba endpoint beranda dengan tombol **Execute** dan melihat respons tersebut.

### 3. Memasang CORS

Saya memasang `CORSMiddleware` dengan origin yang diizinkan `http://localhost:3000`. Semua metode dan header diizinkan agar halaman KRS dari origin tersebut dapat mengakses API.

### 4. Pesan Console sebelum dan sesudah CORS

Sebelum CORS dipasang, browser memblokir permintaan dari `http://localhost:3000` ke API. Pesan yang biasanya muncul menyebut `blocked by CORS policy` atau `No 'Access-Control-Allow-Origin' header`; `fetch` gagal. Sesudah CORS dipasang, permintaan tidak lagi diblokir CORS dan `GET /matkul` dapat dibaca halaman (status 200).

> Cocokkan dan catat teks persis yang muncul di Console browser saat menguji halaman KRS P7; teksnya dapat berbeda menurut browser dan jenis permintaan.

## Bagian 2 — Routing: Path dan Query Parameter

### 1. TODO 1: `GET /matkul`

Endpoint menerima query `sks` secara opsional dan query `batas`. Karena `A = 1`, nilai bawaan `batas` adalah 6. Contoh: `/matkul?sks=3&batas=6` menampilkan mata kuliah dengan 3 SKS, paling banyak 6 data.

### 2. TODO 2: `GET /matkul/{kode}`

Endpoint mengembalikan data mata kuliah jika `kode` ditemukan. Jika kodenya tidak ada, API membalas status 404 dengan detail `Mata kuliah tidak ditemukan`.

### 3. Menguji `/matkul?sks=tiga`

Nilai `tiga` tidak dapat dikonversi menjadi integer, sehingga API membalas 422. Bagian `detail` respons yang diharapkan:

```json
[
  {
    "type": "int_parsing",
    "loc": ["query", "sks"],
    "msg": "Input should be a valid integer, unable to parse string as an integer",
    "input": "tiga"
  }
]
```

### 4. Endpoint sapaan

`GET /halo/{nama}` membalas pesan sapaan sesuai nama pada path. Contohnya, `/halo/Dhani` menghasilkan `{"pesan":"Halo, Dhani!"}`.

## Bagian 3 — Request dan Response Model

### 1. `MatkulIn` dan `MatkulOut`

`MatkulIn` memvalidasi `kode` dengan pola `IF` + dua digit + `-` + lima digit, `nama` minimal 3 karakter, dan `sks` integer dari 1 sampai 6. Spasi di awal dan akhir string dibuang. `MatkulOut` digunakan untuk bentuk data yang dikembalikan API.

### 2. `POST /matkul`

POST dengan data valid menambahkan mata kuliah dan membalas status 201. Jika kode sudah digunakan, API membalas 409 agar data berkode sama tidak ditambahkan lagi.

### 3. Empat body salah dan respons 422

Berikut contoh body yang dapat dikirim melalui `/docs`. Untuk POST, sertakan `X-Kunci` yang sesuai. Lokasi dan pesan validasi yang diharapkan:

| Body | `loc` | `msg` |
|---|---|---|
| `{"kode":"IFX-12345","nama":"Pemrograman Web","sks":3}` | `["body","kode"]` | `String should match pattern '^IF\d{2}-\d{5}$'` |
| `{"kode":"IF25-22050","nama":"","sks":3}` | `["body","nama"]` | `String should have at least 3 characters` |
| `{"kode":"IF25-22050","nama":"Pemrograman Web","sks":0}` | `["body","sks"]` | `Input should be greater than or equal to 1` |
| `{"kode":"IF25-22050","nama":"Pemrograman Web","sks":7}` | `["body","sks"]` | `Input should be less than or equal to 6` |

### 4. `PUT /matkul/{kode}`

PUT memperbarui data mata kuliah yang kodenya ada dan membalas 200. Jika kode pada URL tidak ditemukan, API membalas 404. Jika kode pengganti sudah digunakan mata kuliah lain, API membalas 409.

## Bagian 4 — REST, Keamanan, dan Next.js

### 1. Lima endpoint CRUD

CRUD menggunakan list Python di memori. `GET /matkul` menampilkan daftar (200), `GET /matkul/{kode}` menampilkan detail (200 atau 404), `POST /matkul` menambah data (201 atau 409 jika kode duplikat), `PUT /matkul/{kode}` memperbarui data (200, 404 jika tidak ditemukan, atau 409 jika kode bertabrakan), dan `DELETE /matkul/{kode}` menghapus data (204 atau 404). Operasi tulis memerlukan header `X-Kunci`. Data kembali ke seed ketika server dimulai ulang.

### 2. Menguji endpoint di `/docs`

Di `/docs`, data valid dapat digunakan untuk mencoba daftar, detail, tambah, ubah, dan hapus. Body yang melanggar aturan validasi menghasilkan 422; kode yang tidak tersedia menghasilkan 404; kode duplikat saat tambah menghasilkan 409. Operasi tulis tanpa `X-Kunci` yang cocok menghasilkan 401.

### 3. CORS dan halaman KRS P7

API mengizinkan origin `http://localhost:3000` melalui `CORSMiddleware`. Klien web mengakses API di `http://localhost:8000`, sehingga browser mengizinkan respons API dibaca oleh halaman dari origin tersebut.

### 4. Menampilkan pesan validasi dekat kolom

Saat API membalas 422, formulir membaca `detail` dan mencocokkan nama kolom dari `loc`. Pesan `msg` ditampilkan di dekat kolom Kode, Nama, atau SKS yang bermasalah.

## Catatan verifikasi

Contoh respons dan pesan validasi di atas mengikuti skema implementasi. Uji melalui `/docs` dan Console browser tetap perlu dilakukan untuk mencatat hasil aktual di lingkungan praktikum.
