const MODEL = {
    // MinMaxScaler parameters for ['Usia', 'Kadar_Glukosa_Rata2', 'BMI']
    scalerMin: [
        -0.009523809523809525,
        -0.04433704559781467,
        -0.15214180206794684
    ],
    scalerScale: [
        0.009523809523809525,
        0.002101281781886951,
        0.014771048744460856
    ],
    // LogisticRegression coefficients for:
    // ['Usia', 'Jenis_Kelamin', 'Riwayat_Hipertensi', 'Riwayat_Penyakit_Jantung', 'Kadar_Glukosa_Rata2', 'BMI']
    coef: [
        5.701220128848316,
        0.2746279208792999,
        1.6974994564103505,
        1.1195163458809063,
        6.022912900402741,
        -16.076488961616437
    ],
    intercept: -1.074992392829334
};

const AGE_BOUNDS = [1, 120];
const BMI_BOUNDS = [10, 80];
const RIWAYAT_DIABETES_MAP = { 0: 91.0, 1: 200.0 };
const RISK_THRESHOLD = 0.5;
const RISK_TIER_HIGH = 0.66;
const RISK_TIER_MEDIUM = 0.5;
const MAX_HISTORY_STORED = 500;

function getRecommendations(level) {
    if (level === 'Tinggi') {
        return [
            'Segera konsultasi dokter spesialis saraf.',
            'Kontrol tekanan darah dan gula darah secara rutin.',
            'Diskusikan terapi pengencer darah dengan dokter.',
            'Hindari merokok dan alkohol.',
            'Terapkan pola makan rendah garam dan tinggi serat.',
            'Olahraga ringan teratur sesuai anjuran dokter.'
        ];
    }
    if (level === 'Sedang') {
        return [
            'Konsultasikan faktor risiko Anda ke dokter.',
            'Periksa tekanan darah, glukosa, dan kolesterol secara berkala.',
            'Batasi konsumsi garam, gula, dan lemak jenuh.',
            'Olahraga 30 menit/hari, minimal 5 kali seminggu.',
            'Berhenti merokok dan batasi alkohol.',
            'Kelola stres dan cukupi waktu tidur.'
        ];
    }
    return [
        'Pertahankan pola makan sehat dan seimbang.',
        'Olahraga 30 menit/hari.',
        'Jaga berat badan (BMI) dalam rentang normal.',
        'Lakukan pemeriksaan kesehatan rutin untuk deteksi dini.',
        'Hindari merokok dan batasi alkohol.'
    ];
}

function predictStrokeProbability(data) {
    const glucose = RIWAYAT_DIABETES_MAP[data.diabetes];
    const scaledAge = data.age * MODEL.scalerScale[0] + MODEL.scalerMin[0];
    const scaledGlucose = glucose * MODEL.scalerScale[1] + MODEL.scalerMin[1];
    const scaledBmi = data.bmi * MODEL.scalerScale[2] + MODEL.scalerMin[2];

    const features = [
        scaledAge,
        data.gender,
        data.hypertension,
        data.heart_disease,
        scaledGlucose,
        scaledBmi
    ];

    let z = MODEL.intercept;
    for (let i = 0; i < features.length; i++) {
        z += features[i] * MODEL.coef[i];
    }
    return 1.0 / (1.0 + Math.exp(-z));
}

function formatWibTimestamp() {
    const now = new Date(Date.now() + 7 * 60 * 60 * 1000);
    return now.toISOString().replace('T', ' ').slice(0, 19);
}

function jsonResponse(payload, status = 200) {
    return new Response(JSON.stringify(payload), {
        status,
        headers: { 'Content-Type': 'application/json; charset=utf-8' }
    });
}

export async function onRequestPost(context) {
    try {
        const formData = await context.request.formData();

        const rawAge = String(formData.get('age') ?? '').trim();
        const rawGender = String(formData.get('gender') ?? '').trim();
        const rawHypertension = String(formData.get('hypertension') ?? '').trim();
        const rawHeartDisease = String(formData.get('heart_disease') ?? '').trim();
        const rawDiabetes = String(formData.get('diabetes') ?? '').trim();
        const rawBmi = String(formData.get('bmi') ?? '').trim();

        if (!rawAge || !rawGender || !rawHypertension || !rawHeartDisease || !rawDiabetes || !rawBmi) {
            return jsonResponse({ status: 'error', message: 'Data masukan tidak valid. Pastikan seluruh kolom terisi dengan benar.' }, 400);
        }

        const age = Number(rawAge);
        const gender = Number(rawGender);
        const hypertension = Number(rawHypertension);
        const heart_disease = Number(rawHeartDisease);
        const diabetes = Number(rawDiabetes);
        const bmi = Number(rawBmi);

        if (!Number.isInteger(age) || !Number.isInteger(gender) || !Number.isInteger(hypertension) || !Number.isInteger(heart_disease) || !Number.isInteger(diabetes) || Number.isNaN(bmi)) {
            return jsonResponse({ status: 'error', message: 'Data masukan tidak valid. Pastikan seluruh kolom terisi dengan benar.' }, 400);
        }

        if (!Number.isFinite(bmi)) {
            return jsonResponse({ status: 'error', message: 'BMI harus berupa angka yang valid.' }, 400);
        }
        if (age < AGE_BOUNDS[0] || age > AGE_BOUNDS[1]) {
            return jsonResponse({ status: 'error', message: 'Usia harus antara 1-120 tahun.' }, 400);
        }
        if (bmi <= 0) {
            return jsonResponse({ status: 'error', message: 'BMI harus lebih dari 0.' }, 400);
        }
        if (bmi < BMI_BOUNDS[0] || bmi > BMI_BOUNDS[1]) {
            return jsonResponse({ status: 'error', message: 'BMI harus antara 10-80.' }, 400);
        }
        if (gender !== 0 && gender !== 1) {
            return jsonResponse({ status: 'error', message: 'Jenis kelamin tidak valid.' }, 400);
        }
        if (hypertension !== 0 && hypertension !== 1) {
            return jsonResponse({ status: 'error', message: 'Riwayat hipertensi tidak valid.' }, 400);
        }
        if (heart_disease !== 0 && heart_disease !== 1) {
            return jsonResponse({ status: 'error', message: 'Riwayat penyakit jantung tidak valid.' }, 400);
        }
        if (diabetes !== 0 && diabetes !== 1) {
            return jsonResponse({ status: 'error', message: 'Riwayat diabetes tidak valid.' }, 400);
        }

        const data = { age, gender, hypertension, heart_disease, diabetes, bmi };
        const probabilitas = predictStrokeProbability(data);
        const probabilityPct = Math.round(probabilitas * 1000) / 10;
        const risk_category = probabilitas >= RISK_THRESHOLD ? 'Berisiko Stroke' : 'Tidak Berisiko Stroke';
        const risk_level = probabilitas >= RISK_TIER_HIGH ? 'Tinggi' : (probabilitas >= RISK_TIER_MEDIUM ? 'Sedang' : 'Rendah');
        const recommendation = getRecommendations(risk_level);

        const input_data = {
            age,
            gender: gender === 1 ? 'Laki-laki' : 'Perempuan',
            hypertension: hypertension === 1 ? 'Ya' : 'Tidak',
            heart_disease: heart_disease === 1 ? 'Ya' : 'Tidak',
            diabetes: diabetes === 1 ? 'Ya' : 'Tidak',
            bmi
        };

        if (context.env && context.env.DB) {
            await context.env.DB.prepare(
                'CREATE TABLE IF NOT EXISTS predictions (id INTEGER PRIMARY KEY AUTOINCREMENT, age INTEGER, gender TEXT, hypertension TEXT, heart_disease TEXT, diabetes TEXT, glucose REAL, bmi REAL, probability REAL, risk_category TEXT, created_at TEXT)'
            ).run();

            await context.env.DB.prepare(
                'INSERT INTO predictions (age, gender, hypertension, heart_disease, diabetes, glucose, bmi, probability, risk_category, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
            ).bind(
                age,
                input_data.gender,
                input_data.hypertension,
                input_data.heart_disease,
                input_data.diabetes,
                RIWAYAT_DIABETES_MAP[diabetes],
                bmi,
                probabilityPct,
                risk_category,
                formatWibTimestamp()
            ).run();

            await context.env.DB.prepare(
                'DELETE FROM predictions WHERE id NOT IN (SELECT id FROM predictions ORDER BY id DESC LIMIT ?)'
            ).bind(MAX_HISTORY_STORED).run();
        }

        return jsonResponse({
            status: 'success',
            probability: probabilityPct,
            risk_category,
            risk_level,
            recommendation,
            input_data
        });
    } catch (err) {
        console.error('Predict error:', err);
        return jsonResponse({ status: 'error', message: 'Terjadi kesalahan. Silakan coba lagi.' }, 500);
    }
}
