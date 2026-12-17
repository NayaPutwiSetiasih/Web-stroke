document.addEventListener('DOMContentLoaded', function () {
    var container = document.getElementById('historyContent');
    if (!container) {
        return;
    }

    function escapeHtml(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function renderEmpty(message) {
        container.innerHTML =
            '<div class="history-empty">' +
                '<span class="history-empty-icon"><i class="bi bi-inbox"></i></span>' +
                '<h3>Belum ada riwayat prediksi</h3>' +
                '<p>' + escapeHtml(message || 'Setiap hasil prediksi akan otomatis tersimpan di sini. Lakukan prediksi pertama Anda untuk melihat riwayatnya.') + '</p>' +
                '<a href="/prediction" class="btn btn-primary px-4">' +
                    '<i class="bi bi-shield-check me-2"></i>Mulai Prediksi' +
                '</a>' +
            '</div>';
    }

    function renderRows(rows) {
        if (!rows || !rows.length) {
            renderEmpty();
            return;
        }

        var tbody = rows.map(function (r) {
            var isRisk = r.risk_category === 'Berisiko Stroke';
            var badgeClass = isRisk ? 'is-risk' : 'is-safe';
            return (
                '<tr>' +
                    '<td data-label="Waktu">' + escapeHtml(r.created_at) + '</td>' +
                    '<td class="num" data-label="Usia">' + escapeHtml(r.age) + '</td>' +
                    '<td data-label="Jenis Kelamin">' + escapeHtml(r.gender) + '</td>' +
                    '<td data-label="Hipertensi">' + escapeHtml(r.hypertension) + '</td>' +
                    '<td data-label="Penyakit Jantung">' + escapeHtml(r.heart_disease) + '</td>' +
                    '<td data-label="Riwayat Diabetes">' + escapeHtml(r.diabetes) + '</td>' +
                    '<td class="num" data-label="BMI">' + escapeHtml(r.bmi) + '</td>' +
                    '<td class="num" data-label="Probabilitas">' + escapeHtml(r.probability) + '%</td>' +
                    '<td data-label="Kategori"><span class="risk-badge ' + badgeClass + '">' + escapeHtml(r.risk_category) + '</span></td>' +
                    '<td data-label="Aksi" class="actions">' +
                        '<button type="button" class="history-delete-btn" data-delete-id="' + escapeHtml(r.id) + '" title="Hapus prediksi ini">' +
                            '<i class="bi bi-trash3" aria-hidden="true"></i>' +
                            '<span class="visually-hidden">Hapus prediksi ini</span>' +
                        '</button>' +
                    '</td>' +
                '</tr>'
            );
        }).join('');

        container.innerHTML =
            '<div class="history-card">' +
                '<div class="table-responsive">' +
                    '<table class="history-table">' +
                        '<thead>' +
                            '<tr>' +
                                '<th scope="col">Waktu</th>' +
                                '<th scope="col" class="num">Usia</th>' +
                                '<th scope="col">Jenis Kelamin</th>' +
                                '<th scope="col">Hipertensi</th>' +
                                '<th scope="col">Penyakit Jantung</th>' +
                                '<th scope="col">Riwayat Diabetes</th>' +
                                '<th scope="col" class="num">BMI</th>' +
                                '<th scope="col" class="num">Probabilitas</th>' +
                                '<th scope="col">Kategori</th>' +
                                '<th scope="col" class="actions">Aksi</th>' +
                            '</tr>' +
                        '</thead>' +
                        '<tbody>' + tbody + '</tbody>' +
                    '</table>' +
                '</div>' +
            '</div>';

        container.querySelectorAll('[data-delete-id]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                if (!confirm('Hapus prediksi ini dari riwayat?')) {
                    return;
                }
                var id = btn.getAttribute('data-delete-id');
                btn.disabled = true;
                fetch('/history/delete/' + encodeURIComponent(id), { method: 'POST' })
                    .then(function (res) {
                        if (!res.ok) {
                            throw new Error('Gagal menghapus');
                        }
                        loadHistory();
                    })
                    .catch(function () {
                        btn.disabled = false;
                        alert('Gagal menghapus riwayat. Silakan coba lagi.');
                    });
            });
        });
    }

    function loadHistory() {
        fetch('/api/history')
            .then(function (res) {
                if (!res.ok) {
                    throw new Error('HTTP ' + res.status);
                }
                return res.json();
            })
            .then(function (data) {
                renderRows(data.riwayat || []);
            })
            .catch(function () {
                renderEmpty('Riwayat belum tersedia. Pastikan database Cloudflare D1 sudah terhubung dengan binding "DB".');
            });
    }

    loadHistory();
});
