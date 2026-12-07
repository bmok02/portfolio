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
const SAMPLES = [
  { name: "Matcha Latte", paper: "#EEF1E4", tile: "#DFE6CF", ink: "#1F2A1A", muted: "#4E5A45", hair: "#BFC9AE", accent: "#4F7A28", on_accent: "#FFFFFF", accent_on_ink: "#B5D98A", display_font: "fraunces", body_font: "instrument" },
  { name: "Midnight Tokyo", paper: "#0E1020", tile: "#181B33", ink: "#ECEBFF", muted: "#A9A8C8", hair: "#2C3052", accent: "#FF4FA3", on_accent: "#0E1020", accent_on_ink: "#C2185B", display_font: "grotesk", body_font: "system" },
  { name: "90s Arcade", paper: "#121212", tile: "#1E1E1E", ink: "#F5F5F5", muted: "#BDBDBD", hair: "#333333", accent: "#39FF14", on_accent: "#121212", accent_on_ink: "#1B7F0A", display_font: "mono", body_font: "mono" },
  { name: "Colorado Autumn", paper: "#F7EFE3", tile: "#EEDFC8", ink: "#2B1D12", muted: "#5E4A3A", hair: "#D8C3A5", accent: "#B24A12", on_accent: "#FFFFFF", accent_on_ink: "#F2A25C", display_font: "slab", body_font: "serif" },
];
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
      const t = theme.finish({ ...SAMPLES[n++ % SAMPLES.length] });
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
