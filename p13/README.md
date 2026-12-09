# Hands-on 13 — AI untuk Resep Masakan Nusantara

NIM `124140041`. Aplikasi Next.js dan FastAPI membuat draf ringkasan deskripsi resep dan saran kategori untuk koleksi UTS [Adyoras/uts-paw](https://github.com/Adyoras/uts-paw). Data sumber [`app/public/data/koleksi.json`](https://github.com/Adyoras/uts-paw/blob/main/app/public/data/koleksi.json) memakai kategori `Makanan Utama` dan `Kudapan`. Hasil model tetap harus diperiksa sebelum dipakai.

## API FastAPI

Dari folder `p13/api`:

```sh
python -m venv .venv
# aktifkan virtual environment
pip install -r requirements.txt
cp .env.example .env
```

Mode awal `LLM_MODE=tiruan` tidak memerlukan API key. Mode tiruan hanya membantu mencoba kontrak API; kategori responsnya bukan hasil klasifikasi model. Untuk penyimpanan umpan balik, buat tabel sesuai `DATABASE_URL` yang dipilih:

```sh
python -c "from app import models; from app.database import Base, engine; Base.metadata.create_all(engine)"
```

Jalankan server:

```sh
uvicorn main:app --reload --port 8000
```

Buka dokumentasi di `http://localhost:8000/docs`. `POST /ringkas` menerima teks 50–4100 karakter dan mengembalikan 1–3 poin serta kategori `Makanan Utama` atau `Kudapan`, mengikuti koleksi UTS. Batasnya lima permintaan per menit per alamat IP. `POST /umpan-balik` menyimpan penilaian ke database.

Untuk memanggil penyedia model yang kompatibel dengan API chat completions, atur `LLM_MODE=sungguhan`, `LLM_BASE_URL`, `LLM_MODEL`, dan `LLM_API_KEY` di `p13/api/.env`. API key hanya dibaca oleh FastAPI; jangan menaruhnya pada variabel `NEXT_PUBLIC_*`, source code, atau tangkapan layar. Respons model divalidasi terhadap skema Pydantic; gangguan atau JSON yang tidak valid menghasilkan HTTP 502.

## Web Next.js

Dari folder `p13/web`:

```sh
npm install
npm run dev
```

Buka `http://localhost:3000`. Secara default halaman memanggil `http://localhost:8000`; bila alamat API berbeda, set `NEXT_PUBLIC_API_URL` sebelum menjalankan Next.js. UI menyediakan status memuat, tombol Batalkan, pesan galat, label hasil AI, editor ringkasan dan kategori, serta umpan balik.

## Tes

Dari folder `p13/api` jalankan `pytest`. Tes menggunakan SQLite sementara dan mencakup validasi input, mode tiruan, bentuk respons dengan kategori UTS, perlindungan instruksi pengguna pada prompt, kegagalan model 502, rate limit, dan penyimpanan umpan balik.

Jawaban tugas ada di `JAWABAN.md`. Bukti lokal disimpan di `api/.evidence/`; PDF lampiran lokal bernama `124140041_TUGAS4_PEMWEB.pdf` dan tidak dimasukkan ke Git.
