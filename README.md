# StrokePredict

Sistem Decision Support berbasis web untuk prediksi dini risiko stroke menggunakan Machine Learning (Logistic Regression), dilengkapi fitur konsultasi interaktif berbasis aturan (rule-based).

## Fitur

- Prediksi risiko stroke dari data: usia, jenis kelamin, hipertensi, penyakit jantung, riwayat diabetes, dan BMI.
- Hasil prediksi berupa probabilitas, kategori risiko (Berisiko / Tidak Berisiko Stroke), dan rekomendasi kesehatan.
- Konsultasi interaktif (chatbot rule-based) dengan pencocokan kata kunci di sisi JavaScript.
- Halaman informasi/edukasi stroke.
- Riwayat hasil prediksi tersimpan otomatis di SQLite dan dapat dilihat pada halaman Riwayat.
- Setiap prediksi pada halaman Riwayat dapat dihapus satu per satu.

## Teknologi

- **Backend**: Flask (Python)
- **Machine Learning**: scikit-learn (Logistic Regression), joblib, pandas
- **Frontend**: HTML, Bootstrap 5, JavaScript
- **Database**: SQLite

## Struktur Proyek

```
StrokePredict/
├─ app.py                    # Aplikasi Flask (kelas: LRModel, HasilPrediksi, StrokePredictor)
├─ train_model.py            # Pelatihan model + evaluasi
├─ generate_figures.py       # Membuat ulang gambar evaluasi di figures/
├─ config.py                 # Konstanta bersama (fitur, threshold, batas outlier, retensi)
├─ requirements.txt
├─ pytest.ini                # Konfigurasi pytest
├─ model/                    # model.pkl, scaler.pkl, feature_names.pkl, metadata.json
├─ templates/                # Halaman Jinja2
│  └─ components/            # navbar, footer
├─ static/                   # css/ dan js/
├─ tests/                    # Skrip verifikasi
├─ data_stroke.xlsx          # Data latih stroke: 3.203 RS + 249 Kaggle
├─ data_non_stroke.xlsx      # Data latih non-stroke: 4.861 Kaggle
├─ figures/                  # Gambar evaluasi model + tangkapan layar antarmuka
├─ predictions.db            # dibuat otomatis saat aplikasi dijalankan
├─ setup_venv.bat
└─ run_train.bat
```

## Instalasi

```
setup_venv.bat
```

Atau manual:

```
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

## Menjalankan Aplikasi

```
venv\Scripts\python.exe app.py
```

Lalu buka <http://127.0.0.1:5000>.

## Melatih Ulang Model

```
run_train.bat
```

Atau `venv\Scripts\python.exe train_model.py`. Hasil evaluasi tersimpan di `train_result.txt` dan model di `model/`.

Untuk membuat ulang seluruh gambar evaluasi (confusion matrix, kurva ROC/PR, kurva threshold, koefisien, distribusi sumber data):

```
venv\Scripts\python.exe generate_figures.py
```

Skrip ini memakai model yang sudah tersimpan, mereproduksi pembagian data latih/uji yang sama, lalu memverifikasi metriknya terhadap `model/metadata.json` sebelum menulis gambar. Jika model belum dilatih ulang atau data berubah, skrip berhenti dengan pesan galat agar gambar tidak pernah tidak sinkron dengan model.

## Endpoint

| Method | Route          | Keterangan                                          |
| ------ | -------------- | --------------------------------------------------- |
| GET    | `/`            | Beranda                                             |
| GET    | `/prediction`  | Form input data prediksi                            |
| POST   | `/predict`     | Memproses form dan mengembalikan hasil dalam JSON   |
| GET    | `/information` | Informasi stroke                                    |
| GET    | `/consultation`| Konsultasi interaktif (chatbot)                     |
| GET    | `/history`     | Riwayat hasil prediksi (100 terakhir)               |
| POST   | `/history/delete/<id>` | Hapus satu baris riwayat prediksi            |

Alur prediksi: browser mengirim form via `fetch` -> `POST /predict` -> preprocessing -> Logistic Regression -> simpan riwayat ke SQLite -> respons JSON -> browser menampilkan hasil.

## Catatan

- Threshold klasifikasi 0.5 (probabilitas >= 0.5 diklasifikasikan "Berisiko Stroke").
- MinMaxScaler hanya diterapkan pada fitur numerik (`Usia`, `Kadar_Glukosa_Rata2`, `BMI`).
- Data latih (`train_model.py`) berasal dari `data_stroke.xlsx` (kelas stroke: 3.203 pasien RS + 249 Kaggle) dan `data_non_stroke.xlsx` (kelas non-stroke: 4.861 Kaggle). Data asli RS tetap dipakai, tidak dihilangkan.
- Alur jumlah data: 8.313 baris asli → 8.211 setelah penyaringan nilai di luar batas domain → **8.210** setelah 1 baris berkategori `Jenis_Kelamin = "Lainnya"` (tanpa padanan encoding) dikeluarkan. Sebanyak 202 nilai BMI kosong diimputasi dengan median data latih (25,0). Pembagian stratified 80:20: 6.568 latih / 1.642 uji.
- Fitur model (6): `Usia`, `Jenis_Kelamin`, `Riwayat_Hipertensi`, `Riwayat_Penyakit_Jantung`, `Kadar_Glukosa_Rata2`, `BMI`. Status merokok tidak dipakai karena data RS tidak memilikinya — jika dipakai, seluruh baris RS kosong dan menimbulkan kebocoran (leakage).
- Kelas tidak seimbang. Pelatihan memakai `class_weight='balanced'`. Hasil: akurasi ±0,84, ROC-AUC ±0,91, AUC-PR ±0,86, Brier score ±0,12, recall kelas stroke ±0,85.
- Ambang klasifikasi aplikasi diatur pada `RISK_THRESHOLD` di `config.py`. Menurunkan ambang (mis. 0,40) menaikkan recall kelas stroke dengan konsekuensi precision turun.
- Rekomendasi kesehatan bertingkat berdasarkan probabilitas: **Rendah** (< 0,50), **Sedang** (0,50–0,66), **Tinggi** (≥ 0,66). Ambang diatur pada `RISK_TIER_MEDIUM`/`RISK_TIER_HIGH` di `config.py`; `risk_category` tetap biner (Berisiko / Tidak Berisiko).
- Riwayat prediksi dibatasi maksimal `MAX_HISTORY_STORED` (500) baris terbaru — baris lama dihapus otomatis demi privasi dan ukuran file.
- `model/metadata.json` menyimpan tanggal latih, versi pustaka, hyperparameter, metrik, jumlah baris yang dibuang karena kategori tidak terpetakan, jumlah BMI yang diimputasi, serta median glukosa data latih dan `RIWAYAT_DIABETES_MAP` yang dipakai aplikasi.
- Form prediksi dilindungi CSRF (Flask-WTF). Saat dijalankan di server, set variabel lingkungan `SECRET_KEY` agar token CSRF stabil antar-restart.
- Catatan metodologis: populasi RS dan Kaggle berbeda (rerata usia 61,4 vs 43,6 tahun; glukosa 144,9 vs 106,3 mg/dL; BMI 23,4 vs 29,0). Fitur klinis bahkan dapat memprediksi asal data (RS vs Kaggle) dengan ROC-AUC 0,913, dan ablation menunjukkan performa turun ke ROC-AUC 0,799 bila dilatih tanpa data RS — indikasi sebagian sinyal berasal dari perbedaan sumber data, bukan sepenuhnya faktor risiko stroke.
- Encoding data kategorikal: `Jenis_Kelamin` {Laki-laki: 1, Perempuan: 0}; `Riwayat_Hipertensi`, `Riwayat_Penyakit_Jantung`, dan `Riwayat_Diabetes` {Ya: 1, Tidak: 0}.
- Form prediksi memakai jawaban **Ya/Tidak** untuk riwayat diabetes (bukan angka mg/dL), atas permintaan validator ahli. Jawaban dipetakan ke fitur `Kadar_Glukosa_Rata2` lewat `RIWAYAT_DIABETES_MAP` di `config.py`: **Tidak = 91 mg/dL** (median non-diabetes data latih) dan **Ya = 200 mg/dL**. Model tetap memakai fitur glukosa numerik seperti saat pelatihan.
- Nilai **Ya = 200 mg/dL** dipilih secara sengaja, bukan dari median. Median kelompok diabetes data latih adalah 168 mg/dL, tetapi memakai nilai tersebut membuat seluruh 185 pasien dengan glukosa ≥ 200 mg/dL (11,3% data uji) memperoleh probabilitas **lebih rendah** (rata-rata −0,092), sehingga 20 pasien bergeser dari "Berisiko" menjadi "Tidak Berisiko" — 11 di antaranya benar-benar stroke. Dengan 200 mg/dL (batas atas rentang diabetes PERKENI, persentil 68,5 kelompok diabetes), **recall kelas stroke naik 0,847 → 0,865**, stroke yang terlewat turun **104 → 92**, dan pasien yang turun kategori berkurang **20 → 11**. Dibandingkan pemetaan 168, kenaikan ke 200 tidak menurunkan satu pasien pun — semua pergeserannya menaikkan deteksi. Metrik skenario aplikasi ini tersimpan di `model/metadata.json` (`app_mapping_metrics`) dan dicetak pada `train_result.txt`.
- `predictions.db` dibuat otomatis saat aplikasi dijalankan. Kolom `diabetes` ditambahkan otomatis pada DB versi lama (`ALTER TABLE`), dan baris lama diisi berdasarkan glukosa tersimpan (>= 126 mg/dL = Ya).
- Aplikasi berjalan dengan `debug=False`.

## Pengujian

Tabel pengujian Black Box ada di [PENGUJIAN_BLACKBOX.md](PENGUJIAN_BLACKBOX.md).

```
venv\Scripts\python.exe -m pytest        # test otomatis (route, validasi, CSRF, metadata model)
```
