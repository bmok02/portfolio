# Portfolio design rules (v9 as shipped, 7 Dec 2026)
This file describes the live site at brandon-mok.vercel.app. Follow it when you add or change anything, so the page keeps one consistent look.
The look: calm, airy layout (inspired by akrout.me) with a newspaper identity: paper colour, Fraunces headlines, mono datelines, ink rules.

## Tokens
- Colours: paper #F3EEE3 (background), tile #E9E2D2 (cards, bands), ink #1C1B18 (text, rules), muted #58534A (body), accent #B3301C (one red per element: dots, full stops, eyebrows, the Email button), hair #C9C0AC (hairlines). No blue, no gradients.
- Type: Fraunces for h1, h2, card and case-study titles and the About lead. Instrument Sans for body (17px/1.6, muted). DM Mono for eyebrows, dates, captions, labels and chips.
- Corners: 0 radius everywhere. No shadows.
- Rules: 1px hair between items; one 1px ink rule above each section head only. No 2px rules.
- Spacing: section padding 96px desktop, 64px at 360px. Content max-width 1120px. Body text max ~60ch.

## Layout patterns
- Section head: mono eyebrow "NN / NAME" in accent, h2 in Fraunces. Number sections in order; renumber if you add or remove one. Only add a standfirst line if it's true of everything in the section.
- Header: wordmark left, nav centre (Work, About, Skills, Education, Contact), "Download CV" text link plus "Email me" filled accent button on the right.
- Hero (7/5 split): eyebrow with red dot "AI PRODUCT MANAGER INTERN · GOVTECH"; h1 "Brandon Mok." with red full stop; deck line; buttons "Featured ↓" (filled ink) and "Download CV" (text link); mono meta "Based in Singapore".
  - Photo: square colour crop `brandon-hero-square-360/720`, max 360px, aspect-ratio 1/1, 1px ink border, mono caption "Evergreen, Colorado" (12px, muted, 8px above) on desktop only.
  - Phones: 88×88 square (`176/264` files) right of the h1, no caption. h1 stays the LCP element.
  - Alt: "Brandon Mok smiling by a lake in Evergreen, Colorado, wearing a cream fleece and a backpack".
- Toolkit strip: full-bleed tile band under the hero, mono label "MY WORKING TOOLKIT", then one row of up to 8 names (currently Claude, Grok Bot AI agents, Python, SQL, Tableau, Databricks, AWS S3, UI/UX design). Wraps on phones. No link.
- Work: one featured card (tile fill, 1px hair border, 32px padding) with eyebrow, title, italic standfirst, 2-sentence summary, mono tags, a 3-stat row, "Read the case study →", an optional mono "In the news" line, and the clip on the right. Below it, a 2×2 grid of role cards.
  - Role card: mono eyebrow, Fraunces headline "Org — Role", one body line taken from that case study, mono dates. Keep the grid even (2, 4, 6 cards); don't leave a single card on its own row.
  - Filters (All, Business analytics, AI automation, Product): only tag a card where it truly fits; internships can sit under All only.
- About: h2 left; right column has one Fraunces lead sentence, one muted body paragraph (16px above), then 32px gap before the numbered list.

## Content rules
- Never invent facts, numbers, quotes or press. Every stat must already be stated elsewhere on the site or in the CV.
- No email address in the build; "Email me" buttons point to #contact.
- New images: set width/height (or aspect-ratio), give real alt text, export 1× and 2×, WebP plus JPG.
- External links open in a new tab with rel="noopener"; strip utm_ tracking parameters.
- Test at 360px and 1280px, with reduced motion and with JS off: no horizontal scroll, CLS 0.

## Restyle this site (AI themes)
- The rules above describe the default look. A visitor's Restyle theme deliberately overrides colours, the display and body faces, headline weight/case/tracking, corner radius, line weight, a background texture, the hero portrait treatment and section spacing.
- Claude only chooses from fixed options (`api/theme.js` ENUMS); `tools/theme.js` maps each option to CSS. To add an option, add it in both places.
- Theme display faces are self-hosted in `fonts/theme/` (SIL OFL) and declared in `fonts/fonts.css`; browsers download one only when a theme uses it.
- New components must read the tokens (`--paper`, `--tile`, `--ink`, `--muted`, `--accent`, `--on-accent`, `--hair`, `--f-display`, `--f-sans`) rather than hard-coded values, or themes will skip them.
- Check new layouts with a wide uppercase theme (the "midnight gallery" sample in `tools/dev-server.mjs`) at 390px: no horizontal scroll.
