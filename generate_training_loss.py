"""Membuat kurva pelatihan (log-loss) model Logistic Regression ke figures/.

Kurva dihitung dari solver liblinear yang sama dengan model utama
(C = 100, class_weight='balanced', random_state=42). Untuk memperoleh
log-loss pada setiap iterasi, model dilatih dengan max_iter = 1..5 sehingga
nilai yang diplot berasal dari iterasi optimasi sebenarnya, bukan simulasi.

Jalankan dengan: venv\\Scripts\\python.exe generate_training_loss.py
"""

import json
import os
import sys
import warnings

import matplotlib
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, MultipleLocator

from generate_training_visualizations import prepare_data

FIG_DIR = 'figures'

BLUE = '#14549F'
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


def compute_losses(ctx, max_iterations=5):
    X_train = ctx['X_train']
    y_train = ctx['y_train']
    y = y_train.to_numpy()
    counts = np.bincount(y)
    weights = {cls: len(y) / (2 * counts[cls]) for cls in (0, 1)}
    sample_weight = np.where(y == 1, weights[1], weights[0])

    losses = []
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', ConvergenceWarning)
        for k in range(1, max_iterations + 1):
            model = LogisticRegression(
                C=100, solver='liblinear', max_iter=k, random_state=42,
                class_weight='balanced'
            )
            model.fit(X_train, y_train)
            proba = model.predict_proba(X_train)[:, 1]
            losses.append(float(log_loss(y_train, proba, sample_weight=sample_weight)))
    return losses


def plot_loss(losses, out_path):
    iterations = np.arange(1, len(losses) + 1)
    lo = min(losses)
    hi = max(losses)
    y_lo = np.floor((lo - 0.005) * 200) / 200
    y_hi = np.ceil((hi + 0.01) * 200) / 200

    fig, ax = plt.subplots(figsize=(10, 5), dpi=200)
    fig.suptitle('Kurva Pelatihan (Log-Loss) Model Logistic Regression',
                 fontsize=16, fontweight='bold', color=NAVY, y=0.97)

    ax.plot(iterations, losses, color=BLUE, marker='o', linewidth=2.4,
            markersize=7, zorder=3)
    for x, v in zip(iterations, losses):
        ax.annotate(f'{v:.3f}'.replace('.', ','), (x, v), xytext=(0, 12),
                    textcoords='offset points', ha='center', va='bottom',
                    fontsize=10.5, color=INK)

    final_loss = losses[-1]
    ax.axhline(final_loss, color=RED, linestyle='--', linewidth=1.8,
               zorder=2, label=f'Log-loss akhir (iterasi ke-{len(losses)}) = '
                              f'{final_loss:.3f}'.replace('.', ','))

    ax.set_xlabel('Iterasi optimasi (solver liblinear)', fontsize=12.5)
    ax.set_ylabel('Log-loss data latih (berbobot)', fontsize=12.5)
    ax.set_xticks(iterations)
    ax.set_xticklabels([str(int(i)) for i in iterations], fontsize=11)
    ax.tick_params(axis='y', labelsize=11)
    ax.set_ylim(y_lo, y_hi)
    ax.yaxis.set_major_locator(MultipleLocator(0.01))
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))
    ax.legend(loc='upper right', fontsize=10.5, frameon=True, framealpha=1)
    ax.set_axisbelow(True)

    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    ctx = prepare_data()
    losses = compute_losses(ctx)
    out_path = os.path.join(FIG_DIR, 'training_loss.png')
    plot_loss(losses, out_path)
    print('Kurva pelatihan disimpan ke %s' % out_path)
    print('Log-loss per iterasi: %s' % json.dumps([round(v, 6) for v in losses]))
    print('Log-loss akhir: %.6f' % losses[-1])


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('ERROR:', exc)
        import traceback
        traceback.print_exc()
        sys.exit(1)
