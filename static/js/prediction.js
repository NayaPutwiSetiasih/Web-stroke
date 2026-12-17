document.addEventListener('DOMContentLoaded', function () {
    var form = document.getElementById('predictionForm');
    if (!form) {
        return;
    }

    var button = document.getElementById('predictButton');
    var buttonText = document.getElementById('buttonText');
    var loading = document.getElementById('loadingSpinner');
    var container = document.getElementById('resultContainer');

    var errorBox = document.getElementById('formError');

    function setLoading(isLoading) {
        button.disabled = isLoading;
        buttonText.style.display = isLoading ? 'none' : 'inline';
        loading.style.display = isLoading ? 'inline' : 'none';
    }

    function showError(message) {
        if (!errorBox) {
            return;
        }
        errorBox.textContent = message;
        errorBox.hidden = false;
        errorBox.focus();
        errorBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    function clearError() {
        if (!errorBox) {
            return;
        }
        errorBox.hidden = true;
        errorBox.textContent = '';
    }

    function buildRows(input) {
        var rows = [
            ['Usia', input.age + ' tahun'],
            ['Jenis Kelamin', input.gender],
            ['Hipertensi', input.hypertension],
            ['Penyakit Jantung', input.heart_disease],
            ['Riwayat Diabetes', input.diabetes],
            ['BMI', input.bmi]
        ];
        return rows.map(function (row) {
            return '<div class="input-item"><span>' + row[0] + '</span><strong>' + row[1] + '</strong></div>';
        }).join('');
    }

    function renderResult(data) {
        var isRisk = data.risk_category === 'Berisiko Stroke';
        var riskMod = isRisk ? 'is-risk' : 'is-safe';
        var riskIcon = isRisk ? 'bi-exclamation-triangle-fill' : 'bi-shield-check';

        var recommendations = data.recommendation.map(function (item) {
            return '<li><i class="bi bi-check-circle-fill"></i><span>' + item + '</span></li>';
        }).join('');

        container.innerHTML =
            '<div class="result-card mt-5">' +
                '<div class="result-head">' +
                    '<div class="result-icon ' + riskMod + '"><i class="bi ' + riskIcon + '"></i></div>' +
                    '<div>' +
                        '<h2>Hasil Prediksi Risiko Stroke</h2>' +
                        '<p>Analisis berdasarkan data kesehatan yang Anda masukkan.</p>' +
                    '</div>' +
                '</div>' +

                '<div class="result-verdict ' + riskMod + '">' +
                    '<div class="verdict-item">' +
                        '<small>Kategori Risiko</small>' +
                        '<strong>' + data.risk_category + '</strong>' +
                    '</div>' +
                    '<div class="verdict-item">' +
                        '<small>Tingkat Risiko</small>' +
                        '<strong>' + (data.risk_level || '-') + '</strong>' +
                    '</div>' +
                    '<div class="verdict-item verdict-prob">' +
                        '<small>Probabilitas</small>' +
                        '<strong>' + data.probability + '%</strong>' +
                    '</div>' +
                '</div>' +
                '<div class="prob-bar ' + riskMod + '"><span style="width:' + data.probability + '%"></span></div>' +

                '<h6 class="result-subtitle"><i class="bi bi-clipboard-data me-2"></i>Ringkasan Data yang Dimasukkan</h6>' +
                '<div class="input-grid">' + buildRows(data.input_data) + '</div>' +

                '<div class="recommendation">' +
                    '<h5><i class="bi bi-clipboard2-pulse me-2"></i>Rekomendasi</h5>' +
                    '<ul>' + recommendations + '</ul>' +
                '</div>' +

                '<div class="result-note">' +
                    '<i class="bi bi-exclamation-triangle-fill"></i>' +
                    '<span>Hasil prediksi ini merupakan estimasi model Machine Learning Logistic Regression dan tidak dapat digunakan sebagai diagnosis medis.</span>' +
                '</div>' +

                '<div class="row mt-5">' +
                    '<div class="col-md-6 mb-3"><button type="button" id="predictAgain" class="btn btn-primary w-100">Prediksi Lagi</button></div>' +
                    '<div class="col-md-6"><a href="/" class="btn btn-outline-primary w-100">Kembali ke Beranda</a></div>' +
                '</div>' +
            '</div>';

        document.getElementById('predictAgain').addEventListener('click', function () {
            container.innerHTML = '';
            form.reset();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });

        var card = container.querySelector('.result-card');
        if (card) {
            card.setAttribute('tabindex', '-1');
            card.focus({ preventScroll: true });
        }

        container.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    form.addEventListener('submit', function (event) {
        event.preventDefault();
        clearError();
        setLoading(true);

        fetch('/predict', {
            method: 'POST',
            body: new FormData(form)
        })
            .then(function (response) {
                return response.json().then(function (body) {
                    return { ok: response.ok, body: body };
                });
            })
            .then(function (res) {
                setLoading(false);
                if (!res.ok || res.body.status !== 'success') {
                    showError(res.body.message || 'Terjadi kesalahan. Silakan coba lagi.');
                    return;
                }
                renderResult(res.body);
            })
            .catch(function () {
                setLoading(false);
                showError('Tidak dapat menghubungi server. Periksa koneksi Anda lalu coba lagi.');
            });
    });
});
