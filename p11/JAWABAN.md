# Jawaban Tugas Praktikum Minggu 11

Repository latihan: implementasi ada di folder `p11/`. NIM `124140041` berakhir dengan angka 1, jadi `A = 1` dan batas bawaan daftar adalah `5 + A = 6`.

## Bagian 1 — FastAPI dan CORS

1. Jalankan API dari folder `p11` setelah memasang dependensi:
   `uvicorn api.main:app --reload`.
2. `GET /` mengembalikan `{"pesan":"API KRS berjalan"}`. Dokumentasi interaktif tersedia di `/docs`; tombol **Execute** pada endpoint beranda menjalankan permintaan tersebut.
3. `CORSMiddleware` mengizinkan origin `http://localhost:3000`, semua metode, dan semua header.
4. Perbandingan yang diharapkan ketika klien KRS P7 berjalan pada `localhost:3000`:
   - Sebelum CORS: Console browser menampilkan kegagalan CORS (tidak ada header `Access-Control-Allow-Origin`); pemanggilan `fetch` gagal.
   - Sesudah CORS: tidak ada pesan blokir CORS dan permintaan ke API dapat dibaca klien (misalnya `GET /matkul` berstatus 200).

   Catatan: perbandingan Console ini belum diamati langsung karena klien KRS P7 tidak tersedia di workspace. Klien Next.js latihan yang tersedia ada di `web/`.

## Bagian 2 — Path dan query parameter

1. `GET /matkul` menerima query opsional `sks` dan query `batas` dengan nilai bawaan 6. Contoh: `/matkul?sks=3&batas=6`.
2. `GET /matkul/{kode}` mengembalikan data mata kuliah, atau 404 dengan detail `Mata kuliah tidak ditemukan`.
3. `/matkul?sks=tiga` menghasilkan 422. Isi `detail` yang diharapkan adalah `[{"type":"int_parsing","loc":["query","sks"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"tiga"}]`.
4. `GET /halo/{nama}` mengembalikan sapaan, misalnya `/halo/Dhani` menghasilkan `{"pesan":"Halo, Dhani!"}`.

## Bagian 3 — Model request dan response

1. `MatkulIn` memvalidasi kode dengan pola `IF` + dua digit + `-` + lima digit, nama minimal 3 karakter, dan SKS integer 1–6. `MatkulOut` digunakan sebagai model respons.
2. `POST /matkul` membuat data dan membalas 201. Kode yang sudah dipakai membalas 409.
3. Empat contoh body salah untuk dicoba di `/docs` (semua permintaan POST perlu header `X-Kunci` yang cocok):

   | Body yang salah | `loc` | `msg` |
   |---|---|---|
   | `{"kode":"IFX-12345","nama":"Pemrograman Web","sks":3}` | `["body","kode"]` | `String should match pattern '^IF\d{2}-\d{5}$'` |
   | `{"kode":"IF25-22050","nama":"","sks":3}` | `["body","nama"]` | `String should have at least 3 characters` |
   | `{"kode":"IF25-22050","nama":"Pemrograman Web","sks":0}` | `["body","sks"]` | `Input should be greater than or equal to 1` |
   | `{"kode":"IF25-22050","nama":"Pemrograman Web","sks":7}` | `["body","sks"]` | `Input should be less than or equal to 6` |

   `loc` dan pesan di atas adalah hasil validasi yang diharapkan dari skema Pydantic saat ini; verifikasi langsung melalui `/docs` tetap diperlukan.
4. `PUT /matkul/{kode}` memperbarui data, membalas 404 bila kode URL tidak ditemukan, dan 409 bila kode baru bertabrakan dengan kode mata kuliah lain.

## Bagian 4 — CRUD, keamanan, dan Next.js

1. Lima endpoint CRUD tersedia dengan data in-memory: daftar/detail (`GET`, 200), tambah (`POST`, 201), ubah (`PUT`, 200), dan hapus (`DELETE`, 204). Kode tidak ditemukan menghasilkan 404, body tidak valid 422, dan duplikasi 409. Operasi tulis memerlukan header `X-Kunci`; data kembali ke seed ketika server dimulai ulang.
2. Tes otomatis mencakup filter dan batas daftar, detail tidak ditemukan, validasi 422, konflik duplikasi, autentikasi, update, dan delete. Jalankan `pytest` dari folder `p11`.
3. CORS untuk `http://localhost:3000` telah dipasang. Klien Next.js di `web/` memanggil API pada `http://localhost:8000` secara bawaan.
4. Respons 422 dipetakan menurut `detail[].loc` dan pesan validasinya ditampilkan di dekat kolom Kode, Nama, atau SKS yang terkait.

## Catatan pengumpulan

Perubahan kode dan jawaban telah di-commit lokal. Setelah repository baru tersedia dan push berhasil, tempel URL commit tersebut pada jawaban pengumpulan. Perubahan utamanya ada di `api/main.py`, `api/routers/matkul.py`, `tests/test_matkul.py`, dan `web/app/page.jsx`.
