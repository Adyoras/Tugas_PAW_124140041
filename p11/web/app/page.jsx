"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const KEY = process.env.NEXT_PUBLIC_API_KEY || "rahasia-124140041";
const emptyForm = { kode: "", nama: "", sks: 3 };

export default function Home() {
  const [matkul, setMatkul] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [pesan, setPesan] = useState("");
  const [galat, setGalat] = useState("");
  const [galatKolom, setGalatKolom] = useState({});

  async function muatMatkul() {
    try {
      const response = await fetch(`${API}/matkul`);
      if (!response.ok) throw new Error("Gagal mengambil daftar mata kuliah.");
      setMatkul(await response.json());
    } catch (error) {
      setGalat(error.message);
    }
  }

  useEffect(() => { muatMatkul(); }, []);

  async function tambah(event) {
    event.preventDefault();
    setPesan("");
    setGalat("");
    setGalatKolom({});
    try {
      const response = await fetch(`${API}/matkul`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Kunci": KEY },
        body: JSON.stringify({ ...form, sks: Number(form.sks) }),
      });
      const body = await response.json().catch(() => ({}));
      if (response.status === 422) {
        const errors = {};
        for (const item of body.detail || []) {
          const field = item.loc?.find((part) => ["kode", "nama", "sks"].includes(part));
          if (field) errors[field] = item.msg;
        }
        setGalatKolom(errors);
        if (Object.keys(errors).length === 0) setGalat("Data tidak valid.");
        return;
      }
      if (!response.ok) {
        setGalat(body.detail || `Permintaan gagal (${response.status}).`);
        return;
      }
      setPesan("Mata kuliah berhasil ditambahkan.");
      setForm(emptyForm);
      await muatMatkul();
    } catch {
      setGalat("Tidak dapat terhubung ke API. Pastikan server berjalan.");
    }
  }

  return (
    <main style={{ maxWidth: 760, margin: "40px auto", padding: 20, fontFamily: "sans-serif" }}>
      <h1>Daftar Mata Kuliah</h1>
      <p>Data diambil dari FastAPI P11.</p>
      {galat && <p role="alert" style={{ color: "#b42318" }}>{galat}</p>}
      {pesan && <p role="status">{pesan}</p>}
      <ul>{matkul.map((item) => <li key={item.kode}>{item.kode} — {item.nama} ({item.sks} SKS)</li>)}</ul>
      <h2>Tambah mata kuliah</h2>
      <form onSubmit={tambah}>
        <label>Kode <input required pattern="IF[0-9]{2}-[0-9]{5}" aria-invalid={Boolean(galatKolom.kode)} aria-describedby={galatKolom.kode ? "galat-kode" : undefined} value={form.kode} onChange={(e) => setForm({ ...form, kode: e.target.value })} /></label><br />
        {galatKolom.kode && <p id="galat-kode" role="alert">{galatKolom.kode}</p>}
        <label>Nama <input required minLength={3} aria-invalid={Boolean(galatKolom.nama)} aria-describedby={galatKolom.nama ? "galat-nama" : undefined} value={form.nama} onChange={(e) => setForm({ ...form, nama: e.target.value })} /></label><br />
        {galatKolom.nama && <p id="galat-nama" role="alert">{galatKolom.nama}</p>}
        <label>SKS <input required type="number" min="1" max="6" aria-invalid={Boolean(galatKolom.sks)} aria-describedby={galatKolom.sks ? "galat-sks" : undefined} value={form.sks} onChange={(e) => setForm({ ...form, sks: e.target.value })} /></label><br />
        {galatKolom.sks && <p id="galat-sks" role="alert">{galatKolom.sks}</p>}
        <button type="submit">Simpan</button>
      </form>
    </main>
  );
}
