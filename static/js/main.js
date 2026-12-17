/* ===== Scroll Reveal =====
   Sections are hidden only while <html> has the "js" class (set inline in the
   document head), so content stays visible when JavaScript is unavailable.
   A safety timer reveals everything if the observer never fires. */
(function () {
    const sections = Array.from(document.querySelectorAll("section"));
    if (sections.length === 0) {
        return;
    }

    const revealAll = () => {
        sections.forEach((el) => el.classList.add("is-visible"));
    };

    if (!("IntersectionObserver" in window)) {
        revealAll();
        return;
    }

    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                observer.unobserve(entry.target);
            }
        });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });

    sections.forEach((el) => observer.observe(el));

    // Tandai bahwa reveal aktif. Jika baris ini tidak pernah tercapai
    // (mis. main.js gagal dimuat), skrip di <head> akan melepas class "js"
    // sehingga seluruh konten tampil normal.
    window.__revealReady = true;
})();

/* ===== Back to top ===== */
(function () {
    const backTop = document.querySelector(".back-top");
    if (!backTop) {
        return;
    }

    const toggleBackTop = () => {
        backTop.classList.toggle("is-visible", window.scrollY > 480);
    };

    backTop.addEventListener("click", (event) => {
        event.preventDefault();
        window.scrollTo({ top: 0, behavior: "smooth" });
    });

    window.addEventListener("scroll", toggleBackTop, { passive: true });
    toggleBackTop();
})();

/* ===== Chatbot Konsultasi Interaktif (Rule-Based) ===== */
class KonsultasiEngine {
    constructor() {
        // Aturan / keyword chatbot (rule-based)
        this.rules = [
            {
                keywords: ["hi", "halo", "hai", "assalamualaikum", "selamat pagi", "selamat siang", "selamat sore", "selamat malam", "pagi", "siang", "sore", "malam", "hello", "hey"],
                response: "Halo! 👋 Selamat datang di konsultasi interaktif StrokePredict. Ada yang bisa saya bantu? Anda bisa bertanya seputar stroke, gejala, faktor risiko, pencegahan, atau cara menggunakan sistem ini."
            },
            {
                keywords: ["apa itu stroke", "pengertian stroke", "definisi stroke", "stroke itu apa", "apakah stroke", "tentang stroke", "penyakit stroke"],
                response: "Stroke adalah kondisi medis serius yang terjadi ketika pasokan darah ke bagian otak terganggu atau berkurang, sehingga sel-sel otak kekurangan oksigen dan nutrisi. Akibatnya, sel-sel otak dapat mati dalam hitungan menit. Stroke merupakan kondisi darurat medis yang memerlukan penanganan segera untuk mengurangi risiko kerusakan otak permanen."
            },
            {
                keywords: ["jenis stroke", "macam stroke", "tipe stroke", "klasifikasi stroke", "jenis-jenis stroke"],
                response: "Secara umum, stroke dibagi menjadi 2 jenis utama:<br><br>1. <strong>Stroke Iskemik</strong> (~85% kasus): terjadi akibat penyumbatan pembuluh darah otak oleh bekuan darah.<br>2. <strong>Stroke Hemoragik</strong>: terjadi akibat pecahnya pembuluh darah otak yang menyebabkan perdarahan.<br><br>Ada juga <strong>Transient Ischemic Attack (TIA)</strong> atau stroke ringan yang gejalanya sementara dan merupakan peringatan dini sebelum stroke berat."
            },
            {
                keywords: ["gejala stroke", "tanda stroke", "ciri stroke", "gejala", "tanda-tanda", "ciri-ciri", "cepat", "wajah", "senyum", "bicara", "bicara pelo", "mati rasa", "lemah", "sebelah"],
                response: "Ingat metode <strong>SEGERA</strong> untuk mengenali gejala stroke:<br><br>• <strong>S</strong> - <strong>Senyum</strong>: Senyum tidak simetris / mencong ke satu sisi<br>• <strong>E</strong> - <strong>Gerak</strong>: Gerakan tangan/kaki melemah atau mati rasa satu sisi<br>• <strong>G</strong> - <strong>Bicara</strong>: Bicara pelo, tidak jelas, atau tidak bisa berbicara<br>• <strong>E</strong> - <strong>Ekspresi</strong>: Wajah kaku tidak bisa tersenyum<br>• <strong>R</strong> - <strong>Raba</strong>: Gangguan rasa raba / kesemutan<br>• <strong>A</strong> - <strong>Air Minum</strong>: Kesulitan menelan<br><br>Selain itu, gejala lain meliputi sakit kepala hebat mendadak, penglihatan kabur/hilang satu mata, dan kehilangan keseimbangan. Jika mengalami gejala ini, <strong>segera ke IGD atau hubungi 119</strong>."
            },
            {
                keywords: ["faktor risiko", "penyebab stroke", "risiko stroke", "berisiko", "pemicu", "kolesterol", "alkohol", "obesitas", "genetik", "keturunan", "keluarga"],
                response: "Faktor risiko stroke terdiri dari 2 kategori:<br><br><strong>Tidak dapat diubah:</strong><br>• Usia (semakin tua semakin berisiko)<br>• Jenis kelamin (laki-laki lebih berisiko)<br>• Riwayat keluarga / genetik<br><br><strong>Dapat diubah:</strong><br>• Hipertensi (tekanan darah tinggi)<br>• Diabetes melitus<br>• Penyakit jantung, terutama fibrilasi atrium<br>• Kadar kolesterol tinggi<br>• Kebiasaan merokok dan konsumsi alkohol<br>• Obesitas (BMI tinggi)<br>• Kurang aktivitas fisik<br>• Pola makan tidak sehat<br><br>Mengontrol faktor risiko yang dapat diubah sangat penting untuk mencegah stroke."
            },
            {
                keywords: ["hipertensi", "tekanan darah tinggi", "darah tinggi", "tekanan darah"],
                response: "Hipertensi atau tekanan darah tinggi adalah <strong>faktor risiko utama stroke</strong>. Tekanan darah tinggi (>140/90 mmHg) merusak dinding pembuluh darah sehingga memudahkan terjadinya penyumbatan atau pecahnya pembuluh darah otak. Kontrol tekanan darah dengan rutin minum obat hipertensi, kurangi garam, dan periksa tekanan darah secara berkala."
            },
            {
                keywords: ["diabetes", "gula darah", "kencing manis"],
                response: "Diabetes melitus meningkatkan risiko stroke 2-4 kali lipat. Kadar gula darah tinggi merusak pembuluh darah dan mempercepat aterosklerosis (penumpukan plak). Pasien diabetes disarankan menjaga gula darah tetap terkontrol melalui pola makan sehat, olahraga teratur, dan kepatuhan minum obat."
            },
            {
                keywords: ["jantung", "fibrilasi", "penyakit jantung"],
                response: "Penyakit jantung, terutama <strong>fibrilasi atrium</strong> (detak jantung tidak beraturan), meningkatkan risiko stroke hingga 5 kali lipat. Jantung yang tidak berdetak normal dapat membentuk bekuan darah yang kemudian terbawa ke otak dan menyumbat pembuluh darah. Pemeriksaan jantung secara rutin sangat penting bagi penderita penyakit jantung."
            },
            {
                keywords: ["merokok", "rokok", "perokok"],
                response: "Merokok sangat berbahaya bagi kesehatan otak. Kandungan zat dalam rokok merusak pembuluh darah, meningkatkan tekanan darah, dan mempercepat penggumpalan darah. Perokok memiliki risiko stroke <strong>2-4 kali lebih tinggi</strong>. Berhenti merokok adalah salah satu langkah paling efektif untuk menurunkan risiko stroke."
            },
            {
                keywords: ["mencegah", "pencegahan", "cara mencegah", "hindari", "menghindari", "sehat", "pola hidup", "olahraga", "diet", "makanan", "garam", "lelah", "stres"],
                response: "Cara mencegah stroke dengan gaya hidup sehat (<strong>CERDIK</strong>):<br><br>• <strong>C</strong>ek kesehatan secara rutin<br>• <strong>E</strong>nghindari asap rokok dan alkohol<br>• <strong>R</strong>ajin aktivitas fisik minimal 30 menit/hari<br>• <strong>D</strong>iet sehat dengan gizi seimbang (kurangi garam, gula, lemak jenuh)<br>• <strong>I</strong>stirahat cukup (7-8 jam per hari)<br>• <strong>K</strong>elola stres dengan baik<br><br>Selain itu, kontrol tekanan darah, gula darah, dan kolesterol secara rutin sangat dianjurkan."
            },
            {
                keywords: ["bmi", "berat badan", "obesitas", "kurus", "gemuk", "indeks massa tubuh"],
                response: "BMI (Body Mass Index) atau Indeks Massa Tubuh adalah ukuran berat badan relatif terhadap tinggi badan. Kategori BMI:<br>• < 18.5: Kurus<br>• 18.5 - 24.9: Normal<br>• 25 - 29.9: Berlebih (Overweight)<br>• >= 30: Obesitas<br><br>Obesitas meningkatkan risiko hipertensi, diabetes, dan kolesterol tinggi yang merupakan faktor risiko stroke. Menjaga BMI dalam rentang normal sangat penting untuk kesehatan pembuluh darah."
            },
            {
                keywords: ["glukosa", "kadar gula", "gula darah"],
                response: "Kadar glukosa rata-rata yang tinggi menandakan risiko diabetes. Kadar gula darah normal:<br>• Puasa: 70-99 mg/dL<br>• 2 jam setelah makan: < 140 mg/dL<br>• HbA1c: < 5.7%<br><br>Kadar gula darah tinggi yang berkelanjutan merusak pembuluh darah otak. Periksa gula darah secara rutin, terutama jika memiliki faktor risiko diabetes."
            },
            {
                keywords: ["usia", "umur", "tua"],
                response: "Usia merupakan faktor risiko stroke yang tidak dapat diubah. Risiko stroke meningkat seiring bertambahnya usia, terutama setelah <strong>usia 55 tahun</strong>. Semakin tua usia, pembuluh darah semakin kaku dan rentan terhadap kerusakan. Namun, gaya hidup sehat sejak dini dapat menunda dan mengurangi risiko stroke."
            },
            {
                keywords: ["pengobatan", "obat", "terapi", "aspirin"],
                response: "Pengobatan stroke tergantung pada jenisnya. Pada stroke iskemik akut, dokter dapat memberikan obat penghancur bekuan darah (tPA) atau prosedur trombektomi mekanis, terutama jika pasien tiba di rumah sakit dalam <strong>golden period 3-4,5 jam</strong>. Pasien juga dapat diberikan obat antiplatelet (aspirin, clopidogrel), obat antikoagulan, dan obat penurun tekanan darah/kolesterol. <strong>Penting: jangan mengonsumsi obat tanpa resep dokter.</strong> Pengobatan harus sesuai anjuran dokter spesialis."
            },
            {
                keywords: ["sembuh", "pulih", "rehabilitasi", "pemulihan", "bekas stroke"],
                response: "Pemulihan stroke memerlukan rehabilitasi yang komprehensif dan berkelanjutan, meliputi fisioterapi (terapi fisik), terapi wicara, terapi okupasi, serta dukungan psikologis. Keberhasilan pemulihan dipengaruhi oleh: kecepatan penanganan awal, kepatuhan pengobatan, dukungan keluarga, dan semangat pasien. Beberapa pasien dapat pulih hampir sepenuhnya, namun sebagian lain mungkin mengalami kecacatan permanen. Konsultasikan program rehabilitasi dengan tim medis."
            },
            {
                keywords: ["rujukan", "dokter", "spesialis", "saraf", "rumah sakit", "rs", "rawat", "konsultasi dokter", "kapan harus ke dokter"],
                response: "Anda disarankan segera berkonsultasi ke dokter jika:<br><br>• Mengalami gejala stroke (senyum tidak simetris, anggota tubuh lemah satu sisi, bicara pelo)<br>• Memiliki tekanan darah tinggi yang tidak terkontrol<br>• Mengidap diabetes atau penyakit jantung<br>• Ada riwayat stroke dalam keluarga<br>• Hasil prediksi menunjukkan risiko sedang atau tinggi<br><br>Konsultasikan ke dokter spesialis saraf terdekat untuk pemeriksaan lebih lanjut."
            },
            {
                keywords: ["prediksi", "gunakan sistem", "cara pakai", "cara menggunakan", "fitur", "input", "form", "penggunaan", "proses prediksi", "halaman", "menu"],
                response: "Cara menggunakan sistem StrokePredict:<br><br>1. Buka menu <strong>'Prediksi'</strong> di navigasi atas.<br>2. Isi form data kesehatan Anda: usia, jenis kelamin, riwayat hipertensi, penyakit jantung, riwayat diabetes (Ya/Tidak), dan BMI.<br>3. Klik tombol <strong>'Prediksi Sekarang'</strong>.<br>4. Sistem akan memproses data menggunakan model Logistic Regression.<br>5. Hasil prediksi berupa tingkat risiko stroke beserta saran kesehatan akan ditampilkan.<br><br>Anda juga dapat membaca informasi stroke pada menu <strong>'Informasi'</strong>."
            },
            {
                keywords: ["riwayat", "database", "tersimpan", "simpan", "hasil sebelumnya", "history"],
                response: "Setiap hasil prediksi Anda <strong>otomatis tersimpan di database SQLite</strong> sebagai riwayat prediksi."
            },
            {
                keywords: ["terima kasih", "makasih", "thank", "thanks", "mantap", "oke", "ok", "baik", "sip"],
                response: "Sama-sama! 😊 Semoga informasi ini bermanfaat. Jaga kesehatan dan jangan ragu untuk melakukan prediksi risiko stroke secara rutin. Jika ada pertanyaan lain, silakan ketik di sini ya!"
            },
            {
                keywords: ["selesai", "keluar", "bye", "dadah", "sampai jumpa", "sudah cukup", "tidak ada"],
                response: "Terima kasih telah menggunakan konsultasi interaktif StrokePredict! 🙏 Jangan lupa untuk menerapkan gaya hidup sehat dan lakukan prediksi risiko stroke secara berkala. Sampai jumpa!"
            }
        ];

        // Normalisasi keyword sekali di awal agar pencocokan konsisten
        // dengan teks pertanyaan yang sudah dinormalisasi.
        this.rules = this.rules.map((rule) => ({
            response: rule.response,
            keywords: rule.keywords.map((keyword) => this.normalize(keyword))
        }));

        // Respons default jika tidak ada keyword yang cocok
        this.defaultReply = "Maaf, saya belum memahami pertanyaan Anda. 😊 Silakan tanyakan hal-hal seputar:<br><br>• Apa itu stroke?<br>• Gejala stroke<br>• Faktor risiko stroke<br>• Cara mencegah stroke<br>• Cara menggunakan sistem prediksi<br><br>Atau coba gunakan kata kunci seperti <em>'hipertensi'</em>, <em>'diabetes'</em>, <em>'merokok'</em>, <em>'BMI'</em>, atau <em>'glukosa'</em>.";
    }

    // Normalisasi teks: lowercase, hilangkan tanda baca & spasi berlebih
    normalize(text) {
        return text.toLowerCase()
            .replace(/[.,!?;:"'()\-]/g, ' ')
            .replace(/\s+/g, ' ')
            .trim();
    }

    // Cocokkan keyword pertanyaan dengan aturan
    matchKeyword(normalizedText) {
        for (let rule of this.rules) {
            for (let keyword of rule.keywords) {
                if (this.containsKeyword(normalizedText, keyword)) {
                    return rule.response;
                }
            }
        }
        return this.defaultReply;
    }

    // Cek keyword sebagai kata/frasa utuh (batas kata), sehingga
    // mis. "hi" tidak ikut cocok di dalam kata "hipertensi".
    containsKeyword(normalizedText, keyword) {
        if (keyword.length === 0) {
            return false;
        }
        const escaped = keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const pattern = new RegExp('(^|\\s)' + escaped + '(\\s|$)');
        return pattern.test(normalizedText);
    }

    // Hasilkan respons konsultasi
    getResponse(input) {
        const normalized = this.normalize(input);
        if (normalized.length === 0) {
            return "Silakan ketik pertanyaan Anda terlebih dahulu ya. 😊";
        }
        return this.matchKeyword(normalized);
    }
}

// Inisialisasi chatbot jika elemen ada di halaman
document.addEventListener("DOMContentLoaded", function () {
    const chatInput = document.getElementById("chatInput");
    const chatSendBtn = document.getElementById("chatSendBtn");
    const chatMessages = document.getElementById("chatMessages");

    if (!chatInput || !chatSendBtn || !chatMessages) {
        return; // Halaman bukan halaman konsultasi
    }

    const konsultasiEngine = new KonsultasiEngine();

    // Tambah pesan ke area chat
    function addMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.className = "chat-msg " + sender;

        const bubble = document.createElement("div");
        bubble.className = "chat-bubble";
        bubble.innerHTML = text;

        msgDiv.appendChild(bubble);
        chatMessages.appendChild(msgDiv);

        // Scroll ke pesan terbaru
        chatMessages.scrollTop = chatMessages.scrollHeight;

        return msgDiv;
    }

    // Tampilkan efek mengetik (typing indicator)
    function showTyping() {
        const typingDiv = document.createElement("div");
        typingDiv.className = "chat-msg bot";
        typingDiv.id = "typingIndicator";
        typingDiv.innerHTML = `
            <div class="chat-bubble">
                <div class="typing-indicator">
                    <span></span><span></span><span></span>
                </div>
            </div>`;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function removeTyping() {
        const typingEl = document.getElementById("typingIndicator");
        if (typingEl) {
            typingEl.remove();
        }
    }

    // Kirim pesan user
    function sendMessage() {
        const userText = chatInput.value.trim();
        if (!userText) {
            return;
        }

        // Tambah pesan user
        addMessage(userText.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"), "user");
        chatInput.value = "";
        chatInput.focus();

        // Tampilkan efek mengetik singkat
        showTyping();

        // Proses respons dengan delay agar terlihat natural
        setTimeout(() => {
            removeTyping();
            const response = konsultasiEngine.getResponse(userText);
            addMessage(response, "bot");
        }, 600);
    }

    // Event listener
    chatSendBtn.addEventListener("click", sendMessage);

    chatInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            e.preventDefault();
            sendMessage();
        }
    });

    // Chip saran: klik untuk langsung mengirim pertanyaan
    chatMessages.addEventListener("click", function (e) {
        const chip = e.target.closest(".chat-chip");
        if (!chip) {
            return;
        }
        chatInput.value = chip.textContent.trim();
        sendMessage();
    });
});