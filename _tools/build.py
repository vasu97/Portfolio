"""Builds the portfolio pages. Edit content here, then run: python _tools/build.py
Lives in _tools/ so GitHub Pages (Jekyll) never publishes it; writes the pages to the repo root."""
import os, re, hashlib, json, subprocess, datetime
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root, whatever the cwd
VER = hashlib.sha1(b''.join(open(os.path.join(OUT, 'assets', f), 'rb').read() for f in ('styles.css', 'app.js'))).hexdigest()[:8]
# Christmas lights (assets/festive.js): loaded by app.js only in December, and only when the lights are on.
FVER = hashlib.sha1(open(os.path.join(OUT, 'assets', 'festive.js'), 'rb').read()).hexdigest()[:8]
# New Year fireworks (assets/newyear.js): loaded by app.js on Home, 1 to 7 January only.
NVER = hashlib.sha1(open(os.path.join(OUT, 'assets', 'newyear.js'), 'rb').read()).hexdigest()[:8]
# Page transitions (separate file). Cache-busted the same way once it exists; plain link until then.
_T = os.path.join(OUT, 'assets', 'transitions.css')
TRANS = '/assets/transitions.css' + (f'?v={hashlib.sha1(open(_T, "rb").read()).hexdigest()[:8]}' if os.path.exists(_T) else '')
# ============================================================================================================
# MAKE IT YOURS: the site-wide settings. Change these first, then the content lists further down
# (PROJECTS, SHOTS, SERV, TOOLS, EXP, AW, RECS, CASES) and the images in assets/.
# ============================================================================================================
SITE = 'https://vasu97.site'                     # your live address, no trailing slash (also put the bare domain in CNAME)
DOMAIN = SITE.split('://', 1)[1]
LINKEDIN = 'https://linkedin.com/in/vasu97'
GITHUB = 'https://github.com/vasu97'
REC_URL = 'https://www.linkedin.com/in/vasu97/details/recommendations/'   # where "Kind words" links to
RESUME = '/assets/Vasu-Gondaliya-Resume.pdf'      # your resume PDF in assets/
SHOT_MAX = 720   # widest a case-study screenshot gets, in px; must match --shot-max in assets/styles.css
OG_IMAGE = '/assets/og-cover.png'                 # the picture shown when a page is shared (1200x630)
# Visitor analytics: Microsoft Clarity (clarity.microsoft.com, free): visits, time on page, scroll depth, heatmaps,
# recordings. Paste the project ID from Clarity > Settings > Overview. '' = no tracking at all.
# It loads after the page has finished and gone idle, so it never slows the first view (PageSpeed).
CLARITY_ID = 'zx41qesg3m'
# Product analytics: PostHog (posthog.com, free tier): page views, clicks, funnels, where visitors go next.
# Paste the Project token (starts with phc_, public by design) from PostHog > Project settings. '' = PostHog off.
# POSTHOG_HOST: 'https://us.i.posthog.com' for a US Cloud project, 'https://eu.i.posthog.com' for EU Cloud.
# Like Clarity, it starts only after the page has loaded and the browser is idle.
POSTHOG_KEY = 'phc_nyWy3wFP8PaeGh2W85PpRBG3jhC7jrUJUaz52FzGjED4'
POSTHOG_HOST = 'https://us.i.posthog.com'
# Who you are, for search engines (schema.org structured data in every page head). Facts only: they show in results.
PERSON = dict(name='Vasu Gondaliya', job='Product Designer', photo='/assets/vasu-photo.jpg', city='Ahmedabad', country='IN',
              skills=['Product Design', 'Design Systems', 'UX Design', 'UI Design', 'User Research', 'Prototyping', 'Figma', 'Design in Code with AI'])

# Contact form delivery: Web3Forms (web3forms.com) emails every message to the address the key was made for.
# The access key is public by design (it only lets people send you messages), so it can live in the site.
# Cloning this repo? Replace it with your own free key, or set it to '' and the form opens the visitor's mail app instead.
WEB3FORMS_KEY = 'eb40252a-b483-4c8a-99f1-cb79a5887897'
FORM_ENDPOINT = 'https://api.web3forms.com/submit' if WEB3FORMS_KEY else ''

# Your contact email is read from the environment variable VG_EMAIL, so it never has to be written in this file.
# Set it once:  Windows (PowerShell): setx VG_EMAIL "you@example.com"    macOS / Linux: export VG_EMAIL="you@example.com"
def _email():
    v = os.environ.get('VG_EMAIL')
    if not v and os.name == 'nt':   # setx writes it for new windows; read it directly so an already-open shell works too
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as k:
                v = winreg.QueryValueEx(k, 'VG_EMAIL')[0]
        except OSError:
            v = None
    if not v:
        raise SystemExit('Set your contact email first. Windows: setx VG_EMAIL "you@example.com" (open a new window)'
                         '  macOS/Linux: export VG_EMAIL="you@example.com"   Then run the build again.')
    return v
EMAIL = _email()
# ============================================================================================================
# Clean, root-absolute URLs for every page (GitHub Pages serves /about from about.html; serve.py does the same).
URL = dict(home='/', about='/about', work='/work', blog='/blog/', contact='/contact')

def webp_size(path):   # width and height from a .webp header (lossy, lossless or extended), no image library needed
    d = open(path, 'rb').read(30)
    if d[12:16] == b'VP8X': return 1 + int.from_bytes(d[24:27], 'little'), 1 + int.from_bytes(d[27:30], 'little')
    if d[12:16] == b'VP8L':
        n = int.from_bytes(d[21:25], 'little'); return 1 + (n & 0x3FFF), 1 + ((n >> 14) & 0x3FFF)
    return int.from_bytes(d[26:28], 'little') & 0x3FFF, int.from_bytes(d[28:30], 'little') & 0x3FFF


# Responsive images: _tools/resize_images.py writes NAME-720.webp (phones), NAME-1080.webp (large phones, small
# laptops) and NAME-1600.webp (desktop)
# next to each large screenshot. The viewer always opens the original, so zoom stays sharp.
def _variant(src, w):
    src = src.split('?')[0]   # covers carry a ?v= cache key; the copies are new files and need none
    if not src.endswith('.webp'): return None
    v = src[:-5] + f'-{w}.webp'
    return v if os.path.exists(os.path.join(OUT, v.lstrip('/'))) else None

# Screenshot and cover images are real <img>s, the way large sites do it: the browser picks the copy for the screen
# (srcset + sizes), loads it as it nears the screen (loading=lazy) and decodes it off the main thread (decoding=async).
# The first big image of a page loads straight away instead (eager=True) and is preloaded in <head> (preload_pic).
SZ_COL = '(max-width:767px) calc(100vw - 26px), 45vw'    # fills the centre column (phones: the screen less its margins)
SZ_HALF = '(max-width:767px) calc(50vw - 17px), 23vw'   # half the centre column (Work: square and portrait shots pair up)

def pic(src, alt, sizes=SZ_COL, eager=False):
    w, h = webp_size(os.path.join(OUT, src.split('?')[0].lstrip('/')))
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return f'<img class="ph-img" src="{src}"{srcset(src)} sizes="{sizes}" alt="{alt}" width="{w}" height="{h}"{load} decoding="async">'

def preload_pic(src, sizes=SZ_COL):   # starts the first big image early: the same copy its <img> will pick
    ss = srcset(src).replace(' srcset=', ' imagesrcset=')
    return f'<link rel="preload" as="image" href="{src}"{ss} imagesizes="{sizes}" fetchpriority="high">\n'

def srcset(src):   # srcset attribute for an <img>; empty when the image has no smaller copies
    vs = [(v, w) for w in (720, 1080, 1600) if (v := _variant(src, w))]
    if not vs: return ''
    full = webp_size(os.path.join(OUT, src.split('?')[0].lstrip('/')))[0]
    return ' srcset="' + ', '.join(f'{v} {w}w' for v, w in vs) + f', {src} {full}w"'

def svg(p, s=14):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
# Brand marks from Simple Icons (CC0, simpleicons.org): the real logos, drawn in the text colour.
BRAND = {
 'figma': 'M15.852 8.981h-4.588V0h4.588c2.476 0 4.49 2.014 4.49 4.49s-2.014 4.491-4.49 4.491zM12.735 7.51h3.117c1.665 0 3.019-1.355 3.019-3.019s-1.355-3.019-3.019-3.019h-3.117V7.51zm0 1.471H8.148c-2.476 0-4.49-2.014-4.49-4.49S5.672 0 8.148 0h4.588v8.981zm-4.587-7.51c-1.665 0-3.019 1.355-3.019 3.019s1.354 3.02 3.019 3.02h3.117V1.471H8.148zm4.587 15.019H8.148c-2.476 0-4.49-2.014-4.49-4.49s2.014-4.49 4.49-4.49h4.588v8.98zM8.148 8.981c-1.665 0-3.019 1.355-3.019 3.019s1.355 3.019 3.019 3.019h3.117V8.981H8.148zM8.172 24c-2.489 0-4.515-2.014-4.515-4.49s2.014-4.49 4.49-4.49h4.588v4.441c0 2.503-2.047 4.539-4.563 4.539zm-.024-7.51a3.023 3.023 0 0 0-3.019 3.019c0 1.665 1.365 3.019 3.044 3.019 1.705 0 3.093-1.376 3.093-3.068v-2.97H8.148zm7.704 0h-.098c-2.476 0-4.49-2.014-4.49-4.49s2.014-4.49 4.49-4.49h.098c2.476 0 4.49 2.014 4.49 4.49s-2.014 4.49-4.49 4.49zm-.097-7.509c-1.665 0-3.019 1.355-3.019 3.019s1.355 3.019 3.019 3.019h.098c1.665 0 3.019-1.355 3.019-3.019s-1.355-3.019-3.019-3.019h-.098z',
 'claude': 'm4.7144 15.9555 4.7174-2.6471.079-.2307-.079-.1275h-.2307l-.7893-.0486-2.6956-.0729-2.3375-.0971-2.2646-.1214-.5707-.1215-.5343-.7042.0546-.3522.4797-.3218.686.0608 1.5179.1032 2.2767.1578 1.6514.0972 2.4468.255h.3886l.0546-.1579-.1336-.0971-.1032-.0972L6.973 9.8356l-2.55-1.6879-1.3356-.9714-.7225-.4918-.3643-.4614-.1578-1.0078.6557-.7225.8803.0607.2246.0607.8925.686 1.9064 1.4754 2.4893 1.8336.3643.3035.1457-.1032.0182-.0728-.164-.2733-1.3539-2.4467-1.445-2.4893-.6435-1.032-.17-.6194c-.0607-.255-.1032-.4674-.1032-.7285L6.287.1335 6.6997 0l.9957.1336.419.3642.6192 1.4147 1.0018 2.2282 1.5543 3.0296.4553.8985.2429.8318.091.255h.1579v-.1457l.1275-1.706.2368-2.0947.2307-2.6957.0789-.7589.3764-.9107.7468-.4918.5828.2793.4797.686-.0668.4433-.2853 1.8517-.5586 2.9021-.3643 1.9429h.2125l.2429-.2429.9835-1.3053 1.6514-2.0643.7286-.8196.85-.9046.5464-.4311h1.0321l.759 1.1293-.34 1.1657-1.0625 1.3478-.8804 1.1414-1.2628 1.7-.7893 1.36.0729.1093.1882-.0183 2.8535-.607 1.5421-.2794 1.8396-.3157.8318.3886.091.3946-.3278.8075-1.967.4857-2.3072.4614-3.4364.8136-.0425.0304.0486.0607 1.5482.1457.6618.0364h1.621l3.0175.2247.7892.522.4736.6376-.079.4857-1.2142.6193-1.6393-.3886-3.825-.9107-1.3113-.3279h-.1822v.1093l1.0929 1.0686 2.0035 1.8092 2.5075 2.3314.1275.5768-.3218.4554-.34-.0486-2.2039-1.6575-.85-.7468-1.9246-1.621h-.1275v.17l.4432.6496 2.3436 3.5214.1214 1.0807-.17.3521-.6071.2125-.6679-.1214-1.3721-1.9246L14.38 17.959l-1.1414-1.9428-.1397.079-.674 7.2552-.3156.3703-.7286.2793-.6071-.4614-.3218-.7468.3218-1.4753.3886-1.9246.3157-1.53.2853-1.9004.17-.6314-.0121-.0425-.1397.0182-1.4328 1.9672-2.1796 2.9446-1.7243 1.8456-.4128.164-.7164-.3704.0667-.6618.4008-.5889 2.386-3.0357 1.4389-1.882.929-1.0868-.0062-.1579h-.0546l-6.3385 4.1164-1.1293.1457-.4857-.4554.0608-.7467.2307-.2429 1.9064-1.3114Z',
 'webflow': 'm24 4.515-7.658 14.97H9.149l3.205-6.204h-.144C9.566 16.713 5.621 18.973 0 19.485v-6.118s3.596-.213 5.71-2.435H0V4.515h6.417v5.278l.144-.001 2.622-5.277h4.854v5.244h.144l2.72-5.244H24Z',
 'framer': 'M4 0h16v8h-8zM4 8h8l8 8H4zM4 16h8v8z',
 'jira': 'M11.571 11.513H0a5.218 5.218 0 0 0 5.232 5.215h2.13v2.057A5.215 5.215 0 0 0 12.575 24V12.518a1.005 1.005 0 0 0-1.005-1.005zm5.723-5.756H5.736a5.215 5.215 0 0 0 5.215 5.214h2.129v2.058a5.218 5.218 0 0 0 5.215 5.214V6.758a1.001 1.001 0 0 0-1.001-1.001zM23.013 0H11.455a5.215 5.215 0 0 0 5.215 5.215h2.129v2.057A5.215 5.215 0 0 0 24 12.483V1.005A1.001 1.001 0 0 0 23.013 0Z',
 'adobeillustrator': 'M10.53 10.73c-.1-.31-.19-.61-.29-.92-.1-.31-.19-.6-.27-.89-.08-.28-.15-.54-.22-.78h-.02c-.09.43-.2.86-.34 1.29-.15.48-.3.98-.46 1.48-.14.51-.29.98-.44 1.4h2.54c-.06-.211-.14-.46-.23-.721-.09-.269-.18-.559-.27-.859zM19.75.3H4.25C1.9.3 0 2.2 0 4.55v14.9c0 2.35 1.9 4.25 4.25 4.25h15.5c2.35 0 4.25-1.9 4.25-4.25V4.55C24 2.2 22.1.3 19.75.3zM14.7 16.83h-2.091c-.069.01-.139-.04-.159-.11l-.82-2.38H7.91l-.76 2.35c-.02.09-.1.15-.19.141H5.08c-.11 0-.14-.061-.11-.18L8.19 7.38c.03-.1.06-.21.1-.33.04-.21.06-.43.06-.65-.01-.05.03-.1.08-.11h2.59c.08 0 .12.03.13.08l3.65 10.3c.03.109 0 .16-.1.16zm3.4-.15c0 .11-.039.16-.129.16H16.01c-.1 0-.15-.061-.15-.16v-7.7c0-.1.041-.14.131-.14h1.98c.09 0 .129.05.129.14v7.7zm-.209-9.03c-.231.24-.571.37-.911.35-.33.01-.65-.12-.891-.35-.23-.25-.35-.58-.34-.92-.01-.34.12-.66.359-.89.242-.23.562-.35.892-.35.391 0 .689.12.91.35.22.24.34.56.33.89.01.34-.11.67-.349.92z',
 'adobeaftereffects': 'M8.54 10.73c-.1-.31-.19-.61-.29-.92s-.19-.6-.27-.89c-.08-.28-.15-.54-.22-.78h-.02c-.09.43-.2.86-.34 1.29-.15.48-.3.98-.46 1.48-.13.51-.29.98-.44 1.4h2.54c-.06-.21-.14-.46-.23-.72-.09-.27-.18-.56-.27-.86zm8.58-.29c-.55-.03-1.07.26-1.33.76-.12.23-.19.47-.22.72h2.109c.26 0 .45 0 .57-.01.08-.01.16-.03.23-.08v-.1c0-.13-.021-.25-.061-.37-.178-.56-.708-.94-1.298-.92zM19.75.3H4.25C1.9.3 0 2.2 0 4.55v14.9c0 2.35 1.9 4.25 4.25 4.25h15.5c2.35 0 4.25-1.9 4.25-4.25V4.55C24 2.2 22.1.3 19.75.3zm-7.04 16.511h-2.09c-.07.01-.14-.041-.16-.11l-.82-2.4H5.92l-.76 2.36c-.02.09-.1.15-.19.14H3.09c-.11 0-.14-.06-.11-.18L6.2 7.39c.03-.1.06-.19.1-.31.04-.21.06-.43.06-.65-.01-.05.03-.1.08-.11h2.59c.07 0 .12.03.13.08l3.65 10.25c.03.11.001.161-.1.161zm7.851-3.991c-.021.189-.031.33-.041.42-.01.07-.069.13-.14.13-.06 0-.17.01-.33.021-.159.02-.35.029-.579.029-.23 0-.471-.04-.73-.04h-3.17c.039.31.14.62.31.89.181.271.431.48.729.601.4.17.841.26 1.281.25.35-.011.699-.04 1.039-.11.311-.039.61-.119.891-.23.05-.039.08-.02.08.08v1.531c0 .039-.01.08-.021.119-.021.03-.04.051-.069.07-.32.14-.65.24-1 .3-.471.09-.94.13-1.42.12-.761 0-1.4-.12-1.92-.35-.49-.211-.921-.541-1.261-.95-.319-.39-.55-.83-.69-1.31-.14-.471-.209-.961-.209-1.461 0-.539.08-1.07.25-1.59.16-.5.41-.96.75-1.37.33-.4.739-.72 1.209-.95.471-.23 1.03-.31 1.67-.31.531-.01 1.06.09 1.55.31.41.18.77.45 1.05.8.26.34.47.72.601 1.14.129.4.189.81.189 1.22 0 .24-.01.45-.019.64z',
 'linkedin': 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z',
 'github': 'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12',
}
def brand(k, s=14):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{BRAND[k]}"/></svg>'
I = {
 'tree': '<path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7z"/><path d="M12 22v-3"/>',
 'arrow-left': '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
 'arrow-up-right': '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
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

# Keeps your own visits out of the numbers. No tracking on localhost / file:// (the dev preview), or on any device
# where you once opened the site with ?notrack=1 (remembered in that browser; ?notrack=0 turns tracking back on).
NO_TRACK = ('<script>(function(){var on=false,t="";try{var s=localStorage,q=location.search;'
            'if(/[?&]notrack=1\\b/.test(q)){s.setItem("vg-notrack","1");t="Tracking off on this device"}'
            'if(/[?&]notrack=0\\b/.test(q)){s.removeItem("vg-notrack");t="Tracking back on for this device"}'
            'on=s.getItem("vg-notrack")=="1";'
            'if(t){history.replaceState(null,"",location.pathname+location.hash);addEventListener("DOMContentLoaded",function(){'
            'var d=document.createElement("div");d.textContent=t;d.setAttribute("role","status");'
            'd.style.cssText="position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:9999;padding:10px 16px;border-radius:8px;background:#111;color:#fff;font:14px/1.4 system-ui,sans-serif";'
            'document.body.appendChild(d);setTimeout(function(){d.remove()},3000)})}}catch(e){}'
            'window.vgNoTrack=on||location.protocol=="file:"||/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$|\\.localhost$/.test(location.hostname)})();</script>\n')

def analytics():
    return (NO_TRACK + clarity() + posthog()) if (CLARITY_ID or POSTHOG_KEY) else ''

def clarity():   # the Clarity tag, started once the page is loaded and the browser is idle
    if not CLARITY_ID:
        return ''
    return ('<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};'
            'function go(){if(window.vgNoTrack)return;t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)}'
            'addEventListener("load",function(){(window.requestIdleCallback||setTimeout)(go,{timeout:3000})})'
            f'}})(window,document,"clarity","script","{CLARITY_ID}");</script>\n')

# PostHog's official loader (posthog.com/docs/libraries/js), unchanged; only the init call waits for an idle browser
PH_STUB = ('!function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],Object.defineProperty(u,"toString",{configurable:!0,enumerable:!0,writable:!0,value:function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e}}),Object.defineProperty(u.people,"toString",{configurable:!0,enumerable:!0,writable:!0,value:function(){return u.toString(1)+".people (stub)"}}),'
           'o="init capture register register_once register_for_session unregister unregister_for_session getFeatureFlag getFeatureFlagResult isFeatureEnabled reloadFeatureFlags updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures on onFeatureFlags onSessionId getSurveys getActiveMatchingSurveys renderSurvey canRenderSurvey getNextSurveyStep identify setPersonProperties group resetGroups setPersonPropertiesForFlags resetPersonPropertiesForFlags setGroupPropertiesForFlags resetGroupPropertiesForFlags reset get_distinct_id getGroups get_session_id get_session_replay_url alias set_config startSessionRecording stopSessionRecording sessionRecordingStarted captureException loadToolbar get_property getSessionProperty createPersonProfile opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing clear_opt_in_out_capturing debug".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);')
def posthog():
    if not POSTHOG_KEY:
        return ''
    init = f"posthog.init('{POSTHOG_KEY}',{{api_host:'{POSTHOG_HOST}',defaults:'2026-08-30',person_profiles:'identified_only'}})"
    return ('<script>' + PH_STUB + 'addEventListener("load",function(){(window.requestIdleCallback||setTimeout)(function(){'
            + 'if(window.vgNoTrack)return;' + init + '},{timeout:3000})});</script>\n')

# Structured data (JSON-LD): who the site is about, what each page is, and where it sits. One graph per page;
# the Person and the WebSite carry fixed @ids so every page points at the same two things.
def schema(title, desc, path):
    pid, wid, url = f'{SITE}/#person', f'{SITE}/#website', f'{SITE}{path}'
    person = {'@type': 'Person', '@id': pid, 'name': PERSON['name'], 'jobTitle': PERSON['job'], 'url': f'{SITE}/',
              'image': SITE + PERSON['photo'], 'sameAs': [LINKEDIN, GITHUB], 'knowsAbout': PERSON['skills'],
              'address': {'@type': 'PostalAddress', 'addressLocality': PERSON['city'], 'addressCountry': PERSON['country']}}
    site = {'@type': 'WebSite', '@id': wid, 'url': f'{SITE}/', 'name': PERSON['name'], 'inLanguage': 'en', 'publisher': {'@id': pid}}
    def crumbs(*items):   # (name, path) pairs after Home
        return {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + p} for i, (n, p) in enumerate((('Home', '/'),) + items)]}
    page = {'@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en', 'isPartOf': {'@id': wid},
            'primaryImageOfPage': {'@type': 'ImageObject', 'url': SITE + OG_IMAGE}}
    case = next((c for c in CASES.values() if c['url'] == path), None) if 'CASES' in globals() else None
    if path == '/':
        graph = [site, person, dict(page, **{'@type': 'WebPage', 'about': {'@id': pid}})]
    elif path == URL['about']:
        graph = [site, person, dict(page, **{'@type': 'ProfilePage', 'mainEntity': {'@id': pid}, 'breadcrumb': {'@id': url + '#breadcrumb'}}), crumbs(('About', path))]
    elif case:
        name = re.sub(r'<br\s*/?>', ' ', case['h1'])
        year = next((v for k, e, v in case['meta'] if k == 'Year'), None)
        work = {'@type': 'CreativeWork', '@id': url + '#work', 'name': f'{name} case study', 'headline': f'{name} case study',
                'description': desc, 'url': url, 'inLanguage': 'en', 'author': {'@id': pid}, 'creator': {'@id': pid},
                'image': SITE + OG_IMAGE, 'isPartOf': {'@id': wid}, 'genre': 'Product design case study'}
        if year and year.isdigit():
            work['dateCreated'] = year
        graph = [site, dict(page, **{'@type': 'WebPage', 'mainEntity': {'@id': url + '#work'}, 'breadcrumb': {'@id': url + '#breadcrumb'}}),
                 work, crumbs((name, path))]
    elif 'POSTS' in globals() and any(p['url'] == path for p in POSTS):
        p = next(p for p in POSTS if p['url'] == path)
        art = {'@type': 'BlogPosting', '@id': url + '#post', 'headline': p['title'], 'description': desc, 'url': url, 'inLanguage': 'en',
               'datePublished': p['date'], 'author': {'@id': pid}, 'publisher': {'@id': pid}, 'image': SITE + p['cover'][0],
               'isPartOf': {'@id': wid}, 'mainEntityOfPage': {'@id': url + '#webpage'}}
        graph = [site, person, dict(page, **{'@type': 'WebPage', 'breadcrumb': {'@id': url + '#breadcrumb'}}), art, crumbs(('Blog', URL['blog']), (p['title'], path))]
    else:
        kind = {URL['work']: ('CollectionPage', 'Work'), URL['blog']: ('CollectionPage', 'Blog'), URL['contact']: ('ContactPage', 'Contact')}.get(path, ('WebPage', title))
        graph = [site, dict(page, **{'@type': kind[0], 'about': {'@id': pid}, 'breadcrumb': {'@id': url + '#breadcrumb'}}), crumbs((kind[1], path))]
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'

def head(title, desc, path, index=True, lcp=None):   # lcp: (src, sizes) of the page's first big image, preloaded   # index=False: a page search engines should skip (the 404)
    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<style>@view-transition{{navigation:auto}}@media (prefers-reduced-motion:reduce){{@view-transition{{navigation:none}}}}</style>
<script>/* Landing intro: any load that is not a page change on this site (first visit, reload, typed or shared link)
   plays the page-change column cascade (transitions.css, html.vt-land). Decided in pagereveal, just before the
   first frame, so it never runs out before a slow page appears; page changes have a view transition and skip it. */
(function(){{var d=document.documentElement;if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
function end(){{d.classList.remove('vt-land')}}
function go(){{d.classList.add('vt-land');setTimeout(end,1500)}}
if('onpagereveal' in window)addEventListener('pagereveal',function(e){{if(!e.viewTransition)go()}});else go();
addEventListener('animationend',function(e){{if(e.animationName==='vt-col-in-t'&&e.target.matches('.col-r,main.layout'))end()}})}})();
/* Page change: the leaving page's columns take their own names (transitions.css, html.vt-out) just before they are
   captured, so each fades out where it was on screen instead of being pinned to the new page's column (a scrolled
   page would otherwise flash its top). Cleared again if this page comes back from the back/forward cache. */
addEventListener('pageswap',function(e){{if(e.viewTransition)document.documentElement.classList.add('vt-out')}});
addEventListener('pageshow',function(){{document.documentElement.classList.remove('vt-out')}});</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="{'article' if path.startswith(('/projects/', '/blog/')) else 'website'}">
<meta property="og:site_name" content="Vasu Gondaliya">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{f'<meta property="og:url" content="{SITE}{path}">' if index else ''}
<meta property="og:image" content="{SITE}{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Vasu Gondaliya, Product Designer. {DOMAIN}">
<meta name="twitter:card" content="summary_large_image">
<script>try{{var t=localStorage.getItem('vg-theme')||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/manrope.woff2" as="font" type="font/woff2" crossorigin>
{f'<link rel="canonical" href="{SITE}{path}">' if index else '<meta name="robots" content="noindex">'}
<link rel="stylesheet" href="/assets/vendor/lenis.css">
<link rel="stylesheet" href="/assets/styles.css?v={VER}">
<link rel="stylesheet" href="{TRANS}">
{preload_pic(*lcp) if lcp else ""}<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg?v=3">
<link rel="icon" type="image/png" href="/assets/favicon.png?v=3">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=3">
{schema(title, desc, path) if index else ''}{analytics()}</head>
'''

# Christmas button: the site's own icon button (btn ib t) with a ring of 16 pin lights on its edge, inside its 26px box.
# Hidden by default; app.js shows it in December and turns the lights on and off (assets/festive.js).
def _ring():
    import math
    x0, y0, x1, y1, r, n = 1, 1, 25, 25, 5, 16
    w, h, arc = x1 - x0 - 2 * r, y1 - y0 - 2 * r, math.pi * r / 2
    segs = [(w, lambda u: (x0 + r + u, y0)), (arc, lambda u: (x1 - r + r * math.sin(u / r), y0 + r - r * math.cos(u / r))),
            (h, lambda u: (x1, y0 + r + u)), (arc, lambda u: (x1 - r + r * math.cos(u / r), y1 - r + r * math.sin(u / r))),
            (w, lambda u: (x1 - r - u, y1)), (arc, lambda u: (x0 + r - r * math.sin(u / r), y1 - r + r * math.cos(u / r))),
            (h, lambda u: (x0, y1 - r - u)), (arc, lambda u: (x0 + r - r * math.cos(u / r), y0 + r - r * math.sin(u / r)))]
    per = sum(a for a, _ in segs); dots = ''
    for k in range(n):
        s_ = (k + .5) / n * per
        for ln, f in segs:
            if s_ <= ln: x, y = f(s_); break
            s_ -= ln
        dots += f'<circle class="fl l{k % 4}" cx="{x:.1f}" cy="{y:.1f}" r=".7" style="--d:{k * .025:.3f}s"/>'
    return (f'<svg class="fring" width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><rect class="fw" x="1" y="1" width="24" height="24" rx="5"/>{dots}</svg>')
# Santa hat on the u of "I'm Vasu." (Home). Hidden until html.fest-on; part of the page so it moves with the text.
HAT = '<svg class="xhat" viewBox="0 0 30 24" aria-hidden="true"><defs><filter id="xfur" x="-25%" y="-40%" width="150%" height="180%"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="1.5" xChannelSelector="R" yChannelSelector="G"/></filter><filter id="xvel" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="2.4" numOctaves="2" seed="3" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.32 0" result="d"/><feComposite in="d" in2="SourceGraphic" operator="in" result="dm"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="dm"/></feMerge></filter><linearGradient id="xbd" x1="0" y1="0" x2="1" y2=".35"><stop offset="0" stop-color="#7d0d12"/><stop offset=".45" stop-color="#d3262d"/><stop offset="1" stop-color="#9b1219"/></linearGradient><linearGradient id="xfg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#f3f0ea"/><stop offset="1" stop-color="#dcd6cc"/></linearGradient><radialGradient id="xpg" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#f1ede6"/><stop offset="1" stop-color="#dcd6cc"/></radialGradient></defs><g filter="url(#xvel)"><path d="M4 18 C 6 8, 15 1, 25 4 C 22 7, 21 10, 23 16 Z" fill="url(#xbd)"/><path d="M21.5 5.5 C 19.5 8, 19.2 11.5, 20.6 16" stroke="#000" stroke-opacity=".28" stroke-width="1.6" fill="none" stroke-linecap="round"/><path d="M7 15 C 8.5 9.5, 12.5 5.2, 18 4.2" stroke="#fff" stroke-opacity=".22" stroke-width="1.4" fill="none" stroke-linecap="round"/></g><rect x="2.6" y="17.0" width="23.5" height="6.6" rx="3.3" fill="#000" opacity=".28" filter="url(#xfur)"/><rect x="2" y="15.6" width="23.5" height="6.6" rx="3.3" fill="url(#xfg)" filter="url(#xfur)"/><rect x="4" y="16.5" width="18.5" height="1.3" rx=".65" fill="#fff" opacity=".7" filter="url(#xfur)"/><circle cx="25.7" cy="4.7" r="3.1" fill="#000" opacity=".25" filter="url(#xfur)"/><circle cx="25.3" cy="4" r="3.1" fill="url(#xpg)" filter="url(#xfur)"/></svg>'
# ---------- Christmas decoration: the ONE switch ----------
# True: the lights button in the header, the Santa hat on Home, lights (Home) and snow (all pages).
# False: none of it is on the pages; the code stays here and in assets/festive.js for next year.
# Even when True it only shows in December (assets/app.js checks the month), so it can never show in July.
# The same switch covers the New Year fireworks on Home, 1 to 7 January (assets/newyear.js).
FESTIVE = True
FEST_BTN = f'<button class="btn ib t fest" data-festive hidden aria-label="Christmas lights" aria-pressed="false">{_ring()}{svg(I["tree"])}</button>' if FESTIVE else ''

# Let's Talk goes to the Contact page; one component for the nav and the mobile menu.
def lets_talk(size):
    return f'<a class="btn {size}" href="{URL["contact"]}">{svg(I["msg"])}Let\'s Talk</a>'

def nav(cur):
    items = [('Home', URL['home']), ('About', URL['about']), ('Work', URL['work']), ('Blog', URL['blog']), ('Contact', URL['contact'])]
    links = '<span class="sep" aria-hidden="true">/</span>'.join(f'<a href="{h}"{" aria-current=page" if n == cur else ""}>{n}</a>' for n, h in items)
    sheet = ''.join(f'<a href="{h}">{n}</a>' for n, h in items)
    return f'''<header class="nav">
<a class="logo" href="{URL['home']}"><img class="mark" src="/assets/vasu-face-48.jpg" width="24" height="24" alt="">Vasu Gondaliya.</a>
<nav class="links" aria-label="Main">{links}</nav>
<div class="nav-r"><span id="clock"></span><div class="tools">
{FEST_BTN}
<button class="btn ib t" data-theme-toggle aria-label="Switch light or dark theme"><span class="ico-sun">{svg(I['sun'])}</span><span class="ico-moon">{svg(I['moon'])}</span></button>
{lets_talk('lt')}
<a class="btn p lt" href="{RESUME}" download>{svg(I['dl'])}Resume</a>
<button class="btn ib menu-btn" aria-label="Menu" aria-expanded="false">{svg(I['menu'])}</button>
</div></div>
</header>
<div class="sheet" data-lenis-prevent>{sheet}<div class="sheet-cta">{lets_talk('sm')}<a class="btn p sm" href="{RESUME}" download>{svg(I['dl'])}Resume</a></div></div>
'''

def foot(marquee=True):
    unit = "<span>Say Hello<i></i></span>"
    return f'''<footer class="foot{"" if marquee else " no-marq"}">{f'<a href="{URL["contact"]}" aria-label="Contact Vasu"><div class="marq" aria-hidden="true">{unit * 8}</div></a>' if marquee else ""}
<div class="fl"><span>Crafted by <b>Vasu</b> using <b>Claude Code</b>, <span style="white-space:nowrap">pixel by pixel</span></span><span>Thanks for visiting · Happy <b data-day>Friday</b>!</span></div></footer>'''


LOGOS = [('NutriHQ','nutrihq.svg',23,''),('Angel One','angelone.svg',23,''),('Ventura Securities','ventura-mono.svg',18,''),('entomo','entomo.svg',23,''),('Tandem Diabetes Care','tandem.svg',24,''),('Asepsis','asepsis.svg',24,''),('Avataar','avataar.png',23,''),('Ajmera Infotech','ajmera.svg',25,''),
         ('Thence Digital','thence.svg',27,''),('OneClick IT Consultancy','oneclick-white.svg',26,''),('iTechNotion','itechnotion.svg',23,'')]

def _logo_wh(f, h):   # width and height attributes for a logo shown h px tall: keeps its shape, reserves its space before it loads
    path = os.path.join(OUT, 'assets', 'logos', f)
    if f.endswith('.svg'):
        t = open(path, encoding='utf-8').read(2000)
        vb = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', t)
        if vb: w0, h0 = float(vb.group(1)), float(vb.group(2))
        else: w0, h0 = (float(re.search(fr'\b{k}="([\d.]+)', t).group(1)) for k in ('width', 'height'))
    else:
        from PIL import Image
        w0, h0 = Image.open(path).size
    return round(w0 * h / h0), h

def logos():
    def row(hidden):
        alt = (lambda n: '') if hidden else (lambda n: n)
        return ''.join(f'<li><img class="lg{" keep" if k else ""}" src="/assets/logos/{f}" width="{_logo_wh(f, h)[0]}" height="{h}" alt="{alt(n)}" style="--h:{h}px" decoding="async"></li>' for n,f,h,k in LOGOS)
    return (f'<section class="logos" aria-label="Companies I have worked with"><div class="mq">'
            f'<ul class="mq-t" role="list">{row(False)}</ul><ul class="mq-t" aria-hidden="true">{row(True)}</ul></div></section>')

# One component for the LinkedIn/GitHub buttons on every page: change it here and all pages follow.
SOCIALS = [('linkedin', LINKEDIN, 'LinkedIn'), ('github', GITHUB, 'GitHub')]
def socials(row=False):
    btns = '\n'.join(f'<a class="btn ib" href="{h}" target="_blank" rel="noopener" aria-label="{n} (opens in a new tab)">{brand(k)}</a>' for k, h, n in SOCIALS)
    return f'<div class="soc{" soc-h" if row else ""}">\n{btns}</div>'


def contact(extra=''):
    return f'''<div class="contact"><div><a class="em" href="mailto:{EMAIL}"><span>{EMAIL.split('@')[0]}@<wbr><span class="nw">{EMAIL.split('@')[1]}<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I['arrow-up-right']}</svg></span></span></a></div>{extra}</div>'''

PROJECTS = [
 dict(key='nutrihq', t='NutriHQ', d='A free diet-planning web app for dietitians and coaches, designed and built end to end with AI agents.', y='2026', ph='Screenshot: NutriHQ meal plan builder', img='/assets/shots/nutrihq/home-card.webp', alt='NutriHQ client app on a phone in front of the coach dashboard', href='/projects/nutrihq',
      chips=['<span class="badge g">Live · nutrihq.app</span>', '<span class="badge">Designer &amp; developer</span>']),
 dict(key='angel', t='Angel One NXT 2.0', d="The web app used by Angel One's network of 21,000+ partner brokers to track their clients and their business.", y='2022–23', ph='Screenshot: NXT 2.0 dashboard', img='/assets/shots/angel/home-card.webp', alt='NXT 2.0 dashboard on desktop next to the same app on a phone', href='/projects/angel-one',
      chips=['<span class="badge g">Live</span>', '<span class="badge">21,000+ partner brokers</span>']),
 dict(key='ventura', t='Ventura Securities', d='A website, trading web app and mobile app, with one design system behind all three.', y='2022–23', ph='Screenshot: trading web app + phone mockup', img='/assets/shots/ventura/home-card.webp?v=2', alt='Ventura stock page for Reliance on a phone next to the same page in the web app', href='https://venturasecurities.com',
      chips=['<span class="badge g">Live</span>', '<span class="badge">100,000+ active customers</span>', '<span class="badge">4.4 on Google Play</span>']),
 dict(key='asepsis', t='Asepsis Cleaning Excellence', d='The tablet app on every cleaning trolley and the dashboard supervisors use to see each room&#39;s clean live, in Australian aged care homes.', y='2020', ph='Screenshot: supervisor site snapshot + cleaner tablet', img='/assets/shots/asepsis/home-card.webp?v=2', alt='Asepsis supervisor web dashboard showing the site snapshot: a floor plan with every room coloured by clean type and a cleaner&#39;s live location', href='/projects/asepsis-cleaning-excellence',
      chips=['<span class="badge g">Live</span>', '<span class="badge">50% more efficient cleaning</span>']),
 dict(key='thence', t='Thence:', d='The agency site, rebuilt and launched in Webflow so marketing can update it without developers.', y='2022–23', ph='Screenshot: thence.co homepage', img='/assets/shots/thence/home-card.webp?v=4', alt='thence.co homepage in a browser: the Surge Ahead to Product Success hero and the About us section', href='https://www.thence.digital',
      chips=['<span class="badge g">Live</span>', '<span class="badge">Webflow build</span>']),
 dict(key='ajmera', nda=True, t="Ajmera's AI-powered platform", d='Assets, service and spaces on web and mobile. Sole designer, then built it in code with AI agents.', y='2023–26', ph='Blurred or redrawn screens only (NDA)', img='/assets/shots/ajmera/home-card.webp?v=2', alt='Blurred home dashboard of an asset management web app (under NDA)', href=None,
      chips=[f'<span class="badge">{svg(I["lock"], 11)}NDA</span>', '<span class="badge">Sole designer</span>', '<span class="badge">Locked</span>']),
]
# Which cards each page shows, in order. Home: the featured four, then a "See all work" button. Work: every case study.
HOME_CARDS = ['nutrihq', 'angel', 'ventura', 'asepsis']
WORK_CARDS = ['ajmera', 'nutrihq', 'angel', 'ventura', 'thence', 'asepsis']
def cards(keys, pfx):
    by = {p['key']: p for p in PROJECTS}
    return ''.join(card(by[k], pfx, i == 0) for i, k in enumerate(keys))
def proj(key):
    return next(p for p in PROJECTS if p['key'] == key)

def card(p, pfx, first=False):   # first: the page's first card, its cover loads straight away
    tag = 'a' if p['href'] else 'div'
    href = f' href="{p["href"]}"' + (' target="_blank" rel="noopener"' if p['href'] and p['href'].startswith('http') else '') if p['href'] else ''
    go = f'<span class="go">{svg(I["ur"], 13)}</span>' if p['href'] else ''
    # A real cover image when the project has one, otherwise the labelled placeholder
    media = (f'<div class="ph ratio-43 has-img">{pic(p["img"], p["alt"], eager=first)}</div>'
             if p.get('img') else f'<div class="ph ratio-43"><span>{p["ph"]}</span></div>')
    # Work under NDA: the cover stays blurred with an "Under NDA" pill on it (Ajmera)
    if p.get('nda'):
        cover = (f'<i class="im">{pic(p["img"], p["alt"], eager=first)}</i>'
                 if p.get('img') else '<i class="im" aria-hidden="true"></i>')
        media = (f'<div class="ph ratio-43 nda{" has-img" if p.get("img") else ""}">{cover}'
                 f'<span class="nda-pill">{svg(I["lock"], 13)}Under NDA</span></div>')
    # A card that links to the client's own live site: on hover the cover blurs and a primary "View live" button shows
    if p['href'] and p['href'].startswith('http'):
        cover = (f'<i class="im">{pic(p["img"], p["alt"], eager=first)}</i>'
                 if p.get('img') else f'<i class="im" aria-hidden="true"></i><span>{p["ph"]}</span>')
        media = (f'<div class="ph ratio-43 ext{" has-img" if p.get("img") else ""}">{cover}'
                 f'<span class="btn p sm live">View live{svg(I["ur"], 14)}<span class="sr-only">, opens {p["t"].rstrip(":")}&#39;s website in a new tab</span></span></div>')
    return f'''<{tag} class="card"{href}>
{media}
<div class="cap"><div><b>{p['t']}</b>{go} <span class="d">• <span>{p['d']}</span></span></div><div class="y">{p['y']}</div></div>
<div class="proof">{''.join(p['chips'])}</div>
</{tag}>'''

TAIL = f'''<script src="/assets/vendor/lenis.min.js"></script>
<script src="/assets/app.js?v={VER}" {f'data-festive-src="/assets/festive.js?v={FVER}" data-newyear-src="/assets/newyear.js?v={NVER}"' if FESTIVE else ""}></script>
</body></html>'''
# Home and Info share one photo component: soft-lens reveal, click swaps the title under it.
PHOTO = '''<div class="ph photo has-img lens" data-src="/assets/vasu-photo.webp" data-reveal="/assets/vasu-stage.jpg?v=face" style="background-image:url(/assets/vasu-photo.webp)" role="button" tabindex="0" aria-pressed="false" aria-label="Photo of Vasu Gondaliya. Press to show Vasu on stage at a natural bodybuilding show."><span>Your photo</span><canvas aria-hidden="true"></canvas><i class="lens-hint" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.596 12.768a2 2 0 1 0 2.829-2.829l-1.768-1.767a2 2 0 0 0 2.828-2.829l-2.828-2.828a2 2 0 0 0-2.829 2.828l-1.767-1.768a2 2 0 1 0-2.829 2.829z"/><path d="m2.5 21.5 1.4-1.4"/><path d="m20.1 3.9 1.4-1.4"/><path d="M5.343 21.485a2 2 0 1 0 2.829-2.829l1.767 1.768a2 2 0 1 0 2.829-2.829l-6.364-6.364a2 2 0 1 0-2.829 2.829l1.768 1.767a2 2 0 0 0-2.828 2.829z"/><path d="m9.6 14.4 4.8-4.8"/></svg></i></div>'''
IDENT = '''<div class="ident"><span class="role"><span class="role-a">Product Designer</span><span class="role-b" aria-hidden="true">Natural Bodybuilder</span></span><br>Based in Ahmedabad, India<br><span class="mut">2026</span></div>'''
COPYRIGHT = '<span class="lbl cr"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M14.83 14.83a4 4 0 1 1 0-5.66"/></svg><span class="sr-only">Copyright </span>2026</span>'
STATUS = '<span class="status"><span class="dot"></span><span>Open to work</span></span>'

# ---------------- HOME ----------------
home = head('Vasu Gondaliya · Product Designer', 'Product designer with 7 years across fintech, enterprise, health and AI products. Selected work: NutriHQ, Angel One NXT 2.0 and Ventura Securities.', URL['home'], lcp=(PROJECTS[0]['img'],)) + '<body>\n' + nav('Home') + f'''
<main class="layout">
<aside class="col-l">
<h1 class="h-xl">Hello!<br>I'm Vas<span class="hat-u">u{HAT if FESTIVE else ''}</span>.</h1>
<span class="status m-only"><span class="dot"></span>Open to work</span>
<div class="grow"></div>
{socials()}
<div class="grow"></div>
<p class="lbl disc-h" id="expertise">Expertise</p><ul class="disc" aria-labelledby="expertise"><li><i class="disc-dot" aria-hidden="true"></i><span>Product Design</span></li><li><i class="disc-dot" aria-hidden="true"></i><span>Design Systems</span></li><li><i class="disc-dot" aria-hidden="true"></i><span>Research &amp; Testing</span></li><li><i class="disc-dot" aria-hidden="true"></i><span>Design in Code with AI</span></li></ul>
</aside>
<section class="col-c">
<p class="intro h-lead has-logos"><b>Product designer</b> with 7 years across fintech, enterprise, health and AI products. Often the only designer on the team, I own the work from first sketch to shipped UI, and now build it in code with AI agents.</p>
{logos()}
<div class="sec-head"><h2 class="lbl" style="margin:0">Selected work</h2><span class="lbl">({len(HOME_CARDS)})</span></div>
{cards(HOME_CARDS, 'h')}
<div class="see-all"><a class="btn" href="{URL['work']}">See all work{svg(I['right'], 14)}</a></div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r">
<div class="r-top">{STATUS}{PHOTO}</div>
{IDENT}
<div class="grow"></div>
{contact(COPYRIGHT)}
</aside>
</main>
''' + TAIL

# ---------------- WORK (shot gallery, option B: editorial, same three columns as Home) ----------------
# (key, aspect ratio, placeholder label, title, type). Replace placeholders with real shots:
# put the file in assets/shots/ and set the image on the .ph (see the photo on Home).
# Real shots: (..., year, image in assets/shots/). Years are the Dribbble publish dates.
SHOTS = [('d3', '4/3', '', 'Travel Portal Concept', 'Web', '2021', 'travel-portal-concept.webp', 'Concept'),
         ('d2', '4/3', '', 'Travel Website UI: AirTrip', 'Web', '2021', 'airtrip-travel-website.webp', 'Concept'),
         ('d1', '4/3', '', 'Employee Management System Landing Page', 'Web', '2021', 'employee-management-landing.webp', 'Concept'),
         ('a1', '4/3', '', 'Assistant UI Kit', 'Mobile', '2019', 'assistant-ui-kit.webp', 'Client project'),   # made at Itechnotion for a client's assistant app
         ('a2', '4/3', '', 'Gospel JA fm', 'Mobile', '2020', 'gospel-ja-fm.webp', 'Client project'),
         ('a3', '4/3', '', 'Blackk & One Sports Foundation App', 'Mobile', '2021', 'blackk-one-sports-app.webp', 'Client project'),
         ('o1', '4/5', '', 'Oneclick 3D Logo', 'Branding', '2021', 'oneclick-3d-logo.webp')]   # 2D logo turned 3D for Oneclick's website redesign   # 8th field: optional badge shown after the name
EXPAND = '<path d="M15 3h6v6"/><path d="m21 3-7 7"/><path d="m3 21 7-7"/><path d="M9 21H3v-6"/>'
CHEV_L, CHEV_R = '<path d="m15 18-6-6 6-6"/>', '<path d="m9 18 6-6-6-6"/>'

# Full-size image viewer, shared by the Work page and case studies (assets/app.js drives it).
# Shared viewer zoom: a magnifier with a plus, and with a minus to zoom back out (lucide zoom-in / zoom-out)
ZOOM_IN = '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/><path d="M11 8v6"/><path d="M8 11h6"/>'
ZOOM_OUT = '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/><path d="M8 11h6"/>'
LB = f'''<dialog class="lb" aria-label="Shot viewer">
<div class="lb-top"><span class="lb-n" aria-live="polite"></span><div class="lb-r"><span class="lb-hint"><kbd>Esc</kbd> to close</span><button class="btn ib lb-zoom" type="button" aria-pressed="false" aria-label="Zoom in">{svg(ZOOM_IN, 16)}{svg(ZOOM_OUT, 16)}</button><button class="btn ib lb-close" type="button" aria-label="Close">{svg(I['x'], 16)}</button></div></div>
<div class="lb-stage"><button class="btn ib lb-nav" type="button" data-d="-1" aria-label="Previous shot">{svg(CHEV_L, 18)}</button>
<figure class="lb-fig"><div class="lb-view"><div class="ph lb-img"><span></span></div></div><figcaption><span><span class="shot-t"></span><span class="badge shot-b" hidden></span></span><span class="shot-m"></span></figcaption></figure>
<button class="btn ib lb-nav" type="button" data-d="1" aria-label="Next shot">{svg(CHEV_R, 18)}</button></div>
<div class="lb-foot lb-hint"><span class="lb-k"><kbd>&larr;</kbd><kbd>&rarr;</kbd> to browse</span><span class="lb-k"><kbd>Z</kbd> or click to zoom</span><span class="lb-sw">Swipe to browse · Tap to zoom</span></div>
</dialog>'''

def shot(i, k, ar, ph, t, m, y='Year', img=None, badge=None):   # y: year ('Year' = placeholder); img: file in assets/shots/; badge: e.g. 'Client project'
    w, h = (int(x) for x in ar.split('/'))
    wide = ' wide' if w > h else ''
    box = (f'<div class="ph shot-ph has-img" style="aspect-ratio:{ar}" data-full="/assets/shots/{img}">{pic('/assets/shots/' + img, t, SZ_COL if wide else SZ_HALF)}<span>{t}</span></div>' if img
           else f'<div class="ph shot-ph" style="aspect-ratio:{ar}"><span>{ph}</span></div>')      # landscape shots take the full row, square and portrait ones pair up
    return (f'<figure class="shot{wide}" data-type="{m}"><button class="shot-open" type="button" data-i="{i}" aria-label="Open {t} full size">'
            f'{box}'
            f'<span class="shot-x" aria-hidden="true">{svg(EXPAND)}</span></button>'
            f'<figcaption><span><span class="shot-i">{i + 1:02d}</span><span class="shot-t">{t}</span>{f'<span class="badge shot-b">{badge}</span>' if badge else ''}</span><span class="shot-m"><span>{m}</span><span class="shot-dot" aria-hidden="true">·</span><span class="shot-y">{y}</span></span></figcaption></figure>')
def jump_list():   # Work, left column: jump to a section; app.js scrolls there and follows the reading position
    rows = [('case-studies', 'Case studies', len(WORK_CARDS)), ('shots', 'Shots', len(SHOTS))]
    li = ''.join(f'<li><button type="button" data-jump="{a}" aria-pressed="{"true" if n == 1 else "false"}"><span class="f-n">{n:02d}</span><span>{lab}</span><span class="f-k">{k:02d}</span></button></li>'
                 for n, (a, lab, k) in enumerate(rows, 1))
    return f'<div class="f-head"><span class="lbl">Jump to</span><span class="lbl">Count</span></div><ul class="filters" aria-label="Jump to a section">{li}</ul>'
work = head('Work · Vasu Gondaliya', 'Design work by Vasu Gondaliya: case studies of fintech, enterprise, health and AI products, then a collection of product screens, mobile flows and brand pieces.', URL['work'], lcp=(proj(WORK_CARDS[0])['img'],)) + '<body class="shots-pg">\n' + nav('Work') + f"""
<main class="layout">
<aside class="col-l">
<h1 class="h-xl">Work.</h1>
<p class="shots-sub">Case studies first, then screens and small things.</p>
<div class="grow"></div>
{jump_list()}
</aside>
<section class="col-c">
<div class="sec-head" id="case-studies"><h2 class="lbl" style="margin:0">Case studies</h2><span class="lbl">({len(WORK_CARDS)})</span></div>
{cards(WORK_CARDS, 'w')}
<div class="sec-head" id="shots"><h2 class="lbl" style="margin:0">Shots</h2><span class="lbl">({len(SHOTS)})</span></div>
<div class="shots">{''.join(shot(i, *s) for i, s in enumerate(SHOTS))}</div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r">
<p class="shots-intro">Full case studies on top: the problem, my role, the decisions and what shipped. Below them, a running collection of screens, mobile flows and brand pieces.</p>
<div class="grow"></div>
{contact(COPYRIGHT)}
</aside>
</main>
{LB}
""" + TAIL

# ---------------- INFO ----------------
SERV = [('Product Design', 'End-to-end flows and screens for web and mobile, from first sketch to shipped UI, across fintech, enterprise, health and AI products.'),
        ('Design Systems', 'Component libraries, tokens and documentation that keep many screens and many engineers consistent.'),
        ('Design in Code with AI', 'Building the designed UI in code with Claude Code, Claude Design and Figma MCP, then auditing what shipped.'),
        ('Research &amp; Review', 'User research, usability testing and design reviews, plus interviewing and mentoring designers.')]
TOOLS = [('Figma', 'Variables, auto layout, prototyping', ['figma']), ('Claude Code', 'Building designed UI in code', ['claude']), ('Claude Design', 'Design exploration with AI', ['claude']),
         ('Figma MCP', 'Design-to-code handoff for AI agents', ['figma']), ('Webflow', 'No-code websites', ['webflow']), ('Framer', 'No-code websites', ['framer']),
         ('FigJam', 'Workshops and flows', ['figma']), ('Jira', 'Delivery with engineering', ['jira']), ('Illustrator / Photoshop', 'Graphics and imagery', ['adobeillustrator']), ('After Effects / Spline', 'Motion and 3D', ['adobeaftereffects'])]
# LinkedIn recommendations, word for word, newest first. Writers shown by role only for now (no name or photo).
# Each: (role, company, logo file, logo width, logo height, date, [(sub-heading or '', paragraph), ...])
RECS = [
    ('Senior Tech Lead at Ajmera Infotech', 'Ajmera Infotech', 'ajmera-mark.svg', 12, 15, '25 Dec 2026', [
        ('', 'I had the chance of working closely with Vasu and can surely recommend him for anything involving UI craft, design systems, building using AI-agents.'),
        ('', 'Beyond his technical and design range, he&#8217;s a collaborative, low-ego teammate who elevates the quality bar for everyone around him.')]),
    ('Head of Design at Thence', 'Thence', 'thence.svg', 34, 9, '12 Dec 2023', [
        ('', "I highly recommend Vasu as a skilled and versatile designer with a strong focus on ownership, Figma expertise, design systems, and mentoring other designers"),
        ('Design Systems', 'Really skilled and understanding existing products, gaps in systems, defining and documenting guidelines, grooming designers and auditing systems have been followed by the designer and also upgraded periodically based on needs.'),
        ('Mentoring', 'Very patient and motivated to mentor and groom designers, particularly with figma basics. Explaining concepts in depth. He also makes certain that his learning is not curtailed by keeping up with industry standards.'),
        ('', 'Overall a good collaborator, who is self driven when it needs to.He is a valuable asset to any team and I would not hesitate to recommend them to anyone.')]),
]
def rec_card(n, role, co, logo, lw, lh, date, paras):
    body = ''.join((f'<h3 class="lbl">{h}</h3>' if h else '') + f'<p{" class=lead" if i == 0 else ""}>{"&#8220;" if i == 0 else ""}{t}{"&#8221;" if i == len(paras) - 1 else ""}</p>' for i, (h, t) in enumerate(paras))
    return f'''<figure class="rec"><blockquote class="rec-t" id="rec-t{n}" cite="{REC_URL}">{body}</blockquote>
<button class="rec-more" type="button" aria-expanded="false" aria-controls="rec-t{n}" hidden><span class="op">Show more</span><span class="cl">Show less</span></button>
<figcaption class="rec-who"><span class="rec-logo"><img src="/assets/logos/{logo}" alt="{co}" width="{lw}" height="{lh}"></span><span><b>{role}</b><small>Recommendation on LinkedIn · <span class="nw">{date}</span></small></span><a href="{REC_URL}" target="_blank" rel="noopener">View<span class="sr-only"> on LinkedIn (opens in a new tab)</span>{svg(I['arrow-up-right'], 12)}</a></figcaption></figure>'''
def rec_block():
    cards = '\n'.join(rec_card(n, *r) for n, r in enumerate(RECS, 1))
    return f'''<div class="block"><h2 class="h-sec">Kind words</h2><p class="rec-sub">From people I've worked with.</p>
<div class="recs">{cards}</div></div>'''

EXP = [('Senior Product Designer', 'Ajmera Infotech Private Limited', 'Dec 2023 – Dec 2026', "Sole designer who shipped Ajmera's in-house AI-powered platform on web and mobile, then built the designs in code with AI agents, alongside 2 PMs and 20 engineers."),
       ('UI &amp; Webflow Designer', 'Thence: A Product Success Company', 'Mar 2022 – Dec 2023', 'Designed Angel One NXT 2.0, the whole Ventura Securities product and Avataar Capture; built thence.co in Webflow; mentored 3 junior designers.'),
       ('UI/UX Designer', 'Oneclick IT Consultancy', 'Dec 2020 – Feb 2022', 'Sole designer in cross-functional teams; redesigned the company website and started a weekly design review practice.'),
       ('UI/UX &amp; Graphic Designer', 'Itechnotion Private Limited', 'Oct 2019 – Oct 2020', 'Designed and delivered 10+ B2B and B2C mobile apps, plus logo, print and branding work.')]
# Awards. Rows with posters open on hover/focus/tap to show thumbnails; a thumbnail opens the poster full size.
# poster tuples: (file stem in assets/awards, caption, width/height ratio). link: optional proof link.
AW = [('2022–23', 'Superman Award, 4 times', 'Thence', [('superman-2022-05', 'The Superman · May 2022', '9/16'), ('superman-2022-10', 'The Superman · Oct 2022', '2000/1413'), ('superman-2023-01', 'The Superman · Jan 2023', '9/16'), ('superman-2023-07', 'The Superman · Jul 2023', '9/16')], None),
      ('Apr 2022', 'Good Samaritan Award', 'Thence', [('good-samaritan-2022-04', 'The Good Samaritan · Apr 2022', '9/16')], None),
      ('2023', 'Winner, UIX Hack 2.0 and DSGN Dash', 'with a Thence team', [], None),
      ('Oct 2021', 'Growth Booster of the Year', 'Oneclick IT Consultancy', [], None),
      ('Oct 2021', 'Brainiac of the Month', 'Oneclick IT Consultancy', [('brainiac-2021-10', 'Brainiac of the Month · Oct 2021', '1/1')], 'https://www.linkedin.com/feed/update/urn:li:activity:6866961887645483009/')]
def aw_row(y, t, o, ps, link):
    head = f'<span class="yr">{y}</span><div><b>{t}</b><span class="mut">{o}</span>'
    if not ps:
        return f'<div class="aw">{head}</div></div>'
    th = ''.join(f'<button type="button" class="aw-th" data-full="/assets/awards/{k}.jpg" data-cap="{c}" style="aspect-ratio:{r};background-image:url(/assets/awards/{k}-thumb.jpg)" aria-label="View poster: {c}"></button>' for k, c, r in ps)
    lk = (f'<a class="aw-lk" href="{link}" target="_blank" rel="noopener">LinkedIn post{svg(I["arrow-up-right"], 12)}<span class="sr-only"> (opens in a new tab)</span></a>' if link else '')
    n = len(ps)
    # The thumbnails open ABOVE the title: the empty space above the list absorbs the growth, so the
    # hovered title stays under the cursor (opening below would push it away and make the row flicker).
    xp = f'<div class="aw-x"><div><div class="aw-strip">{th}</div>{lk}</div></div>'
    return (f'<div class="aw has-p">{xp}<span class="yr">{y}</span><div><b>{t}</b><span class="mut">{o}</span>'
            f'<span class="aw-n" aria-hidden="true">{n} photo{"s" if n > 1 else ""}</span></div></div>')
PV = f'''<dialog class="pv" aria-label="Award poster"><figure><div class="pv-img" role="img"></div><figcaption><span class="pv-cap"></span><button class="btn ib" data-close aria-label="Close">{svg(I['x'])}</button></figcaption></figure></dialog>'''

svc = ''.join(f'<div class="svc"><h3>{i+1}. {t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(SERV))
tools = ''.join(f'<div class="tool"><div><b>{t}</b><small>{d}</small></div><span class="tile">{"".join(brand(i) for i in ics)}</span></div>' for t, d, ics in TOOLS)
exp = ''.join(f'<div class="exp"><div><h3>{t}</h3><div class="meta">{c}<br><span>{d}</span></div></div><p>{x}</p></div>' for i, (t, c, d, x) in enumerate(EXP))
aw = ''.join(aw_row(*r) for r in AW)
info = head('About · Vasu Gondaliya', 'Product designer in Ahmedabad, India, with 7 years across fintech, enterprise, health and AI products. Experience, skills, tools, awards and kind words.', URL['about']) + '<body>\n' + nav('About') + f'''
<main class="layout">
<aside class="col-l">
<h1 class="h-xl">About Me.</h1>
<div class="grow"></div>
<div class="me">{PHOTO}{IDENT}</div>
<div class="grow"></div>
{contact(socials(row=True))}
</aside>
<section class="col-c">
<div class="prose">
<p class="h-lead" style="color:var(--fg)">I'm Vasu, a product designer in Ahmedabad. I studied computer engineering, began my career designing mobile apps and brand identities, and grew into product design.</p>
<p class="h-lead" style="color:var(--fg)">Since then I've kept landing in new domains, from trading apps to enterprise platforms, and learning each one fast. Off screen, I've stood on stage at a natural bodybuilding show, and won on my debut.</p>
<p>Over 7 years I have designed the web app used by Angel One's network of 21,000+ partner brokers, the whole Ventura Securities product for 100,000+ active customers, and Ajmera's in-house AI-powered platform as its sole designer.</p>
<div class="block"><h2 class="h-sec">What I do</h2>{svc}</div>
<div class="block"><h2 class="h-sec" style="margin-bottom:14px">Software Stack</h2><div class="tools-grid">{tools}</div></div>
<div class="block"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><h2 class="h-sec" style="margin:0">Experience</h2><a class="btn" href="{RESUME}" download>{svg(I['dl'])}Resume</a></div>{exp}</div>
{rec_block()}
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
def tlink(label, href=URL['home'], icon=None, after=False, cls='', attrs='', sub=''):
    ic = svg(I[icon], 16) if icon else ''
    body = f'{label}{ic}' if after else f'{ic}{label}'
    if sub:  # label row plus a muted line under it (Previous / Next)
        return f'<a class="tl-b{(" " + cls) if cls else ""}" href="{href}"{attrs}><span class="tl">{body}</span><small>{sub}</small></a>'
    return f'<a class="tl{(" " + cls) if cls else ""}" href="{href}"{attrs}>{body}</a>'

# Case studies, in the same order as the Home list. Previous / Next follow PROJECTS order and point at a
# project's case study when it has one, otherwise at Home. Add a case study by adding an entry here.
CASES = {
 'nutrihq': dict(
    file='projects/nutrihq.html', url='/projects/nutrihq',
    title='NutriHQ case study · Vasu Gondaliya',
    desc='Case study: NutriHQ, the web app dietitians, nutritionists and coaches use to run their client work in one place. Designed and built solo by Vasu Gondaliya.',
    h1='NutriHQ',
    short='The web app dietitians, nutritionists and coaches use to run their client work in one place.',
    meta=[('Year', 'year', '2026'), ('Client', 'client', 'NutriHQ (my own product)'),
          ('Role', 'role', 'Designer &amp; developer'), ('Service', 'service', 'Product Design, Design System, Web App, Website')],
    lead='One app where nutrition and fitness professionals build diet plans and workouts, check in with clients and run their practice, with a free app for their clients.',
    # figures: rows of (file in assets/shots/nutrihq, alt text, badge[, kind]); caption; label[, 'compare']. Kinds and rules: see cs_figs
    figs=[([[('dashboard', "NutriHQ dashboard with check-ins to review, clients who need attention and today's sessions", '')]],
           'The coach’s day at a glance: who checked in, who needs a nudge and who is booked.', 'Dashboard'),
          ([[('plan-builder', 'Diet plan builder with macro totals and a meal table', '')]],
           'Plans are built from the coach’s own food library, so calories, macros and cost add up as they type.', 'Plan builder'),
          ([[('client-overview', 'Client profile overview', 'Overview')],
            [('client-progress', 'Client progress charts', 'Progress')],
            [('client-check-ins', 'Client check-ins', 'Check-in')]],
           'Everything about one client on one page, from intake to the latest weigh-in.', 'Client profile'),
          ([[('exercises', 'Exercise library', 'Exercises')], [('workout-template', 'Workout template with days, sets, reps and rest', 'Workout template')]],
           'Training lives next to nutrition, built the same way as diet plans, so coaches learn one pattern.', 'Workouts')],
    story=[('Challenge', 'ch', 'Nutrition professionals often run their work across spreadsheets, PDFs, chat apps and a calendar. Tools built for them tend to cover either diet or training, not both, and few show what a plan costs the client. I started with a personal diet and cost planner and had to turn it into a product a professional could run a practice on.'),
           ('Solution', 'so', 'I built NutriHQ from scratch around the professional and their clients. Coaches build diet plans from their own food library, with nutrition and prices, and assign workouts from an exercise library in the same pattern. Check-ins, messages, session booking, notes and progress charts sit on each client’s profile, and clients get their own app area with today’s plan, progress and check-ins.'),
           ('Outcome', 'ou', 'Live at <a class="ilink" href="https://nutrihq.app" target="_blank" rel="noopener">nutrihq.app</a>, with the app, a client app area and a website with free calculators and guides, shipped solo in about two months. 9 professionals signed up in the first 6 weeks (25 Oct – 7 Dec 2026), with no launch and no marketing.'),
           ('My role', 'ro', 'I owned the product end to end: research, product decisions, UX and visual design, the design system, front-end build, the client app, the website and its content. I designed in code, using AI (Claude Code) as my build partner, and shipped every change myself.')],
 ),
 'angel': dict(
    file='projects/angel-one.html', url='/projects/angel-one',
    old='case-angel-one.html',   # earlier address: build writes a redirect stub there
    title='Angel One NXT 2.0 case study · Vasu Gondaliya',
    desc='Case study: Angel One NXT 2.0. Vasu Gondaliya built its component library and design system at Thence and designed most of the web app, 2022–23.',
    h1='Angel One<br>NXT 2.0',
    short='The web app Angel One’s Authorised Persons use to track their clients, find business and see their revenue.',
    meta=[('Year', 'year', '2022–23'), ('Client', 'client', 'Angel One (via Thence)'),
          ('Role', 'role', 'UI Designer'), ('Service', 'service', 'Product Design, Web App')],
    lead='The platform Angel One’s Authorised Persons run their business on, rebuilt from tables into a dashboard: track clients, spot the next opportunity and see this month’s revenue at a glance.',
    # figures: rows of (file in assets/shots/angel, alt text, badge[, kind]); caption; label[, 'compare']. Kinds and rules: see cs_figs
    figs=[([[('dash-table', 'NXT 2.0 dashboard in table view: client shortage, business opportunities and portfolio as tables', 'Table view')],
             [('dash-chart', 'NXT 2.0 dashboard in chart view: reason summary bars, client and opportunity donut charts, top gainers', 'Chart view')]],
           'Every card on the dashboard switches between a table and a chart: the chart for a read at a glance, the table for the rows behind it.', 'Dashboard'),
          ([[('reports', 'Client reports: report type menu, search, customise table, download and filters over a wide client table', 'Client reports')],
            [('downloads', 'Downloads page: reports grouped by date, each with its filters, status and an action such as retry or download again', 'Downloads')]],
           'APs pick the columns they care about, filter and sort, instead of exporting to a spreadsheet. Reports build in the background and wait in Downloads, each with a clear state: ready, failed and retry, or deleted and download again.', 'Client reports'),
          ([[('opportunities', 'Business Opportunities card in table view: clients with their ledger, opportunity such as Platinum Advisory or Mandate Rejected, revenue and date', '', 'card 897')],
            [('client-status', 'Client Status card: total clients with new clients today, active, inactive and not traded counts, MF bought and ARQ enrolled clients', '', 'card 445')]],
           'Where the next rupee is: which clients have an opportunity waiting, such as advisory or a rejected mandate, and how many are active, inactive or have never traded.', 'Opportunities'),
          ([[('business-dashboard', 'Business Dashboard card: T-1 turnover, MF AUM, YTD and MTD revenue, active and registered clients, each with its change', '', 'card 445')],
            [('portfolio-summary', 'Portfolio Summary card for one client: allocation donut by asset class, invested amount, market value, overall gain and today’s loss', '', 'card 897')]],
           'Turnover, MF AUM, revenue and active clients for this month and this year, each with its change, and for each client a portfolio summary by asset class, so an AP sees how the business is doing without adding it up by hand.', 'Business metrics'),
          ([[('ipos', 'IPO card with Live IPOs and Upcoming IPOs tabs: company, expected issue size and expected dates', '', 'card 897')]],
           'Live and upcoming IPOs in one card, with issue size and dates, so an AP can tell clients what is opening this week.', 'IPOs'),
          ([[('research-reports', 'Research Reports card: Angel One reports such as Top Picks, Daily Metals and Energy, Derivative and Currency reports, each with an Email Report action', '', 'card 897')]],
           'Angel One’s research reports, each one click from a client’s inbox, so an AP always has something useful to share.', 'Research reports'),
          ([[('m-market', 'NXT 2.0 on mobile: dashboard, Market overview tab, with KYC reminder, live IPO banner and the Client Shortage card as a list', 'Market overview', 'phone'),
              ('m-business', 'NXT 2.0 on mobile: dashboard, Business overview tab, with the Business Dashboard and Client Status cards', 'Business overview', 'phone'),
              ('m-client', 'NXT 2.0 on mobile: one client’s dashboard with plan, AUM, cash balance, portfolio summary and risk details', 'Client', 'phone')]],
           'The same app on a phone: market and business overviews, and everything about one client on one screen, so an AP can check the numbers between client visits.', 'Mobile view')],
    story=[('Challenge', 'ch', 'Authorised Persons, formerly called sub-brokers, run their Angel One business on NXT: leads, client onboarding, reports and revenue. In NXT 1.0 that business was shown as tables. Reports were slow to load, could not be customised and had to be waited on, so many APs exported data to spreadsheets to answer everyday questions: which leads are stuck, which clients stopped trading, what they earned this month.'),
           ('Solution', 'so', 'NXT 2.0 was redesigned around those questions. Every dashboard card now switches between a chart and a table. Client reports let the AP choose columns, filter, sort and download in the background. Business Opportunities, Client Status and Business Metrics show where revenue comes from, and IPOs, mutual funds and research reports to share with clients sit in the same app, on desktop and mobile.'),
           ('Outcome', 'ou', 'Angel One reported the launch to investors in January 2023 as a next-gen partner tool, with a revamped reporting module and dashboard, and a relaunched client search and one-client view. By June 2023 Angel One&#39;s partner network had grown past 21,000 Authorised Persons, the largest in India.'),
           ('My role', 'ro', 'I built NXT 2.0’s component library and design system at Thence, and used it to design most of the web app myself: the dashboard, client reports and downloads, and the mobile views.')],
 ),
 'asepsis': dict(
    file='projects/asepsis-cleaning-excellence.html', url='/projects/asepsis-cleaning-excellence',
    title='Asepsis Cleaning Excellence case study · Vasu Gondaliya',
    desc='Case study: Asepsis Cleaning Excellence, tablet and web apps for cleaning in Australian aged care homes. Asepsis saw a 50% improvement in cleaning efficiency.',
    h1='Asepsis<br>Cleaning<br>Excellence',
    short='The tablet app on every cleaning trolley, and the dashboard supervisors use to see every room’s clean live, in Australian aged care homes.',
    meta=[('Year', 'year', '2020'), ('Client', 'client', 'Asepsis, Australia'),
          ('Role', 'role', 'UI/UX Designer'), ('Service', 'service', 'Research, IA, Wireframes, UI, Design System')],
    lead='Cleaning in aged care, made visible: a tablet on every trolley tells cleaners which room is next and how to clean it, and a live floor plan shows supervisors every room’s status, so a home can prove its cleaning to auditors.',
    # figures: rows of (file in assets/shots/asepsis, alt text, badge[, kind]); caption; label[, 'compare']. Kinds and rules: see cs_figs
    figs=['How it was designed',
          ([[('requirements', 'Requirements table listing the web tasks, from dashboard and reports to facility setup and onboarding, with the role columns blurred', 'Requirements', 'card 500')]],
           'It started with Asepsis’s requirements: every task the web dashboard and the tablet app had to support, and which roles could do each one.', 'Requirements'),
          ([[('ia-web', 'Information architecture of the supervisor web dashboard: login, dashboard, group and site management, facility setup in five steps, progress, reports, materials, observations, messages and extra tasks', 'Supervisor web')],
            [('ia-tablet', 'Information architecture of the supervisor tablet app', 'Supervisor tablet')]],
           'Before any screen, I mapped every page and how you get to it: for the supervisor web dashboard, facility setup alone is five steps, from importing locations to planning each cleaner’s path.', 'Information architecture'),
          ([[('wf-cleaning-room', 'Wireframe of the cleaner tablet while cleaning a room: actual and scheduled time, current and upcoming room, maintenance, unable to clean and finish', 'Wireframe · Cleaning a room')]],
           'Every flow was wireframed for all three apps, cleaner tablet, supervisor tablet and supervisor web, and approved by Asepsis before visual design began.', 'Wireframes'),
          ([[('moodboard', 'Mood board with three visual directions: primary colour focused, clean and simple, and colourful styling', 'Mood board')]],
           'Three visual directions on a mood board: primary colour focused, clean and simple, and colourful. The final UI took the primary colour direction, in Asepsis’s purple.', 'Mood board'),
          ([[('components', 'Component library in three layers: master parts such as page headers, inputs, date pickers and progress steps; essentials such as buttons in every state, icon buttons, inputs, tags, avatars, toggles and status icons; and organisms such as file upload, side navigation and page headers', 'Components')]],
           'The full component library, in three layers: master parts, essentials and organisms. Buttons, inputs, tables, date pickers, file upload, page headers and navigation for tablet and web, so later modules were built from the same parts.', 'Components'),
          'The product',
          ([[('wf-floor-plan', 'Wireframe of the cleaner tablet dashboard: floor plan, side menu, clock and start shift', 'Wireframe · Cleaner dashboard'),
             ('floor-plan', 'Cleaner tablet: floor plan of the home with rooms coloured by clean type, the current room card, Finish shift and Jump to', 'Final · Floor plan')]],
           'A cleaner’s shift starts on the floor plan. Every room is coloured by what it needs today, service, detail, infectious or vacate, so the cleaner sees the whole round before pushing the trolley out.', 'Floor plan · wireframe to final', 'compare'),
          ([[('jump-area', 'Cleaner tablet: rooms of one section as a grid of tiles, each marked with its clean type', 'Jump area')],
            [('cleaning-room', 'Cleaner tablet: cleaning one room, with the cleaning order checklist, actual against scheduled time, Skip for now, Raise maintenance, Unable to clean and Finish', 'Cleaning a room')]],
           'Rooms are cleaned one by one, with a checklist and the time taken against the time planned. A room that can’t be cleaned, or needs a repair, is flagged from the same screen instead of being written down for later.', 'Cleaning a room'),
          ([[('training-videos', 'Cleaner tablet: training videos on how to clean different surfaces', 'Training videos')],
            [('order-consumables', 'Cleaner tablet: ordering consumables such as mops and buckets, with quantity steppers and Confirm order', 'Order consumables')]],
           'Training videos, cleaning procedures, safety data sheets and chemical risks live on the trolley tablet, and running out of supplies is an order, not a trip to the store room.', 'Resources'),
          ([[('site-snapshot', 'Supervisor web: site snapshot with the floor plan, the room each cleaner is in and every room’s status', 'Supervisor · Site snapshot')]],
           'Beacons in the rooms tell the dashboard where each trolley is, so a supervisor sees who is where and which rooms are done without walking the floor or calling over the loudspeaker.', 'Site snapshot'),
          ([[('cleaning-schedule', 'Supervisor tablet: cleaning schedule with a month calendar and every room’s clean type for the day, changed from a menu', 'Supervisor · Cleaning schedule')]],
           'Supervisors set every room’s clean for each day, detail, infectious, vacate or offline, and repeat the schedule or assign extra tasks when the day changes.', 'Schedule'),
          ([[('wf-site-summary', 'Wireframe of the supervisor site summary: percent cleaned, cleaner progress, clean type and site breakdown', 'Wireframe · Site summary'),
             ('site-summary', 'Supervisor tablet: site summary with percent completed, scheduled and cleaning time, observations raised and resolved, progress per cleaner, cleans by type and site breakdown', 'Final · Site summary')]],
           'The day in numbers: how much of the schedule is done, how long cleaning took against plan, and what was raised and resolved. The record a home shows its auditors.', 'Site summary · wireframe to final', 'compare'),
          ([[('messages', 'Supervisor tablet: messages with cleaners, a conversation list and a chat', 'Supervisor · Messages')]],
           'Supervisors message a cleaner directly, so a spill or an urgent room reaches the right person at once.', 'Messages'),
          ([[('wf-site-mapping', 'Wireframe of facility setup step 2, site mapping: buildings, floors, sections and areas', 'Wireframe · Site mapping'),
             ('site-mapping', 'Supervisor web: facility setup, step 2 of 5, site mapping: buildings, floors, sections and areas with rooms placed on the floor plan', 'Final · Site mapping')]],
           'Setting up a new home is five steps: import locations, map buildings, floors and rooms onto the floor plan, set the cleaning scope, build the schedule and plan each cleaner’s path.', 'Facility setup · wireframe to final', 'compare')],
    story=[('Challenge', 'ch', 'Aged care homes in Australia have to show that every room is cleaned to standard and on time, and infectious rooms need special cleans. Cleaning was tracked by hand: no live view of which rooms were done, little record of who cleaned what, and supervisors calling cleaners over the loudspeaker to deal with spills.'),
           ('Solution', 'so', 'Asepsis put Bluetooth beacons in the rooms and an Android tablet on each cleaning trolley. Cleaners follow their shift on a floor plan, room by room, with a timer, and flag rooms they can’t clean or that need repairs. Training videos, procedures and safety data sheets travel with them. Supervisors plan every room’s schedule, see cleaners live on the floor plan, message them directly and get a summary of the day.'),
           ('Outcome', 'ou', 'Asepsis saw a 50% improvement in cleaning efficiency from the streamlined workflow. Asepsis sells Cleaning Excellence to aged care providers as a service.',
            ('The system has provided us with a good surveillance of our cleaning compliance. As a manager, it was helpful for me to know when the rooms were detail cleaned, especially when I receive complaints.', 'Facility Manager, NSW · via Asepsis')),
           ('My role', 'ro', 'I designed Cleaning Excellence end to end, from scratch: the cleaner’s tablet app, the supervisor’s tablet app and the supervisor web dashboard. I gathered requirements from Asepsis’s stakeholders, mapped the information architecture and wireframed every flow. Once those were approved, I set the visual direction with a mood board, designed the key screens, and built the components and design system the rest of the modules grew from.')],
 ),
}

def case_link(p):
    c = CASES.get(p['key'])
    return c['url'] if c else URL['home']

def prev_next(key, where='side'):   # 'side': right column (3-column desktop); 'end': end of the story (narrower layouts)
    order = [p for p in PROJECTS if not (p['href'] or '').startswith('http') and p['key'] in CASES]  # only projects with a live case study page
    i = next(n for n, p in enumerate(order) if p['key'] == key)
    prv = order[i - 1] if i > 0 else None
    nxt = order[i + 1] if i + 1 < len(order) else None
    l = tlink('Previous', case_link(prv), 'left', sub=prv['t']) if prv else '<span></span>'
    r = tlink('Next', case_link(nxt), 'right', after=True, cls='end', sub=nxt['t']) if nxt else ''
    return f'<nav class="pn pn-{where}" aria-label="More case studies">{l}{r}</nav>'

# Case-study screenshot rules, the same for every case study, so screenshots of one app look the same size:
#   screen       a whole app screen (the default). Always gets a full row of its own, so every screen on a page
#                shares one scale. A screen taller than it is wide (a long page) shows its top at 16:10 and
#                opens whole in the viewer.
#   'card N'     part of a screen (a card, a panel, a document crop) that is N px wide in the real app.
#                Shown at CARD_SCALE times the scale of a full screen, centred, frame full width, never
#                stretched to fill the row. Its width is a share of the row, so the card keeps the same size
#                next to full screens at every window width, phones included.
#   'phone'      a phone screen: rows of phones sit side by side, top of the screen shown.
# Side by side is only for phones, or for a wireframe → final comparison: add 'compare' as the figure's 4th
# item, and each pair is cropped to the same 16:10 shape. Any other row with two or more shots stops the build.
APP_W = 1440      # width of a full app screen, in the same px as 'card N'
CARD_SCALE = 1.6  # cards are shown 1.6× the scale of full screens: about 60% of real size on a 1440 window

def cs_figs(key, figs):   # case study screenshots: each opens full size in the shared viewer
    def one(f, alt, badge, kind='', cap='', lab='', n=1):   # n: shots sharing the row (a compare pair splits the width)
        src = f'/assets/shots/{key}/{f}.webp'
        w, h = webp_size(os.path.join(OUT, src.lstrip('/')))   # real size: sets the page layout and the viewer's shape
        b = f'<span class="badge">{badge}</span>' if badge else ''
        cls, style, size = kind, '', f'(max-width:767px) calc(100vw - 42px), {SHOT_MAX // n}px'   # phones: the column less its frame
        if kind == 'phone':
            size = '(max-width:767px) 50vw, 400px'
        elif kind.startswith('card'):
            fr = min(1, int(kind.split()[1]) / APP_W * CARD_SCALE)   # share of the row's width
            cls, style, size = 'card', f' style="--f:{fr:.3f}"', f'(max-width:767px) calc({fr:.3f} * (100vw - 42px)), {round(fr * SHOT_MAX)}px'
        elif kind:
            raise ValueError(f'{key}/{f}: unknown shot kind {kind!r} (use "", "phone" or "card <width in the app>")')
        elif h > w:
            cls = 'tall'   # a long page: show its top, open it whole
        return (f'<button class="cs-open{" " + cls if cls else ""}" type="button" data-full="{src}" data-t="{cap}" data-m="{lab}" data-b="{badge}" aria-label="Open {alt} full size">'
                f'<img src="{src}"{srcset(src)} sizes="{size}" width="{w}" height="{h}"{style} alt="{alt}" loading="lazy" decoding="async">{b}'
                f'<span class="shot-x" aria-hidden="true">{svg(EXPAND)}</span></button>')
    out = []
    for f in figs:
        if isinstance(f, str):   # a plain string starts a new section of the figures, e.g. 'How it was designed'
            out.append(f'<p class="lbl cs-sec">{f}</p>')
            continue
        rows, cap, lab, *opt = f
        compare = 'compare' in opt
        def row(r):   # one shot full width; phones, or a compare pair, side by side (--n sets the column count past two)
            phones = all(len(im) > 3 and im[3] == 'phone' for im in r)
            if len(r) > 1 and not phones and not compare:
                raise ValueError(f'{key}: {", ".join(im[0] for im in r)} share a row. Give each screen its own row, '
                                 'or mark the figure "compare" for a wireframe-to-final pair.')
            cls = (' two' if len(r) > 1 else '') + (' phones' if len(r) > 1 and phones else '') + (' cmp' if len(r) > 1 and compare else '')
            n = f' style="--n:{len(r)}"' if len(r) > 2 else ''
            return f'<div class="cs-row{cls}"{n}>' + ''.join(one(*im, cap=cap, lab=lab, n=len(r)) for im in r) + '</div>'
        rr = ''.join(row(r) for r in rows)
        out.append(f'<figure class="cs-fig"><div class="cs-rows">{rr}</div><figcaption><span class="t">{cap}</span><span class="m">{lab}</span></figcaption></figure>')
    return '<div class="cs-figs">\n' + '\n'.join(out) + '\n</div>'

def case_page(key):
    c = CASES[key]
    pj = next(p for p in PROJECTS if p['key'] == key)   # the thumbnail is the project's Home card image
    meta = '\n'.join(f'<div><span class="mut">{k}</span><span>{v}</span></div>' for k, e, v in c['meta'])
    shots = cs_figs(key, c['figs']) if c.get('figs') else '<div class="stack">\n' + '\n'.join(f'<div class="ph {sz}"><span>{t}</span></div>' for sz, im, t in c['shots']) + '\n</div>'
    def quote(q):   # optional (quote, who) after a story section's text
        return f'<blockquote class="cs-quote"><p>&#8220;{q[0]}&#8221;</p><cite>{q[1]}</cite></blockquote>\n' if q else ''
    story = ''.join(f'<h2 class="lbl">{s[0]}</h2><p>{s[2]}</p>\n' + quote(s[3] if len(s) > 3 else None) for s in c['story'])
    return head(c['title'], c['desc'], c['url']) + '<body class="case">\n' + nav('') + f'''
<main class="layout">
<aside class="col-l case-l">
{tlink('Back', URL['home'], 'left', cls='back', attrs=' data-back')}
<h1 class="h-xl">{c['h1']}</h1>
<div class="grow"></div>
{f'<img class="thumb thumb-cover" src="{pj["img"]}"{srcset(pj["img"])} sizes="130px" alt="{pj["alt"]}" width="1280" height="960" decoding="async">' if pj.get('img') else '<div class="ph thumb"><span>Thumb</span></div>'}
<p class="short">{c['short']}</p>
<div class="grow"></div>
<div class="meta-list">
{meta}
</div>
</aside>
<section class="col-c">
<p class="h-lead" style="padding:var(--lead-top) var(--cx) 0">{c['lead']}</p>
{shots}
{prev_next(key, 'end')}
<div style="height:48px"></div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r story">
{story}<div class="grow"></div>
{prev_next(key)}
</aside>
</main>
{LB if c.get('figs') else ''}
''' + TAIL


# ---------------- BLOG ----------------
# Posts, newest first. Each post: its address, list card text, meta and body. The body is a list of sections:
# (heading, short TOC label, html). Figures use fig(); the stats row is STATS_30H. Facts only: every number is real.
def quote(text):   # a pull quote in a post: one shared look for every post (green line, italic), styled by .bl-art blockquote
    return f'<blockquote><p>{text}</p></blockquote>'

def fig(src, alt, cap, lab, eager=False):   # a picture in a post: real <img> with phone/desktop copies, caption under it
    return f'<figure>{pic(src, alt, eager=eager)}<figcaption><span>{cap}</span><span class="m">{lab}</span></figcaption></figure>'

PH_IC = '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>'
MO_IC = '<rect x="2.5" y="4" width="19" height="12.5" rx="2"/><path d="M8.5 20.5h7M12 16.5v4"/>'
def ring(score, ic, label):   # a PageSpeed score ring, the device icon under it
    r, c = 29, 2 * 3.14159 * 29
    return (f'<div class="p-col"><div class="p-r" role="img" aria-label="{label} {score}"><svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true">'
            f'<circle cx="32" cy="32" r="{r}" fill="none" stroke="var(--bds)" stroke-width="3"/>'
            f'<circle cx="32" cy="32" r="{r}" fill="none" stroke="var(--pr)" stroke-width="3" stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{c * (100 - score) / 100:.2f}" transform="rotate(-90 32 32)"/></svg>'
            f'<div class="p-in" aria-hidden="true"><b>{score}</b></div></div><span class="p-ic" title="{label}">{svg(ic, 17)}</span></div>')
STATS_30H = f'''<div class="bs-b1">
<div class="bs-card bs-s4 bs-tl"><div class="bs-ml">{svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>')}Time to live</div><div class="bs-big">~30 hrs</div><div class="x-cols"><div><span>Thu 21:38</span>Research</div><div><span>Fri</span>Design</div><div class="on"><span>Sat 03:14</span>Live</div></div></div>
<div class="bs-card bs-s2 p-card"><div class="bs-ml">{svg('<path d="M12 14l4-4"/><path d="M3.3 19a10 10 0 1 1 17.4 0"/>')}PageSpeed</div><div class="p-row">{ring(99, PH_IC, 'Mobile')}{ring(100, MO_IC, 'Desktop')}</div><div class="bs-note">Mobile 99–100, desktop 100, on every page.</div></div>
<div class="bs-card bs-s2"><div class="bs-ml">{svg('<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>')}Research</div><div class="bs-big bs-sm">20</div><div class="bs-note">portfolios studied before I drew anything</div></div>
<div class="bs-card bs-s2"><div class="bs-ml">{svg('<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>')}Options</div><div class="bs-big bs-sm">100+</div><div class="bs-note">option boards on one canvas</div></div>
<div class="bs-card bs-s2"><div class="bs-ml">{svg('<circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M6 9v3a6 6 0 0 0 6 6h3"/>')}Commits</div><div class="bs-big bs-sm">34</div><div class="bs-note">from launch to open source</div></div>
</div>'''

POSTS = [
 dict(
    slug='ai-agents-what-i-hand-over', file='blog/ai-agents-what-i-hand-over.html', url='/blog/ai-agents-what-i-hand-over',
    title='What I hand to AI agents, and what I never do',
    desc='AI took the easy half of my job and left me the hard half. Where I draw the line, a simple test for drawing yours, and the rules that hold it.',
    date='2026-12-28', topic='AI and design', built='Claude Code, Figma MCP',
    cover=('/assets/shots/blog/post2-cover.webp', 'Torn paper layers labelled build, options and prototype, with a green go-ahead at the centre'),
    lead="My rule is simple: the agent builds, it doesn't decide. It writes nearly all the code I ship now. It doesn't choose what gets built, what good looks like, or when something is finished. Here is exactly where that line sits, the rules that hold it, and how to draw your own.",
    intro='<div class="bl-sum"><div><b>I hand over</b><ul><li>Variations and options</li><li>Building an approved design</li><li>Working prototypes</li><li>Audits and chores</li></ul></div><div><b>We do together</b><ul><li>Research</li><li>First drafts of copy</li><li>Finding what broke</li></ul></div><div class="on"><b>I never hand over</b><ul><li>The problem</li><li>The plan</li><li>The pick</li><li>The whole product</li><li>The real fix</li><li>The sign-off</li></ul></div></div>',
    body=[
     ('What I hand over', None, """<p>Most of the making. I designed and shipped NutriHQ on my own in about two months, and built this portfolio in about 30 hours, both with AI agents writing nearly all the code. Here's what goes to the agent without a second thought:</p>
<ul>
<li><b>Variations.</b> Five versions of a layout used to cost me an afternoon. Now they cost minutes, so I can look at all of them instead of guessing which one to try.</li>
<li><b>Turning an approved design into working code,</b> inside the real product, not a throwaway prototype.</li>
<li><b>Prototypes people can actually use.</b> A clickable, real version of an idea says more in a review than any mockup and spec.</li>
<li><b>Audits and chores.</b> Accessibility checks, image sizes, page speed, updating every screen when a shared component changes.</li>
</ul>
<p>That list used to be most of my week. It isn't anymore, and I don't miss it.</p>"""),
     ('What we do together', None, """<p>Not everything is a clean hand-off. Some work goes best as a back-and-forth, where the agent does the heavy lifting and I steer every step:</p>
<ul>
<li><b>Research.</b> The agent can read and sort far more than I can. I decide what the findings mean and which ones change the plan.</li>
<li><b>First drafts of copy.</b> A draft gets me past the blank page. Every sentence that ships is checked against what's true, and most get rewritten.</li>
<li><b>Finding what broke.</b> Instead of saying "fix this", I describe what I expected, what happened and what I think caused it. The fix gets better when the agent has the context, not just the symptom.</li>
</ul>"""),
     ('What I never hand over', None, """<p>AI removed the easy work and left me the hard work. These six stay with me every time.</p>
<h3>1. The problem</h3>
<p>Before anything gets built, I decide what we're solving and whether it's worth solving at all. An agent will happily build whatever you describe. It will never tell you that you're describing the wrong thing. Before this portfolio had a single page, I went through 20 product designer portfolios to see what the people hiring would look for first. That decided the first screen. The agent built it; it didn't choose it.</p>
<h3>2. The plan, before the build</h3>
<p>I don't let an agent start building until the direction is written down and I've agreed with it: what we're building, what we're deliberately leaving out, and what must not change. I read that plan, correct it and cut it, sometimes over several rounds. For this site, every page structure was settled on a canvas before any code existed. What comes out of an agent is only as good as what goes in, so a vague request gets a confident, average answer. Fixing a plan takes minutes. Fixing something already built on a wrong assumption takes days.</p>
<h3>3. The pick</h3>
<p>An agent's first idea is the average of everything it has seen, so it looks like everyone else's. I ask for options, never one answer, and then I choose. "It looks better" doesn't count as a reason. The reason has to point at the person using it: it's faster to scan, it puts the work first, it's clearer on a phone. My Home page went through three rounds of options before it looked like mine. Generating options is now free. Choosing well between them is the job.</p>
<h3>4. The whole</h3>
<p>Agents are good at the piece in front of them and bad at the product around it. Each screen can look right on its own while the whole thing slowly drifts: a slightly different button here, a new spacing value there. At Ajmera Infotech I was the only designer next to 2 PMs and 20 engineers on an AI-powered platform, with agents writing a lot of the code. So I wrote agent skills and design rules that told the agents how our design system works and what they must never change. The system lived in a file, not just in my head.</p>
<h3>5. The real fix</h3>
<p>When something breaks, an agent's instinct is to add something: another condition, another override, another exception. The bug goes away and the product gets a little worse. I push back every time and ask what actually caused it. Simpler is almost always the right fix, and an agent rarely gets there on its own.</p>
<h3>6. The sign-off</h3>
<p>Nothing goes out under my name until I've looked at it myself: on a real phone, on a real screen, checked against what's actually true. An agent can tell you a task is done. Only you can say it's right, and only your name is on it. You can hand over the work, but not the responsibility. It's also why every page on this site scores 99 to 100 on PageSpeed on phones: someone checked.</p>"""),
     ('A simple test', None, """<p>When I'm not sure whether something should go to the agent, I ask three questions:</p>
<ul>
<li><b>Can I check the result in a minute?</b> If yes, hand it over. If checking it would take as long as doing it, keep it or do it together.</li>
<li><b>Is it easy to undo?</b> A layout variation is. Something a user or a client will see and remember isn't.</li>
<li><b>Would I have to defend it?</b> If someone could ask me "why is it like this?", the answer has to be mine, not the agent's.</li>
</ul>
<p>And the part people talk about less: taking work back. When an agent goes in circles on the same problem, another prompt rarely helps. That's my cue to stop, think it through myself, and come back with a clearer plan, or make the call without it.</p>"""),
     ('Rules, not prompts', None, """<p>The most useful thing I've learned is this: a prompt fixes one task, a written rule fixes every task after it. Whenever I catch myself correcting an agent the same way twice, the correction becomes a rule, saved where the agent reads it at the start of every session. A few of mine:</p>
<ul>
<li><b>Options come as a set.</b> Never one answer. If it's worth a choice, it's worth two or three side by side.</li>
<li><b>Anything used in two or more places is one shared part.</b> Before changing it, find every copy, so a fix can't land in one place and miss the rest.</li>
<li><b>Nothing goes live without my go-ahead.</b> Every change is built on its own, and I decide when it ships.</li>
<li><b>Never invent a number.</b> Every figure has to come from something I can point to.</li>
</ul>
<p>Rules are how your judgement scales. You can't review every line an agent writes, but you can decide in advance what it must never do.</p>"""),
     ('What it costs', None, """<p>The building got faster. The reviewing didn't. When a whole feature arrives in minutes, the review is suddenly the slow part, and it's tempting to skim. That's exactly when mistakes get through.</p>
<p>It's also more tiring than people expect. When the making is quick, almost every hour becomes a decision, and decisions wear you out in a way that pushing pixels never did. I've had to learn to pace myself.</p>
<p>And I worry a little about what it does to imagination. When the next version is always one prompt away, it's easy to keep nudging what's on the screen instead of stepping back and asking whether there's a completely different answer. So sometimes I close the tools and think on paper first.</p>"""),
     ("What I'd tell another designer", None, """<ul>
<li><b>Write the plan before the prompt.</b> Three lines: what you're building, what you're leaving out, what must not change. Hand that to the agent instead of a one-line request.</li>
<li><b>Ask for three, not one.</b> Next time you need a layout, a flow or a piece of copy, ask for three versions and write one sentence on why you picked the winner.</li>
<li><b>Turn one repeated correction into a rule.</b> Find the thing you keep telling the agent, write it down once, and put it where the agent reads it every session.</li>
</ul>
""" + quote("The agent decides how. You decide what, why, and whether it's good enough. That line is the job now.")),
    ],
    figs={},
 ),
 dict(
    slug='portfolio-in-30-hours', file='blog/portfolio-in-30-hours.html', url='/blog/portfolio-in-30-hours',
    title='How I built my portfolio in 30 hours with AI agents',
    desc='From fixing my resume on a Thursday night to a live site at 3 AM on Saturday. What I did, what the agents did, and where it got stuck.',
    date='2026-12-23', topic='Process', built='Claude Code, Figma',
    cover=('/assets/shots/blog/home-cover.webp', 'The Home page of vasu97.site in dark mode: the intro, client logos, selected work and photo column'),
    lead="This site started as a side task. On Thursday evening, 10 December, I was fixing my resume with Claude Code. A little after 3 AM on Saturday, vasu97.site was live. That's about 30 hours on the clock. It wasn't 30 hours of work, and the agents didn't do it on their own. This is what actually happened.",
    body=[
     ('It started with my resume', None, """<p>I spent Thursday evening going through my resume line by line with Claude: job titles, company names, and which numbers I could actually stand behind. Once that was close, the next question was obvious. Where does the resume send people? The answer should have been a portfolio website, but I didn't have one. All I had was a Figma file, and it had done the job for years. But with AI agents, building a website is no longer a big project if you know what you want. As a designer who works with AI every day, I had no good excuse to keep sending people a Figma link. So I started on the portfolio the same night.</p>"""),
     ('Research before any design', None, """<p>I didn't want to start from a blank page or from my own taste. I had Claude study <b>20 product designer portfolios</b> close to my own profile, reading the homepage and one full case study of each.</p>
<p>We scored them on four things: how fast you reach the work, how clear the role and level are, whether there's real proof, and whether the case study is easy to skim. The ones that scored best showed work or a real number in the first screen. That became my brief.</p>"""),
     ('Three rounds of mockups', None, """<p>Friday was design. Round one was pure AI work, and you could tell straight away. It looked like every other AI-made portfolio out there. Round two tried a different layout. For round three I set up <b>a proper design system</b> first, with one set of colour tokens, one type scale, and shared buttons and badges, and then rebuilt every screen with it. That's the one I kept.</p>
<p>Working inside a real system helped more than I expected. I stopped going back and forth on grey values and spacing, because every value already had a name. And because buttons, badges and labels were shared parts, one change reached the whole site. When I added a small press effect to the buttons, every button on every page got it at once.</p>
""" + "{FIG_HOME}"),
     ('I asked for options, not answers', 'Options, not answers', """<p>Whenever I wasn't sure about something, I didn't ask Claude what it thought. I asked for options on the canvas. It would split the job across several sub-agents, each one building one version, and I'd look at them side by side and pick.</p>
<p>The left column of the Home page got 8 versions. The Work gallery got 4. The photo hover got 13 ideas. Page transitions got 5. Today there are more than 100 boards on that canvas, and most of them lost. That's fine. Picking from things I can see is much faster than imagining them.</p>
""" + "{FIG_CANVAS}"),
     ('The small calls that matter', None, """<p>The agents wrote a lot of the first drafts, copy included. Much of my time went into small calls that only I could make. One of them is a tiny Easter egg on the Home page: click my photo and "Product Designer" changes to "Natural Bodybuilder". No agent would have suggested that.</p>
""" + "{FIG_PHOTO}"),
     ('Where it got stuck', None, """<p>The smallest problem took the longest. When I clicked my photo, a thin edge of the old image still showed behind the new one. I reported it four times over about four hours before it was gone. The agents could build a whole page in minutes, but a one-pixel line around a photo took most of an evening.</p>"""),
     ('Live at 3 AM, then the real work', 'Live at 3 AM', """<p>The site went live a little after <b>3 AM on Saturday, 12 December</b>. Just Home, About, Work and Contact. It's plain HTML, built by one Python script and hosted on GitHub Pages under my own domain. Keeping it that plain is also why it's fast: PageSpeed gives every page 99–100 on mobile and 100 on desktop. That comes from the setup, not from the AI.</p>
<p>Over the weekend I added three case studies (NutriHQ, Angel One NXT 2.0 and Asepsis), the linen light theme, and a full check on phones. On Monday morning I made the code public, so anyone can start their own portfolio from it.</p>
""" + "{STATS}"),
     ("What I'd tell another designer", None, f"""<p><b>Do the research first.</b> It told me what belongs in the first screen.</p>
<p><b>Ask for options, not answers.</b> An agent's first idea is rarely the best one. Five ideas side by side usually contain a good one.</p>
<p><b>Check every fact.</b> The agent types fast, but it doesn't know you, and it will fill gaps with things that sound right.</p>
{quote('The agents can build anything you ask for. The hard part is knowing what to ask for.')}
<p>The code is public at <a href="{GITHUB}/Portfolio" target="_blank" rel="noopener">github.com/vasu97/Portfolio</a>. If you start your own portfolio from it, I'd like to see it.</p>"""),
    ],
    figs=dict(
        FIG_HOME=('/assets/shots/blog/rounds.webp', 'Four versions of the Home page: round 1 light AI draft, round 2 three-column layout, round 3 dark design system, and the live page', 'Every round of the Home page, from the first AI draft to the live site.', 'Home'),
        FIG_CANVAS=('/assets/shots/blog/canvas.webp', 'A zoomed-out corner of the design canvas: rows of option boards side by side', 'One corner of the canvas, zoomed out. Each row is one decision.', 'Canvas'),
        FIG_PHOTO=('/assets/shots/blog/photo-flip.webp', 'The photo on the Home page before and after a click: Product Designer becomes Natural Bodybuilder', 'The photo on my Home page, before and after a click. Try it on vasu97.site.', 'Home')),
 ),
]
BLOG_TOPICS = list(dict.fromkeys(p['topic'] for p in POSTS))

def post_date(p, short=False):
    d = datetime.date.fromisoformat(p['date'])
    return f'{d.day} {d.strftime("%b")} {d.year}' if short else f'{d.day} {d.strftime("%B")} {d.year}'

def post_body(p):   # the article html, the TOC and the word count (for the read time)
    secs, toc = [], []
    for n, (h, short, html) in enumerate(p['body'], 1):
        for k, f in p['figs'].items():
            html = html.replace('{' + k + '}', fig(*f))
        html = html.replace('{STATS}', STATS_30H)
        sid = re.sub(r'[^a-z0-9]+', '-', h.lower()).strip('-')
        secs.append(f'<h2 id="{sid}">{h}</h2>\n{html}')
        toc.append(f'<li><a href="#{sid}"><span>{n:02d}</span><span>{short or h}</span></a></li>')
    words = len(re.sub(r'<[^>]+>', ' ', p['lead'] + ' '.join(s[2] for s in p['body'])).split())
    return '\n\n'.join(secs), ''.join(toc), max(1, round(words / 220))

def blog_row(p):
    _, _, mins = post_body(p)
    return (f'<li class="bl-row" data-topic="{p["topic"]}"><span class="dt">{post_date(p, True)}</span><a href="{p["url"]}">'
            f'<h3>{p["title"]}<span class="go">{svg(I["ur"], 13)}</span></h3><p>{p["desc"]}</p>'
            f'<div class="m"><span class="badge">{p["topic"]}</span><span class="bl-m">{mins} min read</span></div></a></li>')

def blog_filters():
    rows = [('all', 'All', len(POSTS))] + [(t, t, sum(1 for p in POSTS if p['topic'] == t)) for t in BLOG_TOPICS]
    li = ''.join(f'<li><button type="button" data-bf="{f}" aria-pressed="{"true" if f == "all" else "false"}"><span class="f-n">{n:02d}</span><span>{lab}</span><span class="f-k">{k:02d}</span></button></li>'
                 for n, (f, lab, k) in enumerate(rows, 1))
    return f'<div class="f-head"><span class="lbl">Topic</span><span class="lbl">Posts</span></div><ul class="filters bl-filters" aria-label="Filter posts">{li}</ul>'

blog = head('Blog · Vasu Gondaliya', 'Notes by Vasu Gondaliya on designing and building products with AI.', URL['blog']) + '<body class="shots-pg blog-pg">\n' + nav('Blog') + f'''
<main class="layout">
<aside class="col-l">
<h1 class="h-xl">Writing.</h1>
<p class="shots-sub">Notes on designing and building products with AI.</p>
<div class="grow"></div>
{blog_filters()}
</aside>
<section class="col-c">
<div class="sec-head"><h2 class="lbl" style="margin:0" data-blog-title>All posts</h2><span class="lbl" data-blog-count>({len(POSTS)})</span></div>
<ul class="bl-list">{''.join(blog_row(p) for p in POSTS)}</ul>
<div style="height:48px"></div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r">
<div class="r-top">{STATUS}{PHOTO}</div>
{IDENT}
<div class="grow"></div>
{contact(COPYRIGHT)}
</aside>
</main>
''' + TAIL

SHARE_LI = '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>'
def post_page(p):
    body, toc, mins = post_body(p)
    i = POSTS.index(p)
    nxt = POSTS[i + 1] if i + 1 < len(POSTS) else None
    more = (f'<nav class="pn pn-side" aria-label="More posts"><span></span>{tlink("Next post", nxt["url"], "right", after=True, cls="end", sub=nxt["title"])}</nav>'
            if nxt else f'<nav class="pn pn-side" aria-label="More posts">{tlink("All posts", URL["blog"], "left", sub="Back to the blog")}<span></span></nav>')
    share_url = SITE + p['url']
    from urllib.parse import quote as urlq
    return head(f'{p["title"]} · Vasu Gondaliya', p['desc'], p['url'], lcp=(p['cover'][0],)) + '<body class="case blog-pg">\n' + nav('Blog') + f'''
<main class="layout">
<aside class="col-l case-l">
{tlink('All posts', URL['blog'], 'left', cls='back', attrs=' data-back')}
<h1 class="bl-title">{p['title']}</h1>
<div class="grow"></div>
<p class="short bl-short">{p['desc']}</p>
<div class="meta-list">
<div><span class="mut">Published</span><span><time datetime="{p['date']}">{post_date(p)}</time></span></div>
<div><span class="mut">Read</span><span>{mins} min</span></div>
<div><span class="mut">Topic</span><span>{p['topic']}</span></div>
<div><span class="mut">Built with</span><span>{p['built']}</span></div>
</div>
</aside>
<section class="col-c">
<div class="bl-cover">{pic(p['cover'][0], p['cover'][1], eager=True)}</div>
<article class="bl-art"><p class="lead">{p['lead']}</p>{p.get('intro', '')}

{body}
</article>
<div style="height:48px"></div>
</section>
<div class="col-f">{foot()}</div>
<aside class="col-r bl-side">
<h2 class="lbl" style="margin:0 0 10px">On this page</h2>
<ol class="toc">{toc}</ol>
<div class="prog" aria-hidden="true"><i></i></div>
<h2 class="lbl" style="margin:32px 0 10px">Share</h2>
<div class="share"><button class="btn sm" type="button" data-share-copy="{share_url}">{svg(I['copy'])}<span>Copy link</span></button><a class="btn sm" href="https://www.linkedin.com/sharing/share-offsite/?url={urlq(share_url, safe='')}" target="_blank" rel="noopener">{brand('linkedin')}LinkedIn</a></div>
<div class="grow"></div>
{more}
</aside>
</main>
''' + TAIL


# ---------------- CONTACT ----------------
def field(name, label, kind='input', req=True, ph='', typ='text', auto='', mx=0, im='', hint_text=''):
    need = ' required' if req else ''
    if mx: need += f' maxlength="{mx}"'
    if im: need += f' inputmode="{im}"'
    if kind == 'ta':
        tag = f'<textarea class="inp ta" id="f-{name}" name="{name}" rows="6" placeholder="{ph}"{need}></textarea>'
    else:
        tag = f'<input class="inp" id="f-{name}" name="{name}" type="{typ}" placeholder="{ph}" autocomplete="{auto}"{need}>'
    # Supabase pattern: required fields are unmarked; only optional ones say so. Red appears only on error.
    hint = '' if req else ' <i>Optional</i>'
    help_p = f'<p class="help" id="h-{name}">{hint_text}</p>' if hint_text else ''
    if hint_text: tag = tag.replace(f'id="f-{name}"', f'id="f-{name}" aria-describedby="h-{name}"', 1)
    return f'<div class="fld"><label for="f-{name}">{label}{hint}</label>{tag}{help_p}<p class="err" id="e-{name}" aria-live="polite"></p></div>'

contact_pg = head('Contact · Vasu Gondaliya', 'Hiring for a product design role, or want to talk about a project? Send Vasu Gondaliya a note by email, LinkedIn or the form, and he will get back to you.', URL['contact']) + '<body class="contact-pg">\n' + nav('Contact') + f'''
<main class="layout">
<aside class="col-l" aria-hidden="true"></aside>
<section class="col-c">
<div class="ct-head"><h1 class="h-xl">Say hello!</h1>
<p class="ct-sub">Hiring for a product design role, or want to talk about a project? Send a note and I'll get back to you.</p></div>
<div class="ct-direct">
<div class="row"><span class="lbl">Email</span><a href="mailto:{EMAIL}">{EMAIL}</a><button class="btn" type="button" data-copy="{EMAIL}">{svg(I['copy'])}<span>Copy</span></button></div>
<div class="row"><span class="lbl">LinkedIn</span><a href="{LINKEDIN}" target="_blank" rel="noopener">linkedin.com/in/vasu97</a><a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">{brand('linkedin')}<span>Open</span></a></div>
</div>
<form class="form" data-form data-endpoint="{FORM_ENDPOINT}" data-to="{EMAIL}" novalidate>
{field('name', 'Name', ph='Your name', auto='name', mx=80)}
{field('email', 'Email', ph='you@company.com', typ='email', auto='email', mx=254)}
{field('phone', 'Phone', req=False, ph='+91 98765 43210', typ='tel', auto='tel', im='tel', hint_text='Include your country code.')}
{field('message', 'Message', kind='ta', ph='Tell me about the role or project…', mx=5000)}
{f'<input type="hidden" name="access_key" value="{WEB3FORMS_KEY}"><input type="hidden" name="from_name" value="{DOMAIN} contact form">' if WEB3FORMS_KEY else ''}
<input class="hp" type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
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

# ---------------- 404 (GitHub Pages serves /404.html for any missing address; option B v2 on the canvas) ----------------
not_found = head('Page not found · Vasu Gondaliya', f'This page does not exist on {DOMAIN}.', '/404', index=False) + '<body class="nf-pg">\n' + nav('') + f'''
<main class="layout">
<aside class="col-l" aria-hidden="true"></aside>
<section class="col-c">
<div class="nf">
<span class="nf-code" aria-hidden="true">404</span>
<span class="lbl">Page not found</span>
<h1 class="h-xl">Lost?</h1>
<p>This page doesn't exist. It may have moved, or the link has a typo. Here's the way back.</p>
<div class="nf-go">
<a class="btn p md" href="{URL['home']}">{svg(I['arrow-left'])}Back to Home</a>
<a class="btn md" href="{URL['work']}">Work</a>
<a class="btn md" href="{URL['about']}">About</a>
<a class="btn md" href="{URL['contact']}">Contact</a>
</div>
</div>
</section>
<div class="col-f">{foot(marquee=False)}</div>
<aside class="col-r"><div class="grow"></div><div class="contact"><div></div>{COPYRIGHT}</div></aside>
</main>
''' + TAIL

# Old address of a moved page: a tiny page that sends visitors (and search engines) to the new URL.
def redirect_stub(url):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Moved</title>
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{SITE}{url}">
<meta name="robots" content="noindex">
<script>location.replace('{url}' + location.search + location.hash)</script>
</head><body><p>This page has moved to <a href="{url}">{SITE}{url}</a>.</p></body></html>
'''

pages = [('index.html', URL['home'], home), ('work.html', URL['work'], work), ('about.html', URL['about'], info), ('blog/index.html', URL['blog'], blog), ('contact.html', URL['contact'], contact_pg)] + [(c['file'], c['url'], case_page(k)) for k, c in CASES.items()] + [(p['file'], p['url'], post_page(p)) for p in POSTS]
CHANGED = set()   # pages whose text this build changed: their sitemap date is today
def lastmod(fn):   # the day a page last changed: today if this build changed it, else its last commit
    if fn in CHANGED:
        return datetime.date.today().isoformat()
    try:
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', fn], cwd=OUT, capture_output=True, text=True).stdout.strip()
    except OSError:
        d = ''
    return d or datetime.date.today().isoformat()
def write(fn, text):
    path = os.path.join(OUT, fn)
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
        CHANGED.add(fn)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)
for fn, url, html in pages:
    write(fn, html)
for c in CASES.values():
    if c.get('old'):
        write(c['old'], redirect_stub(c['url']))
write('info.html', redirect_stub(URL['about']))   # Info was renamed About: the old address forwards
write('404.html', not_found)   # not in `pages`: it stays out of the sitemap
# Search engines: every canonical URL, and where to find the list.
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'<url><loc>{SITE}{url}</loc><lastmod>{lastmod(fn)}</lastmod></url>\n' for fn, url, html in pages) + '</urlset>\n')
write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print(f'built {len(pages)} pages')
