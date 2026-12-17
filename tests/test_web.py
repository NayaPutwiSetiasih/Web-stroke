import sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

import app as app_module
app = app_module.app
app.config['TESTING'] = True
app.config['WTF_CSRF_ENABLED'] = False

results = []
routes = ['/', '/prediction', '/information', '/consultation', '/history']

with app.test_client() as client:
    for route in routes:
        resp = client.get(route, follow_redirects=True)
        status = 'OK' if resp.status_code == 200 else 'FAIL'
        size = len(resp.data)
        results.append(f"[{status}] GET {route} - HTTP {resp.status_code} ({size} bytes)")

    # Test POST to /predict dengan data valid (JSON response)
    resp = client.post('/predict', data={
        'age': '55', 'gender': '1', 'hypertension': '1',
        'heart_disease': '0', 'diabetes': '0', 'bmi': '25.5'
    })
    body = resp.get_json(silent=True) or {}
    ok = resp.status_code == 200 and body.get('status') == 'success' and 'risk_category' in body and 'recommendation' in body
    results.append(f"[{'OK' if ok else 'FAIL'}] POST /predict valid - HTTP {resp.status_code} (JSON status: {body.get('status')})")

    # Test validasi: nilai kategori di luar 0/1 harus ditolak dengan 400
    resp = client.post('/predict', data={
        'age': '55', 'gender': '2', 'hypertension': '1',
        'heart_disease': '0', 'diabetes': '0', 'bmi': '25.5'
    })
    body = resp.get_json(silent=True) or {}
    ok = resp.status_code == 400 and body.get('status') == 'error'
    results.append(f"[{'OK' if ok else 'FAIL'}] POST /predict gender=2 ditolak - HTTP {resp.status_code}")

    # Test validasi: nilai non-numerik harus ditolak dengan 400 (bukan 500)
    resp = client.post('/predict', data={
        'age': 'abc', 'gender': '1', 'hypertension': '1',
        'heart_disease': '0', 'diabetes': '0', 'bmi': '25.5'
    })
    body = resp.get_json(silent=True) or {}
    ok = resp.status_code == 400 and body.get('status') == 'error'
    results.append(f"[{'OK' if ok else 'FAIL'}] POST /predict usia non-numerik ditolak - HTTP {resp.status_code}")

    # Test validasi: usia di luar rentang harus ditolak dengan 400
    resp = client.post('/predict', data={
        'age': '999', 'gender': '1', 'hypertension': '1',
        'heart_disease': '0', 'diabetes': '0', 'bmi': '25.5'
    })
    body = resp.get_json(silent=True) or {}
    ok = resp.status_code == 400 and body.get('status') == 'error'
    results.append(f"[{'OK' if ok else 'FAIL'}] POST /predict usia di luar rentang ditolak - HTTP {resp.status_code}")

    # Test CSRF: saat proteksi aktif, POST tanpa token harus ditolak (400)
    app.config['WTF_CSRF_ENABLED'] = True
    resp = client.post('/predict', data={
        'age': '55', 'gender': '1', 'hypertension': '1',
        'heart_disease': '0', 'diabetes': '0', 'bmi': '25.5'
    })
    ok = resp.status_code == 400
    results.append(f"[{'OK' if ok else 'FAIL'}] POST /predict tanpa CSRF token ditolak - HTTP {resp.status_code}")
    app.config['WTF_CSRF_ENABLED'] = False

print('\n'.join(results))
all_ok = all('[OK]' in r for r in results)
print(f"\n{'ALL ROUTES OK' if all_ok else 'SOME ROUTES FAILED'}")
sys.exit(0 if all_ok else 1)
