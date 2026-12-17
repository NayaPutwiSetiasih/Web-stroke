"""Membuat visualisasi pelatihan untuk lima model pada Subbab 4.1.3.

Setiap gambar menampilkan dua panel: kurva pembelajaran (learning curve)
ROC-AUC terhadap jumlah data latih dan ROC-AUC setiap lipatan validasi
silang 5-fold. Data dan pembagian latih/uji direproduksi sama seperti
train_model.py sehingga angka pada gambar konsisten dengan laporan.

Jalankan dengan: venv\\Scripts\\python.exe generate_training_visualizations.py
"""

import json
import os
import sys

import matplotlib
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (cross_val_score, learning_curve,
                                     train_test_split)
from sklearn.preprocessing import MinMaxScaler

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, MultipleLocator

from config import (AGE_BOUNDS, BMI_BOUNDS, FEATURE_COLS, GENDER_MAP,
                    GLUCOSE_BOUNDS, NUMERIC_COLS, YESNO_MAP)

STROKE_PATH = 'data_stroke.xlsx'
NON_STROKE_PATH = 'data_non_stroke.xlsx'
FIG_DIR = 'figures'

CATEGORICAL_COLS = ['Jenis_Kelamin', 'Riwayat_Hipertensi', 'Riwayat_Penyakit_Jantung']

BLUE = '#14549F'
BAR_BLUE = '#4472C4'
BAR_EDGE = '#2F5597'
RED = '#B02418'
GRID = '#D9D9D9'
INK = '#1A1A1A'
NAVY = '#0B2E59'

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'Liberation Serif', 'DejaVu Serif'],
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

    scaler = MinMaxScaler()
    X_train[NUMERIC_COLS] = scaler.fit_transform(X_train[NUMERIC_COLS])
    X_test[NUMERIC_COLS] = scaler.transform(X_test[NUMERIC_COLS])

    src_frame = data.copy()
    src_frame['BMI'] = src_frame['BMI'].fillna(src_frame['BMI'].median())
    X_src = src_frame[FEATURE_COLS].copy()
    X_src[NUMERIC_COLS] = MinMaxScaler().fit_transform(X_src[NUMERIC_COLS])
    y_src = (src_frame['Sumber'] == 'RS').astype(int)

    return {
        'X_train': X_train,
        'y_train': y_train,
        'sumber_train': sumber_train,
        'X_src': X_src,
        'y_src': y_src,
    }


def model_specs(ctx):
    X_train = ctx['X_train']
    y_train = ctx['y_train']
    mask_kaggle = (ctx['sumber_train'] == 'Kaggle').to_numpy()

    smote_pipeline = ImbPipeline([
        ('smote', SMOTE(random_state=42)),
        ('clf', LogisticRegression(C=100, solver='liblinear', max_iter=1000,
                                   random_state=42)),
    ])

    return [
        {
            'key': 'utama',
            'title': 'Visualisasi Pelatihan Model Logistic Regression',
            'file': 'training_visualization.png',
            'estimator': LogisticRegression(C=100, solver='liblinear', max_iter=1000,
                                            random_state=42, class_weight='balanced'),
            'X': X_train, 'y': y_train,
        },
        {
            'key': 'tanpa_penyeimbangan',
            'title': 'Visualisasi Pelatihan Model Logistic Regression tanpa Penyeimbangan Kelas',
            'file': 'training_visualization_tanpa_penyeimbangan.png',
            'estimator': LogisticRegression(C=100, solver='liblinear', max_iter=1000,
                                            random_state=42),
            'X': X_train, 'y': y_train,
        },
        {
            'key': 'smote',
            'title': 'Visualisasi Pelatihan Model Logistic Regression dengan SMOTE',
            'file': 'training_visualization_smote.png',
            'estimator': smote_pipeline,
            'X': X_train, 'y': y_train,
        },
        {
            'key': 'ablation_kaggle',
            'title': 'Visualisasi Pelatihan Model Logistic Regression Data Kaggle Saja',
            'file': 'training_visualization_ablation_kaggle.png',
            'estimator': LogisticRegression(C=100, solver='liblinear', max_iter=1000,
                                            random_state=42, class_weight='balanced'),
            'X': X_train[mask_kaggle], 'y': y_train[mask_kaggle],
        },
        {
            'key': 'confounding',
            'title': 'Visualisasi Pelatihan Model Prediksi Asal Data',
            'file': 'training_visualization_confounding.png',
            'estimator': LogisticRegression(max_iter=1000, class_weight='balanced'),
            'X': ctx['X_src'], 'y': ctx['y_src'],
            'shuffle_lc': True,
        },
    ]


def axis_bounds(values):
    lo_v = float(np.min(values))
    hi_v = float(np.max(values))
    if lo_v >= 0.80:
        return 0.80, 1.00
    lo = max(0.0, np.floor((lo_v - 0.03) * 40) / 40)
    hi = min(1.0, np.ceil((hi_v + 0.03) * 40) / 40)
    return float(lo), float(hi)


def plot_model(spec, out_dir):
    estimator = spec['estimator']
    X, y = spec['X'], spec['y']

    X_lc, y_lc = X, y
    if spec.get('shuffle_lc'):
        perm = np.random.RandomState(42).permutation(len(y))
        X_lc = X.iloc[perm].reset_index(drop=True) if hasattr(X, 'iloc') else X[perm]
        y_lc = y.iloc[perm].reset_index(drop=True) if hasattr(y, 'iloc') else y[perm]

    train_sizes_abs, train_scores, val_scores = learning_curve(
        estimator, X_lc, y_lc, cv=5, scoring='roc_auc', n_jobs=-1,
        train_sizes=[0.1, 0.25, 0.5, 0.75, 1.0]
    )
    cv_scores = cross_val_score(estimator, X, y, cv=5, scoring='roc_auc')

    train_mean = train_scores.mean(axis=1)
    train_std = train_scores.std(axis=1)
    val_mean = val_scores.mean(axis=1)
    val_std = val_scores.std(axis=1)

    lo, hi = axis_bounds(np.concatenate([
        train_scores.ravel(), val_scores.ravel(), cv_scores.ravel()
    ]))

    fig = plt.figure(figsize=(2274 / 200, 947 / 200), dpi=200)
    fig.suptitle(spec['title'], fontsize=18, fontweight='bold', color=NAVY, y=0.975)
    gs = fig.add_gridspec(1, 2, left=0.072, right=0.985, bottom=0.17, top=0.82, wspace=0.22)

    ax = fig.add_subplot(gs[0, 0])
    ax.plot(train_sizes_abs, train_mean, color=BLUE, marker='o', linewidth=2.2,
            markersize=6, label='Skor data latih')
    ax.fill_between(train_sizes_abs, train_mean - train_std, train_mean + train_std,
                    color=BLUE, alpha=0.13, linewidth=0)
    ax.plot(train_sizes_abs, val_mean, color=RED, marker='s', linewidth=2.2,
            markersize=6, label='Skor validasi silang 5-fold')
    ax.fill_between(train_sizes_abs, val_mean - val_std, val_mean + val_std,
                    color=RED, alpha=0.13, linewidth=0)
    ax.set_title('Kurva Pembelajaran Model', fontsize=14.5, fontweight='bold', color=NAVY)
    ax.set_xlabel('Jumlah data latih', fontsize=12.5)
    ax.set_ylabel('ROC-AUC', fontsize=12.5)
    ax.set_xticks(train_sizes_abs)
    ax.set_xticklabels([f'{int(s):,}'.replace(',', '.') for s in train_sizes_abs], fontsize=11)
    ax.tick_params(axis='y', labelsize=11)
    ax.set_ylim(lo, hi)
    ax.yaxis.set_major_locator(MultipleLocator(0.025))
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))
    ax.legend(loc='lower right', fontsize=10.5, frameon=True, framealpha=1)
    ax.set_axisbelow(True)

    ax = fig.add_subplot(gs[0, 1])
    folds = np.arange(1, len(cv_scores) + 1)
    ax.bar(folds, cv_scores, width=0.62, color=BAR_BLUE, edgecolor=BAR_EDGE,
           linewidth=0.8, zorder=3)
    mean = float(cv_scores.mean())
    for pos, score in zip(folds, cv_scores):
        ax.text(pos, score + (hi - lo) * 0.012, f'{score:.3f}', ha='center',
                va='bottom', fontsize=10)
    ax.axhline(mean, color=RED, linestyle='--', linewidth=1.8,
               label=f'Rata-rata = {mean:.3f}', zorder=4)
    ax.set_title('ROC-AUC Validasi Silang 5-Fold', fontsize=14.5, fontweight='bold', color=NAVY)
    ax.set_ylabel('ROC-AUC', fontsize=12.5)
    ax.set_xticks(folds)
    ax.set_xticklabels([f'Fold {i}' for i in folds], fontsize=11)
    ax.tick_params(axis='y', labelsize=11)
    ax.set_ylim(lo, hi)
    ax.yaxis.set_major_locator(MultipleLocator(0.025))
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))
    ax.legend(loc='lower right', fontsize=10.5, frameon=True, framealpha=1)
    ax.set_axisbelow(True)

    path = os.path.join(out_dir, spec['file'])
    fig.savefig(path, dpi=200)
    plt.close(fig)

    return {
        'key': spec['key'],
        'file': spec['file'],
        'title': spec['title'],
        'n_samples': int(len(y)),
        'train_sizes': [int(s) for s in train_sizes_abs],
        'train_mean': [round(float(v), 4) for v in train_mean],
        'val_mean': [round(float(v), 4) for v in val_mean],
        'cv_scores': [round(float(v), 4) for v in cv_scores],
        'cv_mean': round(mean, 4),
        'cv_std': round(float(cv_scores.std()), 4),
    }


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    ctx = prepare_data()
    specs = model_specs(ctx)
    print('Membuat visualisasi pelatihan di %s/' % FIG_DIR)
    stats = []
    for spec in specs:
        info = plot_model(spec, FIG_DIR)
        stats.append(info)
        print('  %s -> %s' % (spec['key'], info['file']))
        print('    CV folds: %s | mean %.4f | std %.4f' % (
            info['cv_scores'], info['cv_mean'], info['cv_std']))
        print('    Learning curve val: %s' % info['val_mean'])
        print('    Learning curve train: %s' % info['train_mean'])
    print('STATS_JSON_START')
    print(json.dumps(stats, ensure_ascii=False))
    print('STATS_JSON_END')
    print('Selesai - %d gambar dibuat.' % len(stats))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('ERROR:', exc)
        import traceback
        traceback.print_exc()
        sys.exit(1)
