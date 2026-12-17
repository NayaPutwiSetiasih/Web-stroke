import joblib
import numpy as np
import pandas as pd
import os
import sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

from config import RIWAYAT_DIABETES_MAP

# Test model loading
model_path = 'model/model.pkl'
scaler_path = 'model/scaler.pkl'
fn_path = 'model/feature_names.pkl'

print("Files in model/:")
if os.path.exists('model'):
    for f in os.listdir('model'):
        print(f"  {f}")

# Load model
model = joblib.load(model_path)
scaler = joblib.load(scaler_path)
feature_names = joblib.load(fn_path)

print(f"\nModel type: {type(model).__name__}")
print(f"Scaler type: {type(scaler).__name__}")
print(f"Feature names: {feature_names}")
print(f"Model n_features: {model.n_features_in_}")

# Test inference with a sample patient
# Sample: usia=55, laki-laki=1, hipertensi=1, penyakit jantung=0, riwayat diabetes=Tidak, bmi=25.5
# Kadar glukosa mengikuti pemetaan Ya/Tidak yang dipakai aplikasi (config.RIWAYAT_DIABETES_MAP).
diabetes = 0
glucose = RIWAYAT_DIABETES_MAP[diabetes]
features = pd.DataFrame(
    [[55, 1, 1, 0, glucose, 25.5]],
    columns=feature_names
)
print(f"\nInput features:\n{features}")

# Scale numeric attributes only
numeric_cols = ['Usia', 'Kadar_Glukosa_Rata2', 'BMI']
features[numeric_cols] = scaler.transform(features[numeric_cols])
print(f"\nScaled features:\n{features}")

# Predict
proba = model.predict_proba(features)[0][1]
pred = model.predict(features)[0]

print(f"\nPrediction: {pred} (1=Stroke, 0=Non-Stroke)")
print(f"Probability: {proba*100:.1f}%")

# Verify column names match
train_cols = ['Usia', 'Jenis_Kelamin', 'Riwayat_Hipertensi',
              'Riwayat_Penyakit_Jantung', 'Kadar_Glukosa_Rata2', 'BMI']
print(f"\nTraining columns: {train_cols}")
print(f"Model expects {model.n_features_in_} features")
assert len(feature_names) == model.n_features_in_, "Feature count mismatch!"
assert feature_names == train_cols, "Feature names mismatch!"
print("All checks passed!")
