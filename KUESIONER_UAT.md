# Kuesioner User Acceptance Testing (UAT) — StrokePredict

Dokumen ini disusun untuk dijadikan **form UAT** (Google Forms / kertas). Pertanyaan
dibagi menjadi lima bagian: identitas, skenario penggunaan, penilaian Likert per aspek,
pertanyaan terbuka, dan penutup.

- **Responden sasaran:** pengguna umum / calon pengguna sistem (bukan pengembang).
- **Skala penilaian:** 1–5 (Likert)
  1 = Sangat Tidak Setuju, 2 = Tidak Setuju, 3 = Netral, 4 = Setuju, 5 = Sangat Setuju.
- **Cara pakai di Google Forms:** Bagian A → isian singkat/pilihan ganda;
  Bagian C → *Linear scale* 1–5; Bagian D → *Paragraph*; Bagian E → *Multiple choice*.
- **Urutan wajib:** responden menjalankan Bagian B dulu, baru mengisi Bagian C.
  Tanpa itu penilaian UAT tidak sah karena responden menilai tanpa mencoba sistem.

---

## Bagian A — Identitas Responden

1. Nama / inisial
2. Usia
3. Jenis kelamin
4. Pendidikan terakhir
5. Pekerjaan
6. Apakah Anda pernah menggunakan aplikasi/website prediksi risiko kesehatan sebelumnya?
   (Ya / Tidak)
7. Perangkat yang digunakan saat pengujian (Komputer/Laptop / Ponsel)

---

## Bagian B — Skenario Penggunaan (dilakukan sebelum menilai)

Petunjuk untuk responden: *"Silakan lakukan langkah berikut pada aplikasi StrokePredict.
Anda boleh mencoba berulang kali. Setelah selesai, lanjutkan ke bagian penilaian."*

| Kode | Skenario |
| --- | --- |
| S1 | Buka halaman **Beranda** dan amati informasi singkat tentang aplikasi. |
| S2 | Buka halaman **Prediksi**, isi: usia 55, Laki-laki, Hipertensi **Ya**, Penyakit Jantung **Tidak**, Riwayat Diabetes **Tidak**, BMI 25,5. Tekan "Prediksi Risiko Stroke". |
| S3 | Amati **hasil**: kategori risiko, probabilitas (%), tingkat risiko, dan rekomendasi. |
| S4 | Lakukan prediksi kedua dengan data berbeda, mis. usia 70, Hipertensi **Ya**, Riwayat Diabetes **Ya**, BMI 35. |
| S5 | Buka **Riwayat**, pastikan kedua prediksi tersimpan, lalu hapus salah satunya. |
| S6 | Buka halaman **Informasi**, baca bagian gejala dan faktor risiko stroke. |
| S7 | Buka **Konsultasi**, ketik "gejala stroke", lalu klik salah satu chip pertanyaan yang disarankan. |
| S8 | Coba isi data tidak valid (usia 999 atau BMI 0) untuk melihat pesan kesalahan. |
| S9 | Ulangi langkah S2 pada ponsel (jika memungkinkan) untuk menilai tampilan responsif. |

---

## Bagian C — Penilaian (Likert 1–5)

Tuliskan nilai 1–5 untuk setiap pernyataan sesuai pengalaman Anda saat menjalankan
Bagian B.

### C1. Aspek Fungsionalitas (F)

| Kode | Pernyataan |
| --- | --- |
| F1 | Semua menu (Beranda, Prediksi, Riwayat, Informasi, Konsultasi) dapat dibuka tanpa error. |
| F2 | Form prediksi menerima data yang saya isi dan menampilkan hasil prediksi. |
| F3 | Hasil prediksi menampilkan kategori risiko, probabilitas, tingkat risiko, dan rekomendasi secara jelas. |
| F4 | Riwayat prediksi tersimpan otomatis dan dapat dihapus sesuai kebutuhan. |
| F5 | Fitur konsultasi menjawab pertanyaan sesuai topik yang saya tanyakan. |
| F6 | Pesan kesalahan muncul dengan jelas ketika data yang saya isi tidak valid. |

### C2. Aspek Kemudahan Penggunaan (U)

| Kode | Pernyataan |
| --- | --- |
| U1 | Saya dapat menggunakan aplikasi ini tanpa bantuan orang lain. |
| U2 | Alur prediksi runtut dan mudah diikuti dari awal sampai hasil. |
| U3 | Istilah pada form (hipertensi, riwayat diabetes, BMI) mudah saya pahami. |
| U4 | Saya dapat menemukan menu atau fitur yang saya butuhkan dengan cepat. |
| U5 | Saya memahami arti kategori risiko dan rekomendasi yang ditampilkan. |

### C3. Aspek Tampilan Antarmuka (T)

| Kode | Pernyataan |
| --- | --- |
| T1 | Tampilan aplikasi menarik dan profesional. |
| T2 | Tata letak rapi serta teks mudah dibaca. |
| T3 | Penggunaan warna, ikon, dan tombol membantu saya, tidak mengganggu. |
| T4 | Aplikasi tetap nyaman digunakan pada layar ponsel maupun komputer. |

### C4. Aspek Isi dan Informasi (I)

| Kode | Pernyataan |
| --- | --- |
| I1 | Informasi stroke (gejala, faktor risiko, pencegahan) jelas dan mudah dipahami. |
| I2 | Rekomendasi pada hasil prediksi sesuai dengan tingkat risiko yang ditampilkan. |
| I3 | Bahasa yang digunakan mudah dipahami masyarakat umum, bukan hanya tenaga medis. |
| I4 | Informasi yang disajikan menambah pengetahuan saya tentang stroke. |

### C5. Aspek Kebermanfaatan (M)

| Kode | Pernyataan |
| --- | --- |
| M1 | Aplikasi membantu saya mengetahui risiko stroke sejak dini. |
| M2 | Saya akan menggunakan aplikasi ini kembali jika diperlukan. |
| M3 | Saya akan merekomendasikan aplikasi ini kepada orang lain. |

### C6. Aspek Kinerja Sistem (K)

| Kode | Pernyataan |
| --- | --- |
| K1 | Halaman aplikasi terbuka dengan cepat. |
| K2 | Proses prediksi selesai tanpa waktu tunggu yang mengganggu. |
| K3 | Aplikasi stabil, tidak macet atau berhenti saat saya gunakan. |

---

## Bagian D — Pertanyaan Terbuka

1. Bagian atau fitur mana yang paling membantu Anda? Mengapa?
2. Bagian mana yang menurut Anda paling membingungkan atau sulit digunakan?
3. Apakah ada informasi yang Anda harapkan muncul pada hasil prediksi tetapi belum ada?
4. Fitur apa yang menurut Anda perlu ditambahkan?
5. Saran perbaikan untuk tampilan atau isi aplikasi.

---

## Bagian E — Penutup

1. Secara keseluruhan, apakah aplikasi StrokePredict layak digunakan?
   (Ya / Tidak)
2. Apakah Anda bersedia data penilaian ini digunakan sebagai data penelitian
   Tugas Akhir? (Ya / Tidak)

---

## Lampiran — Cara Mengolah Hasil UAT

**Skor per butir** = nilai responden (1–5).

**Persentase per aspek:**

```
Skor (%) = (jumlah skor seluruh responden pada aspek) / (jumlah item aspek × 5 × jumlah responden) × 100
```

**Persentase keseluruhan** memakai seluruh 25 item (F1–K3).

**Kriteria interpretasi** (skala Likert 5):

| Rentang Skor | Kategori |
| --- | --- |
| 81–100% | Sangat Baik |
| 61–80% | Baik |
| 41–60% | Cukup |
| 21–40% | Kurang |
| 0–20% | Sangat Kurang |

**Syarat kelayakan minimum (umum dipakai pada penelitian TA):**
skor keseluruhan ≥ 61% ("Baik") dan jawaban "layak digunakan" pada Bagian E
≥ 75% responden. Jika belum tercapai, catat butir dengan skor terendah sebagai
dasar perbaikan, lalu lakukan UAT ulang pada butir tersebut.

**Tabel rekap yang disarankan untuk laporan:**

| Aspek | Jumlah Item | Jumlah Skor | Skor Maks | Persentase | Kategori |
| --- | --- | --- | --- | --- | --- |
| Fungsionalitas | 6 |  |  |  |  |
| Kemudahan Penggunaan | 5 |  |  |  |  |
| Tampilan Antarmuka | 4 |  |  |  |  |
| Isi dan Informasi | 4 |  |  |  |  |
| Kebermanfaatan | 3 |  |  |  |  |
| Kinerja Sistem | 3 |  |  |  |  |
| **Total** | **25** |  |  |  |  |

**Keterkaitan dengan pengujian yang sudah ada:** butir F1–F6 berpasangan dengan
skenario *black box* di `PENGUJIAN_BLACKBOX.md` (fitur dan validasi), sedangkan
butir U1–K3 mengukur penerimaan pengguna yang tidak tercakup pengujian fungsional.
