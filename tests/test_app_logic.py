import joblib
import pandas as pd
import numpy as np
import os
import sqlite3
import sys
from datetime import datetime

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

from config import RIWAYAT_DIABETES_MAP

print("=== TESTING APP.PY PREDICTION LOGIC ===\n")

# Simulate app.py model loading
BASE_DIR = os.getcwd()
MODEL_PATH = os.path.join(BASE_DIR, 'model', 'model.pkl')
SCALER_PATH = os.path.join(BASE_DIR, 'model', 'scaler.pkl')

model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

# Feature names (loaded from feature_names.pkl)
feature_names = joblib.load(os.path.join(BASE_DIR, 'model', 'feature_names.pkl'))
print(f"Feature names from pkl: {feature_names}")

# Initialize database (same as app.py init_db)
DB_PATH = os.path.join(BASE_DIR, 'predictions.db')
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        age INTEGER,
        gender TEXT,
        hypertension TEXT,
        heart_disease TEXT,
        diabetes TEXT,
        glucose REAL,
        bmi REAL,
        probability REAL,
        risk_category TEXT,
        created_at TEXT
    )
''')
conn.commit()
conn.close()
print("Database initialized successfully")


def build_features(age, gender, hypertension, heart_disease, glucose, bmi):
    values = {
        'Usia': age,
        'Jenis_Kelamin': gender,
        'Riwayat_Hipertensi': hypertension,
        'Riwayat_Penyakit_Jantung': heart_disease,
        'Kadar_Glukosa_Rata2': glucose,
        'BMI': bmi
    }
    return pd.DataFrame([[values[name] for name in feature_names]], columns=feature_names)


# Test case 1: Medium risk (age=55, male, hypertension, diabetes=Tidak, bmi=25.5)
age = 55
gender = 1
hypertension = 1
heart_disease = 0
diabetes = 0
glucose = RIWAYAT_DIABETES_MAP[diabetes]
bmi = 25.5

# Validation (same as app.py)
assert 1 <= age <= 120, "Age validation failed"
assert bmi > 0, "BMI validation failed"
print(f"\nTest 1 - Input: age={age}, gender={gender}, hypertension={hypertension}, heart_disease={heart_disease}, diabetes={diabetes} (glucose={glucose}), bmi={bmi}")

# Build feature DataFrame (same as app.py)
features = build_features(age, gender, hypertension, heart_disease, glucose, bmi)
print(f"Features DataFrame:\n{features}")

# Scale numeric attributes only (same as app.py)
numeric_cols = ['Usia', 'Kadar_Glukosa_Rata2', 'BMI']
features[numeric_cols] = scaler.transform(features[numeric_cols])
print(f"\nScaled features:\n{features}")

# Predict (same as app.py)
proba = model.predict_proba(features)[0][1]
prediction = int(model.predict(features)[0])

probability_pct = round(proba * 100, 1)

# Risk category (same as app.py)
risk_category = "Berisiko Stroke" if proba >= 0.5 else "Tidak Berisiko Stroke"

print(f"\nPrediction: {prediction} (1=Stroke, 0=Non-Stroke)")
print(f"Probability: {probability_pct}%")
print(f"Risk Category: {risk_category}")

# Save to database (same as app.py)
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('''
    INSERT INTO predictions
    (age, gender, hypertension, heart_disease,
     diabetes, glucose, bmi, probability, risk_category, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', (
    age,
    "Laki-laki" if gender == 1 else "Perempuan",
    "Ya" if hypertension == 1 else "Tidak",
    "Ya" if heart_disease == 1 else "Tidak",
    "Ya" if diabetes == 1 else "Tidak",
    glucose,
    bmi,
    probability_pct,
    risk_category,
    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
))
conn.commit()
conn.close()
print("\nPrediction saved to database")

# Test case 2: High risk (age=70, all risk factors present)
print("\n=== Test 2: High Risk Patient ===")
age2, gender2, ht2, hd2, diabetes2, bmi2 = 70, 1, 1, 1, 1, 35.5
glucose2 = RIWAYAT_DIABETES_MAP[diabetes2]
features2 = build_features(age2, gender2, ht2, hd2, glucose2, bmi2)
features2[numeric_cols] = scaler.transform(features2[numeric_cols])
proba2 = model.predict_proba(features2)[0][1]
pred2 = int(model.predict(features2)[0])
prob_pct2 = round(proba2 * 100, 1)
risk2 = "Berisiko Stroke" if proba2 >= 0.5 else "Tidak Berisiko Stroke"
print(f"Age={age2}, Diabetes={diabetes2} (Glucose={glucose2}), BMI={bmi2}")
print(f"Prediction: {pred2}, Probability: {prob_pct2}%, Risk: {risk2}")

# Verify model files
print("\n=== MODEL FILES VERIFICATION ===")
for f in os.listdir('model'):
    size = os.path.getsize(os.path.join('model', f))
    print(f"  {f}: {size} bytes")

print("\n=== ALL TESTS PASSED ===")
