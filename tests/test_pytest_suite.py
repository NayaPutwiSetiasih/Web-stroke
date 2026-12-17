import json
import os
import sqlite3
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

import app as app_module

VALID = {
    'age': '55', 'gender': '1', 'hypertension': '1',
    'heart_disease': '0', 'diabetes': '0', 'bmi': '25.5'
}


@pytest.fixture()
def client():
    app = app_module.app
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as test_client:
        yield test_client


@pytest.mark.parametrize('route', ['/', '/prediction', '/information', '/consultation', '/history'])
def test_get_routes_ok(client, route):
    assert client.get(route, follow_redirects=True).status_code == 200


def test_predict_valid_returns_success(client):
    resp = client.post('/predict', data=VALID)
    body = resp.get_json()
    assert resp.status_code == 200
    assert body['status'] == 'success'
    assert body['risk_category'] in ('Berisiko Stroke', 'Tidak Berisiko Stroke')
    assert body['risk_level'] in ('Rendah', 'Sedang', 'Tinggi')
    assert isinstance(body['recommendation'], list) and body['recommendation']


@pytest.mark.parametrize('field,value', [
    ('gender', '2'),
    ('hypertension', '5'),
    ('heart_disease', '9'),
    ('diabetes', '2'),
])
def test_predict_rejects_invalid_category(client, field, value):
    data = dict(VALID)
    data[field] = value
    assert client.post('/predict', data=data).status_code == 400


def test_predict_rejects_non_numeric(client):
    data = dict(VALID)
    data['age'] = 'abc'
    assert client.post('/predict', data=data).status_code == 400


@pytest.mark.parametrize('field,value', [
    ('age', '0'), ('age', '121'), ('age', '999'),
    ('bmi', '0'), ('bmi', '0.5'), ('bmi', '81'), ('bmi', '999'),
])
def test_predict_rejects_out_of_range(client, field, value):
    data = dict(VALID)
    data[field] = value
    resp = client.post('/predict', data=data)
    assert resp.status_code == 400
    assert resp.get_json()['status'] == 'error'


@pytest.mark.parametrize('field,value', [
    ('bmi', 'nan'), ('bmi', 'inf'), ('bmi', '1e400'),
])
def test_predict_rejects_non_finite(client, field, value):
    data = dict(VALID)
    data[field] = value
    resp = client.post('/predict', data=data)
    assert resp.status_code == 400
    assert resp.get_json()['status'] == 'error'


def test_predictor_keeps_no_shared_result_state():
    assert not hasattr(app_module.predictor, 'hasil')
    low = app_module.predictor.prosesInput({
        'age': 30, 'gender': 0, 'hypertension': 0,
        'heart_disease': 0, 'diabetes': 0, 'bmi': 22,
    })
    high = app_module.predictor.prosesInput({
        'age': 75, 'gender': 1, 'hypertension': 1,
        'heart_disease': 1, 'diabetes': 1, 'bmi': 45,
    })
    assert low.probabilitas < high.probabilitas
    assert app_module.predictor.tampilHasil(low)['probability'] == round(low.probabilitas * 100, 1)


def test_predict_requires_csrf_token():
    app = app_module.app
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = True
    try:
        with app.test_client() as csrf_client:
            assert csrf_client.post('/predict', data=VALID).status_code == 400
    finally:
        app.config['WTF_CSRF_ENABLED'] = False


def test_model_metadata_matches_model():
    meta_path = os.path.join(ROOT, 'model', 'metadata.json')
    assert os.path.exists(meta_path), 'metadata.json belum dibuat - jalankan train_model.py'
    with open(meta_path, encoding='utf-8') as f:
        meta = json.load(f)
    assert meta['feature_names'] == app_module.predictor.lrModel.feature_names


def _insert_prediction():
    conn = sqlite3.connect(app_module.DB_PATH)
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO predictions (age, gender, hypertension, heart_disease, diabetes, glucose, bmi, probability, risk_category, created_at) '
        "VALUES (?,?,?,?,?,?,?,?,?,?)",
        (55, 'Laki-laki', 'Ya', 'Tidak', 'Tidak', 91, 25.5, 42.1, 'Berisiko Stroke', '2026-11-15 10:00:00'),
    )
    prediction_id = cur.lastrowid
    conn.commit()
    conn.close()
    return prediction_id


def test_delete_history_removes_single_row(client):
    prediction_id = _insert_prediction()
    resp = client.post(f'/history/delete/{prediction_id}')
    assert resp.status_code == 302
    conn = sqlite3.connect(app_module.DB_PATH)
    remaining = conn.execute('SELECT COUNT(*) FROM predictions WHERE id = ?', (prediction_id,)).fetchone()[0]
    conn.close()
    assert remaining == 0


def test_delete_history_unknown_id_keeps_data(client):
    before = client.get('/history')
    assert before.status_code == 200
    conn = sqlite3.connect(app_module.DB_PATH)
    total_before = conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0]
    conn.close()

    resp = client.post('/history/delete/999999999')
    assert resp.status_code == 302

    conn = sqlite3.connect(app_module.DB_PATH)
    total_after = conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0]
    conn.close()
    assert total_after == total_before
