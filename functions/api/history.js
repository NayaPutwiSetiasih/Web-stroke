export async function onRequestGet(context) {
    try {
        if (!context.env || !context.env.DB) {
            return new Response(JSON.stringify({
                riwayat: [],
                page: 1,
                limit: 10,
                total: 0,
                totalPages: 1,
                warning: 'D1 binding DB belum dikonfigurasi.'
            }), {
                status: 200,
                headers: { 'Content-Type': 'application/json; charset=utf-8' }
            });
        }

        await context.env.DB.prepare(
            'CREATE TABLE IF NOT EXISTS predictions (id INTEGER PRIMARY KEY AUTOINCREMENT, age INTEGER, gender TEXT, hypertension TEXT, heart_disease TEXT, diabetes TEXT, glucose REAL, bmi REAL, probability REAL, risk_category TEXT, created_at TEXT)'
        ).run();

        const url = new URL(context.request.url);
        const rawPage = Number(url.searchParams.get('page') || 1);
        const rawLimit = Number(url.searchParams.get('limit') || 10);

        const limit = Number.isInteger(rawLimit) && rawLimit >= 1 && rawLimit <= 50 ? rawLimit : 10;
        const countRow = await context.env.DB.prepare('SELECT COUNT(*) AS total FROM predictions').first();
        const total = Number(countRow ? countRow.total : 0);
        const totalPages = Math.max(1, Math.ceil(total / limit));
        const page = Number.isInteger(rawPage) && rawPage >= 1 ? Math.min(rawPage, totalPages) : 1;
        const offset = (page - 1) * limit;

        const { results } = await context.env.DB.prepare(
            'SELECT id, age, gender, hypertension, heart_disease, diabetes, glucose, bmi, probability, risk_category, created_at FROM predictions ORDER BY id DESC LIMIT ? OFFSET ?'
        ).bind(limit, offset).all();

        return new Response(JSON.stringify({
            riwayat: results || [],
            page,
            limit,
            total,
            totalPages
        }), {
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
