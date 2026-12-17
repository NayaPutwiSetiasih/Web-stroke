"""Membuat seluruh gambar evaluasi model ke direktori figures/.

Skrip ini memuat model dan scaler yang sudah tersimpan (model/), lalu
mereproduksi pembagian data latih/uji yang sama seperti train_model.py
(stratified 80/20, random_state=42). Metrik yang dihitung dibandingkan
dengan model/metadata.json agar gambar dijamin sesuai model yang dipakai
aplikasi. Jika hasilnya tidak cocok, skrip berhenti dengan pesan galat.

Jalankan dengan: venv\\Scripts\\python.exe generate_figures.py
"""

import json
import os
import sys

import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, average_precision_score,
                             confusion_matrix, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score,
                             roc_curve, f1_score)
from sklearn.model_selection import train_test_split

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from config import (AGE_BOUNDS, BMI_BOUNDS, FEATURE_COLS, GENDER_MAP,
                    GLUCOSE_BOUNDS, NUMERIC_COLS, YESNO_MAP)

STROKE_PATH = 'data_stroke.xlsx'
NON_STROKE_PATH = 'data_non_stroke.xlsx'
MODEL_DIR = 'model'
FIG_DIR = 'figures'

CATEGORICAL_COLS = ['Jenis_Kelamin', 'Riwayat_Hipertensi', 'Riwayat_Penyakit_Jantung']

BLUE = '#14549F'
BLUE_LIGHT = '#3D7CC9'
RED = '#B02418'
PINK = '#FBE4E4'
PINK_EDGE = '#F3CFCF'
GREEN = '#1E7B4F'
GRID = '#E3E3E3'
INK = '#1A1A1A'
MUTED = '#6B6B6B'
NAVY = '#0B2E59'

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'Liberation Serif', 'DejaVu Serif'],
    'font.size': 16,
    'axes.edgecolor': INK,
    'axes.labelcolor': INK,
    'xtick.color': INK,
    'ytick.color': INK,
    'text.color': INK,
    'axes.grid': True,
    'grid.color': GRID,
    'grid.linestyle': (0, (2, 3)),
    'grid.linewidth': 1.0,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'savefig.facecolor': 'white',
})


def prepare_data():
    """Reproduksi pra-pemrosesan dan pembagian data yang sama dengan train_model.py."""
    df_stroke = pd.read_excel(STROKE_PATH)
    df_non = pd.read_excel(NON_STROKE_PATH)
    df = pd.concat([df_stroke, df_non], ignore_index=True)

    for col in ['Usia', 'Kadar_Glukosa_Rata2', 'BMI']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df[df['BMI'].isna() | ((df['BMI'] >= BMI_BOUNDS[0]) & (df['BMI'] <= BMI_BOUNDS[1]))]
    df = df[(df['Kadar_Glukosa_Rata2'] >= GLUCOSE_BOUNDS[0]) & (df['Kadar_Glukosa_Rata2'] <= GLUCOSE_BOUNDS[1])]
    df = df[(df['Usia'] >= AGE_BOUNDS[0]) & (df['Usia'] <= AGE_BOUNDS[1])]

    data = pd.DataFrame({
        'Usia': df['Usia'],
        'Jenis_Kelamin': df['Jenis_Kelamin'].map(GENDER_MAP),
        'Riwayat_Hipertensi': df['Riwayat_Hipertensi'].map(YESNO_MAP),
        'Riwayat_Penyakit_Jantung': df['Riwayat_Penyakit_Jantung'].map(YESNO_MAP),
        'Kadar_Glukosa_Rata2': df['Kadar_Glukosa_Rata2'],
        'BMI': df['BMI'],
        'label': df['label'],
        'Sumber': df['Sumber'],
    })
    data = data.dropna(subset=['Usia'] + CATEGORICAL_COLS + ['Kadar_Glukosa_Rata2']).reset_index(drop=True)

    X = data[FEATURE_COLS]
    y = data['label']
    sumber = data['Sumber']
    X_train, X_test, y_train, y_test, sumber_train, sumber_test = train_test_split(
        X, y, sumber, test_size=0.2, random_state=42, stratify=y
    )

    bmi_median = X_train['BMI'].median()
    X_train = X_train.copy()
    X_test = X_test.copy()
    X_train['BMI'] = X_train['BMI'].fillna(bmi_median)
    X_test['BMI'] = X_test['BMI'].fillna(bmi_median)

    model = joblib.load(os.path.join(MODEL_DIR, 'model.pkl'))
    scaler = joblib.load(os.path.join(MODEL_DIR, 'scaler.pkl'))
    feature_names = joblib.load(os.path.join(MODEL_DIR, 'feature_names.pkl'))

    X_train = X_train[feature_names]
    X_test = X_test[feature_names]
    X_train[NUMERIC_COLS] = scaler.transform(X_train[NUMERIC_COLS])
    X_test[NUMERIC_COLS] = scaler.transform(X_test[NUMERIC_COLS])

    return {
        'model': model,
        'scaler': scaler,
        'feature_names': feature_names,
        'data': data,
        'X_train': X_train,
        'X_test': X_test,
        'y_train': y_train,
        'y_test': y_test,
        'sumber_train': sumber_train,
        'sumber_test': sumber_test,
        'y_pred': model.predict(X_test),
        'y_prob': model.predict_proba(X_test)[:, 1],
    }


def check_against_metadata(ctx):
    """Pastikan data yang direproduksi menghasilkan metrik yang sama dengan metadata tersimpan."""
    meta_path = os.path.join(MODEL_DIR, 'metadata.json')
    if not os.path.exists(meta_path):
        print('metadata.json tidak ditemukan, verifikasi metrik dilewati.')
        return
    with open(meta_path, encoding='utf-8') as f:
        meta = json.load(f)

    metrics = {
        'accuracy': accuracy_score(ctx['y_test'], ctx['y_pred']),
        'roc_auc': roc_auc_score(ctx['y_test'], ctx['y_prob']),
        'auc_pr': average_precision_score(ctx['y_test'], ctx['y_prob']),
    }
    mismatch = []
    for key, value in metrics.items():
        expected = meta['metrics'][key]
        if abs(value - expected) > 1e-9:
            mismatch.append('%s: dihitung %.6f vs metadata %.6f' % (key, value, expected))
    if len(ctx['y_test']) != meta['n_test']:
        mismatch.append('n_test: dihitung %d vs metadata %d' % (len(ctx['y_test']), meta['n_test']))
    if mismatch:
        raise SystemExit(
            'Data tidak mereproduksi metrik model tersimpan:\n  - ' + '\n  - '.join(mismatch) +
            '\nLatih ulang model (train_model.py) atau periksa data sebelum membuat gambar.'
        )
    print('Verifikasi metrik terhadap metadata.json: cocok (accuracy %.4f, ROC-AUC %.4f, AUC-PR %.4f).'
          % (metrics['accuracy'], metrics['roc_auc'], metrics['auc_pr']))


def save_confusion_matrix(ctx):
    cm = confusion_matrix(ctx['y_test'], ctx['y_pred'])
    (tn, fp), (fn, tp) = cm
    n = cm.sum()
    acc = accuracy_score(ctx['y_test'], ctx['y_pred'])
    auc = roc_auc_score(ctx['y_test'], ctx['y_prob'])
    rec = recall_score(ctx['y_test'], ctx['y_pred'])

    fig = plt.figure(figsize=(10, 7.8), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.8)
    ax.axis('off')
    ax.grid(False)

    ax.text(0.3, 7.35, 'Confusion Matrix \u2014 Logistic Regression',
            fontsize=25, fontweight='bold', color=NAVY, va='center')
    ax.text(0.32, 6.92, 'Hasil pada data uji (n = %s sampel)' % f'{n:,}'.replace(',', '.'),
            fontsize=15, color=MUTED, va='center')

    ax.text(2.75, 6.05, 'PREDIKSI \u2192', fontsize=13, color=MUTED, ha='center', va='center')
    ax.text(4.55, 6.05, 'Non-Stroke', fontsize=17, fontweight='bold', color=NAVY, ha='center', va='center')
    ax.text(6.85, 6.05, 'Stroke', fontsize=17, fontweight='bold', color=NAVY, ha='center', va='center')

    ax.text(0.28, 4.55, 'AKTUAL', fontsize=12, color=MUTED, rotation=90, ha='center', va='center')
    ax.text(2.45, 5.0, 'Non-Stroke', fontsize=17, fontweight='bold', color=NAVY, ha='right', va='center')
    ax.text(2.45, 3.1, 'Stroke', fontsize=17, fontweight='bold', color=NAVY, ha='right', va='center')

    cells = [
        (3.5, 4.2, tn, tn / (tn + fp), True),
        (5.8, 4.2, fp, fp / (tn + fp), False),
        (3.5, 2.3, fn, fn / (fn + tp), False),
        (5.8, 2.3, tp, tp / (fn + tp), True),
    ]
    for cx, cy, value, share, correct in cells:
        face = BLUE if (correct and cx < 4) else (BLUE_LIGHT if correct else PINK)
        edge = 'none' if correct else PINK_EDGE
        ax.add_patch(FancyBboxPatch(
            (cx, cy), 2.05, 1.62,
            boxstyle='round,pad=0,rounding_size=0.28',
            facecolor=face, edgecolor=edge, linewidth=2, zorder=2
        ))
        text_color = 'white' if correct else RED
        ax.text(cx + 1.025, cy + 0.95, f'{value:,}'.replace(',', '.'), fontsize=40,
                fontweight='bold', color=text_color, ha='center', va='center', zorder=3)
        ax.text(cx + 1.025, cy + 0.42, ('%.1f%%' % (share * 100)).replace('.', ','), fontsize=14,
                color=text_color, ha='center', va='center', zorder=3)

    ax.plot([0.3, 9.7], [1.62, 1.62], color=GRID, linewidth=1.4)

    ax.add_patch(FancyBboxPatch((0.32, 0.72), 0.18, 0.18, boxstyle='round,pad=0,rounding_size=0.04',
                                facecolor=BLUE, edgecolor='none'))
    ax.text(0.62, 0.81, 'Prediksi benar', fontsize=13, color=INK, va='center')
    ax.add_patch(FancyBboxPatch((2.15, 0.72), 0.18, 0.18, boxstyle='round,pad=0,rounding_size=0.04',
                                facecolor=PINK, edgecolor=PINK_EDGE))
    ax.text(2.45, 0.81, 'Prediksi salah', fontsize=13, color=INK, va='center')

    ax.text(5.05, 0.81, 'Accuracy %.3f' % acc, fontsize=13.5, fontweight='bold', color=NAVY,
            ha='center', va='center')
    ax.text(6.95, 0.81, 'ROC-AUC %.3f' % auc, fontsize=13.5, fontweight='bold', color=NAVY,
            ha='center', va='center')
    ax.text(8.8, 0.81, 'Recall (Stroke) %.2f' % rec, fontsize=13.5, fontweight='bold', color=NAVY,
            ha='center', va='center')

    path = os.path.join(FIG_DIR, 'confusion_matrix.png')
    fig.savefig(path, bbox_inches=None, pad_inches=0)
    plt.close(fig)
    print('  %s' % path)


def save_roc_curve(ctx):
    fpr, tpr, _ = roc_curve(ctx['y_test'], ctx['y_prob'])
    auc = roc_auc_score(ctx['y_test'], ctx['y_prob'])

    fig, ax = plt.subplots(figsize=(8, 6), dpi=200)
    ax.plot(fpr, tpr, color=BLUE, linewidth=3.5,
            label='Logistic Regression (AUC = %.3f)' % auc)
    ax.plot([0, 1], [0, 1], color='#8C8C8C', linewidth=2, linestyle='--',
            label='Klasifikasi acak')
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel('Tingkat Positif Palsu (1 - Spesifisitas)', fontsize=18, labelpad=10)
    ax.set_ylabel('Tingkat Positif Benar (Sensitivitas)', fontsize=18, labelpad=10)
    ax.tick_params(labelsize=16)
    ax.legend(loc='lower right', fontsize=16, frameon=True, framealpha=1)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(lambda v, _: ('%.1f' % v).replace('.', ','))
    ax.yaxis.set_major_formatter(lambda v, _: ('%.1f' % v).replace('.', ','))

    path = os.path.join(FIG_DIR, 'roc_curve.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print('  %s' % path)


def save_pr_curve(ctx):
    precision, recall, _ = precision_recall_curve(ctx['y_test'], ctx['y_prob'])
    ap = average_precision_score(ctx['y_test'], ctx['y_prob'])
    baseline = float(np.mean(ctx['y_test']))

    fig, ax = plt.subplots(figsize=(8, 6), dpi=200)
    ax.plot(recall, precision, color=BLUE, linewidth=3.5,
            label='Logistic Regression (AP = %.3f)' % ap)
    ax.axhline(baseline, color='#8C8C8C', linewidth=2, linestyle='--',
               label='Proporsi kelas stroke (%.3f)' % baseline)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel('Recall (Sensitivitas)', fontsize=18, labelpad=10)
    ax.set_ylabel('Precision', fontsize=18, labelpad=10)
    ax.tick_params(labelsize=16)
    ax.legend(loc='lower left', fontsize=16, frameon=True, framealpha=1)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(lambda v, _: ('%.1f' % v).replace('.', ','))
    ax.yaxis.set_major_formatter(lambda v, _: ('%.1f' % v).replace('.', ','))

    path = os.path.join(FIG_DIR, 'pr_curve.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print('  %s' % path)


def save_threshold_curve(ctx):
    thresholds = np.linspace(0.05, 0.95, 91)
    recalls, precisions, f1s = [], [], []
    for thr in thresholds:
        pred = (ctx['y_prob'] >= thr).astype(int)
        recalls.append(recall_score(ctx['y_test'], pred, zero_division=0))
        precisions.append(precision_score(ctx['y_test'], pred, zero_division=0))
        f1s.append(f1_score(ctx['y_test'], pred, zero_division=0))

    fig, ax = plt.subplots(figsize=(8, 6), dpi=200)
    ax.plot(thresholds, recalls, color=BLUE, linewidth=3.5, label='Recall kelas stroke')
    ax.plot(thresholds, precisions, color=RED, linewidth=3.5, label='Precision kelas stroke')
    ax.plot(thresholds, f1s, color=GREEN, linewidth=3.5, linestyle='--', label='F1-score kelas stroke')
    ax.axvline(0.5, color=INK, linewidth=1.8, linestyle=':')
    ax.set_xlim(0.03, 0.97)
    ax.set_ylim(0.40, 1.02)
    ax.set_xlabel('Ambang batas probabilitas', fontsize=18, labelpad=10)
    ax.set_ylabel('Nilai metrik', fontsize=18, labelpad=10)
    ax.tick_params(labelsize=16)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=3, fontsize=13.5,
              frameon=False)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(lambda v, _: ('%.1f' % v).replace('.', ','))
    ax.yaxis.set_major_formatter(lambda v, _: ('%.1f' % v).replace('.', ','))

    path = os.path.join(FIG_DIR, 'threshold_curve.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print('  %s' % path)


def save_coefficients(ctx):
    names = ctx['feature_names']
    coefs = ctx['model'].coef_[0]
    order = np.argsort(coefs)

    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=200)
    positions = np.arange(len(order))
    values = coefs[order]
    colors = [RED if v < 0 else BLUE for v in values]

    ax.barh(positions, values, color=colors, height=0.62, zorder=3)
    ax.axvline(0, color=INK, linewidth=1.6, zorder=4)
    ax.set_yticks(positions)
    ax.set_yticklabels([names[i] for i in order], fontsize=16)
    ax.set_xlabel('Nilai koefisien (\u03b2)', fontsize=17, labelpad=10)
    ax.tick_params(axis='x', labelsize=15)
    ax.set_axisbelow(True)
    for pos, value in zip(positions, values):
        if value >= 0:
            x_text, ha = value + 0.4, 'left'
        else:
            x_text, ha = value * 0.5, 'center'
        ax.text(x_text, pos, ('%+.2f' % value).replace('.', ','), va='center',
                ha=ha, fontsize=15, color='white' if value < 0 else INK, zorder=5)
    span = max(abs(values.min()), abs(values.max()))
    ax.set_xlim(-span * 1.22, span * 1.22)
    ax.xaxis.set_major_formatter(lambda v, _: ('%g' % v).replace('.', ','))

    path = os.path.join(FIG_DIR, 'coefficients.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print('  %s' % path)


def save_source_distribution(ctx):
    data = ctx['data']
    specs = [
        ('Usia', 'Usia (tahun)', np.arange(0, 105, 5)),
        ('Kadar_Glukosa_Rata2', 'Glukosa (mg/dL)', np.arange(0, 501, 25)),
        ('BMI', 'BMI', np.arange(10, 82, 2.5)),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(14, 5.2), dpi=160)
    for ax, (col, title, bins) in zip(axes, specs):
        kaggle = data.loc[data['Sumber'] == 'Kaggle', col].dropna()
        rs = data.loc[data['Sumber'] == 'RS', col].dropna()
        ax.hist(kaggle, bins=bins, density=True, alpha=0.62, color='#5B8FD6',
                edgecolor='white', linewidth=0.6, label='Kaggle')
        ax.hist(rs, bins=bins, density=True, alpha=0.58, color='#D9736B',
                edgecolor='white', linewidth=0.6, label='RS')
        ax.axvline(kaggle.mean(), color=BLUE, linewidth=2, linestyle='--')
        ax.axvline(rs.mean(), color=RED, linewidth=2, linestyle='--')
        ax.set_title(title, fontsize=17, pad=12)
        ax.set_ylabel('Kepadatan', fontsize=15)
        ax.tick_params(labelsize=14)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(lambda v, _: ('%.3f' % v).replace('.', ','))
        ax.xaxis.set_major_formatter(lambda v, _: ('%g' % v).replace('.', ','))
        if col == 'Usia':
            ax.legend(fontsize=14, frameon=True, framealpha=1, loc='upper right')

    fig.tight_layout()
    path = os.path.join(FIG_DIR, 'source_distribution.png')
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
    print('  %s' % path)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    ctx = prepare_data()
    check_against_metadata(ctx)

    print('Membuat gambar di %s/' % FIG_DIR)
    save_confusion_matrix(ctx)
    save_roc_curve(ctx)
    save_pr_curve(ctx)
    save_threshold_curve(ctx)
    save_coefficients(ctx)
    save_source_distribution(ctx)
    print('Selesai - %d gambar dibuat.' % len([f for f in os.listdir(FIG_DIR)
                                               if f.endswith('.png') and not f.startswith('ui_')]))


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001 - tampilkan galat ringkas saat dijalankan manual
        print('ERROR:', exc)
        import traceback
        traceback.print_exc()
        sys.exit(1)
