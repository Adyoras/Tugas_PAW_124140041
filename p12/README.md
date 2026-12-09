# Hands-on 12 — PostgreSQL dan SQLAlchemy

Membuat skema KRS, mengisi data, menyelesaikan latihan SQL berdasarkan NIM 124140041 (A=1, B=4), lalu memakai PostgreSQL melalui SQLAlchemy. API memakai `GET /matkul` dan `POST /matkul`; duplicate `kode` memberi 409, validasi SKS di luar 1–6 memberi 422.

## PostgreSQL dan latihan SQL

Buat database `krs_124140041`, lalu dari folder repo jalankan:

```sh
psql -d krs_124140041 -f p12/sql/schema.sql
psql -d krs_124140041 -f p12/sql/seed.sql
psql -d krs_124140041 -f p12/sql/answers.sql
```

`answers.sql` memuat insert mahasiswa dan 4 KRS semester 3, query mata kuliah, update SKS, JOIN tiga tabel, serta rekap total SKS dengan `HAVING > 10` (`6+B`).

## Menjalankan API

```sh
cd p12/api
python -m venv .venv
# aktifkan .venv, lalu:
pip install -r requirements.txt
cp .env.example .env
# sesuaikan DATABASE_URL dengan kredensial PostgreSQL lokal
alembic upgrade head
uvicorn app.main:app --reload
```

Uji `http://localhost:8000/docs`. POST sukses 201. Data tetap tersimpan setelah server dimulai ulang karena menggunakan basis data, bukan list Python. Origin Next.js `http://localhost:3000` telah diizinkan.

## Alembic

Migration `alembic/versions/20261209_01_perluas_matkul_dan_feedback.py` menambahkan `deskripsi` ke `matkul` dan tabel feedback untuk pengayaan P13. Jalankan `alembic upgrade head` setelah skema starter dibuat. Untuk mencoba autogenerate seperti di lembar tugas, ubah model, jalankan `alembic revision --autogenerate -m "deskripsi mata kuliah"`, tinjau migration, lalu `alembic upgrade head`.

## Tes API (SQLite sementara)

```sh
cd p12/api
pytest
```

Tes menggunakan SQLite in-memory; integrasi PostgreSQL perlu server lokal yang aktif.
