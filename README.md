# Brandon Mok portfolio

**Live site:** [brandon-mok.vercel.app](https://brandon-mok.vercel.app/)

Static HTML, CSS and a little JavaScript for https://brandon-mok.vercel.app.

## Build

From the repo root:

```
python3 tools/build.py
```

This rebuilds `index.html` from `tools/design-full.html` plus the transforms in `tools/build.py` and `tools/v9.py`. The build never writes an email address into tracked files. Contact buttons point at `#contact`.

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

## Also in this repo

- `cv/brandon-mok-cv.pdf` — the public CV
- `DESIGN.md` — v9 layout spec
- `SEO.md` — schema, canonical, sitemap and alt-text notes
