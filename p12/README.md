# Hands-on 12 — PostgreSQL dan SQLAlchemy

Folder ini berisi latihan KRS P12 dan studi kasus **Oda-Ading Mini POS** dari proyek Pertemuan 1. NIM saya `124140041`.

## 1. Latihan SQL KRS

Buat database lalu jalankan schema, data awal, dan query latihan dari root folder `Tugas PAW`:

```sh
createdb krs_124140041
psql -d krs_124140041 -f p12/sql/schema.sql
psql -d krs_124140041 -f p12/sql/seed.sql
psql -d krs_124140041 -f p12/sql/answers.sql
```

`answers.sql` menambahkan data mahasiswa saya, tiga mata kuliah semester 3, query JOIN tiga tabel, update SKS Kerja Praktik, serta total SKS per mahasiswa yang lebih dari 6.

## 2. Menjalankan API KRS dan Alembic

API memakai tabel hasil migrasi Alembic. Gunakan database kosong terpisah dari database latihan SQL di atas:

```sh
createdb krs_api_124140041
cd p12/api
python -m venv .venv
# aktifkan .venv, lalu:
pip install -r requirements.txt
cp .env.example .env
# atur DATABASE_URL di .env agar mengarah ke krs_api_124140041
alembic upgrade head
uvicorn app.main:app --reload
```

Dokumentasi tersedia di `http://localhost:8000/docs`. API KRS menyediakan GET, POST, PUT, dan DELETE. API POS memakai `/categories`, `/items`, dan `/items/{item_id}`. Data tersimpan di database; restart API tidak menghapusnya.

Untuk mencoba `coba.py`, dari folder `p12/api` jalankan:

```sh
python coba.py
python coba.py --insert-demo
python coba.py --insert-demo --without-commit
```

Perintah pertama menampilkan mata kuliah 3 SKS berdasarkan nama. Perintah kedua menambahkan contoh dan commit transaksi; bila dijalankan lagi, data yang sama tidak ditambahkan ulang. Opsi terakhir mencontohkan perubahan tanpa commit.

## 3. Studi kasus Oda-Ading Mini POS

Skema POS terdiri dari tabel `kategori` dan `item`. Barang memiliki kode unik, nama, kategori, harga nonnegatif, dan stok nonnegatif. Relasi kategori ke barang adalah satu-ke-banyak; kategori yang masih dipakai barang tidak dapat dihapus dari database.

Untuk membuka klien, API harus berjalan. Dari folder `p12/api`, jalankan server statis:

```sh
python -m http.server 3000 --directory ../web
```

Buka `http://localhost:3000`. Halaman menggunakan `fetch` ke API; tidak ada data yang disimpan di `localStorage`. CORS API mengizinkan origin `http://localhost:3000`.

## 4. Tes

Dari folder `p12/api`:

```sh
pytest
```

Tes menggunakan SQLite sementara, jadi tidak memerlukan server PostgreSQL. Untuk membuktikan persistensi pada PostgreSQL, jalankan migrasi, tambah data lewat `/docs`, hentikan lalu nyalakan API lagi, kemudian cari datanya kembali.

## Berkas jawaban

Jawaban ringkas tugas ada di `JAWABAN.md`. PDF lampiran lokal dibuat sebagai `124140041_TUGAS3_PEMWEB.pdf`; berkas PDF tersebut sengaja tidak dimasukkan ke Git.
