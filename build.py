"""Builds the portfolio pages. Edit content here, then run: python build.py"""
import os, hashlib
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
VER = hashlib.sha1(b''.join(open(os.path.join(OUT_DIR, 'assets', f), 'rb').read() for f in ('styles.css', 'app.js'))).hexdigest()[:8]
OUT = os.path.dirname(os.path.abspath(__file__))

def svg(p, s=14):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
I = {
 'github': '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>',
 'arrow-left': '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
 'arrow-up-right': '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
 'linkedin': '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>',
 'dribbble': '<circle cx="12" cy="12" r="10"/><path d="M19.13 5.09C15.22 9.14 10 10.44 2.25 10.94"/><path d="M21.75 12.84c-6.62-1.41-12.14 1-16.38 6.32"/><path d="M8.56 2.75c4.37 6 6 9.42 8 17.72"/>',
 'file': '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
 'mail': '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
 'dl': '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/>',
 'menu': '<line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/>',
 'ur': '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
 'lock': '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
 'left': '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
 'right': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
 'msg': '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
 'moon': '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
 'pen': '<path d="M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z"/>',
 'copy': '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
 'send': '<path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/><path d="m21.854 2.147-10.94 10.939"/>',
 'check': '<path d="M20 6 9 17l-5-5"/>',
 'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
 'reset': '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
}
EMAIL = 'gondaliya.vasu97@gmail.com'
LINKEDIN = 'https://linkedin.com/in/vasu97'
GITHUB = 'https://github.com/vasu97'
# Paste a form service address here (for example https://formspree.io/f/xxxxxxx) to deliver messages to your inbox.
# Left empty, the form opens the visitor's mail app with the message filled in.
FORM_ENDPOINT = ''
RESUME = 'assets/Vasu-Gondaliya-Resume.pdf'

def head(title, desc):
    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<script>try{{var t=localStorage.getItem('vg-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700&family=Inter:wght@400;500;600&family=Source+Code+Pro:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/styles.css?v={VER}">
<link rel="icon" type="image/png" href="assets/favicon.png">
</head>
'''

def nav(cur):
    items = [('Home', 'index.html'), ('Info', 'info.html'), ('Work', 'work.html'), ('Contact', 'contact.html')]
    dc = lambda h: ' data-contact' if h.startswith('mailto:') else ''
    links = '<span class="sep" aria-hidden="true">/</span>'.join(f'<a href="{h}"{dc(h)}{" aria-current=page" if n == cur else ""}>{n}</a>' for n, h in items)
    sheet = ''.join(f'<a href="{h}"{dc(h)}>{n}</a>' for n, h in items)
    return f'''<header class="nav">
<a class="logo" href="index.html"><img class="mark" src="assets/vasu-face.jpg" width="24" height="24" alt="">Vasu Gondaliya.</a>
<nav class="links" aria-label="Main">{links}</nav>
<div class="nav-r"><span id="clock"></span><div class="tools">
<button class="btn ib t" data-theme-toggle aria-label="Switch light or dark theme"><span class="ico-sun">{svg(I['sun'])}</span><span class="ico-moon">{svg(I['moon'])}</span></button>
<a class="btn lt" href="mailto:{EMAIL}" data-contact>{svg(I['msg'])}Let's Talk</a>
<a class="btn p lt" href="{RESUME}" download>{svg(I['dl'])}Resume</a>
<button class="btn ib menu-btn" aria-label="Menu" aria-expanded="false">{svg(I['menu'])}</button>
</div></div>
</header>
<div class="sheet">{sheet}<div class="sheet-cta"><a class="btn sm" href="mailto:{EMAIL}" data-contact>{svg(I['msg'])}Let's Talk</a><a class="btn p sm" href="{RESUME}" download>{svg(I['dl'])}Resume</a></div></div>
<dialog class="cdlg" aria-labelledby="cdlg-t"><div class="cdlg-h"><h2 id="cdlg-t">Say hello</h2><button class="btn ib" data-close aria-label="Close">{svg(I['x'])}</button></div>
<p class="cdlg-s">Open to product design roles. Pick whichever is easiest.</p>
<div class="crow"><span class="lbl">Email</span><b>{EMAIL}</b><button class="btn" data-copy="{EMAIL}">{svg(I['copy'])}<span>Copy</span></button></div>
<div class="cdlg-f"><a class="btn sm" href="{LINKEDIN}" target="_blank" rel="noopener">{svg(I['linkedin'])}LinkedIn</a><a class="btn p sm" href="mailto:{EMAIL}">{svg(I['mail'])}Open mail app</a></div>
</dialog>
'''

def foot(marquee=True):
    unit = "<span>Say Hello<i></i></span>"
    return f'''<footer class="foot{"" if marquee else " no-marq"}">{f'<a href="contact.html" aria-label="Contact Vasu"><div class="marq" aria-hidden="true">{unit * 8}</div></a>' if marquee else ""}
<div class="fl"><span>Crafted by <b>Vasu</b> using <b>Claude Code</b>, <span style="white-space:nowrap">pixel by pixel</span></span><span>Thanks for visiting · Happy <b data-day>Friday</b>!</span></div></footer>'''


LOGOS = [('Angel One','angelone.svg',24,''),('Ventura Securities','ventura-mono.svg',20,''),('entomo','entomo.svg',24,''),('Tandem Diabetes Care','tandem.svg',24,''),('Asepsis','asepsis.svg',28,''),('Avataar','avataar.png',23,''),('Ajmera Infotech','ajmera.svg',21,''),
         ('Thence Digital','thence.svg',29,''),('OneClick IT Consultancy','oneclick-white.svg',25,''),('iTechNotion','itechnotion.svg',21,'')]

def logos():
    def row(hidden):
        alt = (lambda n: '') if hidden else (lambda n: n)
        return ''.join(f'<li><img class="lg{" keep" if k else ""}" src="assets/logos/{f}" alt="{alt(n)}" style="--h:{h}px" decoding="async"></li>' for n,f,h,k in LOGOS)
    return (f'<section class="logos" aria-label="Companies I have worked with"><div class="mq">'
            f'<ul class="mq-t" role="list">{row(False)}</ul><ul class="mq-t" aria-hidden="true">{row(True)}</ul></div></section>')

def socials(vertical=True):
    return f'''<div class="soc">
<a class="btn ib" href="{LINKEDIN}" target="_blank" rel="noopener" aria-label="LinkedIn (opens in a new tab)">{svg(I['linkedin'])}</a>
<a class="btn ib" href="{GITHUB}" target="_blank" rel="noopener" aria-label="GitHub (opens in a new tab)">{svg(I['github'])}</a></div>'''

def contact(extra=''):
    return f'''<div class="contact"><div><a class="em" href="mailto:{EMAIL}"><span>{EMAIL}</span><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I['arrow-up-right']}</svg></a></div>{extra}</div>'''

PROJECTS = [
 dict(key='nutrihq', t='NutriHQ', d='A free diet-planning web app for dietitians and coaches, designed and built end to end with AI agents.', y='2026', ph='Screenshot: NutriHQ meal plan builder', href='https://nutrihq.app',
      chips=['<span class="badge g">Live · nutrihq.app</span>', '<span class="badge">Designer &amp; developer</span>']),
 dict(key='ventura', t='Ventura Securities', d='A website, trading web app and mobile app, with one design system behind all three.', y='2022–23', ph='Screenshot: trading web app + phone mockup', href=None,
      chips=['<span class="badge g">Live</span>', '<span class="badge">100,000+ active customers</span>', '<span class="badge">4.4 on Google Play</span>']),
 dict(key='angel', t='Angel One NXT 2.0', d="The web app Angel One's 10,000+ partner brokers use to onboard clients and track their business.", y='2022–23', ph='Screenshot: NXT 2.0 dashboard', href='case-angel-one.html',
      chips=['<span class="badge g">Live</span>', '<span class="badge">10,000+ partner brokers</span>']),
 dict(key='avataar', t='Avataar Capture', d='A mobile app that turns a real object into a 3D model with a phone.', y='2022–23', ph='Screenshot: capture flow on three phones', href=None,
      chips=['<span class="badge">Complete mobile app</span>', '<span class="badge">Avataar: 3.5x conversion in AR</span>']),
 dict(key='thence', t='thence.co', d='The agency site, rebuilt and launched in Webflow so marketing can update it without developers.', y='2022–23', ph='Screenshot: thence.co homepage', href=None,
      chips=['<span class="badge g">Live</span>', '<span class="badge">Webflow build</span>']),
 dict(key='ajmera', t="Ajmera's AI-powered platform", d='Assets, service and spaces on web and mobile. Sole designer, then built it in code with AI agents.', y='2023–26', ph='Blurred or redrawn screens only (NDA)', href=None,
      chips=[f'<span class="badge">{svg(I["lock"], 11)}NDA</span>', '<span class="badge">Sole designer</span>', '<span class="badge">Coming soon</span>']),
]

def card(p, pfx):
    tag = 'a' if p['href'] else 'div'
    href = f' href="{p["href"]}"' + (' target="_blank" rel="noopener"' if p['href'] and p['href'].startswith('http') else '') if p['href'] else ''
    go = f'<span class="go">{svg(I["ur"], 13)}</span>' if p['href'] else ''
    return f'''<{tag} class="card"{href}>
<div class="ph ratio-43"><span>{p['ph']}</span></div>
<div class="cap"><div><b>{p['t']}</b>{go} <span class="d">• <span>{p['d']}</span></span></div><div class="y">{p['y']}</div></div>
<div class="proof">{''.join(p['chips'])}</div>
</{tag}>'''

TAIL = f'''<script src="assets/app.js?v={VER}"></script>
</body></html>'''
# Home and Info share one photo component: soft-lens reveal, click swaps the title under it.
PHOTO = '''<div class="ph photo has-img lens" data-src="assets/vasu-photo.jpg" data-reveal="assets/vasu-stage.jpg?v=face" style="background-image:url(assets/vasu-photo.jpg)" role="button" tabindex="0" aria-pressed="false" aria-label="Photo of Vasu Gondaliya. Press to show Vasu on stage at a natural bodybuilding show."><span>Your photo</span><canvas aria-hidden="true"></canvas><i class="lens-hint" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.596 12.768a2 2 0 1 0 2.829-2.829l-1.768-1.767a2 2 0 0 0 2.828-2.829l-2.828-2.828a2 2 0 0 0-2.829 2.828l-1.767-1.768a2 2 0 1 0-2.829 2.829z"/><path d="m2.5 21.5 1.4-1.4"/><path d="m20.1 3.9 1.4-1.4"/><path d="M5.343 21.485a2 2 0 1 0 2.829-2.829l1.767 1.768a2 2 0 1 0 2.829-2.829l-6.364-6.364a2 2 0 1 0-2.829 2.829l1.768 1.767a2 2 0 0 0-2.828 2.829z"/><path d="m9.6 14.4 4.8-4.8"/></svg></i></div>'''
IDENT = '''<div class="ident"><span class="role"><span class="role-a">Product Designer</span><span class="role-b" aria-hidden="true">Natural Bodybuilder</span></span><br>Based in Ahmedabad, India<br><span class="mut">2026</span></div>'''
STATUS = '<span class="status"><span class="dot"></span><span>Open to work</span></span>'

# ---------------- HOME ----------------
home = head('Vasu Gondaliya · Product Designer', 'Product designer with 7 years in fintech and enterprise products.') + '<body>\n' + nav('Home') + f'''
<main class="layout">
<aside class="col-l">
<h1 class="h-xl">Hello!<br>I'm Vasu.</h1>
<span class="status m-only"><span class="dot"></span>Open to work · Ahmedabad, India</span>
<div class="grow"></div>
{socials()}
<div class="grow"></div>
<ul class="disc"><li><span>01</span><span>Product Design</span></li><li><span>02</span><span>Design Systems</span></li><li><span>03</span><span>Research &amp; Testing</span></li><li><span>04</span><span>Design in Code with AI</span></li></ul>
</aside>
<section class="col-c">
<p class="intro h-lead has-logos"><b>Product designer</b> with 7 years in fintech and enterprise products, from design systems to shipped UI. Now designing and building product UI in code with AI agents.</p>
{logos()}
<div class="sec-head"><h2 class="lbl" style="margin:0">Selected work</h2><span class="lbl">(6)</span></div>
{''.join(card(p, 'h') for p in PROJECTS)}
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r">
<div class="r-top">{STATUS}{PHOTO}</div>
{IDENT}
<div class="grow"></div>
{contact('<span class="lbl cr"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M14.83 14.83a4 4 0 1 1 0-5.66"/></svg><span class="sr-only">Copyright </span>2026</span>')}
</aside>
</main>
''' + TAIL

# ---------------- WORK ----------------
# ---------------- WORK (shot gallery, option A: masonry + viewer) ----------------
# (key, aspect ratio, placeholder label, title, type). Replace placeholders with real shots:
# put the file in assets/shots/ and set data-src (see the photo on Home), or upload in edit mode.
SHOTS = [('s01', '16/10', 'Shot: web dashboard', 'Dashboard', 'Web'),
         ('s02', '9/16', 'Shot: single mobile screen', 'Mobile screen', 'Mobile'),
         ('s03', '1/1', 'Shot: logo or brand mark', 'Brand mark', 'Branding'),
         ('s04', '4/3', 'Shot: mobile flow, 3 screens', 'Mobile flow', 'Mobile'),
         ('s05', '16/10', 'Shot: design system components', 'Components', 'Design system'),
         ('s06', '4/5', 'Shot: illustration', 'Illustration', 'Illustration'),
         ('s07', '16/10', 'Shot: landing page', 'Landing page', 'Web'),
         ('s08', '4/3', 'Shot: data table or form', 'Table and filters', 'Web'),
         ('s09', '1/1', 'Shot: app icon studies', 'Icon studies', 'Branding'),
         ('s10', '16/10', 'Shot: settings screens', 'Settings', 'Web'),
         ('s11', '4/5', 'Shot: mobile checkout', 'Checkout', 'Mobile'),
         ('s12', '4/3', 'Shot: visual exploration', 'Exploration', 'Visual')]
EXPAND = '<path d="M15 3h6v6"/><path d="m21 3-7 7"/><path d="m3 21 7-7"/><path d="M9 21H3v-6"/>'
CHEV_L, CHEV_R = '<path d="m15 18-6-6 6-6"/>', '<path d="m9 18 6-6-6-6"/>'
def shot(i, k, ar, ph, t, m, y='Year'):   # y: year of the shot; 'Year' is a placeholder until filled in
    return (f'<figure class="shot"><button class="shot-open" type="button" data-i="{i}" aria-label="Open {t} full size">'
            f'<div class="ph shot-ph" style="aspect-ratio:{ar}"><span>{ph}</span></div>'
            f'<span class="shot-x" aria-hidden="true">{svg(EXPAND)}</span></button>'
            f'<figcaption><span class="shot-t">{t}</span><span class="shot-m"><span>{m}</span><span class="shot-dot" aria-hidden="true">·</span><span class="shot-y">{y}</span></span></figcaption></figure>')
work = head('Work · Vasu Gondaliya', 'Design shots: UI, brand and visual work.') + '<body>\n' + nav('Work') + f"""
<main class="work-wrap">
<div class="shots-head"><div><h1 class="h-xl">My Work.</h1>
<p class="shots-intro">Selected UI, brand and visual explorations. Project write-ups live on <a href="index.html">Home</a>.</p></div>
<span class="lbl">{len(SHOTS)} shots</span></div>
<div class="shots">{''.join(shot(i, *s) for i, s in enumerate(SHOTS))}</div>
</main>
<dialog class="lb" aria-label="Shot viewer">
<div class="lb-top"><span class="lb-n" aria-live="polite"></span><div class="lb-r"><span class="lb-hint"><kbd>Esc</kbd> to close</span><button class="btn ib lb-close" type="button" aria-label="Close">{svg(I['x'], 16)}</button></div></div>
<div class="lb-stage"><button class="btn ib lb-nav" type="button" data-d="-1" aria-label="Previous shot">{svg(CHEV_L, 18)}</button>
<figure class="lb-fig"><div class="ph lb-img"><span></span></div><figcaption><span class="shot-t"></span><span class="shot-m"></span></figcaption></figure>
<button class="btn ib lb-nav" type="button" data-d="1" aria-label="Next shot">{svg(CHEV_R, 18)}</button></div>
<div class="lb-foot lb-hint"><span class="lb-k"><kbd>&larr;</kbd><kbd>&rarr;</kbd> to browse</span><span class="lb-sw">Swipe to browse</span></div>
</dialog>
<div class="foot-wide">{foot().replace('class="foot"', 'class="foot" style="margin:0;border-top:0"')}</div>
""" + TAIL

# ---------------- INFO ----------------
SERV = [('Product Design', 'End-to-end flows and screens for web and mobile, from first sketch to shipped UI, for fintech and enterprise teams.'),
        ('Design Systems', 'Component libraries, tokens and documentation that keep many screens and many engineers consistent.'),
        ('Design in Code with AI', 'Building the designed UI in code with Claude Code, Claude Design and Figma MCP, then auditing what shipped.'),
        ('Research &amp; Review', 'User research, usability testing and design reviews, plus interviewing and mentoring designers.')]
TOOLS = [('Figma', 'Variables, auto layout, prototyping'), ('Claude Code', 'Building designed UI in code'), ('Claude Design', 'Design exploration with AI'),
         ('Figma MCP', 'Design-to-code handoff for AI agents'), ('Webflow', 'No-code websites'), ('Framer', 'No-code websites'),
         ('FigJam', 'Workshops and flows'), ('Jira', 'Delivery with engineering'), ('Illustrator / Photoshop', 'Graphics and imagery'), ('After Effects / Spline', 'Motion and 3D')]
EXP = [('Senior Product Designer', 'Ajmera Infotech Private Limited', 'Dec 2023 – Dec 2026', "Sole designer who shipped Ajmera's in-house AI-powered platform on web and mobile, then built the designs in code with AI agents, alongside 2 PMs and 20 engineers."),
       ('UI &amp; Webflow Designer', 'Thence: A Product Success Company', 'Mar 2022 – Dec 2023', 'Designed Angel One NXT 2.0, the whole Ventura Securities product and Avataar Capture; built thence.co in Webflow; mentored 3 junior designers.'),
       ('UI/UX Designer', 'Oneclick IT Consultancy', 'Dec 2020 – Feb 2022', 'Sole designer in cross-functional teams; redesigned the company website and started a weekly design review practice.'),
       ('UI/UX &amp; Graphic Designer', 'Itechnotion Private Limited', 'Oct 2019 – Oct 2020', 'Designed and delivered 10+ B2B and B2C mobile apps, plus logo, print and branding work.')]
# Awards. Rows with posters open on hover/focus/tap to show thumbnails; a thumbnail opens the poster full size.
# poster tuples: (file stem in assets/awards, caption, width/height ratio). link: optional proof link.
AW = [('2022–23', 'Superman Award, 4 times', 'Thence', [('superman-2022-05', 'The Superman · May 2022', '9/16'), ('superman-2023-01', 'The Superman · Jan 2023', '9/16'), ('superman-2023-07', 'The Superman · Jul 2023', '9/16')], None),
      ('Apr 2022', 'Good Samaritan Award', 'Thence', [('good-samaritan-2022-04', 'The Good Samaritan · Apr 2022', '9/16')], None),
      ('2023', 'Winner, UIX Hack 2.0 and DSGN Dash', 'with a Thence team', [], None),
      ('Oct 2021', 'Growth Booster of the Year', 'Oneclick IT Consultancy', [], None),
      ('Oct 2021', 'Brainiac of the Month', 'Oneclick IT Consultancy', [('brainiac-2021-10', 'Brainiac of the Month · Oct 2021', '1/1')], 'https://www.linkedin.com/feed/update/urn:li:activity:6866961887645483009/')]
def aw_row(y, t, o, ps, link):
    head = f'<span class="yr">{y}</span><div><b>{t}</b><span class="mut">{o}</span>'
    if not ps:
        return f'<div class="aw">{head}</div></div>'
    th = ''.join(f'<button type="button" class="aw-th" data-full="assets/awards/{k}.jpg" data-cap="{c}" style="aspect-ratio:{r};background-image:url(assets/awards/{k}-thumb.jpg)" aria-label="View poster: {c}"></button>' for k, c, r in ps)
    lk = (f'<a class="aw-lk" href="{link}" target="_blank" rel="noopener">LinkedIn post{svg(I["arrow-up-right"], 12)}<span class="sr-only"> (opens in a new tab)</span></a>' if link else '')
    n = len(ps)
    # The thumbnails open ABOVE the title: the empty space above the list absorbs the growth, so the
    # hovered title stays under the cursor (opening below would push it away and make the row flicker).
    xp = f'<div class="aw-x"><div><div class="aw-strip">{th}</div>{lk}</div></div>'
    return (f'<div class="aw has-p">{xp}<span class="yr">{y}</span><div><b>{t}</b><span class="mut">{o}</span>'
            f'<span class="aw-n" aria-hidden="true">{n} photo{"s" if n > 1 else ""}</span></div></div>')
PV = f'''<dialog class="pv" aria-label="Award poster"><figure><div class="pv-img" role="img"></div><figcaption><span class="pv-cap"></span><button class="btn ib" data-close aria-label="Close">{svg(I['x'])}</button></figcaption></figure></dialog>'''

svc = ''.join(f'<div class="svc"><h3>{i+1}. {t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(SERV))
tools = ''.join(f'<div class="tool"><div><b>{t}</b><small>{d}</small></div><span class="tile">{t[:2]}</span></div>' for t, d in TOOLS)
exp = ''.join(f'<div class="exp"><div><h3>{t}</h3><div class="meta">{c}<br><span>{d}</span></div></div><p>{x}</p></div>' for i, (t, c, d, x) in enumerate(EXP))
aw = ''.join(aw_row(*r) for r in AW)
info = head('Info · Vasu Gondaliya', 'About Vasu Gondaliya, product designer.') + '<body>\n' + nav('Info') + f'''
<main class="layout">
<aside class="col-l">
<h1 class="h-xl">About Me.</h1>
<div class="grow"></div>
<div class="me">{PHOTO}{IDENT}</div>
<div class="grow"></div>
{contact('<div style="display:flex;gap:6px">' + ''.join(f'<a class="btn ib" href="{h}" target="_blank" rel="noopener" aria-label="{n} (opens in a new tab)">{svg(I[k])}</a>' for k, h, n in [('linkedin', LINKEDIN, 'LinkedIn'), ('github', GITHUB, 'GitHub')]) + '</div>')}
</aside>
<section class="col-c">
<div class="prose">
<p class="h-lead" style="color:var(--fg)">I'm Vasu, a product designer based in Ahmedabad, India.</p>
<p class="h-lead" style="color:var(--fg)">I design fintech and enterprise products, from design systems to shipped UI, and now build that UI in code with AI agents.</p>
<p>Over 7 years I have designed the web app 10,000+ Angel One partner brokers use every day, the whole Ventura Securities product for 100,000+ active customers, and Ajmera's in-house AI-powered platform as its sole designer. <span class="fill">fill: one line on how you work with PMs and engineers</span></p>
<div class="ph" style="aspect-ratio:615/346;margin-top:40px"><span>Optional: 60-second video walkthrough, or a photo of you at work</span></div>
<div class="block"><h2 class="h-sec">What I do</h2>{svc}</div>
<div class="block"><h2 class="h-sec" style="margin-bottom:14px">Software Stack</h2><div class="tools-grid">{tools}</div></div>
<div class="block"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><h2 class="h-sec" style="margin:0">Experience</h2><a class="btn" href="{RESUME}" download>{svg(I['dl'])}Download CV</a></div>{exp}</div>
<div style="height:48px"></div>
</div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r">
<div><div class="lbl" style="margin-bottom:6px">Education</div>
<div class="row"><span class="mut">Gujarat Technological University</span><b>B.E. Computer Eng.</b></div>
<div class="row"><span class="mut">Coursera (Google)</span><b>UX Design Certificate</b></div></div>
<div class="grow"></div>
<div style="margin-top:32px"><div class="lbl" style="text-align:right;margin-bottom:8px">Awards and Recognition</div>{aw}</div>
</aside>
</main>
''' + PV + TAIL

# ---------------- CASE STUDIES ----------------
# Text link: the one quiet link style (after supabase.com's "Back" link). Used for Back, Previous and Next.
def tlink(label, href='index.html', icon=None, after=False, cls='', attrs='', sub=''):
    ic = svg(I[icon], 16).replace('stroke-width="1.5"', 'stroke-width="2"') if icon else ''
    body = f'{label}{ic}' if after else f'{ic}{label}'
    if sub:  # label row plus a muted line under it (Previous / Next)
        return f'<a class="tl-b{(" " + cls) if cls else ""}" href="{href}"{attrs}><span class="tl">{body}</span><small>{sub}</small></a>'
    return f'<a class="tl{(" " + cls) if cls else ""}" href="{href}"{attrs}>{body}</a>'

# Case studies, in the same order as the Home list. Previous / Next follow PROJECTS order and point at a
# project's case study when it has one, otherwise at Home. Add a case study by adding an entry here.
CASES = {
 'angel': dict(
    file='case-angel-one.html',
    title='Angel One NXT 2.0 · Vasu Gondaliya',
    desc='Case study: the web app Angel One partner brokers use to run their business.',
    h1='Angel One<br>NXT 2.0',
    short="The web app Angel One's partner brokers use to run their business.",
    meta=[('Year', 'year', '2022–23'), ('Client', 'client', 'Angel One (via Thence)'),
          ('Role', 'role', 'UI &amp; Webflow Designer · <span class="fill">team size</span>'), ('Service', 'service', 'Product Design, Web App')],
    lead='The web app 10,000+ Authorised Persons use to onboard clients, manage portfolios and track their business.',
    shots=[('mid', 'angel', 'Hero: NXT 2.0 dashboard (or a 60-second walkthrough video)'),
           ('tall', 'angel-s1', 'Client onboarding flow: 3 screens with a short label'),
           ('tall', 'angel-s2', 'Portfolio view: before and after'),
           ('tall', 'angel-s3', 'Business tracking: dashboard and components'),
           ('mid', 'angel-s4', 'Design system slice: type, colour, key components')],
    story=[('Challenge', 'ch', '<span class="fill">fill: what partner brokers struggled with before NXT 2.0, in 2–3 sentences</span>'),
           ('Solution', 'so', 'A new web app, designed from scratch, where Authorised Persons onboard clients, manage their portfolios and track their business in one place.'),
           ('Outcome', 'ou', "Live and in daily use by Angel One's 10,000+ partner brokers. <span class=\"fill\">fill: any adoption, speed or support numbers</span>"),
           ('My role', 'ro', '<span class="fill">fill: what you owned vs the team, and 3 key decisions</span>')],
 ),
}

def case_link(p):
    c = CASES.get(p['key'])
    return c['file'] if c else 'index.html'

def prev_next(key):
    order = [p for p in PROJECTS if not (p['href'] or '').startswith('http')]  # live sites open outside, not case studies
    i = next(n for n, p in enumerate(order) if p['key'] == key)
    prv = order[i - 1] if i > 0 else None
    nxt = order[i + 1] if i + 1 < len(order) else None
    l = tlink('Previous', case_link(prv), 'left', sub=prv['t']) if prv else '<span></span>'
    r = tlink('Next', case_link(nxt), 'right', after=True, cls='end', sub=nxt['t']) if nxt else ''
    return f'<nav class="pn" aria-label="More case studies">{l}{r}</nav>'

def case_page(key):
    c = CASES[key]
    meta = '\n'.join(f'<div><span class="mut">{k}</span><span>{v}</span></div>' for k, e, v in c['meta'])
    shots = '\n'.join(f'<div class="ph {sz}"><span>{t}</span></div>' for sz, im, t in c['shots'])
    story = ''.join(f'<h3 class="lbl">{h}</h3><p>{v}</p>\n' for h, e, v in c['story'])
    return head(c['title'], c['desc']) + '<body class="case">\n' + nav('') + f'''
<main class="layout">
<aside class="col-l case-l">
{tlink('Back', 'index.html', 'left', cls='back', attrs=' data-back')}
<h1 class="h-xl">{c['h1']}</h1>
<div class="grow"></div>
<div class="ph thumb"><span>Thumb</span></div>
<p class="short">{c['short']}</p>
<div class="grow"></div>
<div class="meta-list">
{meta}
</div>
</aside>
<section class="col-c">
<p class="h-lead" style="padding:var(--lead-top) 9px 0">{c['lead']}</p>
<div class="stack">
{shots}
</div>
<div style="height:48px"></div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r story">
{story}<div class="grow"></div>
{prev_next(key)}
</aside>
</main>
''' + TAIL


# ---------------- CONTACT ----------------
def field(name, label, kind='input', req=True, ph='', typ='text', auto=''):
    need = ' required' if req else ''
    if kind == 'ta':
        tag = f'<textarea class="inp ta" id="f-{name}" name="{name}" rows="6" placeholder="{ph}"{need}></textarea>'
    else:
        tag = f'<input class="inp" id="f-{name}" name="{name}" type="{typ}" placeholder="{ph}" autocomplete="{auto}"{need}>'
    hint = 'Required' if req else 'Optional'
    return f'<div class="fld"><label for="f-{name}">{label} <i>{hint}</i></label>{tag}<p class="err" id="e-{name}" aria-live="polite"></p></div>'

contact_pg = head('Contact · Vasu Gondaliya', 'Get in touch with Vasu Gondaliya, product designer.') + '<body class="contact-pg">\n' + nav('Contact') + f'''
<main class="layout">
<aside class="col-l" aria-hidden="true"></aside>
<section class="col-c">
<div class="ct-head"><h1 class="h-xl">Say hello!</h1>
<p class="ct-sub">Hiring for a product design role, or want to talk about a project? Send a note and I'll get back to you.</p></div>
<div class="ct-direct">
<div class="row"><span class="lbl">Email</span><a href="mailto:{EMAIL}">{EMAIL}</a><button class="btn" type="button" data-copy="{EMAIL}">{svg(I['copy'])}<span>Copy</span></button></div>
<div class="row"><span class="lbl">LinkedIn</span><a href="{LINKEDIN}" target="_blank" rel="noopener">linkedin.com/in/vasu97</a><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">{svg(I['linkedin'])}<span>Open</span></a></div>
</div>
<form class="form" data-form data-endpoint="{FORM_ENDPOINT}" data-to="{EMAIL}" novalidate>
{field('name', 'Name', ph='Your name', auto='name')}
{field('email', 'Email', ph='you@company.com', typ='email', auto='email')}
{field('phone', 'Phone', req=False, ph='+91 00000 00000', typ='tel', auto='tel')}
{field('message', 'Message', kind='ta', ph='Tell me about the role or project…')}
<input class="hp" type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="err form-err" aria-live="polite"></p>
<div class="send"><span class="note">Goes straight to my inbox.</span><button class="btn p md" type="submit">{svg(I['send'])}<span>Send message</span></button></div>
</form>
<div class="sent" hidden tabindex="-1">
<span class="ok-ic">{svg(I['check'], 18)}</span>
<h2 class="h-sec" data-sent-title>Thanks! Your message is on its way.</h2>
<p class="ct-sub" data-sent-text>I'll reply to <b data-sent-email></b>.</p>
<button class="btn sm" type="button" data-again>Send another message</button>
</div>
<div class="ct-spacer"></div>
</section>
<div class="col-f">{foot(marquee=False)}</div>
<aside class="col-r" aria-hidden="true"></aside>
</main>
''' + TAIL

pages = [('index.html', home), ('work.html', work), ('info.html', info), ('contact.html', contact_pg)] + [(c['file'], case_page(k)) for k, c in CASES.items()]
for fn, html in pages:
    open(os.path.join(OUT, fn), 'w', encoding='utf-8').write(html)
print(f'built {len(pages)} pages')
