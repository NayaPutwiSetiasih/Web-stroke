import math
import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_wtf import CSRFProtect
import joblib
import pandas as pd

from config import (AGE_BOUNDS, BMI_BOUNDS, NUMERIC_COLS,
                    RIWAYAT_DIABETES_MAP, MAX_HISTORY_STORED, kategori_risiko,
                    level_risiko)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024  # batas ukuran request 1 MB
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(32)
csrf = CSRFProtect(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'model', 'model.pkl')
SCALER_PATH = os.path.join(BASE_DIR, 'model', 'scaler.pkl')
FEATURE_NAMES_PATH = os.path.join(BASE_DIR, 'model', 'feature_names.pkl')
DB_PATH = os.path.join(BASE_DIR, 'predictions.db')


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS predictions (id INTEGER PRIMARY KEY AUTOINCREMENT, age INTEGER, gender TEXT, hypertension TEXT, heart_disease TEXT, diabetes TEXT, glucose REAL, bmi REAL, probability REAL, risk_category TEXT, created_at TEXT)')
    columns = [row[1] for row in cursor.execute('PRAGMA table_info(predictions)').fetchall()]
    if 'diabetes' not in columns:
        cursor.execute('ALTER TABLE predictions ADD COLUMN diabetes TEXT')
    cursor.execute("UPDATE predictions SET diabetes = CASE WHEN glucose >= 126 THEN 'Ya' ELSE 'Tidak' END WHERE diabetes IS NULL")
    conn.commit()
    conn.close()


def get_recommendations(level):
    if level == 'Tinggi':
        return ['Segera konsultasi dokter spesialis saraf.', 'Kontrol tekanan darah dan gula darah secara rutin.', 'Diskusikan terapi pengencer darah dengan dokter.', 'Hindari merokok dan alkohol.', 'Terapkan pola makan rendah garam dan tinggi serat.', 'Olahraga ringan teratur sesuai anjuran dokter.']
    if level == 'Sedang':
        return ['Konsultasikan faktor risiko Anda ke dokter.', 'Periksa tekanan darah, glukosa, dan kolesterol secara berkala.', 'Batasi konsumsi garam, gula, dan lemak jenuh.', 'Olahraga 30 menit/hari, minimal 5 kali seminggu.', 'Berhenti merokok dan batasi alkohol.', 'Kelola stres dan cukupi waktu tidur.']
    return ['Pertahankan pola makan sehat dan seimbang.', 'Olahraga 30 menit/hari.', 'Jaga berat badan (BMI) dalam rentang normal.', 'Lakukan pemeriksaan kesehatan rutin untuk deteksi dini.', 'Hindari merokok dan batasi alkohol.']


class LRModel:
    def __init__(self, model_path, scaler_path, feature_names_path):
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.modelPath = model_path
        self.scalerPath = scaler_path
        self.featureNamesPath = feature_names_path

    def load(self):
        self.model = joblib.load(self.modelPath)
        self.scaler = joblib.load(self.scalerPath)
        self.feature_names = joblib.load(self.featureNamesPath)
        return self

    def preprocess(self, data):
        glucose = RIWAYAT_DIABETES_MAP[data['diabetes']]
        values = {
            'Usia': data['age'],
            'Jenis_Kelamin': data['gender'],
            'Riwayat_Hipertensi': data['hypertension'],
            'Riwayat_Penyakit_Jantung': data['heart_disease'],
            'Kadar_Glukosa_Rata2': glucose,
            'BMI': data['bmi']
        }
        features = pd.DataFrame([[values[name] for name in self.feature_names]], columns=self.feature_names)
        features[NUMERIC_COLS] = self.scaler.transform(features[NUMERIC_COLS])
        return features

    def predict(self, x):
        return float(self.model.predict_proba(x)[0][1])


class HasilPrediksi:
    def __init__(self, probabilitas):
        self.probabilitas = probabilitas
        self.klasifikasi = kategori_risiko(probabilitas)
        self.level = level_risiko(probabilitas)
        self.saranKesehatan = get_recommendations(self.level)

    def getKlasifikasi(self):
        return self.klasifikasi

    def getLevel(self):
        return self.level

    def getSaran(self):
        return self.saranKesehatan


class StrokePredictor:
    def __init__(self, model_path, scaler_path, feature_names_path, db_path):
        self.modelPath = model_path
        self.scalerPath = scaler_path
        self.db = db_path
        self.lrModel = LRModel(model_path, scaler_path, feature_names_path).load()

    def prosesInput(self, data):
        features = self.lrModel.preprocess(data)
        probabilitas = self.lrModel.predict(features)
        return HasilPrediksi(probabilitas)

    def tampilHasil(self, hasil):
        return {
            'probability': round(hasil.probabilitas * 100, 1),
            'risk_category': hasil.getKlasifikasi(),
            'risk_level': hasil.getLevel(),
            'recommendation': hasil.getSaran()
        }

    def simpanRiwayat(self, data, hasil):
        conn = sqlite3.connect(self.db)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO predictions (age, gender, hypertension, heart_disease, diabetes, glucose, bmi, probability, risk_category, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)', (data['age'], 'Laki-laki' if data['gender'] == 1 else 'Perempuan', 'Ya' if data['hypertension'] == 1 else 'Tidak', 'Ya' if data['heart_disease'] == 1 else 'Tidak', 'Ya' if data['diabetes'] == 1 else 'Tidak', RIWAYAT_DIABETES_MAP[data['diabetes']], data['bmi'], round(hasil.probabilitas * 100, 1), hasil.getKlasifikasi(), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        cursor.execute('DELETE FROM predictions WHERE id NOT IN (SELECT id FROM predictions ORDER BY id DESC LIMIT ?)', (MAX_HISTORY_STORED,))
        conn.commit()
        conn.close()


predictor = StrokePredictor(MODEL_PATH, SCALER_PATH, FEATURE_NAMES_PATH, DB_PATH)
init_db()


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/predict', methods=['POST'])
def predict():
    try:
        try:
            data = {
                'age': int(request.form.get('age', '')),
                'gender': int(request.form.get('gender', '')),
                'hypertension': int(request.form.get('hypertension', '')),
                'heart_disease': int(request.form.get('heart_disease', '')),
                'diabetes': int(request.form.get('diabetes', '')),
                'bmi': float(request.form.get('bmi', ''))
            }
        except (TypeError, ValueError):
            return jsonify({'status': 'error', 'message': 'Data masukan tidak valid. Pastikan seluruh kolom terisi dengan benar.'}), 400

        if not math.isfinite(data['bmi']):
            return jsonify({'status': 'error', 'message': 'BMI harus berupa angka yang valid.'}), 400
        if data['age'] < AGE_BOUNDS[0] or data['age'] > AGE_BOUNDS[1]:
            return jsonify({'status': 'error', 'message': 'Usia harus antara 1-120 tahun.'}), 400
        if data['bmi'] <= 0:
            return jsonify({'status': 'error', 'message': 'BMI harus lebih dari 0.'}), 400
        if data['bmi'] < BMI_BOUNDS[0] or data['bmi'] > BMI_BOUNDS[1]:
            return jsonify({'status': 'error', 'message': 'BMI harus antara 10-80.'}), 400
        if data['gender'] not in (0, 1):
            return jsonify({'status': 'error', 'message': 'Jenis kelamin tidak valid.'}), 400
        if data['hypertension'] not in (0, 1):
            return jsonify({'status': 'error', 'message': 'Riwayat hipertensi tidak valid.'}), 400
        if data['heart_disease'] not in (0, 1):
            return jsonify({'status': 'error', 'message': 'Riwayat penyakit jantung tidak valid.'}), 400
        if data['diabetes'] not in (0, 1):
            return jsonify({'status': 'error', 'message': 'Riwayat diabetes tidak valid.'}), 400

        hasil = predictor.prosesInput(data)
        predictor.simpanRiwayat(data, hasil)
        result = predictor.tampilHasil(hasil)
        result['status'] = 'success'
        result['input_data'] = {'age': data['age'], 'gender': 'Laki-laki' if data['gender'] == 1 else 'Perempuan', 'hypertension': 'Ya' if data['hypertension'] == 1 else 'Tidak', 'heart_disease': 'Ya' if data['heart_disease'] == 1 else 'Tidak', 'diabetes': 'Ya' if data['diabetes'] == 1 else 'Tidak', 'bmi': data['bmi']}
        return jsonify(result)
    except Exception as e:
        print(f'Error: {e}')
        return jsonify({'status': 'error', 'message': 'Terjadi kesalahan. Silakan coba lagi.'}), 500


@app.route('/prediction')
def prediction():
    return render_template('prediction.html')


@app.route('/history')
def history():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute('SELECT id, age, gender, hypertension, heart_disease, diabetes, glucose, bmi, probability, risk_category, created_at FROM predictions ORDER BY id DESC LIMIT 100').fetchall()
    conn.close()
    return render_template('history.html', riwayat=rows)


@app.route('/history/delete/<int:prediction_id>', methods=['POST'])
def delete_history(prediction_id):
    conn = sqlite3.connect(DB_PATH)
    conn.execute('DELETE FROM predictions WHERE id = ?', (prediction_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('history'))


@app.route('/information')
def information():
    return render_template('information.html')


@app.route('/consultation')
def consultation():
    return render_template('consultation.html')


if __name__ == '__main__':
    app.run(debug=False)
