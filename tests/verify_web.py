import sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

import app as app_module
app = app_module.app
app.config['TESTING'] = True

with app.test_client() as client:
    resp = client.get('/')
    html = resp.data.decode('utf-8')

checks = {
    'navbar-brand': 'navbar-brand' in html,
    'navbar nav links': 'nav-link' in html,
    'footer': 'footer' in html.lower(),
    'hero illustration': 'hero-dashboard.svg' in html,
    'about illustration': 'about-stroke.svg' in html,
    'heart-pulse icon': 'bi-heart-pulse' in html,
    'section-badge': 'section-badge' in html,
    'hero badge': 'hero-badge' in html,
    'hero trust indicators': 'hero-trust' in html,
    'feature-card': 'feature-card' in html,
    'cta-section': 'cta-section' in html,
    'navbar toggler labelled': 'aria-label="Buka menu navigasi"' in html,
    'back-top labelled': 'aria-label="Kembali ke atas"' in html,
    'meta description': 'name="description"' in html,
    'open graph image': 'og-image.png' in html,
}

resp2 = client.get('/consultation')
html2 = resp2.data.decode('utf-8')
checks['chatbot engine loaded'] = 'main.js' in html2
checks['chatbot-card'] = 'chatbot-card' in html2
checks['chatbot-header'] = 'chatbot-header' in html2
checks['chatInput'] = 'chatInput' in html2
checks['chat live region'] = 'aria-live="polite"' in html2
checks['chat input labelled'] = 'for="chatInput"' in html2
checks['send button labelled'] = 'aria-label="Kirim pertanyaan"' in html2

resp3 = client.get('/prediction')
html3 = resp3.data.decode('utf-8')
checks['form label terhubung'] = ('for="age"' in html3) and ('id="age"' in html3)
checks['radiogroup ditandai'] = 'role="radiogroup"' in html3
checks['input riwayat diabetes'] = ('name="diabetes"' in html3) and ('Riwayat Diabetes' in html3)
checks['tidak ada input glukosa numerik'] = 'name="glucose"' not in html3

resp4 = client.get('/history')
html4 = resp4.data.decode('utf-8')
checks['halaman riwayat'] = 'Riwayat Hasil Prediksi' in html4
checks['link riwayat di navbar'] = 'href="/history"' in html
checks['og image tersedia'] = client.get('/static/img/og-image.png').status_code == 200

for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'} {name}")

all_ok = all(checks.values())
print(f"\n{'ALL CHECKS PASSED' if all_ok else 'SOME CHECKS FAILED'}")
sys.exit(0 if all_ok else 1)
