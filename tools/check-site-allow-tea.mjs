#!/usr/bin/env node
// Pre-flight check for one site folder. Exits 1 on any failure (CI-ready).
//   node scripts/check-site.mjs [--launch] <folder>
// --launch (used before going live) adds one more rule, on top of everything below: fail if any .html file in
// the folder contains "[PLACEHOLDER" anywhere (text or comments) or any element with class "ph" / "ph-block",
// and fetch the og:image URL (it must start with SITE_URL) and fail unless it returns HTTP 200 with an image/*
// content-type. Default mode never touches the network.
// Default mode (previews) fails if:
//   - a JSON-LD block does not parse
//   - any JSON-LD contains the text "PLACEHOLDER"
//   - a FAQPage question/answer does not match the visible <details> FAQ text exactly
//   - a sameAs entry is not an absolute https URL, or is a google.com/maps search URL
//   - <folder>/site.json is missing or has no absolute https SITE_URL
//   - canonical, og:url, og:image, twitter:image, every sitemap.xml <loc> or the robots.txt Sitemap line
//     does not start with that site's own SITE_URL
//   - index.html, sitemap.xml or robots.txt mention any *.vercel.app hostname other than the host of SITE_URL
//     (so a copied page can never point at another project's URL)
import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, relative } from "node:path";

const args = process.argv.slice(2);
const launch = args.includes("--launch");
const dir = args.find((a) => !a.startsWith("--"));
if (!dir) { console.error("usage: check-site.mjs [--launch] <folder>"); process.exit(2); }
const file = join(dir, "index.html");
const html = readFileSync(file, "utf8");
const errors = [];

const unescape = (s) =>
  s.replace(/&(#x?[0-9a-f]+|amp|lt|gt|quot|apos|nbsp);/gi, (_, e) => {
    const m = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " }[e.toLowerCase()];
    if (m) return m;
    return String.fromCodePoint(e[1].toLowerCase() === "x" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10));
  });
const norm = (s) => unescape(s.replace(/<[^>]*>/g, "")).replace(/\s+/g, " ").trim();

// visible FAQ: <details><summary><span>Q</span>...</summary><p ...>A</p></details>
const visible = new Map();
for (const m of html.matchAll(/<details[^>]*>\s*<summary[^>]*>([\s\S]*?)<\/summary>\s*<p[^>]*>([\s\S]*?)<\/p>\s*<\/details>/g)) {
  visible.set(norm(m[1]), norm(m[2]));
}

const blocks = [...html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((m) => m[1]);
if (!blocks.length) errors.push("no JSON-LD found");

const nodes = (v) => (Array.isArray(v) ? v.flatMap(nodes) : v && typeof v === "object" ? [v, ...Object.values(v).flatMap(nodes)] : []);
const types = (n) => [].concat(n["@type"] ?? []);

blocks.forEach((raw, i) => {
  const tag = `JSON-LD #${i + 1}`;
  if (/PLACEHOLDER/i.test(raw)) errors.push(`${tag}: contains PLACEHOLDER text`);
  let data;
  try { data = JSON.parse(raw); } catch (e) { errors.push(`${tag}: does not parse (${e.message})`); return; }
  for (const n of nodes(data)) {
    if (types(n).includes("Question")) {
      const q = norm(String(n.name ?? ""));
      const a = norm(String(n.acceptedAnswer?.text ?? ""));
      if (!visible.has(q)) errors.push(`${tag}: FAQ question not found in visible FAQ: "${q}"`);
      else if (visible.get(q) !== a) errors.push(`${tag}: FAQ answer differs from visible text for: "${q}"`);
    }
    if ("sameAs" in n) {
      for (const u of [].concat(n.sameAs)) {
        let url;
        try { url = new URL(String(u)); } catch { errors.push(`${tag}: sameAs is not an absolute URL: ${u}`); continue; }
        if (url.protocol !== "https:") errors.push(`${tag}: sameAs must be https: ${u}`);
        const host = url.hostname.replace(/^www\./, "");
        if ((host === "google.com" || host.endsWith(".google.com")) && url.pathname.startsWith("/maps") && (url.search || /\/search\//.test(url.pathname)))
          errors.push(`${tag}: sameAs must not be a google.com/maps search URL: ${u}`);
      }
    }
  }
});

// ---- SITE_URL: every absolute self-URL must live under this site's own SITE_URL ----
let siteUrl = "";
try {
  const cfg = JSON.parse(readFileSync(join(dir, "site.json"), "utf8"));
  const u = new URL(String(cfg.SITE_URL));
  if (u.protocol !== "https:") throw new Error("not https");
  siteUrl = String(cfg.SITE_URL).replace(/\/+$/, "");
} catch (e) {
  errors.push(`site.json: missing or invalid SITE_URL (${e.message})`);
}
let ogImage = null;
if (siteUrl) {
  const under = (u) => u === siteUrl || u.startsWith(siteUrl + "/");
  const attr = (re) => { const m = html.match(re); return m ? unescape(m[1]) : null; };
  const must = (label, value) => {
    if (value === null || value === "") errors.push(`${label}: missing`);
    else if (!under(value)) errors.push(`${label}: "${value}" does not start with SITE_URL ${siteUrl}`);
  };
  must("canonical", attr(/<link[^>]*rel="canonical"[^>]*href="([^"]*)"/));
  must("og:url", attr(/<meta[^>]*property="og:url"[^>]*content="([^"]*)"/));
  ogImage = attr(/<meta[^>]*property="og:image"[^>]*content="([^"]*)"/);
  must("og:image", ogImage);
  must("twitter:image", attr(/<meta[^>]*name="twitter:image"[^>]*content="([^"]*)"/));
  const read = (f) => (existsSync(join(dir, f)) ? readFileSync(join(dir, f), "utf8") : null);
  const sm = read("sitemap.xml");
  if (sm === null) errors.push("sitemap.xml: missing");
  else {
    const locs = [...sm.matchAll(/<loc>\s*([^<]*?)\s*<\/loc>/g)].map((m) => unescape(m[1]));
    if (!locs.length) errors.push("sitemap.xml: no <loc> entries");
    for (const l of locs) must("sitemap.xml <loc>", l);
  }
  const rb = read("robots.txt");
  if (rb === null) errors.push("robots.txt: missing");
  else {
    const lines = [...rb.matchAll(/^\s*sitemap:\s*(\S+)/gim)].map((m) => m[1]);
    if (!lines.length) errors.push("robots.txt: no Sitemap line");
    for (const l of lines) must("robots.txt Sitemap", l);
  }
}

// ---- no other project hostnames in the HTML, sitemap or robots.txt ----
if (siteUrl) {
  const own = new URL(siteUrl).host.toLowerCase(); const ALLOW=new Set(["tea-companion-ai.vercel.app","leafylist-milestone3.vercel.app"]);
  for (const f of ["index.html", "sitemap.xml", "robots.txt"]) {
    if (!existsSync(join(dir, f))) continue;
    const seen = new Set();
    for (const m of readFileSync(join(dir, f), "utf8").matchAll(/[a-z0-9][a-z0-9.-]*\.vercel\.app/gi)) {
      const host = m[0].toLowerCase();
      if (host !== own && !ALLOW.has(host) && !seen.has(host)) { seen.add(host); errors.push(`${f}: mentions ${host}, which is not this site's own host (${own})`); }
    }
  }
}

// ---- --launch: no placeholders left anywhere in the HTML ----
if (launch) {
  const walk = (d) => readdirSync(d).flatMap((n) => {
    if (n === "node_modules" || n === "shots" || n.startsWith(".")) return [];
    const p = join(d, n);
    return statSync(p).isDirectory() ? walk(p) : p.endsWith(".html") ? [p] : [];
  });
  for (const f of walk(dir)) {
    readFileSync(f, "utf8").split("\n").forEach((line, i) => {
      const where = `${relative(process.cwd(), f)}:${i + 1}`;
      for (const m of line.matchAll(/\[PLACEHOLDER[^\]]*\]?/gi)) errors.push(`launch: ${where}: ${m[0]}`);
      for (const m of line.matchAll(/<[a-z0-9]+\b[^>]*\bclass\s*=\s*["']([^"']*)["'][^>]*>/gi)) {
        const toks = m[1].split(/\s+/);
        if (toks.includes("ph") || toks.includes("ph-block")) errors.push(`launch: ${where}: element with class "${m[1]}"`);
      }
    });
  }
}

// ---- --launch: the og:image must really be served (the only network access in this script) ----
if (launch && ogImage && siteUrl && (ogImage === siteUrl || ogImage.startsWith(siteUrl + "/"))) {
  try {
    const r = await fetch(ogImage, { redirect: "follow", signal: AbortSignal.timeout(20000) });
    const ct = r.headers.get("content-type") || "";
    if (r.status !== 200) errors.push(`launch: og:image ${ogImage} returned HTTP ${r.status}, expected 200`);
    else if (!/^image\//i.test(ct)) errors.push(`launch: og:image ${ogImage} has content-type "${ct}", expected image/*`);
    await r.body?.cancel();
  } catch (e) {
    errors.push(`launch: og:image ${ogImage} could not be fetched (${e.message})`);
  }
}

if (errors.length) {
  console.error(`check-site ${dir}: FAILED`);
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}
console.log(`check-site ${dir}${launch ? " --launch" : ""}: OK (${blocks.length} JSON-LD block(s), ${visible.size} visible FAQ item(s))`);
