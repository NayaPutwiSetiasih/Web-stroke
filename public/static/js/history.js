document.addEventListener('DOMContentLoaded', function () {
    var container = document.getElementById('historyContent');
    if (!container) {
        return;
    }

    var currentPage = 1;
    var pageSize = 10;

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

    function getPageItems(page, totalPages) {
        if (totalPages <= 7) {
            var all = [];
            for (var i = 1; i <= totalPages; i++) {
                all.push(i);
            }
            return all;
        }
        var items = [1];
        var start = Math.max(2, page - 1);
        var end = Math.min(totalPages - 1, page + 1);
        if (start > 2) {
            items.push('...');
        }
        for (var p = start; p <= end; p++) {
            items.push(p);
        }
        if (end < totalPages - 1) {
            items.push('...');
        }
        items.push(totalPages);
        return items;
    }

    function buildPagination(page, limit, total, totalPages) {
        var startItem = (page - 1) * limit + 1;
        var endItem = Math.min(total, page * limit);
        var pageItems = getPageItems(page, totalPages);

        var buttonsHtml =
            '<button type="button" class="page-btn" data-page="' + (page - 1) + '"' + (page <= 1 ? ' disabled' : '') + ' aria-label="Halaman sebelumnya">' +
                '<i class="bi bi-chevron-left" aria-hidden="true"></i>' +
            '</button>';

        pageItems.forEach(function (item) {
            if (item === '...') {
                buttonsHtml += '<span class="page-ellipsis" aria-hidden="true">...</span>';
            } else {
                var activeClass = item === page ? ' is-active' : '';
                var ariaCurrent = item === page ? ' aria-current="page"' : '';
                buttonsHtml +=
                    '<button type="button" class="page-btn' + activeClass + '" data-page="' + item + '"' + ariaCurrent + '>' +
                        item +
                    '</button>';
            }
        });

        buttonsHtml +=
            '<button type="button" class="page-btn" data-page="' + (page + 1) + '"' + (page >= totalPages ? ' disabled' : '') + ' aria-label="Halaman berikutnya">' +
                '<i class="bi bi-chevron-right" aria-hidden="true"></i>' +
            '</button>';

        return (
            '<div class="history-pagination">' +
                '<div class="history-page-info">' +
                    'Menampilkan <strong>' + startItem + '&ndash;' + endItem + '</strong> dari <strong>' + total + '</strong> riwayat' +
                '</div>' +
                '<nav class="history-page-nav" aria-label="Navigasi halaman riwayat">' +
                    buttonsHtml +
                '</nav>' +
            '</div>'
        );
    }

    function renderRows(data) {
        var rows = data.riwayat || [];
        var total = Number(data.total || rows.length);
        if (!rows.length && total === 0) {
            renderEmpty();
            return;
        }

        currentPage = Number(data.page || 1);
        var limit = Number(data.limit || pageSize);
        var totalPages = Number(data.totalPages || 1);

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
                buildPagination(currentPage, limit, total, totalPages) +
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
                        var nextPage = (rows.length === 1 && currentPage > 1) ? currentPage - 1 : currentPage;
                        loadHistory(nextPage);
                    })
                    .catch(function () {
                        btn.disabled = false;
                        alert('Gagal menghapus riwayat. Silakan coba lagi.');
                    });
            });
        });

        container.querySelectorAll('.page-btn[data-page]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                if (btn.disabled) {
                    return;
                }
                var targetPage = Number(btn.getAttribute('data-page'));
                if (targetPage >= 1 && targetPage !== currentPage) {
                    loadHistory(targetPage);
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                }
            });
        });
    }

    function loadHistory(page) {
        var targetPage = page || 1;
        fetch('/api/history?page=' + encodeURIComponent(targetPage) + '&limit=' + pageSize)
            .then(function (res) {
                if (!res.ok) {
                    throw new Error('HTTP ' + res.status);
                }
                return res.json();
            })
            .then(function (data) {
                renderRows(data);
            })
            .catch(function () {
                renderEmpty('Riwayat belum tersedia. Pastikan database Cloudflare D1 sudah terhubung dengan binding "DB".');
            });
    }

    loadHistory(1);
});
