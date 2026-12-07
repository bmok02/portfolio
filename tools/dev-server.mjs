// Local preview: serves the site on http://localhost:3000 and runs api/theme.js like Vercel would.
//   node tools/dev-server.mjs            real Claude calls (needs ANTHROPIC_API_KEY)
//   node tools/dev-server.mjs --mock     sample themes, no API calls (also used when no key is set)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";

const ROOT = process.cwd();
const PORT = 3000;
const MOCK = process.argv.includes("--mock") || !process.env.ANTHROPIC_API_KEY;
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml",
  ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".woff2": "font/woff2", ".mp4": "video/mp4",
  ".webm": "video/webm", ".pdf": "application/pdf", ".json": "application/json", ".txt": "text/plain", ".xml": "application/xml" };

const theme = await import(path.join(ROOT, "api/theme.js"));
const SAMPLES = {
  "matcha latte": { name: "Matcha Latte", note: "Steamed milk, stone-ground green, a slow afternoon.", paper: "#EEF0E2", tile: "#DFE5CC", ink: "#1E2A18", muted: "#4C5A42", hair: "#C3CDB0", accent: "#4D7A26", on_accent: "#FFFFFF", accent_on_ink: "#B9DB8E",
    display_font: "instrument_serif", body_font: "sans", headline_weight: "regular", headline_case: "as_written", headline_tracking: "tight", shape: "round", lines: "hairline", texture: "grain", photo: "warm", spacing: "airy" },
  "90s arcade": { name: "Insert Coin", note: "Neon on black, scanlines humming, high score pending.", paper: "#0B0B14", tile: "#161626", ink: "#F2F2FF", muted: "#B4B4D0", hair: "#2B2B45", accent: "#39FF6A", on_accent: "#0B0B14", accent_on_ink: "#0E8A33",
    display_font: "silkscreen", body_font: "mono", headline_weight: "bold", headline_case: "uppercase", headline_tracking: "normal", shape: "square", lines: "strong", texture: "scanlines", photo: "tinted", spacing: "compact" },
  "colorado autumn": { name: "Aspen Gold", note: "Gold leaves, cold air, woodsmoke on the trail.", paper: "#F6EEDF", tile: "#EBDDC3", ink: "#2A1C10", muted: "#5D4936", hair: "#D6C1A0", accent: "#A8460F", on_accent: "#FFFFFF", accent_on_ink: "#F0A65E",
    display_font: "young_serif", body_font: "serif", headline_weight: "regular", headline_case: "as_written", headline_tracking: "tight", shape: "soft", lines: "strong", texture: "ruled", photo: "warm", spacing: "regular" },
  "midnight gallery": { name: "Midnight Gallery", note: "White walls gone dark, one spotlight left on.", paper: "#111111", tile: "#1C1C1C", ink: "#F4F1EA", muted: "#B9B4AA", hair: "#333333", accent: "#FF5A36", on_accent: "#111111", accent_on_ink: "#C2361A",
    display_font: "syne", body_font: "sans", headline_weight: "black", headline_case: "uppercase", headline_tracking: "tight", shape: "pill", lines: "hairline", texture: "dots", photo: "mono", spacing: "airy" },
};
const ROTATE = Object.values(SAMPLES);
let n = 0;

function body(req) {
  return new Promise((resolve) => { let d = ""; req.on("data", (c) => (d += c)); req.on("end", () => resolve(d)); });
}
function wrapRes(res) {
  return { setHeader: (k, v) => res.setHeader(k, v), status(c) { res.statusCode = c; return this; },
    json(d) { res.setHeader("Content-Type", "application/json"); res.end(JSON.stringify(d)); } };
}

http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  if (url.pathname === "/api/theme") {
    const raw = await body(req);
    if (MOCK && req.method === "POST") {
      await new Promise((r) => setTimeout(r, 900));
      let p = ""; try { p = String(JSON.parse(raw || "{}").prompt || "").toLowerCase().trim(); } catch {}
      const t = theme.finish({ ...(SAMPLES[p] || ROTATE[n++ % ROTATE.length]) });
      t.name += " (sample)";
      return wrapRes(res).status(200).json(t);
    }
    let parsed = {}; try { parsed = JSON.parse(raw || "{}"); } catch {}
    return theme.default({ method: req.method, headers: req.headers, body: parsed }, wrapRes(res));
  }
  let file = path.join(ROOT, decodeURIComponent(url.pathname));
  if (!file.startsWith(ROOT)) { res.statusCode = 403; return res.end(); }
  if (url.pathname === "/") file = path.join(ROOT, "index.html");
  fs.readFile(file, (err, data) => {
    if (err) { res.statusCode = 404; return res.end("Not found"); }
    res.setHeader("Content-Type", TYPES[path.extname(file)] || "application/octet-stream");
    res.end(data);
  });
}).listen(PORT, () => console.log(`http://localhost:${PORT}  (${MOCK ? "sample themes, no Claude calls" : "live Claude calls"})`));
