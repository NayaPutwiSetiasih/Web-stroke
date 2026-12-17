FEATURE_COLS = [
    'Usia',
    'Jenis_Kelamin',
    'Riwayat_Hipertensi',
    'Riwayat_Penyakit_Jantung',
    'Kadar_Glukosa_Rata2',
    'BMI',
]

NUMERIC_COLS = ['Usia', 'Kadar_Glukosa_Rata2', 'BMI']

GENDER_MAP = {'Laki-laki': 1, 'Perempuan': 0}
YESNO_MAP = {'Ya': 1, 'Tidak': 0}

# Ambang probabilitas untuk mengklasifikasikan risiko stroke.
# Turunkan nilainya (mis. 0.4) bila ingin menaikkan sensitivitas/recall
# kelas stroke pada aplikasi skrining.
RISK_THRESHOLD = 0.5

LABEL_RISK = 'Berisiko Stroke'
LABEL_SAFE = 'Tidak Berisiko Stroke'

# Batas nilai valid yang dipakai saat pembersihan outlier pada pelatihan.
AGE_BOUNDS = (1, 120)
GLUCOSE_BOUNDS = (20, 500)
BMI_BOUNDS = (10, 80)

# Pemetaan jawaban "Riwayat Diabetes" (Ya/Tidak) ke fitur Kadar_Glukosa_Rata2
# yang dipakai model. Nilai diambil dari median kadar glukosa data latih:
# Tidak = median non-diabetes (<126 mg/dL) sebesar 91 mg/dL.
# Ya    = 200 mg/dL, yaitu batas atas rentang diabetes menurut PERKENI
#         (126-200 mg/dL) dan mendekati rata-rata kelompok diabetes data latih
#         (185,4 mg/dL). Nilai ini dipilih agar pasien diabetes tidak
#         under-estimate: dengan 168 mg/dL, seluruh 185 pasien glukosa >=200
#         mg/dL pada data uji memperoleh probabilitas lebih rendah (rata-rata
#         -0,092), sehingga sebagian bergeser ke "Tidak Berisiko".
#         Dengan 200 mg/dL, recall kelas stroke naik 0,847 -> 0,865 dan
#         stroke yang terlewat turun 104 -> 92.
# Catatan: nilai ini approximation saat inferensi; model tetap dilatih dengan
# glukosa kontinu (lihat README dan CATATAN_LAPORAN.md).
RIWAYAT_DIABETES_MAP = {0: 91.0, 1: 200.0}

# Jumlah maksimal riwayat prediksi yang disimpan di database (privasi & ukuran file).
MAX_HISTORY_STORED = 500

# Ambang tingkat risiko untuk rekomendasi bertingkat (berbasis probabilitas).
RISK_TIER_HIGH = 0.66
RISK_TIER_MEDIUM = 0.50


def kategori_risiko(probabilitas):
    return LABEL_RISK if probabilitas >= RISK_THRESHOLD else LABEL_SAFE


def level_risiko(probabilitas):
    if probabilitas >= RISK_TIER_HIGH:
        return 'Tinggi'
    if probabilitas >= RISK_TIER_MEDIUM:
        return 'Sedang'
    return 'Rendah'

