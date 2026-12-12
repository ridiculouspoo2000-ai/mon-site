/*
 * Fourmi'Action · compteur de visites interne (sans cookie de suivi, sans service extérieur)
 * POST /api/visite        → { p: "/page.html", src: "qr" | "" } : compte une page vue
 * GET  /api/visite?j=30   → les chiffres des 30 derniers jours (pour la page statistiques)
 * GET  /qr-partenaires    → compte un scan du QR code puis renvoie vers la page partenaires
 *
 * Données conservées par jour : nombre de pages vues, de visiteurs (empreinte anonyme recalculée chaque jour,
 * jamais l'adresse IP), de scans du QR code. Aucune donnée personnelle n'est stockée.
 * Un appareil marqué « ne pas compter » (cookie fa_nocount=1, posé depuis la page statistiques) n'est jamais compté.
 */
import { getStore } from "@netlify/blobs";
import crypto from "node:crypto";

export const config = { path: ["/api/visite", "/qr-partenaires"] };
const env = (k, d = "") => (globalThis.Netlify?.env?.get?.(k) ?? process.env[k] ?? d);
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" } });
const CIBLE_QR = "/partenaires-collectif-jeunes.html?src=qr";
const ROBOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|discord|slack|headless|lighthouse|python|curl|wget|httpclient|monitor|pingdom|uptime/i;
const store = () => getStore({ name: "visites", consistency: "strong" });
const jourParis = (d = new Date()) => new Intl.DateTimeFormat("fr-CA", { timeZone: "Europe/Paris" }).format(d); // AAAA-MM-JJ

function exclu(req) {
  const c = req.headers.get("cookie") || "";
  const ua = req.headers.get("user-agent") || "";
  return /(?:^|;\s*)fa_nocount=1/.test(c) || !ua || ROBOT.test(ua);
}
function empreinte(req, jour) {
  const ip = req.headers.get("x-nf-client-connection-ip") || req.headers.get("x-forwarded-for") || "?";
  const ua = req.headers.get("user-agent") || "";
  return crypto.createHash("sha256").update(ip + "|" + ua + "|" + jour + "|" + env("DI_SECRET", "fa-visites")).digest("hex").slice(0, 16);
}
const vide = () => ({ v: 0, u: 0, p: {}, qr: 0, qru: 0, sqr: 0, h: [], hq: [] });
async function lireJour(s, j) { try { const o = await s.get("j/" + j, { type: "json" }); return o ? { ...vide(), ...o } : vide(); } catch { return vide(); } }

async function compter(req, j, maj) {
  const s = store();
  // deux essais en cas d'écriture simultanée
  for (let i = 0; i < 2; i++) {
    const o = await lireJour(s, j); maj(o);
    try { await s.setJSON("j/" + j, o); return; } catch { /* nouvel essai */ }
  }
}

export default async (req) => {
  const url = new URL(req.url);
  const j = jourParis();

  if (url.pathname === "/qr-partenaires") {
    if (!exclu(req)) {
      const e = empreinte(req, j);
      try { await compter(req, j, (o) => { o.qr++; if (!o.hq.includes(e)) { o.hq.push(e); o.qru++; } }); } catch {}
    }
    return new Response(null, { status: 302, headers: { Location: CIBLE_QR, "Cache-Control": "no-store" } });
  }

  if (req.method === "GET") {
    const n = Math.min(Math.max(parseInt(url.searchParams.get("j") || "30", 10) || 30, 1), 400);
    const s = store(); const jours = [];
    const now = Date.now();
    const cles = Array.from({ length: n }, (_, i) => jourParis(new Date(now - i * 864e5)));
    const tout = await Promise.all(cles.map((k) => lireJour(s, k)));
    tout.forEach((o, i) => jours.push({ jour: cles[i], vues: o.v, visiteurs: o.u, scans: o.qr, scanneurs: o.qru, visitesQr: o.sqr, pages: o.p }));
    return json({ ok: true, jours });
  }

  if (req.method !== "POST") return json({ ok: false }, 405);
  if (exclu(req)) return json({ ok: true, compte: false });
  let b; try { b = await req.json(); } catch { return json({ ok: false }, 400); }
  let p = String(b.p || "/").slice(0, 120).split(/[?#]/)[0].replace(/\/index\.html$/, "/").replace(/\.html$/, "");
  if (!/^\/[\w\-./]*$/.test(p)) return json({ ok: false }, 400);
  if (p === "") p = "/";
  const e = empreinte(req, j);
  try {
    await compter(req, j, (o) => {
      o.v++; o.p[p] = (o.p[p] || 0) + 1;
      if (!o.h.includes(e)) { o.h.push(e); o.u++; }
      if (b.src === "qr") o.sqr++;
    });
  } catch { return json({ ok: false }, 500); }
  return json({ ok: true, compte: true });
};
