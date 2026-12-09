# Hands-on 11 — FastAPI

API KRS in-memory dengan operasi CRUD, validasi Pydantic, query `sks`/`batas`, CORS, dan autentikasi header untuk operasi tulis. NIM 124140041 memberi A=1, sehingga batas bawaan adalah `5 + A = 6`.

## Menjalankan API

```sh
cd p11
python -m venv .venv
# aktifkan .venv, lalu:
pip install -r api/requirements.txt
cp api/.env.example api/.env
uvicorn api.main:app --reload
```

`/docs` menyediakan uji interaktif. Untuk daftar: `GET /matkul?sks=3&batas=6`. Operasi POST, PUT, DELETE meminta `X-Kunci` sesuai `API_KEY` pada `.env`; tanpa kunci yang cocok API memberi 401. POST menghasilkan 201, data tidak valid menghasilkan 422, kode duplikat 409, dan DELETE sukses 204.

## Menjalankan klien P7/Next.js

```sh
cd p11/web
npm install
cp .env.example .env.local
npm run dev
```

Buka `http://localhost:3000`. Klien memuat `GET /matkul`, mengirim POST, dan menampilkan pesan validasi `detail[0].msg`. `NEXT_PUBLIC_API_KEY` hanya untuk latihan lokal agar browser dapat mengirim header; jangan pernah menaruh secret nyata di variabel `NEXT_PUBLIC_*` pada aplikasi produksi.

## Uji

```sh
cd p11
python -m pip install -r api/requirements.txt
pytest
```

Data list akan kembali ke seed ketika proses API dimulai ulang; P12 menggantinya dengan PostgreSQL.
