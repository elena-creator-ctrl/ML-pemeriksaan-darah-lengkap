// Supabase > Edge Functions > buat fungsi bernama "kelola-akun", tempel file ini, Deploy.
import { createClient } from "https://esm.sh/@supabase/supabase-js@2.45.4";
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type" };
const jawab = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const token = (req.headers.get("Authorization") ?? "").replace("Bearer ", "");
  const { data: { user } } = await sb.auth.getUser(token);
  if (!user) return jawab({ error: "Belum masuk" }, 401);
  const { data: saya } = await sb.from("profiles").select("nama,role,aktif").eq("id", user.id).single();
  if (saya?.role !== "admin" || !saya.aktif) return jawab({ error: "Hanya admin" }, 403);
  const b = await req.json();
  const catat = (aksi: string, objek: string) => sb.from("audit").insert({ aktor: user.id, aktor_nama: saya.nama, aksi, objek });

  if (b.aksi === "tambah") {
    if (!b.password || b.password.length < 8) return jawab({ error: "Kata sandi minimal 8 karakter" }, 400);
    const { data, error } = await sb.auth.admin.createUser({ email: b.email, password: b.password, email_confirm: true });
    if (error) return jawab({ error: error.message }, 400);
    const p = await sb.from("profiles").insert({ id: data.user.id, nama: b.nama, email: b.email, role: b.role });
    if (p.error) { await sb.auth.admin.deleteUser(data.user.id); return jawab({ error: p.error.message }, 400); }
    await catat("TAMBAH AKUN", `${b.email} (${b.role})`);
    return jawab({ ok: true });
  }
  if (b.aksi === "hapus") {
    if (b.id === user.id) return jawab({ error: "Tidak bisa menghapus akun sendiri" }, 400);
    const { data: target } = await sb.from("profiles").select("email").eq("id", b.id).single();
    const { error } = await sb.auth.admin.deleteUser(b.id);
    if (error) return jawab({ error: error.message }, 400);
    await catat("HAPUS AKUN", target?.email ?? b.id);
    return jawab({ ok: true });
  }
  return jawab({ error: "Aksi tidak dikenal" }, 400);
});
