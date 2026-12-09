# Hands-on 12 — PostgreSQL dan SQLAlchemy

Folder ini berisi latihan KRS P12 dan integrasi **Resep Masakan Nusantara** dari UTS saya: [Adyoras/uts-paw](https://github.com/Adyoras/uts-paw). NIM saya `124140041`.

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

Dokumentasi tersedia di `http://localhost:8000/docs`. API KRS menyediakan GET, POST, PUT, dan DELETE. API resep memakai `/categories`, `/recipes`, dan `/recipes/{recipe_id}`. Data tersimpan di database; restart API tidak menghapusnya.

Untuk mencoba `coba.py`, dari folder `p12/api` jalankan:

```sh
python coba.py
python coba.py --insert-demo
python coba.py --insert-demo --without-commit
```

Perintah pertama menampilkan mata kuliah 3 SKS berdasarkan nama. Perintah kedua menambahkan contoh dan commit transaksi; bila dijalankan lagi, data yang sama tidak ditambahkan ulang. Opsi terakhir mencontohkan perubahan tanpa commit.

## 3. Integrasi UTS Resep Masakan Nusantara

Studi kasus memakai tema dari repo UTS `Adyoras/uts-paw`: koleksi resep masakan Nusantara. Data awal mengikuti `app/public/data/koleksi.json` dengan judul, kategori, daerah asal, waktu memasak, dan tingkat kesulitan. Tabel `kategori_resep` berelasi satu-ke-banyak dengan `resep`; kategori yang masih dipakai resep tidak dapat dihapus.

API menyediakan daftar/tambah kategori serta daftar, detail, tambah, ubah, dan hapus resep. Daftar resep dapat difilter dengan `q`, `kategori_id`, dan `tingkat_kesulitan`. Website memakai `fetch` untuk koleksi, pencarian judul, filter kategori/kesulitan, detail, dan CRUD resep.

Untuk membuka klien, API harus berjalan. Dari folder `p12/api`, jalankan server statis:

```sh
python -m http.server 3000 --directory ../web
```

Buka `http://localhost:3000`. Halaman memakai `fetch` ke API; data resep tidak disimpan di `localStorage`. CORS API mengizinkan origin `http://localhost:3000`.

## 4. Tes

Dari folder `p12/api`:

```sh
pytest
```

Tes menggunakan SQLite sementara, jadi tidak memerlukan server PostgreSQL. Migrasi `20261211_03_resep_nusantara.py` membuat tabel kategori/resep dan mengisi 10 resep contoh dari data UTS. Untuk membuktikan persistensi PostgreSQL, jalankan migrasi, cari resep lewat `/docs`, restart API, lalu ulangi request.

## Berkas jawaban

Jawaban tugas ada di `JAWABAN.md`. PDF lampiran lokal dibuat sebagai `124140041_TUGAS3_PEMWEB.pdf` dan tidak dimasukkan ke Git.
