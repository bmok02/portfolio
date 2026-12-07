# v9 "clean newspaper" layout (figma bro spec /workspace/pm/portfolio/v9-clean-spec.md).
# Exec'd by build.py after all content edits; shares its globals (src, sub, cut, re, PHOTO_TONE).
T = PHOTO_TONE  # '' = colour, '-ink' = ink-toned (set at top of build.py)
ALT = 'Brandon Mok smiling by a lake in Evergreen, Colorado, wearing a cream fleece and a backpack'

# ---------- header: wordmark, 5 links, CV text link + one filled button; facts toggle moves to footer ----------
sub('<a class="mark" href="#top"><b>BM</b>brandon-mok</a>', '<a class="mark" href="#top">Brandon Mok<span class="stop">.</span></a>')
sub('<a href="#tea-case">Work</a><a href="#beyond">Beyond work</a>', '<a href="#work">Work</a><a href="#about">About</a>')
facts = re.search(r'\s*(<label class="facts">.*?</label>)', src, re.S)
src = src.replace(facts.group(0), '', 1)
sub('      <a class="link" href="https://www.linkedin.com/in/brandon-mok/">LinkedIn&nbsp;↗</a>\n', '')
sub('<a class="btn" href="/cv/brandon-mok-cv.pdf" download>Download CV <span class="arrow">↓</span></a>\n      <a class="btn primary"',
    '<a class="link" href="/cv/brandon-mok-cv.pdf" download>Download CV</a>\n      <a class="btn primary"')

# ---------- hero: two columns, photo right (square beside the name on phones), no small gantt ----------
hero = re.search(r'<section class="hero" aria-labelledby="h1">.*?</section>', src, re.S).group(0)
deck = re.search(r'<p class="deck">.*?</p>', hero, re.S).group(0)
aside = re.search(r'<p class="aside-note">(.*?)</p>', hero, re.S).group(1)
photo = f'''<figure class="hero-photo">
      <picture>
        <source media="(max-width:47.99rem)" type="image/webp" srcset="/assets/brandon-square{T}-176.webp 176w, /assets/brandon-square{T}-264.webp 264w" sizes="88px" width="88" height="88">
        <source media="(max-width:47.99rem)" srcset="/assets/brandon-square{T}-176.jpg 176w, /assets/brandon-square{T}-264.jpg 264w" sizes="88px" width="88" height="88">
        <source type="image/webp" srcset="/assets/brandon-hero-square-360.webp 360w, /assets/brandon-hero-square-720.webp 720w" sizes="360px">
        <img src="/assets/brandon-hero-square-720.jpg" srcset="/assets/brandon-hero-square-360.jpg 360w, /assets/brandon-hero-square-720.jpg 720w" sizes="360px" width="360" height="360" alt="{ALT}" loading="eager" fetchpriority="high" decoding="async">
      </picture>
      <figcaption>Evergreen, Colorado</figcaption>
    </figure>'''

src = src.replace(hero, f'''<section class="hero" aria-labelledby="h1">
    <div class="hero-copy">
      <p class="label"><span class="live" aria-hidden="true"></span>AI Product Manager Intern · GovTech</p>
      <h1 id="h1">Brandon Mok<span class="stop">.</span></h1>
      {deck}
      <div class="hero-actions">
        <a class="btn ink" href="#work">Selected work <span class="arrow">↓</span></a>
        <a class="link" href="/cv/brandon-mok-cv.pdf" download>Download CV</a>
      </div>
      <p class="hero-meta">Based in Singapore</p>
    </div>
    {photo}
  </section>''', 1)

# ---------- toolkit strip: 8 names, PM's exact order; no "All tools" link ----------
# Sources (this page or /workspace/resume-master/master.md; no invented tools):
#   Claude, Tableau, Databricks, AWS S3 — Skills section / former tool matrix
#   Grok Bot AI agents — side quest ("teams of Grok Bot agents"); master.md 1 Dec 2026 ("also uses Grok Bot")
#   Python — movie-recommendation tags on this page; master.md
#   SQL — Skills section; former matrix "Also used" note; master.md
#   UI/UX design — Aquarii case ("the website's UI/UX"); master.md (Designed UI/UX; UI/UX Designer)
tools = ['Claude', 'Grok Bot AI agents', 'Python', 'SQL', 'Tableau', 'Databricks', 'AWS S3', 'UI/UX design']
strip = ('</div>\n<div class="toolkit"><div class="wrap"><span class="label">My working toolkit</span><ul>'
         + ''.join(f'<li>{t}</li>' for t in tools) + '</ul></div></div>\n<div class="wrap">')
sub('  </section>\n\n  <section class="plain-only plain"', '  </section>\n' + strip + '\n\n  <section class="plain-only plain"')

def sechead(n, label, h2_open, standfirst=None):
    """akrout-style section head: mono eyebrow, h2 left, optional standfirst right."""
    sf = f'<p class="standfirst">{standfirst}</p>' if standfirst else ''
    return f'<div class="sec-head"><div><p class="eyebrow">{n:02d} / {label}</p>{h2_open}</div>{sf}</div>'

# ---------- 01 / WORK: featured Tea card + 2-up tiles ----------
tea_tile = re.search(r'\s*<a class="tile feature" id="tea".*?</a>\n', src, re.S).group(0)
clip = re.search(r'\s*<figure class="tea-clip site-clip">.*?</figure>', src, re.S).group(0)
src = src.replace(clip, '', 1)
featured = f'''
    <article class="featured" id="tea" aria-labelledby="tea-f-h">
      <div class="featured-copy">
        <p class="eyebrow">01 · Featured · 2026</p>
        <h3 id="tea-f-h">Tea Companion AI</h3>
        <p class="featured-sub">From a chatbot to a guided brewing ritual.</p>
        <p>A bilingual web app that guides home brewers through about 58 teas, grounded in <a href="https://www.teachapter.com/" rel="noopener" target="_blank">Tea Chapter</a>’s own catalogue. I pitched it to a panel of five “Sharks” at the SHHK Final Showdown, and it was awarded Heritage Re-imagined Challenge 2026 Champions.</p>
        <div class="tags"><span>Next.js</span><span>Claude API</span><span>ElevenLabs</span><span>Web Audio</span></div>
        <dl class="featured-stats">
          <div><dt>teas from Tea Chapter’s catalogue</dt><dd class="count">~58</dd></div>
          <div><dt>Sharks gave unanimous investment approval</dt><dd class="count">5/5</dd></div>
          <div><dt>Heritage Re-imagined Challenge Champions</dt><dd>2026</dd></div>
        </dl>
        <a class="text-link" href="#tea-case">Read the case study <span aria-hidden="true">→</span></a>
        <a class="news-link" href="https://www.zaobao.com.sg/news/singapore/story20261113-9989881" rel="noopener" target="_blank">In the news: Lianhe Zaobao, 13 Nov 2026 <span aria-hidden="true">→</span></a>
      </div>
      <div class="featured-media">{clip.strip()}</div>
    </article>
'''
src = src.replace(tea_tile, '\n', 1)
sub('  <div class="filters" role="group" aria-label="Filter tiles by skill">',
    '  <section class="work" id="work" aria-labelledby="work-h">\n    '
    + sechead(1, 'WORK', '<h2 id="work-h">Selected work</h2>')
    + featured + '  <div class="filters" role="group" aria-label="Filter tiles by skill">')
sub('''  </section>

  <section class="pillars viz" aria-labelledby="pl">''', '''  </section>
  </section>

  <section class="pillars viz" aria-labelledby="pl">''')

# 2x2 role grid: GovTech, Synapxe, Konvy, Aquarii (newest first). Drop the Education tile.
tiles = re.search(r'  <section class="tiles viz" aria-label="Key figures and projects">.*?</section>', src, re.S).group(0)
src = src.replace(tiles, r"""  <section class="tiles viz" aria-label="Key figures and projects">
    <a class="tile" href="#govtech" data-s="product ai">
      <span class="label">Now · Product + AI</span>
      <span class="tile-title">GovTech — AI Product Manager Intern</span>
      <p class="what">I build and test AI-driven solutions to advance responsible AI.</p>
      <span class="src">Aug 2026 – present</span>
    </a>

    <a class="tile" href="#synapxe" data-s="analytics ai">
      <span class="label">Analytics · automation</span>
      <span class="tile-title">Synapxe — ETL Data Engineer Intern</span>
      <div class="flow" aria-label="Pipeline"><i>AWS S3</i><s>→</s><i>Databricks</i><s>→</s><i>Tableau</i></div>
      <p class="what">ETL pipeline from AWS S3 to Tableau.</p>
      <span class="src">Jan – Jul 2026</span>
    </a>

    <a class="tile" href="#konvy" data-s="analytics">
      <span class="label">Capstone · team result</span>
      <span class="tile-title">NUS Capstone — Konvy Retail Management Platform</span>
      <div class="stat"><span class="big">28/28</span></div>
      <p class="what">backlog items shipped by our 6-person team.</p>
      <span class="src">Aug – Nov 2026</span>
    </a>

    <a class="tile" href="#aquarii" data-s="">
      <span class="label">Strategy + design</span>
      <span class="tile-title">Aquarii BD, Phnom Penh — Business Strategy and Development Intern</span>
      <p class="what">In Phnom Penh I worked on emerging-market strategy, an ESG campaign for SMEs, and the website’s UI/UX.</p>
      <span class="src">May 2025 – Jul 2025</span>
    </a>
  </section>""", 1)

# Zaobao press link in the Tea RESULT button row
sub('          <div class="cta">\n            <a class="btn primary" href="https://tea-companion-ai.vercel.app/" rel="noopener" target="_blank">Open the live app <span class="arrow">↗</span></a>\n            <a class="btn" href="https://github.com/bmok02/tea-companion-ai" rel="noopener" target="_blank">View the code <span class="arrow">↗</span></a>\n          </div>',
    '          <div class="cta">\n            <a class="btn primary" href="https://tea-companion-ai.vercel.app/" rel="noopener" target="_blank">Open the live app <span class="arrow">↗</span></a>\n            <a class="btn" href="https://github.com/bmok02/tea-companion-ai" rel="noopener" target="_blank">View the code <span class="arrow">↗</span></a>\n            <a class="news-link" href="https://www.zaobao.com.sg/news/singapore/story20261113-9989881" rel="noopener" target="_blank">In the news: Lianhe Zaobao, 13 Nov 2026 <span aria-hidden="true">→</span></a>\n          </div>')

# Case-study headlines (same wording; keep existing org links on GovTech and Aquarii BD)
sub('<div class="h2w"><h2 id="gt-h"><a href="https://www.tech.gov.sg/" rel="noopener" target="_blank">GovTech</a></h2></div>',
    '<div class="h2w"><h2 id="gt-h"><a href="https://www.tech.gov.sg/" rel="noopener" target="_blank">GovTech</a> — AI Product Manager Intern</h2></div>')
sub('<div class="h2w"><h2 id="sy-h">An ETL pipeline from S3 to dashboard</h2></div>\n      <p class="lede">I built an end-to-end ETL pipeline from AWS S3 through Databricks to Tableau, replacing a manual extract-and-present process.</p>',
    '<div class="h2w"><h2 id="sy-h">Synapxe — ETL Data Engineer Intern</h2></div>\n      <p class="lede">An ETL pipeline from S3 to dashboard. I built an end-to-end ETL pipeline from AWS S3 through Databricks to Tableau, replacing a manual extract-and-present process.</p>')
sub('<div class="h2w"><h2 id="kv-h">Konvy Retail Management Platform</h2></div>',
    '<div class="h2w"><h2 id="kv-h">NUS Capstone — Konvy Retail Management Platform</h2></div>')
sub('<div class="h2w"><h2 id="aq-h"><a href="https://www.aquariibd.com/" rel="noopener" target="_blank">Aquarii BD</a>, Phnom Penh</h2></div>',
    '<div class="h2w"><h2 id="aq-h"><a href="https://www.aquariibd.com/" rel="noopener" target="_blank">Aquarii BD</a>, Phnom Penh — Business Strategy and Development Intern</h2></div>')

# ---------- 02 / ABOUT: two columns, lead in Fraunces, pillars below ----------
sub('''  <section class="pillars viz" aria-labelledby="pl">
    <h2 id="pl">Three things I’m good for, in order</h2>''',
    f'''  <section class="about" id="about" aria-labelledby="about-h">
    <div><p class="eyebrow">02 / ABOUT</p><h2 id="about-h">About</h2></div>
    <div>
    <p class="about-lead">{ABOUT_LEAD}</p>
    <p class="about-body">I believe AI adoption has to be sustainable to last. Every business and field has its own struggles, so I start by scoping the problem properly before reaching for a tool.</p>
    <div class="pillars viz" role="group" aria-labelledby="pl">
    <h3 id="pl" class="label">Three things I’m good for, in order</h3>''')
src = re.sub(r'(<div class="prow"><span class="n">03</span>.*?</div>\n)  </section>', r'\1    </div>\n    </div>\n  </section>', src, count=1, flags=re.S)
src = re.sub(r'<div class="prow"><span class="n">(\d\d)</span><h3>(.*?)</h3>', r'<div class="prow"><span class="n">\1</span><h4>\2</h4>', src)

# ---------- 03 / CASE STUDIES (tea band goes light) ----------
sub('<section class="band" id="tea-case" aria-labelledby="tea-h" style="scroll-margin-top:64px">\n  <div class="wrap">',
    '<section class="cases" id="tea-case" aria-labelledby="tea-h" style="scroll-margin-top:64px">\n  <div class="wrap">\n    <p class="eyebrow sec-rule">03 / CASE STUDIES</p>')

# ---------- remaining numbered heads ----------
sub('<h2 id="mb-h">More things I’ve built</h2>', sechead(4, 'MORE BUILDS', '<h2 id="mb-h">More things I’ve built</h2>'))
sub('<div><span class="sec-n">Side quest</span><h2 id="sq-h">The AI agent team</h2></div>', '<div><p class="eyebrow">05 / SIDE QUEST</p><h2 id="sq-h">The AI agent team</h2></div>')
sub('<h2 id="lc-h">The whole timeline</h2>', sechead(6, 'TIMELINE', '<h2 id="lc-h">The whole timeline</h2>', 'Aug 2023 → May 2027'))
sub('<span class="sec-n">Off the clock</span>\n        <h2 id="bw-h">Beyond work</h2>', '<p class="eyebrow">07 / BEYOND WORK</p>\n        <h2 id="bw-h">Beyond work</h2>')
cut(r'<section class="tool-matrix viz" id="tool-matrix".*?</section>\s*')
src = src.replace('href="#tool-matrix"', 'href="#skills"')
sub('<h2 id="sk-h">Skills, by pillar</h2>', sechead(8, 'SKILLS', '<h2 id="sk-h">Skills, by pillar</h2>'))
sub('<h2 id="ed-h">Education</h2>', sechead(9, 'EDUCATION', '<h2 id="ed-h">Education</h2>'))
sub('<span class="sec-n">Contact</span>', '<p class="eyebrow">10 / CONTACT</p>')
sub('<p class="fine"><span>Singapore</span><span>Available from Feb 2027</span></p>',
    '<p class="fine"><span>Singapore</span><span>Available from Feb 2027</span></p>\n    <div class="fine-tools">' + facts.group(1) + '</div>')

# ---------- motion: count up the featured stats as the tiles did ----------
sub(".tile.feature > .big, .tile .stat > .big'", ".featured-stats dd.count, .tile .stat > .big'")
