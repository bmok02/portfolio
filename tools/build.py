#!/usr/bin/env python3
"""Build index.html from figma bro's tools/design-full.html (source of truth) + SWE changes. Run from repo root.

python3 tools/build.py            writes the public (no-email) index.html
python3 tools/build.py --no-email also stages the deployable site to /tmp/deploy/site

The build never writes an email address into tracked files. Contact links point at #contact.
Only the --no-email staged site is deployed, to the Vercel project brandon-mok.
"""
import re,sys,os,shutil
STAGE_SITE='--no-email' in sys.argv
import hashlib
def _v(path):  # content hash, so browsers refetch a changed stylesheet despite the cache headers
    return hashlib.sha1(open(path,'rb').read()).hexdigest()[:10]
CSS_V=_v('assets/styles.css'); FONTS_V=_v('fonts/fonts.css')
PHOTO_TONE=''  # '' colour photo, '-ink' ink-toned (v9 hero)
ABOUT_LEAD = 'I turn data and AI into products that drive meaningful change, from ETL pipelines to AI agents, with a focus on social good and sustainability.'
src=open('tools/design-full.html').read()
def sub(old,new,count=1):
    global src
    assert old in src, old[:80]
    src=src.replace(old,new,count)
def cut(pattern):
    global src
    n=len(re.findall(pattern,src,re.S)); assert n==1,(n,pattern[:70])
    src=re.sub(pattern,'',src,flags=re.S)

# ---------- head ----------
desc=re.search(r'<meta name="description" content="([^"]*)"',src).group(1)
og_desc=re.search(r'<meta property="og:description" content="([^"]*)"',src).group(1)
PERSON_DESCRIPTION = desc + ' ' + ABOUT_LEAD
U='https://brandon-mok.vercel.app'
head=f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brandon Mok, Business Analytics and AI Automation</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#F3EEE3">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="canonical" href="{U}/">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Brandon Mok">
<meta property="og:title" content="Brandon Mok, Business Analytics and AI Automation">
<meta property="og:description" content="{og_desc}">
<meta property="og:url" content="{U}/">
<meta property="og:image" content="{U}/assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Brandon Mok, Business Analytics and AI Automation">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Brandon Mok, Business Analytics and AI Automation">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="{U}/assets/og-image.png">
<link rel="preload" href="/fonts/Fraunces-normal-3.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/InstrumentSans-normal-4.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts/fonts.css?v={FONTS_V}">
<link rel="stylesheet" href="/assets/styles.css?v={CSS_V}">
<script>try{{var c=localStorage.getItem("bm-theme-v2-css");if(c){{var s=document.createElement("style");s.id="ai-theme";s.textContent=c;document.head.appendChild(s)}}}}catch(e){{}}</script>
<script>document.documentElement.className='js'</script>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Person","name":"Brandon Mok","url":"{U}/","jobTitle":"AI Product Manager Intern","image":"{U}/assets/brandon-hero-square-720.jpg","description":"{PERSON_DESCRIPTION}",
 "worksFor":{{"@type":"Organization","name":"GovTech Singapore"}},
 "alumniOf":{{"@type":"CollegeOrUniversity","name":"National University of Singapore","url":"https://www.comp.nus.edu.sg/"}},"award":"NUS Merit Scholarship, National University of Singapore (Aug 2023)",
 "knowsAbout":["Business analytics","Data visualisation","AI automation workflows","Product management","Claude","Grok Bot AI agents","Python","SQL","Tableau","Databricks","AWS S3","UI/UX design"],
 "address":{{"@type":"PostalAddress","addressCountry":"SG"}},
 "sameAs":["https://www.linkedin.com/in/brandon-mok/"],
 "subjectOf":{{"@type":"NewsArticle","url":"https://www.zaobao.com.sg/news/singapore/story20261113-9989881","headline":"福建会馆首办挑战赛 青年为老字号“痛点”献创意夺冠","publisher":{{"@type":"Organization","name":"Lianhe Zaobao"}},"datePublished":"2026-11-13"}}}}
</script>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"VideoObject","name":"Tea Companion AI highlight",
 "description":"21-second walkthrough of Tea Companion: choose a tea and companion, follow the guided brewing steps, and ask the AI about your tea.",
 "thumbnailUrl":"{U}/assets/tea-companion-poster.jpg",
 "contentUrl":"{U}/assets/tea-companion-highlight.mp4",
 "uploadDate":"2026-12-04T19:30:00+08:00","duration":"PT21S",
 "creator":{{"@type":"Person","name":"Brandon Mok"}}}}
</script>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"VideoObject","name":"AI agent team at work",
 "description":"16-second clip at 4x speed: my Dev team bots planning, designing and building a change to this site.",
 "thumbnailUrl":"{U}/assets/bot-team-poster.jpg",
 "contentUrl":"{U}/assets/bot-team.mp4",
 "uploadDate":"2026-12-04T19:30:00+08:00","duration":"PT16S",
 "creator":{{"@type":"Person","name":"Brandon Mok"}}}}
</script>
</head>
'''
body=src[src.index('<body>'):]
src=body
sub('<body>','<body>\n<a class="skip" href="#top">Skip to content</a>')
# Wire the chosen public CV and drop the CV/availability placeholders.
src = src.replace('href="#cv" download', 'href="/cv/brandon-mok-cv.pdf" download')
sub('<span>CV file: <span class="ph">[PLACEHOLDER: which CV to publish]</span></span>', '')
sub('<span class="ph">[PLACEHOLDER: availability line, confirm what to show publicly]</span>', '<span>Available from Feb 2027</span>')

# gantt scale (months since May 2025 over 19.1)
sub('style="left:0;width:15%"','style="left:0;width:15.7%"'); sub('style="left:40%;width:35%"','style="left:41.9%;width:36.6%"')
sub('style="left:75%;width:20.5%"','style="left:78.5%;width:21.5%"'); sub('style="left:40%;transform:translateX(-50%)"','style="left:41.9%;transform:translateX(-50%)"')

# ---------- PM ruling: remove optional placeholders ----------
# Tea: requirements placeholders (both gone) -> merge into problem block
cut(r'\s*<p class="sidenote" style="margin-top:12px"><span class="ph">\[PLACEHOLDER: how requirements were gathered[^<]*</span></p>')
cut(r'\s*<p class="sidenote"><span class="ph">\[PLACEHOLDER: the 3 requirements[^<]*</span></p>')
# metrics placeholder in outcome
cut(r'\s*<li><span class="ph">\[PLACEHOLDER: usage or feedback numbers[^<]*</span></li>')
# GovTech / Synapxe outcome blocks
cut(r'\s*<div class="blk"><h3><b>02</b>Outcome</h3><div><p><span class="ph">\[PLACEHOLDER: one outcome or deliverable[^<]*</span></p></div></div>')
cut(r'\s*<div class="blk"><h3><b>02</b>Outcome</h3><div><p><span class="ph">\[PLACEHOLDER: hours or % saved[^<]*</span></p></div></div>')
# side quest example
cut(r'\s*<p><span class="ph">\[PLACEHOLDER: one concrete example of a workflow[^<]*</span></p>')
# beyond work
sub('<span class="when">2023 – 2025<br><span class="ph">[PLACEHOLDER: year]</span></span>','<span class="when">2023 – 2025</span>')
sub('<span class="when">2023 – 2025<br><span class="ph">[PLACEHOLDER: dates]</span></span>','<span class="when">2023 – 2025</span>')
cut(r'\s*<span class="ph">\[PLACEHOLDER: what you did there, who it served[^<]*</span>')
cut(r'\s*<span class="ph">\[PLACEHOLDER: what a session looked like[^<]*</span>')
# CU Boulder: AY wording, dance/astronomy line pending OK
sub('<span class="when">Semester 1, AY2025/26</span>','<span class="when">AY2025/26 Semester 1</span>')
# Brandon OK'd the LinkedIn-post wording recorded in master.md. Drop the credits-transferred line.
sub('19.00 credits transferred back to NUS. I joined a hip-hop dance crew, took an African dance class and explored astronomy and sociology.</p>',
    'I joined a hip-hop dance crew, took an African dance class, and explored subjects like astronomy and sociology.</p>')
cut(r'\s*<span class="ph">\[PLACEHOLDER: months you were there, one line on what it changed for you]</span>')

sub('<div class="m">Semester 1, AY2025/26</div>','<div class="m">AY2025/26 Semester 1</div>')
# GPA, award, Tea dates and role: Brandon confirmed 4 Dec.
sub('<span class="big">4.47</span><span class="unit">CGPA</span>','<span class="big">4.47</span><span class="unit">CGPA / 5.00</span>')
sub('<span class="ph">[PLACEHOLDER: GPA scale + OK to publish]</span>','')
sub('CGPA <span class="ph">[PLACEHOLDER: figure, scale, OK to publish]</span>','CGPA 4.47 / 5.00')
sub('<span class="ph">[PLACEHOLDER: award wording, “Champions” or “Gold Team Winner”]</span>','<span class="src">Heritage Re-imagined Challenge 2026 Champions</span>')
sub('<li>Award: <span class="ph">[PLACEHOLDER: wording, “Champions” or “Gold Team Winner”]</span></li>','<li>Award: Heritage Re-imagined Challenge 2026 Champions.</li>')
sub('<div><dt>When</dt><dd>[PLACEHOLDER: start month, Mar or Apr] – Nov 2026</dd></div>','<div><dt>When</dt><dd>Apr 2026 – Nov 2026</dd></div>')
sub('<div><dt>My role</dt><dd>[PLACEHOLDER: role title; sources differ]</dd></div>','<div><dt>My role</dt><dd>Full Stack Developer &amp; Product Lead</dd></div>')

# Brandon asked to drop the Thrive360 and Hack&Roll 2025 rows.
cut(r'\s*<div class="mrow"><b>Thrive360</b>[\s\S]*?</div>')

# Tea: merge requirements into the problem block (no empty cell), real screenshots in a browser frame
sub('<h3><b>01</b>The problem</h3>','<h3><b>01</b>Problem and requirements</h3>')
sub('<div class="blk"><h3><b>02</b>Requirements gathering</h3><div>\n          <table','<div class="blk"><h3><b>02</b>What feedback changed</h3><div>\n          <table')
src=re.sub(r'<div class="shots">.*?</div>\s*</div>\s*</div></div>\n\s*\n\s*<div class="blk"><h3><b>04</b>',
 lambda m:'''<div class="shots">
            <figure class="bframe"><div class="bbar" aria-hidden="true"><i></i><i></i><i></i><span>tea-companion-ai.vercel.app</span></div>
              <img src="/assets/tea-app-pick-a-tea.webp" width="1000" height="625" loading="lazy" decoding="async" alt="Tea Companion app on desktop: a gaiwan illustration, the tea Tie Guan Yin selected, a flavour-profile radar chart and a Begin Brew Session button.">
              <figcaption>Pick a tea, see its flavour profile.</figcaption></figure>
            <figure class="bframe"><div class="bbar" aria-hidden="true"><i></i><i></i><i></i><span>tea-companion-ai.vercel.app</span></div>
              <img src="/assets/tea-app-quick-rinse.webp" width="1000" height="625" loading="lazy" decoding="async" alt="Tea Companion guided brewing step titled Quick rinse: an animated kettle pouring over leaves in a gaiwan, with a timer and a Start timer button.">
              <figcaption>Guided, animated brew steps with a timer.</figcaption></figure>
          </div>
        </div></div>

        <div class="blk"><h3><b>04</b>''',src,count=1,flags=re.S)
assert 'tea-app-quick-rinse' in src

# ----- Brandon 4 Dec evening edits: shorter copy, official-site links, bot-team, CU wording -----
GOV = "https://www.tech.gov.sg/"
SYN = "https://www.synapxe.sg/"
AQU = "https://www.aquariibd.com/"
NUS = "https://www.comp.nus.edu.sg/"
LEE = "https://www.colorado.edu/business/"
TEA = "https://www.teachapter.com/"
APP = "https://tea-companion-ai.vercel.app/"
REPO = "https://github.com/bmok02/tea-companion-ai"

def ext(href, label):
    return f'<a href="{href}" rel="noopener" target="_blank">{label}</a>'

sub("I use data and strategy to drive meaningful change, with a focus on social good and sustainability. Below is the evidence, and every figure comes from my CV or project reports. Click a tile to see the work behind it, or flip the switch for the plain version.", "I use data and strategy to drive meaningful change, with a focus on social good and sustainability.")
sub("teas in the knowledge base I scraped from Tea Chapter’s own catalogue, so Tea Companion’s answers stay grounded in the teahouse’s data. It started as a chatbot. Feedback from teammates and judges turned it into a guided, animated brewing ritual.", "teas I scraped from Tea Chapter’s catalogue, so answers stay grounded in the teahouse’s data. Feedback turned a chatbot into a guided brewing ritual.")
sub("AI Product Manager Intern. Built and tested agents, Claude skills and applied ML tools; ran sessions to upskill teams on agentic workflows.", "AI Product Manager Intern. Built and tested agents, Claude skills and applied ML tools.")
sub("End-to-end ETL pipeline at Synapxe, replacing a manual extract-and-present process.", "End-to-end ETL pipeline at Synapxe, from AWS S3 to Databricks to Tableau.")
sub("backlog items shipped by our 6-person team for Konvy. I built the store-check form, access levels and audit logs.", "backlog items shipped by our 6-person team for Konvy. I built the store-check form, access and audit logs.")
sub("Data and visualisation, with Tableau, SAP Analytics Cloud, Databricks and R. Streamlit when it needs to ship as an app.", "Data and visualisation with Tableau, SAP Analytics Cloud, Databricks, R and Streamlit.")
sub("Agents, Claude skills and ETL pipelines that take manual extraction and reporting off people’s plates.", "Agents, Claude skills and ETL pipelines that replace manual extraction and reporting.")
sub("Requirements first, then the build: AI Product Manager Intern at GovTech, and the product story behind Tea Companion.", "Requirements first, then the build — at GovTech and on Tea Companion.")
sub("A bilingual web app that guides home brewers through about 58 teas with timed, personalised, animated brew steps.", "A bilingual web app that guides home brewers through about 58 teas with timed, animated brew steps.")
sub("<p>The brief: help young people discover traditional Chinese tea by making home brewing simple, calming and fun.</p>\n          <p>Answers are grounded in Tea Chapter’s own data: the app uses the teahouse’s own catalogue and history.</p>", "<p>The brief: help young people discover traditional Chinese tea by making home brewing simple, calming and fun. Answers are grounded in Tea Chapter’s own catalogue and history.</p>")
sub("<dt>Guided brewing</dt><dd>Animated, step-by-step scenes, matched to the user’s teaware and tea format; timed, personalised steps.</dd>", "<dt>Guided brewing</dt><dd>Animated, timed steps, matched to the user’s teaware and tea format.</dd>")
sub("<dt>Voice</dt><dd>Spoken narration in English and Chinese with a Singaporean voice (ElevenLabs), plus voice input (Web Speech API).</dd>", "<dt>Voice</dt><dd>English and Chinese narration with a Singaporean voice (ElevenLabs), plus voice input (Web Speech API).</dd>")
sub("<dt>Companions</dt><dd>Brewing companions with their own personalities and voices, such as Tea Master, Hyrox Buddy and Study Pal.</dd>", "<dt>Companions</dt><dd>Companions with their own voices, such as Tea Master, Hyrox Buddy and Study Pal.</dd>")
sub("<dt>Resilience</dt><dd>Brew state survives a page refresh, the screen stays on during brewing (Wake Lock API), and a first-visit guided tour.</dd>", "<dt>Resilience</dt><dd>Brew state survives a refresh; the screen stays on during brewing (Wake Lock API).</dd>")
sub("<dt>Delivery</dt><dd>Next.js and TypeScript, deployed on Vercel with CI/CD; UI/UX refined with the Impeccable design package.</dd>", "<dt>Delivery</dt><dd>Next.js and TypeScript, deployed on Vercel with CI/CD.</dd>")
sub("<p>I scraped the teahouse’s website into a structured knowledge base of about 58 teas. It grounds Claude’s answers in Tea Chapter’s own catalogue and history.</p>\n          <p>Claude is called through a streaming server-side API route, and chat replies are read aloud as they stream in.</p>", "<p>I scraped the teahouse’s website into a knowledge base of about 58 teas, and call Claude through a streaming server-side API route, so answers stay grounded in Tea Chapter’s catalogue.</p>")
sub("<div class=\"blk\"><h3><b>01</b>What I do</h3><ul>\n        <li>Built and tested AI-driven solutions (agents, Claude skills and applied ML tools) to advance responsible AI.</li>\n        <li>Facilitated innovation sessions and curated resources to upskill teams on AI tools, prompting techniques and agentic workflows, driving a culture of experimentation.</li>\n        <li>Applied AI engineering skills and Systems Thinking to solve real business problems.</li>\n      </ul></div>", "<div class=\"blk\"><h3><b>01</b>What I do</h3><ul>\n        <li>Built and tested AI-driven solutions (agents, Claude skills, and applied ML tools) to advance responsible AI.</li>\n        <li>Facilitated innovation sessions and curated resources to upskill teams on AI tools, prompting techniques, and agentic workflows.</li>\n      </ul></div>")
sub("<div class=\"blk\"><h3><b>01</b>What I built</h3><div>\n        <p>The store check form and the initial base platform, access levels, store-check edit history and audit logs.</p>\n        <ul>\n          <li>The store check form is a mobile form that records shelf counts, damage reports with comments, and time-stamped photos.</li>\n          <li>Each user has a login, a role and a region, enforced in the database with Supabase row-level security. Every change to shared data is logged.</li>\n        </ul>\n      </div></div>", "<div class=\"blk\"><h3><b>01</b>What I built</h3><div>\n        <ul>\n          <li>Built the store check form and the initial base platform, access levels, store-check edit history and audit logs.</li>\n          <li>The store check form is a mobile form that records shelf counts, damage reports with comments, and time-stamped photos.</li>\n        </ul>\n      </div></div>")
sub("<div class=\"blk\"><h3><b>01</b>What I did</h3><ul>\n        <li>Exposure to Cambodia’s business landscape, deepening my understanding of emerging markets, stakeholder dynamics and cross-sector collaboration.</li>\n        <li>Spearheaded a campaign to promote the ESG Framework among SMEs, with in-depth research to shape programme guidelines and engagement strategies.</li>\n        <li>Designed UI/UX for the company’s website revamp and collaborated with external developers.</li>\n      </ul></div>", "<div class=\"blk\"><h3><b>01</b>What I did</h3><ul>\n        <li>Spearheaded a campaign to promote the ESG Framework among SMEs, with in-depth research to shape programme guidelines and engagement strategies.</li>\n        <li>Designed UI/UX for the company’s website revamp and collaborated with external developers.</li>\n      </ul></div>")
sub("These results belong to the team. The platform covers the Philippines and Malaysia and was deployed for Konvy’s teams. Forecasting was another group’s work.", "Team results, not mine alone. Forecasting was another group’s work.")
sub("A hobby, kept small on purpose. I work mostly with Claude, run agents and skills, and automate my own workflows with plugins.", 'I run several teams of Grok Bot agents in the cloud. My product team takes the ideas I throw in and runs its own scrum meetings without me. An internship scout team finds and preps roles, and another team handles my daily admin. I love automating things and I’m always looking for the next thing to plug&nbsp;in.')

# Official-site links (open in a new tab)
sub(
    '<p class="deck"><strong>AI Product Manager Intern at GovTech.</strong> Final-year Business Analytics at NUS Computing. NUS Merit Scholar.</p>',
    '<p class="deck"><strong>AI Product Manager Intern at ' + ext(GOV, 'GovTech') + '.</strong> Final-year Business Analytics at ' + ext(NUS, 'NUS Computing') + '. NUS Merit Scholar.</p>')
sub('<div><dt>Where</dt><dd>GovTech, Singapore (onsite)</dd></div>',
    '<div><dt>Where</dt><dd>' + ext(GOV, 'GovTech') + ', Singapore (onsite)</dd></div>')
sub('<div class="h2w"><h2 id="gt-h">GovTech</h2></div>',
    '<div class="h2w"><h2 id="gt-h">' + ext(GOV, 'GovTech') + '</h2></div>')
sub('<div><dt>Where</dt><dd>Synapxe, Singapore (onsite)</dd></div>',
    '<div><dt>Where</dt><dd>' + ext(SYN, 'Synapxe') + ', Singapore (onsite)</dd></div>')
sub('<div><dt>Where</dt><dd>Aquarii BD, Phnom Penh, Cambodia (onsite)</dd></div>',
    '<div><dt>Where</dt><dd>' + ext(AQU, 'Aquarii BD') + ', Phnom Penh, Cambodia (onsite)</dd></div>')
sub('<div class="h2w"><h2 id="aq-h">Aquarii BD, Phnom Penh</h2></div>',
    '<div class="h2w"><h2 id="aq-h">' + ext(AQU, 'Aquarii BD') + ', Phnom Penh</h2></div>')
sub('<div><dt>For</dt><dd>Tea Chapter (茶渊), Singapore’s oldest traditional Chinese teahouse</dd></div>',
    '<div><dt>For</dt><dd>' + ext(TEA, 'Tea Chapter') + ' (茶渊), Singapore’s oldest traditional Chinese teahouse</dd></div>')
sub('<b>National University of Singapore</b><span class="m">Computing</span>',
    '<b>' + ext(NUS, 'National University of Singapore') + '</b><span class="m">Computing</span>')
sub('<b>University of Colorado Boulder</b><span class="m">Leeds School of Business</span>',
    '<b>University of Colorado Boulder</b><span class="m">' + ext(LEE, 'Leeds School of Business') + '</span>')
sub('<span class="org">University of Colorado Boulder, Leeds School of Business</span>',
    '<span class="org">University of Colorado Boulder, ' + ext(LEE, 'Leeds School of Business') + '</span>')

# Outbound buttons and project links open in a new tab
src = re.sub(
    r'<a class="(btn[^"]*)" href="(https://[^"]+)"',
    r'<a class="\1" href="\2" rel="noopener" target="_blank"',
    src,
)
src = re.sub(
    r'<a href="(https://turtletrackr\.web\.app/)"',
    r'<a href="\1" rel="noopener" target="_blank"',
    src,
)



# A little more tightening on secondary project blurbs
sub('Personal finance web app from an NUS final project: expense logging, savings goals, a spending dashboard, group accountability and hand-drawn turtle avatars. Vue 3, Pinia, Firebase.',
    'NUS final-project finance app: expense logging, savings goals and group accountability. Vue 3, Pinia, Firebase.')
sub('Tableau data story on 2011–2017 price trends and policy changes, with recommendations on housing types and locations.',
    'Tableau data story on Beijing price trends and policy changes, 2011–2017.')
sub('Collaborative, content-based (SBERT), neural and LSTM recommenders compared. Python, scikit-learn, pandas.',
    'Collaborative, content-based (SBERT), neural and LSTM recommenders. Python, scikit-learn, pandas.')
sub('Gamified task manager where completed tasks grow virtual trees. Figma, HTML, CSS, JavaScript, Firebase.',
    'Gamified task manager: completed tasks grow virtual trees. Figma, HTML, CSS, JavaScript, Firebase.')
sub('Collaborated with trained medical professionals on monthly home visits to support an elderly resident, and proposed home improvements to a panel at SGH.',
    'Monthly home visits with medical professionals to support an elderly resident; proposed home improvements to a panel at SGH.')

# ---------- Harder copy trim (aim ~1100 visible words) ----------
# Tea Companion: headline + three real sentences (problem, build, result) + two screenshots. Drop the feature table, ledger and chatbot diagram.
tea_old = """        <p class=\"lede\">A bilingual web app that guides home brewers through about 58 teas with timed, animated brew steps.</p>

        <div class=\"blk\"><h3><b>01</b>Problem and requirements</h3><div>
          <p>The brief: help young people discover traditional Chinese tea by making home brewing simple, calming and fun. Answers are grounded in Tea Chapter’s own catalogue and history.</p>
        </div></div>

        <div class=\"blk\"><h3><b>02</b>What feedback changed</h3><div>
          <table class=\"vtable\">
            <thead><tr><th scope=\"col\">Version</th><th scope=\"col\">What it was</th><th scope=\"col\">What changed it</th></tr></thead>
            <tbody>
              <tr><td>v1</td><td>A chatbot.</td><td>Feedback from teammates and the first round of judges.</td></tr>
              <tr><td>v2</td><td>A guided, visual brewing experience.</td><td>Became the product: animated, step-by-step scenes matched to the user’s teaware and tea format.</td></tr>
            </tbody>
          </table>
        </div></div>

        <div class=\"blk\"><h3><b>03</b>What I built</h3><div>
          <dl class=\"ledger\">
            <dt>Guided brewing</dt><dd>Animated, timed steps, matched to the user’s teaware and tea format.</dd>
            <dt>Voice</dt><dd>English and Chinese narration with a Singaporean voice (ElevenLabs), plus voice input (Web Speech API).</dd>
            <dt>Sound</dt><dd>Ambient music generated live in the browser with the Web Audio API.</dd>
            <dt>Companions</dt><dd>Companions with their own voices, such as Tea Master, Hyrox Buddy and Study Pal.</dd>
            <dt>Resilience</dt><dd>Brew state survives a refresh; the screen stays on during brewing (Wake Lock API).</dd>
            <dt>Delivery</dt><dd>Next.js and TypeScript, deployed on Vercel with CI/CD.</dd>
          </dl>
          <div class=\"shots\">
            <figure class=\"bframe\"><div class=\"bbar\" aria-hidden=\"true\"><i></i><i></i><i></i><span>tea-companion-ai.vercel.app</span></div>
              <img src=\"/assets/tea-app-pick-a-tea.webp\" width=\"1000\" height=\"625\" loading=\"lazy\" decoding=\"async\" alt=\"Tea Companion app on desktop: a gaiwan illustration, the tea Tie Guan Yin selected, a flavour-profile radar chart and a Begin Brew Session button.\">
              <figcaption>Pick a tea, see its flavour profile.</figcaption></figure>
            <figure class=\"bframe\"><div class=\"bbar\" aria-hidden=\"true\"><i></i><i></i><i></i><span>tea-companion-ai.vercel.app</span></div>
              <img src=\"/assets/tea-app-quick-rinse.webp\" width=\"1000\" height=\"625\" loading=\"lazy\" decoding=\"async\" alt=\"Tea Companion guided brewing step titled Quick rinse: an animated kettle pouring over leaves in a gaiwan, with a timer and a Start timer button.\">
              <figcaption>Guided, animated brew steps with a timer.</figcaption></figure>
          </div>
        </div></div>

        <div class=\"blk\"><h3><b>04</b>The AI chatbot</h3><div>
          <div class=\"pipe\" aria-label=\"Data path\">
            <div class=\"node\">Tea Chapter website<small>public catalogue</small></div><div class=\"join\"><span>→</span></div>
            <div class=\"node\">Knowledge base<small>about 58 teas</small></div><div class=\"join\"><span>→</span></div>
            <div class=\"node\">Claude (Anthropic API)<small>streaming server-side route</small></div><div class=\"join\"><span>→</span></div>
            <div class=\"node\">Answer<small>read aloud as it streams</small></div>
          </div>
          <p>I scraped the teahouse’s website into a knowledge base of about 58 teas, and call Claude through a streaming server-side API route, so answers stay grounded in Tea Chapter’s catalogue.</p>
        </div></div>

        <div class=\"blk\"><h3><b>05</b>Outcome</h3><div>
          <ul>
            <li>Built, deployed and live on Vercel; code on GitHub.</li>
            <li>Pitched to a panel of five “Sharks” at the SHHK Final Showdown and won unanimous investment approval from all five.</li>
            <li>Award: Heritage Re-imagined Challenge 2026 Champions.</li>
          </ul>
          <div class=\"cta\">
            <a class=\"btn primary\" href=\"https://tea-companion-ai.vercel.app/\" rel=\"noopener\" target=\"_blank\">Open the live app <span class=\"arrow\">↗</span></a>
            <a class=\"btn\" href=\"https://github.com/bmok02/tea-companion-ai\" rel=\"noopener\" target=\"_blank\">View the code <span class=\"arrow\">↗</span></a>
          </div>
        </div></div>"""

tea_new = """        <div class=\"blk\"><h3><b>01</b>Problem</h3><div>
          <p>The brief was to help young people discover traditional Chinese tea by making home brewing simple, calming and fun, with answers grounded in Tea Chapter’s own catalogue and history.</p>
        </div></div>

        <div class=\"blk\"><h3><b>02</b>Build</h3><div>
          <p>I built a bilingual web app that guides home brewers through about 58 teas with timed, animated brew steps, English and Chinese voice narration, and a chatbot grounded in a knowledge base I scraped from the teahouse’s catalogue.</p>
          <div class=\"shots\">
            <figure class=\"bframe\"><div class=\"bbar\" aria-hidden=\"true\"><i></i><i></i><i></i><span>tea-companion-ai.vercel.app</span></div>
              <img src=\"/assets/tea-app-pick-a-tea.webp\" width=\"1000\" height=\"625\" loading=\"lazy\" decoding=\"async\" alt=\"Tea Companion app on desktop: a gaiwan illustration, the tea Tie Guan Yin selected, a flavour-profile radar chart and a Begin Brew Session button.\">
              <figcaption>Pick a tea, see its flavour profile.</figcaption></figure>
            <figure class=\"bframe\"><div class=\"bbar\" aria-hidden=\"true\"><i></i><i></i><i></i><span>tea-companion-ai.vercel.app</span></div>
              <img src=\"/assets/tea-app-quick-rinse.webp\" width=\"1000\" height=\"625\" loading=\"lazy\" decoding=\"async\" alt=\"Tea Companion guided brewing step titled Quick rinse: an animated kettle pouring over leaves in a gaiwan, with a timer and a Start timer button.\">
              <figcaption>Guided, animated brew steps with a timer.</figcaption></figure>
          </div>
        </div></div>

        <div class=\"blk\"><h3><b>03</b>Result</h3><div>
          <p>Feedback from teammates and judges turned an early chatbot into a guided brewing ritual; I pitched it to a panel of five “Sharks” at the SHHK Final Showdown, won unanimous investment approval from all five, and the app was awarded Heritage Re-imagined Challenge 2026 Champions.</p>
          <div class=\"cta\">
            <a class=\"btn primary\" href=\"https://tea-companion-ai.vercel.app/\" rel=\"noopener\" target=\"_blank\">Open the live app <span class=\"arrow\">↗</span></a>
            <a class=\"btn\" href=\"https://github.com/bmok02/tea-companion-ai\" rel=\"noopener\" target=\"_blank\">View the code <span class=\"arrow\">↗</span></a>
          </div>
        </div></div>"""
assert tea_old in src, 'tea block not found'
src = src.replace(tea_old, tea_new, 1)
tea_clip = open('tools/tea-clip-fragment.html').read()
bot_clip = open('tools/bot-clip-fragment.html').read()
# Wrap the side-quest body with copy + portrait clip.
sq_old = """    <div>
      <p>I run several teams of Grok Bot agents in the cloud. My product team takes the ideas I throw in and runs its own scrum meetings without me. An internship scout team finds and preps roles, and another team handles my daily admin. I love automating things and I’m always looking for the next thing to plug&nbsp;in.</p>
    </div>"""
assert sq_old in src, 'side-quest block not found'
src = src.replace(sq_old, bot_clip, 1)

assert src.count('<div class="shots">')==1
src = src.replace('<div class="shots">', tea_clip + '          <div class="shots tea-shots">', 1)


# GovTech, Synapxe, Konvy, Aquarii: one sentence + at most two bullets (folds still wrap the lists).
sub('<p class="lede">Building and testing AI-driven solutions to advance responsible AI.</p>',
    '<p class="lede">I build and test AI-driven solutions to advance responsible AI.</p>')
sub('''      <div class="blk"><h3><b>01</b>What I do</h3><ul>
        <li>Built and tested AI-driven solutions (agents, Claude skills, and applied ML tools) to advance responsible AI.</li>
        <li>Facilitated innovation sessions and curated resources to upskill teams on AI tools, prompting techniques, and agentic workflows.</li>
      </ul></div>''',
    '''      <div class="blk"><h3><b>01</b>What I do</h3><ul>
        <li>Built and tested agents, Claude skills and applied ML tools.</li>
        <li>Facilitated innovation sessions and curated resources to upskill teams on AI tools and agentic workflows.</li>
      </ul></div>''')

sub('<p class="lede">An end-to-end automation that replaced a manual data extraction and presentation process.</p>',
    '<p class="lede">I built an end-to-end ETL pipeline from AWS S3 through Databricks to Tableau, replacing a manual extract-and-present process.</p>')
sub('''      <div class="blk"><h3><b>01</b>What I did</h3><ul>
        <li>Developed an end-to-end ETL automation pipeline, integrating data from AWS S3 → Databricks → Tableau, reducing the manual data extraction and presentation process.</li>
        <li>Engaged with stakeholder entities to monitor cloud system usage, producing utilisation reports and maintaining project documentation.</li>
      </ul></div>''',
    '''      <div class="blk"><h3><b>01</b>What I did</h3><ul>
        <li>Integrated data from AWS S3 through Databricks to Tableau.</li>
        <li>Monitored cloud-system usage with stakeholders, produced utilisation reports and kept project documentation.</li>
      </ul></div>''')

sub('<div><dt>Client</dt><dd>Konvy International Co., Ltd, a health and beauty retailer in the Philippines, Malaysia and Thailand</dd></div>',
    '<div><dt>Client</dt><dd>Konvy International Co., Ltd, a health and beauty retailer</dd></div>')
sub('<p class="lede">A 6-person Scrum team built a retail management platform for Konvy’s teams.</p>',
    '<p class="lede">A 6-person Scrum team built a retail management platform for Konvy; I built the store-check form, access levels and audit logs.</p>')
konvy_old = '''      <div class="stats" role="group" aria-label="Team results">
        <div><b>28/28</b><span>backlog items completed (team)</span></div>
        <div><b>6</b><span>people on the Scrum team</span></div>
        <div><b>~580</b><span>stores in one database (team)</span></div>
        <div><b>~590</b><span>products in one database (team)</span></div>
      </div>
      <div class="blk"><h3><b>01</b>What I built</h3><div>
        <ul>
          <li>Built the store check form and the initial base platform, access levels, store-check edit history and audit logs.</li>
          <li>The store check form is a mobile form that records shelf counts, damage reports with comments, and time-stamped photos.</li>
        </ul>
      </div></div>
      <div class="blk"><h3><b>02</b>Scope note</h3><div><p>Team results, not mine alone. Forecasting was another group’s work.</p></div></div>'''
konvy_new = '''      <p class="sidenote">Team results, not mine alone. Forecasting was another group’s work.</p>
      <div class="blk"><h3><b>01</b>What I built</h3><div>
        <ul>
          <li>Built the store-check form, the initial base platform, access levels and audit logs.</li>
          <li>The store-check form records shelf counts, damage reports and time-stamped photos.</li>
        </ul>
      </div></div>'''
assert konvy_old in src, 'konvy block not found'
src = src.replace(konvy_old, konvy_new, 1)

sub('<p class="lede">Emerging-market strategy, an ESG campaign for SMEs, and the website’s UI/UX, in Phnom Penh.</p>',
    '<p class="lede">In Phnom Penh I worked on emerging-market strategy, an ESG campaign for SMEs, and the website’s UI/UX.</p>')
sub('''      <div class="blk"><h3><b>01</b>What I did</h3><ul>
        <li>Spearheaded a campaign to promote the ESG Framework among SMEs, with in-depth research to shape programme guidelines and engagement strategies.</li>
        <li>Designed UI/UX for the company’s website revamp and collaborated with external developers.</li>
      </ul></div>''',
    '''      <div class="blk"><h3><b>01</b>What I did</h3><ul>
        <li>Led a campaign to promote the ESG Framework among SMEs, including research for programme guidelines and engagement strategies.</li>
        <li>Designed UI/UX for the company’s website revamp and worked with external developers.</li>
      </ul></div>''')

# More things I've built: name, ~6-word blurb, date. Keep the TurtleTrackr live link.
sub('NUS final-project finance app: expense logging, savings goals and group accountability. Vue 3, Pinia, Firebase.',
    'Finance app with group goals.')
sub('<span class="m"><a href="https://turtletrackr.web.app/" rel="noopener" target="_blank">turtletrackr.web.app ↗</a></span>',
    '<span class="m">Jan 2025 · <a href="https://github.com/bmok02/turtletrackr" rel="noopener" target="_blank">Code</a> · <a href="https://turtletrackr.web.app/" rel="noopener" target="_blank">Live</a></span>')
sub('Tableau data story on Beijing price trends and policy changes, 2011–2017.',
    'Tableau story of 2011–2017 prices.')
sub('NUS module · Mar – Apr 2024',
    'Mar – Apr 2024')
sub('<div class="mrow"><b>Movie recommendation system</b><span>Collaborative, content-based (SBERT), neural and LSTM recommenders. Python, scikit-learn, pandas.</span><span class="m">Jan – Apr 2025</span></div>',
    '''<div class="mrow mrow-fold"><b>Movie recommendation system</b><span>Recommender models from collaborative filtering to neural CF and LSTMs.
    <div class="tags"><span>Python</span><span>scikit-learn</span><span>SBERT</span><span>pandas</span></div></span><span class="m">Jan – Apr 2025 · <a href="https://github.com/eesean/movies-recommendation-system" rel="noopener" target="_blank">Team repo</a> · <a href="https://claude.ai/artifact/PgoWzZj1EdckhLQ8hvgPzV" rel="noopener" target="_blank">How it works</a></span>
    <div class="fold">
        <input type="checkbox" id="fold-movie" class="fold-toggle">
        <label class="fold-label" for="fold-movie"><span class="closed">Show details</span><span class="opened">Hide details</span></label>
        <div class="fold-body"><p>Collaborative filtering (user-based, item-based, hybrid), content-based filtering with SBERT embeddings, and a hybrid of the two. Neural collaborative filtering: MLP NCF, NeuMF combining GMF and MLP, and hybrid NCF with movie metadata via concatenation and gated fusion. LSTM models with softmax classification and with triplet loss for representation learning.</p></div>
    </div></div>''')
# LeafyList removed from the projects list.
sub('\n    <div class="mrow"><b>LeafyList</b><span>Gamified task manager: completed tasks grow virtual trees. Figma, HTML, CSS, JavaScript, Firebase.</span><span class="m">NUS Orbital · Apr – Aug 2024</span></div>',
    '')

# Prepared figure slot for Beijing dashboards (images not arrived; render nothing visible).
sub(
    '<div class="mrow"><b>Beijing property market</b><span>Tableau story of 2011–2017 prices.</span><span class="m">Mar – Apr 2024</span></div>',
    '<div class="mrow mrow-fold"><b>Beijing property market</b><span>Tableau story of 2011–2017 prices.</span><span class="m">Mar – Apr 2024</span>\n    <figure class="beijing-dash"><a href="/assets/beijing-dashboard-1280.jpg" target="_blank" rel="noopener" aria-label="Open the location analysis dashboard full size"><picture><source type="image/webp" srcset="/assets/beijing-dashboard-640.webp 640w, /assets/beijing-dashboard-1280.webp 1280w" sizes="(max-width:47.99rem) 100vw, 360px"><img src="/assets/beijing-dashboard-640.jpg" srcset="/assets/beijing-dashboard-640.jpg 640w, /assets/beijing-dashboard-1280.jpg 1280w" sizes="(max-width:47.99rem) 100vw, 360px" width="1280" height="720" loading="lazy" decoding="async" alt="Tableau dashboard from my Beijing property project: price per square metre across Beijing, a district map, and 2011–2017 price trends highlighting Xicheng (highest growth) and Shunyi (least risky)."></picture></a><figcaption>Location analysis dashboard, built in Tableau. Tap to open full size.</figcaption></figure></div>')


# Skills: one line of tags per pillar, no descriptions; cut the lists harder.
sub('<div class="srow"><h3><span>01</span>Analytics and visualisation</h3><ul><li>Tableau</li><li>SAP Analytics Cloud</li><li>Databricks</li><li>R</li><li>SQL (basic to intermediate)</li><li>Streamlit</li></ul></div>',
    '<div class="srow"><h3><span>01</span>Analytics</h3><ul><li>Tableau</li><li>SAP Analytics Cloud</li><li>Databricks</li><li>R</li><li>SQL</li></ul></div>')
sub('<div class="srow"><h3><span>02</span>AI automation</h3><ul><li>Claude and Claude API</li><li>Agents</li><li>Claude skills</li><li>ETL automation</li><li>ElevenLabs</li></ul></div>',
    '<div class="srow"><h3><span>02</span>AI automation</h3><ul><li>Claude</li><li>Agents</li><li>Claude skills</li><li>ElevenLabs</li></ul></div>')
sub('<div class="srow"><h3><span>03</span>Product and build</h3><ul><li>Scrum</li><li>Figma</li><li>Canva</li><li>Next.js</li><li>TypeScript</li><li>React</li><li>Git</li><li>API integration</li><li>AWS cloud</li></ul></div>',
    '<div class="srow"><h3><span>03</span>Product and build</h3><ul><li>Next.js</li><li>TypeScript</li><li>React</li><li>Figma</li><li>Git</li></ul></div>')

# Education: two lines. Drop degree, Merit Scholar and the Beyond work cross-link (already in the hero). Keep CGPA. Certificates live on the CV.
sub('''    <div class="erow"><div><b><a href="https://www.comp.nus.edu.sg/" rel="noopener" target="_blank">National University of Singapore</a></b><span class="m">Computing</span></div>
      <p>Bachelor of Science in Business Analytics. NUS Merit Scholar. Alice and Peter Tan Bursary.</p>
      <div class="m">Aug 2023 – May 2027<br>CGPA 4.47 / 5.00</div></div>
    <div class="erow"><div><b>University of Colorado Boulder</b><span class="m"><a href="https://www.colorado.edu/business/" rel="noopener" target="_blank">Leeds School of Business</a></span></div>
      <p>Student exchange. See <a href="#beyond">Beyond work</a>.</p>
      <div class="m">AY2025/26 Semester 1</div></div>
    <div class="erow"><div><b>Certificates</b></div>
      <p>Exploring SAP Analytics Cloud (SAP, Sep 2025). AI4I® – AI Project Lifecycle (AI Singapore, Apr 2025). Data Visualisation and Communication with Tableau (Duke University, Oct 2024).</p>
      <div class="m"></div></div>''',
    '''    <div class="erow"><div><b><a href="https://www.comp.nus.edu.sg/" rel="noopener" target="_blank">National University of Singapore</a></b><span class="m">Computing</span></div>
      <p>NUS Merit Scholarship · Alice and Peter Tan Bursary.</p>
      <div class="m">Aug 2023 – May 2027<br>CGPA 4.47 / 5.00</div></div>
    <div class="erow"><div><b>University of Colorado Boulder</b><span class="m"><a href="https://www.colorado.edu/business/" rel="noopener" target="_blank">Leeds School of Business</a></span></div>
      <p>Student exchange.</p>
      <div class="m">AY2025/26 Semester 1</div></div>''')

# Second pass: secondary sections, so the Tea case can stay in full sentences.
sub("""    <ul>
      <li>Business analytics: data and visualisation (Tableau, SAP Analytics Cloud, Streamlit, Databricks, R)</li>
      <li>AI automation workflows (agents, Claude skills, ETL automation)</li>
      <li>Product management (AI Product Manager Intern, GovTech)</li>
    </ul>
    <h2>Where</h2>
    <ul>
      <li>GovTech, AI Product Manager Intern, Aug 2026 – present</li>
      <li>Synapxe, Systems Analyst Intern, Jan 2026 – Jul 2026</li>
      <li>Aquarii BD, Business Strategy and Development Intern, May 2025 – Jul 2025</li>
      <li>NUS, BSc Business Analytics, 2023 – 2027 (Merit Scholar); exchange at University of Colorado Boulder</li>
    </ul>
    <h2>Featured</h2>
    <ul><li><a href=\"#tea-case\">Tea Companion AI for Tea Chapter</a>: bilingual brewing guide for about 58 teas; Next.js, Claude API, ElevenLabs</li></ul>""",
    """    <ul>
      <li>Business analytics</li>
      <li>AI automation workflows</li>
      <li>Product management</li>
    </ul>
    <h2>Where</h2>
    <ul>
      <li>GovTech, AI Product Manager Intern, Aug 2026 – present</li>
      <li>Synapxe, Systems Analyst Intern, Jan 2026 – Jul 2026</li>
      <li>Aquarii BD, Business Strategy and Development Intern, May 2025 – Jul 2025</li>
      <li>NUS, BSc Business Analytics, 2023 – 2027; exchange at CU Boulder</li>
    </ul>
    <h2>Featured</h2>
    <ul><li><a href=\"#tea-case\">Tea Companion AI</a> for Tea Chapter</li></ul>""")

sub('<div class="prow"><span class="n">01</span><h3>Business analytics</h3><p>Data and visualisation with Tableau, SAP Analytics Cloud, Databricks, R and Streamlit.</p></div>',
    '<div class="prow"><span class="n">01</span><h3>Business analytics</h3><p>Data and visualisation.</p></div>')
sub('<div class="prow"><span class="n">02</span><h3>AI automation workflows</h3><p>Agents, Claude skills and ETL pipelines that replace manual extraction and reporting.</p></div>',
    '<div class="prow"><span class="n">02</span><h3>AI automation workflows</h3><p>Agents, Claude skills and ETL.</p></div>')
sub('<p>Requirements first, then the build — at GovTech and on Tea Companion.</p>',
    '<p>Requirements first, then the build.</p>')

sub("teas I scraped from Tea Chapter’s catalogue, so answers stay grounded in the teahouse’s data. Feedback turned a chatbot into a guided brewing ritual.",
    "teas from Tea Chapter’s catalogue, grounded in the teahouse’s data.")
sub("AI Product Manager Intern. Built and tested agents, Claude skills and applied ML tools.",
    "AI Product Manager Intern.")
sub("End-to-end ETL pipeline at Synapxe, from AWS S3 to Databricks to Tableau.",
    "ETL pipeline from AWS S3 to Tableau.")
sub("backlog items shipped by our 6-person team for Konvy. I built the store-check form, access and audit logs.",
    "backlog items shipped by our 6-person team.")
sub("BSc Business Analytics, NUS Computing, 2023 – 2027. Merit Scholar.",
    "NUS Computing, 2023 – 2027.")
sub("Aug 2026 – present · source: CV", "Aug 2026 – present")
sub("Jan – Jul 2026 · source: CV", "Jan – Jul 2026")
sub("Aug – Nov 2026 · source: capstone report", "Aug – Nov 2026")
sub('<div><dt>When</dt><dd>14 Aug – 13 Nov 2026 (13 weeks)</dd></div>',
    '<div><dt>When</dt><dd>14 Aug – 13 Nov 2026</dd></div>')

sub('<p class="intro">A smaller log of exchange, mentoring and community work.</p>',
    '<p class="intro">Exchange, mentoring and community work.</p>')
sub('Monthly home visits with medical professionals to support an elderly resident; proposed home improvements to a panel at SGH.',
    'Monthly home visits; proposed improvements to a panel at SGH.')
sub('Planned and ran a student-initiated campaign with an experiential room to spread awareness about mental health.',
    'Student-initiated campaign on mental health.')
sub('Ran craft activities and explained the science behind them, to build interest in STEM.',
    'Craft activities to build interest in STEM.')



# Mobile tap-to-open wrappers for long role lists. Desktop and "just the facts" stay expanded via CSS.
# Checkbox pattern (not <details>): Chrome will not let CSS reveal a closed <details>.
_fold_i=0
def wrap_all(pattern):
    global src, _fold_i
    def repl(m):
        global _fold_i
        _fold_i+=1
        fid=f'fold-{_fold_i}'
        return (m.group(1)+
            f'<div class="fold">\n        <input type="checkbox" id="{fid}" class="fold-toggle">\n        '
            f'<label class="fold-label" for="{fid}"><span class="closed">Show details</span><span class="opened">Hide details</span></label>\n        '
            f'<div class="fold-body">'+m.group(2)+'</div></div>')
    src, n = re.subn(pattern, repl, src)
    return n
n_do = wrap_all(r'(<div class="blk"><h3><b>01</b>What I do</h3>)(<ul>[\s\S]*?</ul>)')
n_did = wrap_all(r'(<div class="blk"><h3><b>01</b>What I did</h3>)(<ul>[\s\S]*?</ul>)')
n_konvy = wrap_all(r'(<div class="blk"><h3><b>01</b>What I built</h3>)(<div>\s*<ul>[\s\S]*?</ul>\s*</div>)')
n_ledger = wrap_all(r'(<div class="blk"><h3><b>03</b>What I built</h3><div>\s*)(<dl class="ledger">[\s\S]*?</dl>)')
assert (n_do, n_did, n_konvy)==(1,2,1), (n_do, n_did, n_konvy, n_ledger)

sub('<span class="when">May – Jun 2019</span>','<span class="when">May – Jun 2019</span>')
sub("Let’s <em>talk.</em>", "Let’s <em><span class=\"talk\">talk</span>.</em>")

tm = open('tools/tool-matrix-fragment.html').read()
assert src.count('<section class="skills" id="skills" aria-labelledby="sk-h">')==1
src = src.replace('  <section class="skills" id="skills" aria-labelledby="sk-h">', tm + '  <section class="skills" id="skills" aria-labelledby="sk-h">', 1)

video_js = open('tools/tea-clip.js').read()
if src.count('</script>\n</body>')!=1:
    raise SystemExit('script close not found')
motion_js = open('tools/motion.js').read()
theme_js = open('tools/theme.js').read()
sections_js = open('tools/sections.js').read()
contact_js = open('tools/contact.js').read()
src = src.replace('</script>\n</body>', video_js + '\n' + motion_js + '\n' + theme_js + '\n' + sections_js + '\n' + contact_js + '\n</script>\n</body>', 1)

exec(open('tools/v9.py').read())

# GovTech: team photo from the Discover Showcase, placed under the role block.
_gt_photo = ('\n      <figure class="team-photo"><picture><source type="image/webp" srcset="/assets/discover-showcase-640.webp 640w, /assets/discover-showcase-1280.webp 1280w" sizes="(max-width:47.99rem) 100vw, 560px">'
  '<img src="/assets/discover-showcase-1280.jpg" srcset="/assets/discover-showcase-640.jpg 640w, /assets/discover-showcase-1280.jpg 1280w" sizes="(max-width:47.99rem) 100vw, 560px" width="1280" height="960" loading="lazy" decoding="async" '
  'alt="My GovTech team in green Discover Showcase shirts, kneeling around the DG Level Up poster and sign at our booth, with a box of snacks."></picture>'
  '<figcaption>My team at Discover Showcase 2026, GovTech\'s agency-wide programme. We showcased our AI upskilling programme, DG Level Up.</figcaption></figure>')
_gt_end = '</ul></div></div></div>\n    </div>\n  </article>\n\n  <article class="case" id="synapxe"'
assert src.count(_gt_end)==1
src = src.replace(_gt_end, '</ul></div></div></div>' + _gt_photo + '\n    </div>\n  </article>\n\n  <article class="case" id="synapxe"',1)
# Aquarii BD: meeting photo under the role block.
_aq_photo = ('\n      <figure class="team-photo"><picture><source type="image/webp" srcset="/assets/aquarii-meeting-640.webp 640w, /assets/aquarii-meeting-1280.webp 1280w" sizes="(max-width:47.99rem) 100vw, 560px">'
  '<img src="/assets/aquarii-meeting-1280.jpg" srcset="/assets/aquarii-meeting-640.jpg 640w, /assets/aquarii-meeting-1280.jpg 1280w" sizes="(max-width:47.99rem) 100vw, 560px" width="1280" height="960" loading="lazy" decoding="async" '
  'alt="Six people standing in front of a gold relief crest and Cambodian flags at the Ministry of Education, Youth and Sport in Phnom Penh."></picture>'
  '<figcaption>Meeting with His Excellency Dr. Om Romny, Secretary of State, MoEYS, and His Excellency Dr. Seng Sopheap, President of the National Institute of Posts, Telecoms and ICT and Cambodia Academy of Digital Technology (CADT). The conversation centred on AI\'s transformative role in education.</figcaption></figure>')
_aq_end = '</ul></div></div></div>\n    </div>\n  </article>\n\n  <section class="more"'
assert src.count(_aq_end)==1
src = src.replace(_aq_end, '</ul></div></div></div>' + _aq_photo + '\n    </div>\n  </article>\n\n  <section class="more"',1)
html=head+src
# Refuse to write a site that contains an email address or a mail: URL scheme.
_scheme='mail'+'to:'
if _scheme in html or re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', html):
    raise SystemExit('build refused: output would contain an email address')
open('index.html','w').write(html)
if STAGE_SITE:
    dest='/tmp/deploy/site'
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    os.makedirs(dest, exist_ok=True)
    open(os.path.join(dest,'index.html'),'w').write(html)
    for name in ('robots.txt','site.json','sitemap.xml','vercel.json','package.json','package-lock.json'):
        shutil.copy2(name, os.path.join(dest,name))
    for folder in ('assets','cv','fonts','api'):
        shutil.copytree(folder, os.path.join(dest,folder))
    print('staged', dest)
print('ph count',len(re.findall(r'\[PLACEHOLDER',html)))
