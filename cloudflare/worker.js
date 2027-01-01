const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

function b64ToBytes(value) {
  const binary = atob(value);
  return Uint8Array.from(binary, c => c.charCodeAt(0));
}
async function encryptionKey(env) {
  if (!env.CAMCONTROL_ENCRYPTION_KEY) throw new Error("CAMCONTROL_ENCRYPTION_KEY não configurada");
  return crypto.subtle.importKey("raw", b64ToBytes(env.CAMCONTROL_ENCRYPTION_KEY), "AES-GCM", false, ["encrypt"]);
}
async function encryptUrl(value, env) {
  const key = await encryptionKey(env);
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const ciphertext = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, new TextEncoder().encode(value));
  const bytes = new Uint8Array(iv.length + ciphertext.byteLength);
  bytes.set(iv); bytes.set(new Uint8Array(ciphertext), iv.length);
  return btoa(String.fromCharCode(...bytes));
}
function authorized(request, env) {
  // Configure a Cloudflare Access application for this hostname. Access validates
  // the signed assertion at the edge; this check blocks requests missing that assertion.
  return env.ALLOW_UNAUTHENTICATED === "true" || Boolean(request.headers.get("Cf-Access-Jwt-Assertion"));
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/health" && request.method === "GET") return json({ status: "ok", app: "CamControl", runtime: "cloudflare-workers" });
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(request);
    if (!authorized(request, env)) return json({ detail: "Acesso protegido. Entre pelo Cloudflare Access." }, 401);

    try {
      if (url.pathname === "/api/cameras" && request.method === "GET") {
        const { results } = await env.DB.prepare("SELECT id, name, protocol FROM cameras ORDER BY id DESC").all();
        return json(results);
      }
      if (url.pathname === "/api/cameras" && request.method === "POST") {
        const body = await request.json();
        const name = typeof body.name === "string" ? body.name.trim() : "";
        const streamUrl = typeof body.stream_url === "string" ? body.stream_url.trim() : "";
        if (!name || name.length > 120) return json({ detail: "Nome obrigatório (máximo 120 caracteres)." }, 400);
        if (streamUrl.length > 2048 || !/^rtsps?:\/\//i.test(streamUrl)) return json({ detail: "Informe uma URL RTSP ou RTSPS válida." }, 400);
        const ciphertext = await encryptUrl(streamUrl, env);
        const result = await env.DB.prepare("INSERT INTO cameras (name, protocol, stream_ciphertext, created_at) VALUES (?, 'rtsp', ?, ?)").bind(name, ciphertext, new Date().toISOString()).run();
        return json({ id: result.meta.last_row_id, name, protocol: "rtsp" }, 201);
      }
      const match = url.pathname.match(/^\/api\/cameras\/(\d+)$/);
      if (match && request.method === "DELETE") {
        const result = await env.DB.prepare("DELETE FROM cameras WHERE id = ?").bind(Number(match[1])).run();
        if (!result.meta.changes) return json({ detail: "Câmera não encontrada" }, 404);
        return new Response(null, { status: 204 });
      }
      if (url.pathname === "/api/discovery/status" && request.method === "GET") {
        return json({ available: false, mode: "cloud", detail: "A descoberta ONVIF multicast precisa ser executada por um agente instalado na mesma rede local da câmera." });
      }
      if (url.pathname === "/api/discovery/scan" && request.method === "POST") {
        return json({ detail: "A descoberta ONVIF não pode ser executada dentro da Cloudflare. Instale o agente CamControl na mesma rede local da câmera." }, 501);
      }
      return json({ detail: "Rota não encontrada" }, 404);
    } catch (error) {
      return json({ detail: error instanceof Error ? error.message : "Erro interno" }, 500);
    }
  }
};
