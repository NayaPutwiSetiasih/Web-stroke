export async function onRequestPost(context) {
    try {
        const id = Number(context.params.id);
        if (!Number.isInteger(id) || id <= 0) {
            return new Response(JSON.stringify({ status: 'error', message: 'ID tidak valid.' }), {
                status: 400,
                headers: { 'Content-Type': 'application/json; charset=utf-8' }
            });
        }

        if (!context.env || !context.env.DB) {
            return new Response(JSON.stringify({ status: 'error', message: 'D1 binding DB belum dikonfigurasi.' }), {
                status: 500,
                headers: { 'Content-Type': 'application/json; charset=utf-8' }
            });
        }

        await context.env.DB.prepare('DELETE FROM predictions WHERE id = ?').bind(id).run();

        return new Response(JSON.stringify({ status: 'success' }), {
            status: 200,
            headers: { 'Content-Type': 'application/json; charset=utf-8' }
        });
    } catch (err) {
        console.error('Delete history error:', err);
        return new Response(JSON.stringify({ status: 'error', message: 'Gagal menghapus riwayat.' }), {
            status: 500,
            headers: { 'Content-Type': 'application/json; charset=utf-8' }
        });
    }
}
