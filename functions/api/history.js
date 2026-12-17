export async function onRequestGet(context) {
    try {
        if (!context.env || !context.env.DB) {
            return new Response(JSON.stringify({ riwayat: [], warning: 'D1 binding DB belum dikonfigurasi.' }), {
                status: 200,
                headers: { 'Content-Type': 'application/json; charset=utf-8' }
            });
        }

        await context.env.DB.prepare(
            'CREATE TABLE IF NOT EXISTS predictions (id INTEGER PRIMARY KEY AUTOINCREMENT, age INTEGER, gender TEXT, hypertension TEXT, heart_disease TEXT, diabetes TEXT, glucose REAL, bmi REAL, probability REAL, risk_category TEXT, created_at TEXT)'
        ).run();

        const { results } = await context.env.DB.prepare(
            'SELECT id, age, gender, hypertension, heart_disease, diabetes, glucose, bmi, probability, risk_category, created_at FROM predictions ORDER BY id DESC LIMIT 100'
        ).all();

        return new Response(JSON.stringify({ riwayat: results || [] }), {
            status: 200,
            headers: { 'Content-Type': 'application/json; charset=utf-8' }
        });
    } catch (err) {
        console.error('History error:', err);
        return new Response(JSON.stringify({ status: 'error', message: 'Gagal memuat riwayat.' }), {
            status: 500,
            headers: { 'Content-Type': 'application/json; charset=utf-8' }
        });
    }
}
