// Content Studio relay (UI redesign 2026-10-22: sidebar dashboard, AIOB brand, /assets)
// Content Studio relay (Cloudflare Worker + private R2). The box does all processing; this only stores files and messages.
// Browser: password login -> signed cookie. Box agent: Bearer BOX_TOKEN.
// R2 layout: uploads/<id>/<name> · outputs/<job>/<file> · requests/<job>.json · cancel/<job> · state/state.json · state/reels.json · state/scripts/*
import HTML from "./index.html";
import LOGIN from "./login.html";
// Brand assets (AIOB icon/wordmark, fonts removed in the public copy: Neue Haas Display is a licensed font, add your own), base64 text modules; served at /assets/<name> without login.
import A0 from "./assets/icon-green.png.b64";
import A1 from "./assets/icon-white.png.b64";
import A7 from "./assets/style-ads-reel.webp.b64";
import A8 from "./assets/style-side-head-captions.webp.b64";
import A27 from "./assets/wordmark-green.png.b64";
import A28 from "./assets/wordmark-white.png.b64";
const ASSETS = {"icon-green.png": A0, "icon-white.png": A1, "style-ads-reel.webp": A7, "style-side-head-captions.webp": A8, "wordmark-green.png": A27, "wordmark-white.png": A28};
const enc = new TextEncoder();
async function hmac(key, msg) {
  const k = await crypto.subtle.importKey("raw", enc.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(msg)))].map(b => b.toString(16).padStart(2, "0")).join("");
}
function eq(a, b) { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
async function authed(req, env) {
  const c = (req.headers.get("cookie") || "").match(/(?:^|;\s*)cs=([^;]+)/); if (!c) return false;
  const [exp, sig] = c[1].split("."); return +exp > Date.now() / 1000 && eq(sig || "", await hmac(env.SESSION_KEY, exp));
}
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });
const rid = () => [...crypto.getRandomValues(new Uint8Array(5))].map(b => b.toString(16).padStart(2, "0")).join("");

async function serveObj(env, key, req, dl) {
  const range = req.headers.get("range"); let opts = {};
  if (range) { const m = range.match(/bytes=(\d*)-(\d*)/); if (m) { const s = m[1] ? +m[1] : undefined, e = m[2] ? +m[2] : undefined;
    opts.range = s === undefined ? { suffix: e } : (e === undefined ? { offset: s } : { offset: s, length: e - s + 1 }); } }
  const o = await env.BUCKET.get(key, opts); if (!o) return new Response("not found", { status: 404 });
  const h = new Headers(); o.writeHttpMetadata(h); h.set("etag", o.httpEtag); h.set("accept-ranges", "bytes");
  const name = key.split("/").pop(); const ext = name.split(".").pop().toLowerCase();
  if (!h.get("content-type")) h.set("content-type", { mp4: "video/mp4", png: "image/png", jpg: "image/jpeg", md: "text/plain; charset=utf-8", json: "application/json", edl: "text/plain", csv: "text/plain", txt: "text/plain; charset=utf-8" }[ext] || "application/octet-stream");
  // RFC 6266/5987: ASCII fallback + UTF-8 filename* (2026-10-22: names with %, em dashes etc. broke the header)
  if (dl) h.set("content-disposition", `attachment; filename="${name.replace(/[^\x20-\x7e]|["\\%;]/g, "_")}"; filename*=UTF-8''${encodeURIComponent(name).replace(/['()*]/g, c => "%" + c.charCodeAt(0).toString(16).toUpperCase())}`);
  // cache: previews/posters never change; outputs rarely (same name = same job file); state is live
  h.set("cache-control", key.includes("/_pv/") || /^uploads\/[^/]+\/thumb\.jpg$/.test(key) ? "private, max-age=31536000, immutable" : key.startsWith("outputs/") ? "private, max-age=86400" : "no-store");
  if (opts.range && o.range) { const st = o.range.offset ?? (o.size - o.range.suffix), len = o.range.length ?? (o.size - st);
    h.set("content-range", `bytes ${st}-${st + len - 1}/${o.size}`); h.set("content-length", len); return new Response(o.body, { status: 206, headers: h }); }
  h.set("content-length", o.size); return new Response(o.body, { headers: h });
}

// multipart upload helpers shared by browser (uploads/) and box (outputs/, state/)
async function mp(env, url, req, prefixOk) {
  const a = url.searchParams.get("action"), key = url.searchParams.get("key");
  if (a === "init") { const b = await req.json(); const k = prefixOk === "uploads/" ? `uploads/${rid()}/${b.name.replace(/[^A-Za-z0-9._-]+/g, "_")}` : b.key;
    if (!k.startsWith(prefixOk)) return J({ error: "prefix" }, 403);
    const u = await env.BUCKET.createMultipartUpload(k, { customMetadata: { size: String(b.size || 0) } }); return J({ key: k, uploadId: u.uploadId }); }
  if (!key || !key.startsWith(prefixOk)) return J({ error: "prefix" }, 403);
  const u = env.BUCKET.resumeMultipartUpload(key, url.searchParams.get("uploadId"));
  if (a === "part") { const p = await u.uploadPart(+url.searchParams.get("part"), req.body); return J({ partNumber: p.partNumber, etag: p.etag }); }
  if (a === "complete") { const b = await req.json(); await u.complete(b.parts); return J({ ok: true, key }); }
  if (a === "abort") { await u.abort(); return J({ ok: true }); }
  return J({ error: "action" }, 400);
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), p = url.pathname;
    // ---- box agent ----
    if (p.startsWith("/box/")) {
      if (!eq(req.headers.get("authorization") || "", "Bearer " + env.BOX_TOKEN)) return J({ error: "auth" }, 401);
      if (p === "/box/list") { const l = await env.BUCKET.list({ prefix: url.searchParams.get("prefix") || "", limit: 1000 }); return J(l.objects.map(o => ({ key: o.key, size: o.size }))); }
      if (p === "/box/mp") return mp(env, url, req, "");
      const key = decodeURIComponent(p.slice("/box/obj/".length));
      if (req.method === "GET") return serveObj(env, key, req, false);
      if (req.method === "PUT") { await env.BUCKET.put(key, req.body); return J({ ok: true }); }
      if (req.method === "DELETE") { await env.BUCKET.delete(key); return J({ ok: true }); }
      return J({ error: "method" }, 405);
    }
    // ---- brand assets (public, cached a year) ----
    if (p.startsWith("/assets/")) { const n = p.slice(8), b = ASSETS[n]; if (!b) return new Response("not found", { status: 404 });
      const bin = Uint8Array.from(atob(b), c => c.charCodeAt(0));
      return new Response(bin, { headers: { "content-type": n.endsWith(".woff2") ? "font/woff2" : n.endsWith(".webp") ? "image/webp" : "image/png", "cache-control": "public, max-age=31536000, immutable" } }); }
    // ---- login ----
    if (p === "/login" && req.method === "GET") return new Response(LOGIN.replace("{{BAD}}", url.searchParams.get("bad") ? "Wrong password." : ""), { headers: { "content-type": "text/html" } });
    if (p === "/login" && req.method === "POST") {
      const f = await req.formData();
      const typed = String(f.get("password") || "").trim();
      const hex = [...new Uint8Array(await crypto.subtle.digest("SHA-256", enc.encode(typed)))].map(b => b.toString(16).padStart(2, "0")).join("");
      const ok = env.APP_PASSWORD_SHA256 ? eq(hex, env.APP_PASSWORD_SHA256.trim().toLowerCase()) : eq(typed, env.APP_PASSWORD || "");
      if (!ok) { await new Promise(r => setTimeout(r, 800)); return Response.redirect(url.origin + "/login?bad=1", 303); }
      const exp = String(Math.floor(Date.now() / 1000) + 30 * 86400);
      const nx = ((req.headers.get("cookie") || "").match(/(?:^|;\s*)cs_next=([^;]+)/) || [])[1];
      return new Response(null, { status: 303, headers: { location: nx === "board" ? "/board/" : "/", "set-cookie": `cs=${exp}.${await hmac(env.SESSION_KEY, exp)}; Max-Age=2592000; Path=/; HttpOnly; Secure; SameSite=Lax` } });
    }
    if (p === "/logout") return new Response(null, { status: 303, headers: { location: "/login", "set-cookie": "cs=; Max-Age=0; Path=/" } });
    if (!(await authed(req, env)) && (p === "/board" || p.startsWith("/board/"))) return new Response(null, { status: 302, headers: { location: url.origin + "/login", "set-cookie": "cs_next=board; Max-Age=600; Path=/; Secure; SameSite=Lax" } });
    if (!(await authed(req, env))) return p.startsWith("/api") || p.startsWith("/r2") ? J({ error: "login" }, 401) : Response.redirect(url.origin + "/login", 302);
    // ---- app ----
    // ---- flywheel whiteboard (2026-10-26): static Excalidraw app stored in R2 under board/ ----
    if (p === "/board") return Response.redirect(url.origin + "/board/", 302);
    if (p.startsWith("/board/")) {
      let k; try { k = decodeURIComponent(p.slice(7)); } catch { return new Response("bad path", { status: 400 }); }
      if (!k || k.endsWith("/")) k += "index.html"; if (k.includes("..")) return new Response("no", { status: 403 });
      const o = await env.BUCKET.get("board/" + k); if (!o) return new Response("not found", { status: 404 });
      const ext = k.split(".").pop().toLowerCase();
      const ct = { html: "text/html; charset=utf-8", js: "text/javascript; charset=utf-8", css: "text/css; charset=utf-8", json: "application/json", webp: "image/webp", png: "image/png", jpg: "image/jpeg", svg: "image/svg+xml", woff2: "font/woff2", ttf: "font/ttf" }[ext] || "application/octet-stream";
      const cc = k.startsWith("assets/") || k.startsWith("fonts/") ? "private, max-age=31536000, immutable" : k.startsWith("img/") ? "private, max-age=86400" : "no-cache";
      return new Response(o.body, { headers: { "content-type": ct, "cache-control": cc, etag: o.httpEtag } });
    }
    if (p === "/") return new Response(HTML, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
    if (p === "/api/upload") return mp(env, url, req, "uploads/");
    // upload thumbnail (2026-12-10, Engineer 2): the browser stores a small JPEG frame as uploads/<id>/thumb.jpg, next to the upload, in the same private bucket.
    if (p === "/api/thumb" && req.method === "PUT") {
      const k = url.searchParams.get("key") || "";
      if (!/^uploads\/[A-Za-z0-9_-]+\/thumb\.jpg$/.test(k)) return J({ error: "key" }, 400);
      const b = await req.arrayBuffer();
      if (b.byteLength < 100 || b.byteLength > 600 * 1024) return J({ error: "size" }, 413);
      const u8 = new Uint8Array(b); if (u8[0] !== 0xff || u8[1] !== 0xd8) return J({ error: "not a jpeg" }, 415);
      await env.BUCKET.put(k, b, { httpMetadata: { contentType: "image/jpeg" } }); return J({ ok: true, key: k });
    }
    if (p === "/api/jobs" && req.method === "POST") {
      const b = await req.json(); const id = new Date().toISOString().slice(5, 19).replace(/[-:T]/g, "") + "-" + rid().slice(0, 4);
      const body = JSON.stringify({ id, kind: b.kind, file: b.file || null, options: b.options || {}, created: Date.now() / 1000 });
      // 2026-10-22: a video job only runs when the page says the user pressed Start (start: true). Anything else (e.g. an old
      // open tab's "start when uploaded") is parked under staged/ and never reaches the box.
      if (b.file && b.start !== true) { await env.BUCKET.put(`staged/${id}.json`, body); return J({ id, staged: true }); }
      await env.BUCKET.put(`requests/${id}.json`, body); return J({ id });
    }
    let m = p.match(/^\/api\/jobs\/([\w-]+)\/cancel$/);
    if (m) {
      // Not picked up yet: mark the request cancelled so the box records it as Cancelled without running it.
      const q = await env.BUCKET.get(`requests/${m[1]}.json`);
      if (q) { const r = await q.json(); r.cancelled = true; await env.BUCKET.put(`requests/${m[1]}.json`, JSON.stringify(r)); }
      await env.BUCKET.delete(`staged/${m[1]}.json`);
      await env.BUCKET.put(`cancel/${m[1]}`, "1"); return J({ ok: true });
    }
    if (p === "/api/state") {
      const s = await env.BUCKET.get("state/state.json"); const st = s ? await s.json() : { jobs: [], uploads: [], scripts: [], seen: 0 };
      const pend = await env.BUCKET.list({ prefix: "requests/" });
      st.pending = await Promise.all(pend.objects.map(async o => (await (await env.BUCKET.get(o.key)).json())));
      st.now = Date.now() / 1000; return J(st);
    }
    if (p.startsWith("/r2/")) { const raw = p.slice(4); let key; try { key = decodeURIComponent(raw); } catch { key = decodeURIComponent(raw.replace(/%(?![0-9A-Fa-f]{2})/g, "%25")); } /* tolerate a bare % (old links) */ if (!/^(outputs|state|uploads)\//.test(key)) return J({ error: "no" }, 403); return serveObj(env, key, req, url.searchParams.get("dl")); }
    return new Response("not found", { status: 404 });
  },
};
