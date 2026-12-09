-- NIM 124140041: A=1, B=4. Maka ambil 3 + (A mod 3) = 4 matkul.
INSERT INTO mahasiswa (nim, nama)
VALUES ('124140041', 'Muhammad Aditya Dhani Putra')
ON CONFLICT (nim) DO UPDATE SET nama = EXCLUDED.nama;

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, c.id, 3
FROM mahasiswa AS m
CROSS JOIN matkul AS c
WHERE m.nim = '124140041'
  AND c.kode IN ('IF25-22014', 'IF25-22017', 'IF25-21012', 'IF25-21020')
ON CONFLICT DO NOTHING;

-- SKS 3, urut nama.
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;

-- Tampilkan nilai sebelum, ubah SKS mata kuliah pilihan, lalu cek sesudah.
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21099';
UPDATE matkul SET sks = 4 WHERE kode = 'IF25-21099';
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21099';

-- KRS semester 3 dengan JOIN tiga tabel.
SELECT m.nama AS mahasiswa, c.nama AS mata_kuliah, c.sks
FROM krs AS k
JOIN mahasiswa AS m ON m.id = k.mahasiswa_id
JOIN matkul AS c ON c.id = k.matkul_id
WHERE k.semester = 3
ORDER BY m.nama, c.nama;

-- Total SKS per mahasiswa; ambang 6+B = 10.
SELECT m.nim, m.nama, SUM(c.sks) AS total_sks
FROM mahasiswa AS m
JOIN krs AS k ON k.mahasiswa_id = m.id
JOIN matkul AS c ON c.id = k.matkul_id
GROUP BY m.nim, m.nama
HAVING SUM(c.sks) > 10
ORDER BY total_sks DESC;
