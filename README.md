# Brandon Mok portfolio

Static HTML, CSS and a little JavaScript for https://brandon-mok.vercel.app.

## Build

From the repo root:

```
python3 tools/build.py
```

This rebuilds `index.html` from `tools/design-full.html` plus the transforms in `tools/build.py` and `tools/v9.py`. The build never writes an email address into tracked files. Contact buttons point at `#contact` in the HTML; `tools/contact.js` (inlined by the build) assembles the address at runtime and turns the Email buttons into mail links.

To stage the deployable site (the same no-email HTML, plus `assets/`, `cv/`, `fonts/`, `robots.txt`, `sitemap.xml`, `site.json` and `vercel.json`) to `/tmp/deploy/site`:

```
python3 tools/build.py --no-email
```

Only this `--no-email` staged site is deployed. Deploys go to the Vercel project `brandon-mok` at https://brandon-mok.vercel.app.

## Launch check

After staging:

```
node tools/check-site-allow-tea.mjs --launch /tmp/deploy/site
```

## Restyle this site (AI themes)

Visitors can type a theme (for example "matcha latte") into the "Restyle this site" button. `tools/theme.js` (inlined into the page by the build) posts it to `api/theme.js`, a Vercel serverless function. That function asks Claude (`claude-opus-5-5`, low effort, structured output) for a palette and a font choice, fixes any colour pair that fails WCAG contrast, and returns CSS custom-property values. The page saves the theme in `localStorage` and reapplies it on the next visit.

Setup:

- Set `ANTHROPIC_API_KEY` in the Vercel project's environment variables (Production).
- Set a monthly spend limit for that key's workspace in the Anthropic Console. The function's per-IP and per-hour limits are in-memory and best-effort, so the Console limit is the real ceiling.
- Only `https://brandon-mok.vercel.app` and `http://localhost:3000` may call the function (see `ALLOWED_ORIGINS`).

`python3 tools/build.py --no-email` stages `api/`, `package.json` and `package-lock.json` along with the site so Vercel installs the SDK.

## Also in this repo

- `cv/brandon-mok-cv.pdf` — the public CV
- `DESIGN.md` — v9 layout spec
- `SEO.md` — schema, canonical, sitemap and alt-text notes
