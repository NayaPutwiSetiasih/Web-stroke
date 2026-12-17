import pandas as pd
import numpy as np
import joblib
import json
import datetime
import sklearn
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import MinMaxScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             roc_auc_score, average_precision_score, brier_score_loss,
                             precision_score, recall_score, f1_score)
import io
import sys
import os

from config import (FEATURE_COLS, NUMERIC_COLS, GENDER_MAP, YESNO_MAP,
                    AGE_BOUNDS, GLUCOSE_BOUNDS, BMI_BOUNDS, RIWAYAT_DIABETES_MAP)

STROKE_PATH = 'data_stroke.xlsx'
NON_STROKE_PATH = 'data_non_stroke.xlsx'

CATEGORICAL_COLS = ['Jenis_Kelamin', 'Riwayat_Hipertensi', 'Riwayat_Penyakit_Jantung']

output = io.StringIO()
sys.stdout = output

try:
    df_stroke = pd.read_excel(STROKE_PATH)
    df_non = pd.read_excel(NON_STROKE_PATH)

    print('=== DATA ASLI ===')
    print('Data stroke:', df_stroke.shape)
    print('Data non-stroke:', df_non.shape)
    df = pd.concat([df_stroke, df_non], ignore_index=True)
    print('Total data:', df.shape)
    print('\nKomposisi sumber (Sumber x label):')
    print(pd.crosstab(df['Sumber'], df['label']).to_string())

    # === Pra-pemrosesan Data (sesuai metodologi TA) ===

    # Data cleaning: konversi numerik. BMI yang kosong TIDAK diimputasi di sini,
    # melainkan nanti memakai median dari data latih saja (menghindari kebocoran data uji).
    for col in ['Usia', 'Kadar_Glukosa_Rata2', 'BMI']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    print('\nMissing values sebelum pembersihan:')
    print(df[FEATURE_COLS + ['label']].isnull().sum().to_string())

    # Cross-check ambang outlier: bandingkan batas domain (fisiologis) dengan metode IQR (1,5x).
    # Batas domain dipakai karena rentangnya fisiologis dan tidak membuang nilai yang wajar.
    print('\n=== CEK AMBANG OUTLIER (domain vs IQR) ===')
    for col, (lo, hi) in [('Usia', AGE_BOUNDS), ('Kadar_Glukosa_Rata2', GLUCOSE_BOUNDS), ('BMI', BMI_BOUNDS)]:
        series = df[col].dropna()
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        iqr_lo, iqr_hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n_domain = int(((series < lo) | (series > hi)).sum())
        n_iqr = int(((series < iqr_lo) | (series > iqr_hi)).sum())
        print('%s: domain [%g, %g] -> %d outlier | IQR [%.1f, %.1f] -> %d outlier' % (
            col, lo, hi, n_domain, iqr_lo, iqr_hi, n_iqr))

    n_before = len(df)
    # Baris dengan BMI kosong tetap dipertahankan (akan diimputasi dari median data latih);
    # hanya nilai BMI yang berada di luar rentang wajar yang dibuang.
    df = df[df['BMI'].isna() | ((df['BMI'] >= BMI_BOUNDS[0]) & (df['BMI'] <= BMI_BOUNDS[1]))]
    df = df[(df['Kadar_Glukosa_Rata2'] >= GLUCOSE_BOUNDS[0]) & (df['Kadar_Glukosa_Rata2'] <= GLUCOSE_BOUNDS[1])]
    df = df[(df['Usia'] >= AGE_BOUNDS[0]) & (df['Usia'] <= AGE_BOUNDS[1])]
    print(f'\nJumlah baris sebelum pembersihan outlier: {n_before}')
    print(f'Jumlah baris setelah pembersihan outlier: {len(df)}')

    # === ANALISIS SUMBER DATA (uji potensi confounding antar sumber) ===
    print('\n=== PERBANDINGAN DISTRIBUSI FITUR PER SUMBER DATA ===')
    print(df.groupby('Sumber')[['Usia', 'Kadar_Glukosa_Rata2', 'BMI']].agg(['mean', 'std']).round(2).to_string())

    # Seleksi atribut + label encoding untuk data kategorikal (kolom Sumber dipertahankan untuk analisis)
    data = pd.DataFrame({
        'Usia': df['Usia'],
        'Jenis_Kelamin': df['Jenis_Kelamin'].map(GENDER_MAP),
        'Riwayat_Hipertensi': df['Riwayat_Hipertensi'].map(YESNO_MAP),
        'Riwayat_Penyakit_Jantung': df['Riwayat_Penyakit_Jantung'].map(YESNO_MAP),
        'Kadar_Glukosa_Rata2': df['Kadar_Glukosa_Rata2'],
        'BMI': df['BMI'],
        'label': df['label'],
        'Sumber': df['Sumber']
    })
    # Drop baris yang tidak lengkap, kecuali BMI (diimputasi dari median data latih).
    data = data.dropna(subset=['Usia'] + CATEGORICAL_COLS + ['Kadar_Glukosa_Rata2']).reset_index(drop=True)

    print('\nEncoding data kategorikal:')
    print('Jenis_Kelamin           :', GENDER_MAP)
    print('Riwayat_Hipertensi      :', YESNO_MAP)
    print('Riwayat_Penyakit_Jantung:', YESNO_MAP)

    # Laporkan baris yang terbuang karena nilai kategorikal tidak memiliki padanan encoding
    # (mis. Jenis_Kelamin = "Lainnya" pada data Kaggle) agar selisih jumlah baris dapat ditelusuri.
    n_sebelum_encoding = len(df)
    n_setelah_encoding = len(data)
    n_dibuang = n_sebelum_encoding - n_setelah_encoding
    print('\nJumlah baris sebelum encoding kategori: %d' % n_sebelum_encoding)
    print('Jumlah baris setelah encoding kategori: %d' % n_setelah_encoding)
    print('Baris dibuang karena kategori tidak terpetakan: %d' % n_dibuang)
    if n_dibuang:
        tidak_terpetakan = df[
            ~df['Jenis_Kelamin'].isin(GENDER_MAP)
            | ~df['Riwayat_Hipertensi'].isin(YESNO_MAP)
            | ~df['Riwayat_Penyakit_Jantung'].isin(YESNO_MAP)
        ]
        for col in ['Jenis_Kelamin', 'Riwayat_Hipertensi', 'Riwayat_Penyakit_Jantung']:
            nilai = tidak_terpetakan.loc[~tidak_terpetakan[col].isin(
                GENDER_MAP if col == 'Jenis_Kelamin' else YESNO_MAP), col].unique()
            if len(nilai):
                print('  %s tidak terpetakan: %s' % (col, list(nilai)))

    print('\nDistribusi kelas:')
    print('Label 1 (stroke):', int((data['label'] == 1).sum()))
    print('Label 0 (non-stroke):', int((data['label'] == 0).sum()))

    # Uji confounding: seberapa mudah fitur klinis memprediksi asal data (RS vs Kaggle)?
    # Jika ROC-AUC mendekati 1, fitur membawa informasi sumber data -> berpotensi confounding.
    src_frame = data.copy()
    src_frame['BMI'] = src_frame['BMI'].fillna(src_frame['BMI'].median())
    X_src = src_frame[FEATURE_COLS].copy()
    X_src[NUMERIC_COLS] = MinMaxScaler().fit_transform(X_src[NUMERIC_COLS])
    y_src = (src_frame['Sumber'] == 'RS').astype(int)
    src_auc = cross_val_score(
        LogisticRegression(max_iter=1000, class_weight='balanced'),
        X_src, y_src, cv=5, scoring='roc_auc'
    )
    print('\n=== UJI PREDIKSI ASAL DATA (RS vs Kaggle) DARI FITUR KLINIS ===')
    print('ROC-AUC rata-rata (5-fold): %.4f' % src_auc.mean())
    print('(AUC mendekati 1,0 menandakan fitur mudah memisahkan sumber data -> indikasi confounding.)')

    X = data[FEATURE_COLS]
    y = data['label']
    sumber = data['Sumber']

    # Pembagian data training/testing (stratified 80/20)
    X_train, X_test, y_train, y_test, sumber_train, sumber_test = train_test_split(
        X, y, sumber, test_size=0.2, random_state=42, stratify=y
    )

    # Imputasi BMI memakai median dari DATA LATIH saja (bukan seluruh data),
    # lalu nilai median yang sama diterapkan ke data uji.
    bmi_train_median = X_train['BMI'].median()
    n_bmi_missing_train = int(X_train['BMI'].isna().sum())
    n_bmi_missing_test = int(X_test['BMI'].isna().sum())
    X_train = X_train.copy()
    X_test = X_test.copy()
    X_train['BMI'] = X_train['BMI'].fillna(bmi_train_median)
    X_test['BMI'] = X_test['BMI'].fillna(bmi_train_median)

    print('\nData training:', len(X_train), '| Data testing:', len(X_test))
    print('Median BMI data latih (untuk imputasi):', bmi_train_median)
    print('Nilai BMI kosong yang diimputasi - train: %d | test: %d | total: %d' % (
        n_bmi_missing_train, n_bmi_missing_test, n_bmi_missing_train + n_bmi_missing_test))

    # Verifikasi akhir: pastikan tidak ada missing value tersisa pada data latih maupun uji.
    n_missing_train = int(X_train.isnull().sum().sum())
    n_missing_test = int(X_test.isnull().sum().sum())
    print('Missing value tersisa - train: %d | test: %d' % (n_missing_train, n_missing_test))
    assert n_missing_train == 0 and n_missing_test == 0, 'Masih ada missing value pada data latih/uji.'

    # Cek konsistensi RIWAYAT_DIABETES_MAP (dipakai aplikasi untuk input Ya/Tidak)
    # terhadap sebaran kadar glukosa pada DATA LATIH, memakai ambang diabetes 126 mg/dL.
    # Nilai "Tidak" harus sama dengan median non-diabetes, sedangkan nilai "Ya" harus
    # berada di dalam rentang diabetes dan tidak lebih rendah daripada mediannya,
    # agar pasien diabetes tidak memperoleh probabilitas yang lebih rendah dari semestinya.
    glucose_train = X_train['Kadar_Glukosa_Rata2']
    median_non_diabetes = float(glucose_train[glucose_train < 126].median())
    median_diabetes = float(glucose_train[glucose_train >= 126].median())
    mean_diabetes = float(glucose_train[glucose_train >= 126].mean())
    diabet = glucose_train[glucose_train >= 126]
    pct_diabetes = float((diabet <= RIWAYAT_DIABETES_MAP[1]).mean() * 100)

    print('\n=== CEK PEMETAAN RIWAYAT DIABETES ===')
    print('Data latih, glukosa < 126 mg/dL : median %.1f | mean %.1f | n %d' % (
        median_non_diabetes, float(glucose_train[glucose_train < 126].mean()),
        int((glucose_train < 126).sum())))
    print('Data latih, glukosa >= 126 mg/dL: median %.1f | mean %.1f | n %d' % (
        median_diabetes, mean_diabetes, int(len(diabet))))
    print('Mapping config.py               : Tidak=%s | Ya=%s' % (
        RIWAYAT_DIABETES_MAP[0], RIWAYAT_DIABETES_MAP[1]))
    print('Nilai "Ya" berada pada persentil %.1f kelompok diabetes.' % pct_diabetes)

    if round(median_non_diabetes) != RIWAYAT_DIABETES_MAP[0]:
        print('PERINGATAN: nilai "Tidak" (%s) tidak sama dengan median non-diabetes (%.1f).' % (
            RIWAYAT_DIABETES_MAP[0], median_non_diabetes))
    elif not (126 <= RIWAYAT_DIABETES_MAP[1] <= GLUCOSE_BOUNDS[1]):
        print('PERINGATAN: nilai "Ya" (%s) berada di luar rentang diabetes 126-%d mg/dL.' % (
            RIWAYAT_DIABETES_MAP[1], GLUCOSE_BOUNDS[1]))
    elif RIWAYAT_DIABETES_MAP[1] < median_diabetes:
        print('PERINGATAN: nilai "Ya" (%s) lebih rendah daripada median diabetes (%.1f), '
              'berisiko under-estimate.' % (RIWAYAT_DIABETES_MAP[1], median_diabetes))
    else:
        print('Hasil: pemetaan sesuai (Tidak = median non-diabetes, Ya berada di rentang diabetes).')

    # Normalisasi data numerik dengan MinMaxScaler (fit hanya pada data latih)
    scaler = MinMaxScaler()
    X_train_scaled = X_train.copy()
    X_test_scaled = X_test.copy()
    X_train_scaled[NUMERIC_COLS] = scaler.fit_transform(X_train[NUMERIC_COLS])
    X_test_scaled[NUMERIC_COLS] = scaler.transform(X_test[NUMERIC_COLS])

    # Pelatihan model Logistic Regression (regulasi L2 / default) + optimasi hiperparameter 5-fold cross-validation.
    # class_weight='balanced' dipakai karena distribusi kelas tidak seimbang.
    # scoring='roc_auc' dipilih (bukan 'accuracy') agar pemilihan hiperparameter tidak
    # didominasi kelas mayoritas dan tetap mengutamakan kemampuan diskriminasi kelas stroke.
    param_grid = {
        'C': [0.01, 0.1, 1, 10, 100],
        'solver': ['liblinear', 'lbfgs'],
        'max_iter': [1000, 2000, 5000]
    }
    grid_search = GridSearchCV(
        LogisticRegression(random_state=42, class_weight='balanced'),
        param_grid,
        cv=5,
        scoring='roc_auc',
        n_jobs=-1
    )
    grid_search.fit(X_train_scaled, y_train)

    best_index = grid_search.best_index_

    print('\n=== OPTIMASI HIPERPARAMETER (5-FOLD CROSS-VALIDATION) ===')
    print('Metrik optimasi: ROC-AUC')
    print('Best parameters:', grid_search.best_params_)
    print('Best CV ROC-AUC:', grid_search.best_score_)
    print('Std dev CV ROC-AUC: %.4f' % grid_search.cv_results_['std_test_score'][best_index])

    model = grid_search.best_estimator_

    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]

    # Evaluasi: accuracy dan confusion matrix sebagai metrik utama sesuai metodologi TA.
    # Karena data tidak seimbang (stroke adalah kelas minoritas), ditambahkan ROC-AUC,
    # AUC-PR, Brier score, dan recall kelas stroke sebagai metrik pelengkap.
    print('\n=== EVALUASI MODEL ===')
    print('Accuracy:', accuracy_score(y_test, y_pred))
    print('ROC-AUC:', roc_auc_score(y_test, y_prob))
    print('AUC-PR (Average Precision):', average_precision_score(y_test, y_prob))
    print('Brier score:', brier_score_loss(y_test, y_prob))
    print('\nClassification Report:')
    print(classification_report(y_test, y_pred, target_names=['Non-Stroke', 'Stroke']))
    print('Confusion Matrix:')
    print(confusion_matrix(y_test, y_pred))

    # Simulasi kondisi aplikasi: pengguna hanya dapat menjawab Riwayat Diabetes Ya/Tidak,
    # sehingga glukosa pada data uji diganti nilai RIWAYAT_DIABETES_MAP.
    # Hasilnya dilaporkan agar selisih performa antara model murni dan aplikasi terukur.
    X_app = X_test_scaled.copy()
    is_diabetes = (X_test['Kadar_Glukosa_Rata2'] >= 126).to_numpy()
    glucose_idx = NUMERIC_COLS.index('Kadar_Glukosa_Rata2')
    g_min = scaler.data_min_[glucose_idx]
    g_max = scaler.data_max_[glucose_idx]
    mapped_raw = np.where(is_diabetes, RIWAYAT_DIABETES_MAP[1], RIWAYAT_DIABETES_MAP[0])
    X_app['Kadar_Glukosa_Rata2'] = (mapped_raw - g_min) / (g_max - g_min)
    y_prob_app = model.predict_proba(X_app)[:, 1]
    y_pred_app = (y_prob_app >= 0.5).astype(int)

    _, fp_cont, fn_cont, _ = confusion_matrix(y_test, y_pred).ravel()
    _, fp_app, fn_app, _ = confusion_matrix(y_test, y_pred_app).ravel()
    app_metrics = {
        'accuracy': float(accuracy_score(y_test, y_pred_app)),
        'roc_auc': float(roc_auc_score(y_test, y_prob_app)),
        'recall_stroke': float(recall_score(y_test, y_pred_app)),
        'precision_stroke': float(precision_score(y_test, y_pred_app)),
        'false_negative': int(fn_app),
        'false_positive': int(fp_app),
        'baseline_false_negative': int(fn_cont),
        'baseline_false_positive': int(fp_cont),
        'category_identical_pct': float((y_pred == y_pred_app).mean() * 100),
    }
    print('\n=== SIMULASI KONDISI APLIKASI (input Ya/Tidak, bukan glukosa kontinu) ===')
    print('Mapping dipakai: Tidak=%s mg/dL | Ya=%s mg/dL' % (
        RIWAYAT_DIABETES_MAP[0], RIWAYAT_DIABETES_MAP[1]))
    print('Metrik              | Glukosa kontinu | Input Ya/Tidak')
    print('Accuracy            | %.4f          | %.4f' % (
        accuracy_score(y_test, y_pred), app_metrics['accuracy']))
    print('ROC-AUC             | %.4f          | %.4f' % (
        roc_auc_score(y_test, y_prob), app_metrics['roc_auc']))
    print('Recall (stroke)     | %.4f          | %.4f' % (
        recall_score(y_test, y_pred), app_metrics['recall_stroke']))
    print('Precision (stroke)  | %.4f          | %.4f' % (
        precision_score(y_test, y_pred), app_metrics['precision_stroke']))
    print('Stroke terlewat(FN) | %d             | %d' % (fn_cont, fn_app))
    print('Positif palsu (FP)  | %d             | %d' % (fp_cont, fp_app))
    print('Kategori identik    | -               | %.2f%%' % app_metrics['category_identical_pct'])

    # Analisis ambang batas (threshold): menurunkan threshold menaikkan recall/sensitivitas
    # kelas stroke dengan konsekuensi precision turun. Berguna untuk penentuan ambang aplikasi.
    print('\n=== ANALISIS AMBANG BATAS (THRESHOLD) ===')
    print('Threshold | Recall(stroke) | Precision(stroke) | F1(stroke) | Accuracy')
    for thr in [0.5, 0.45, 0.4, 0.35, 0.3]:
        y_pred_thr = (y_prob >= thr).astype(int)
        print('%.2f      | %.3f          | %.3f             | %.3f      | %.3f' % (
            thr,
            recall_score(y_test, y_pred_thr),
            precision_score(y_test, y_pred_thr),
            f1_score(y_test, y_pred_thr),
            accuracy_score(y_test, y_pred_thr)
        ))

    print('\n=== FEATURE IMPORTANCE (Coefficients) ===')
    for name, coef in zip(FEATURE_COLS, model.coef_[0]):
        print(f'{name}: {coef:.4f}')

    # Perbandingan strategi penanganan ketidakseimbangan kelas pada data uji.
    # Model yang disimpan tetap memakai class_weight='balanced' (konfigurasi utama TA);
    # eksperimen ini hanya untuk melaporkan pengaruh tiap strategi.
    print('\n=== PERBANDINGAN STRATEGI PENANGANAN KETIDAKSEIMBANGAN ===')
    print('Strategi               | Accuracy | ROC-AUC | Recall(stroke) | Precision(stroke) | F1(stroke)')

    def _eval_strategy(label, classifier, X_tr, y_tr):
        classifier.fit(X_tr, y_tr)
        pred = classifier.predict(X_test_scaled)
        prob = classifier.predict_proba(X_test_scaled)[:, 1]
        print('%-22s | %.3f    | %.3f   | %.3f          | %.3f             | %.3f' % (
            label,
            accuracy_score(y_test, pred),
            roc_auc_score(y_test, prob),
            recall_score(y_test, pred),
            precision_score(y_test, pred),
            f1_score(y_test, pred)
        ))

    best_C = grid_search.best_params_.get('C', 1)
    best_solver = grid_search.best_params_.get('solver', 'liblinear')
    best_max_iter = grid_search.best_params_.get('max_iter', 1000)

    _eval_strategy(
        'Tanpa penyeimbangan',
        LogisticRegression(C=best_C, solver=best_solver, max_iter=best_max_iter, random_state=42),
        X_train_scaled, y_train
    )
    _eval_strategy(
        'class_weight=balanced',
        LogisticRegression(C=best_C, solver=best_solver, max_iter=best_max_iter,
                           random_state=42, class_weight='balanced'),
        X_train_scaled, y_train
    )
    try:
        from imblearn.over_sampling import SMOTE
        smote = SMOTE(random_state=42)
        X_res, y_res = smote.fit_resample(X_train_scaled, y_train)
        print('Distribusi setelah SMOTE: label 0=%d, label 1=%d' % ((y_res == 0).sum(), (y_res == 1).sum()))
        _eval_strategy(
            'SMOTE',
            LogisticRegression(C=best_C, solver=best_solver, max_iter=best_max_iter, random_state=42),
            X_res, y_res
        )
    except ImportError:
        print('SMOTE dilewati: paket imbalanced-learn tidak terpasang.')

    # Ablation: model dilatih hanya dari data Kaggle (tanpa data RS), diuji pada set uji yang sama.
    # Dipakai untuk melihat seberapa besar kontribusi data RS dan seberapa besar sinyal yang
    # mungkin berasal dari perbedaan sumber data.
    print('\n=== ABLATION: PENGARUH DATA RS ===')
    print('Model                                   | ROC-AUC | Recall(stroke) | F1(stroke)')
    mask_kaggle = (sumber_train == 'Kaggle').to_numpy()
    clf_kaggle = LogisticRegression(C=best_C, solver=best_solver, max_iter=best_max_iter,
                                    random_state=42, class_weight='balanced')
    clf_kaggle.fit(X_train_scaled[mask_kaggle], y_train[mask_kaggle])
    prob_k = clf_kaggle.predict_proba(X_test_scaled)[:, 1]
    pred_k = clf_kaggle.predict(X_test_scaled)
    print('Latih Kaggle saja (tanpa RS)             | %.3f   | %.3f          | %.3f' % (
        roc_auc_score(y_test, prob_k), recall_score(y_test, pred_k), f1_score(y_test, pred_k)
    ))
    print('Latih RS + Kaggle (model utama)          | %.3f   | %.3f          | %.3f' % (
        roc_auc_score(y_test, y_prob), recall_score(y_test, y_pred), f1_score(y_test, y_pred)
    ))

    os.makedirs('model', exist_ok=True)
    joblib.dump(model, 'model/model.pkl')
    joblib.dump(scaler, 'model/scaler.pkl')
    joblib.dump(FEATURE_COLS, 'model/feature_names.pkl')

    # Metadata untuk reproduksibilitas (tanggal, versi pustaka, parameter, metrik).
    metadata = {
        'trained_at': datetime.datetime.now().isoformat(timespec='seconds'),
        'sklearn_version': sklearn.__version__,
        'pandas_version': pd.__version__,
        'numpy_version': np.__version__,
        'best_params': grid_search.best_params_,
        'cv_roc_auc_mean': float(grid_search.best_score_),
        'cv_roc_auc_std': float(grid_search.cv_results_['std_test_score'][best_index]),
        'metrics': {
            'accuracy': float(accuracy_score(y_test, y_pred)),
            'roc_auc': float(roc_auc_score(y_test, y_prob)),
            'auc_pr': float(average_precision_score(y_test, y_prob)),
            'brier': float(brier_score_loss(y_test, y_prob)),
        },
        'bmi_imputation_median': float(bmi_train_median),
        'n_bmi_imputed_train': n_bmi_missing_train,
        'n_bmi_imputed_test': n_bmi_missing_test,
        'n_dropped_unmapped_category': n_dibuang,
        'riwayat_diabetes_map': {str(k): float(v) for k, v in RIWAYAT_DIABETES_MAP.items()},
        'glucose_median_train': {
            'non_diabetes_lt_126': round(median_non_diabetes, 2),
            'diabetes_ge_126': round(median_diabetes, 2),
            'diabetes_mean_ge_126': round(mean_diabetes, 2),
        },
        'app_mapping_metrics': app_metrics,
        'n_train': int(len(X_train)),
        'n_test': int(len(X_test)),
        'feature_names': FEATURE_COLS,
    }
    with open('model/metadata.json', 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print('\nModel, scaler, feature names, dan metadata berhasil disimpan ke model/')
    print('Feature names:', FEATURE_COLS)
    print('Jalankan generate_figures.py untuk membuat ulang gambar evaluasi di figures/.')
except Exception as e:
    print('ERROR:', str(e))
    import traceback
    traceback.print_exc()

sys.stdout = sys.__stdout__
with open('train_result.txt', 'w', encoding='utf-8') as f:
    f.write(output.getvalue())
print('Done - hasil pelatihan ada di train_result.txt')
