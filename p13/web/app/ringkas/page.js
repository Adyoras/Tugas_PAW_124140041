"use client";

import { useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const KATEGORI = ["Makanan Utama", "Kudapan"];

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [hasil, setHasil] = useState(null);
  const [status, setStatus] = useState("");
  const [galat, setGalat] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [umpanBalik, setUmpanBalik] = useState("");
  const controllerRef = useRef(null);

  async function kirim(event) {
    event.preventDefault();
    setMemuat(true);
    setHasil(null);
    setGalat("");
    setStatus("Meminta ringkasan… perkiraan waktu 5–30 detik.");
    setUmpanBalik("");
    const controller = new AbortController();
    controllerRef.current = controller;
    try {
      const response = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: controller.signal,
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        const detail = Array.isArray(body.detail) ? body.detail[0]?.msg : body.detail;
        if (response.status === 502) {
          throw new Error("Model AI gagal memberikan ringkasan terstruktur. Coba lagi atau periksa konfigurasi model.");
        }
        throw new Error(detail || `Permintaan gagal (${response.status}).`);
      }
      setHasil(body);
      setStatus("Ringkasan selesai. Periksa kembali informasi penting sebelum digunakan.");
    } catch (error) {
      if (error.name === "AbortError") {
        setStatus("Permintaan dibatalkan.");
      } else {
        setGalat(error.message || "Terjadi kesalahan saat meminta ringkasan.");
        setStatus("");
      }
    } finally {
      controllerRef.current = null;
      setMemuat(false);
    }
  }

  function batalkan() {
    controllerRef.current?.abort();
  }

  async function kirimUmpanBalik(berguna) {
    setUmpanBalik("");
    try {
      const response = await fetch(`${API}/umpan-balik`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ berguna }),
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "Umpan balik gagal disimpan.");
      setUmpanBalik(body.pesan);
    } catch (error) {
      setUmpanBalik(error.message);
    }
  }

  return (
    <main style={{ maxWidth: 760, margin: "40px auto", padding: 20, fontFamily: "sans-serif", lineHeight: 1.5 }}>
      <h1>Asisten Resep Masakan Nusantara</h1>
      <p>Ringkas deskripsi resep dan dapatkan saran kategori sesuai koleksi UTS. Tempel 50–4100 karakter. Hasil AI adalah draf—periksa sebelum dipakai.</p>
      <form onSubmit={kirim}>
        <label htmlFor="teks">Deskripsi resep</label>
        <textarea
          id="teks"
          required
          minLength={50}
          maxLength={4100}
          rows={10}
          value={teks}
          onChange={(event) => setTeks(event.target.value)}
          style={{ display: "block", boxSizing: "border-box", width: "100%", margin: "8px 0 16px", padding: 12 }}
        />
        <p aria-live="polite">{teks.length}/4100 karakter</p>
        <button type="submit" disabled={memuat || teks.trim().length < 50}>Ringkas</button>{" "}
        <button type="button" onClick={batalkan} disabled={!memuat}>Batalkan</button>
      </form>
      {status && <p role="status">{status}</p>}
      {galat && <p role="alert" style={{ color: "#b42318" }}>{galat}</p>}
      {hasil && (
        <section aria-labelledby="hasil-heading">
          <h2 id="hasil-heading">Hasil <span aria-label="dibuat oleh AI">Dibuat AI</span></h2>
          <label htmlFor="poin">Poin ringkasan (bisa diedit)</label>
          <textarea
            id="poin"
            rows={Math.max(3, hasil.poin.length)}
            value={hasil.poin.join("\n")}
            onChange={(event) => setHasil({ ...hasil, poin: event.target.value.split("\n").slice(0, 3) })}
            style={{ display: "block", boxSizing: "border-box", width: "100%", margin: "8px 0 16px", padding: 12 }}
          />
          <label htmlFor="kategori">Kategori</label>{" "}
          <select id="kategori" value={hasil.kategori} onChange={(event) => setHasil({ ...hasil, kategori: event.target.value })}>
            {KATEGORI.map((kategori) => <option key={kategori} value={kategori}>{kategori}</option>)}
          </select>
          <p>Apakah hasil ini berguna?</p>
          <button type="button" onClick={() => kirimUmpanBalik(true)}>Berguna</button>{" "}
          <button type="button" onClick={() => kirimUmpanBalik(false)}>Tidak berguna</button>
          {umpanBalik && <p role="status">{umpanBalik}</p>}
        </section>
      )}
    </main>
  );
}
