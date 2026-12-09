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
    try {
      const response = await fetch(`${API}/matkul`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Kunci": KEY },
        body: JSON.stringify({ ...form, sks: Number(form.sks) }),
      });
      const body = await response.json().catch(() => ({}));
      if (response.status === 422) {
        setGalat(body.detail?.[0]?.msg || "Data tidak valid.");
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
        <label>Kode <input required pattern="IF[0-9]{2}-[0-9]{5}" value={form.kode} onChange={(e) => setForm({ ...form, kode: e.target.value })} /></label><br />
        <label>Nama <input required minLength={3} value={form.nama} onChange={(e) => setForm({ ...form, nama: e.target.value })} /></label><br />
        <label>SKS <input required type="number" min="1" max="6" value={form.sks} onChange={(e) => setForm({ ...form, sks: e.target.value })} /></label><br />
        <button type="submit">Simpan</button>
      </form>
    </main>
  );
}
