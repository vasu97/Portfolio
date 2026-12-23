# Portfolio: vasu97.site

The personal portfolio of Vasu Gondaliya, product designer. Live at **[vasu97.site](https://vasu97.site)**.

![The portfolio home page](assets/og-cover.png)

A fast, static site with no framework and no build dependencies: one Python script writes plain HTML pages, one CSS file and one JS file style them, and GitHub Pages hosts them. The visual language follows the [Supabase design system](https://supabase.com/design-system), in dark and light themes.

**What's in it**

- Home, About, Work, Blog, Contact and case-study pages, all generated from one script
- Dark and light themes that follow the visitor's system setting, with a toggle that remembers their choice
- A Work page with every case study, then a shots gallery with a full-screen viewer (keyboard, swipe and zoom)
- Optional analytics: Microsoft Clarity and PostHog, each off until you paste its ID, loaded only once the page is idle
- Responsive images: phones get smaller copies, the viewer opens the full-size original
- Contact form that emails you through [Web3Forms](https://web3forms.com), with a mail-app fallback
- Accessible by default: one heading per page, labelled controls, 44px tap targets on phones, reduced motion respected
- SEO basics: titles, descriptions, canonical URLs, share images, sitemap and a real 404

## Quick start

You need Python 3.12 or later. Nothing else is required to build or preview.

```bash
git clone https://github.com/vasu97/Portfolio.git
cd Portfolio

# 1. Set the contact email once (it is read from the environment, never written in the code)
#    Windows (PowerShell), then open a new window:
setx VG_EMAIL "you@example.com"
#    macOS / Linux:
export VG_EMAIL="you@example.com"

# 2. Build the pages
python _tools/build.py          # prints how many pages it built

# 3. Preview at http://localhost:5180
python _tools/serve.py
```

`serve.py` works like `python -m http.server`, but it serves clean URLs the way GitHub Pages does (`/about` → `about.html`) and never shows stale files.

## How it is organised

```
_tools/build.py          Every page's content and markup. Edit this, then rebuild.
_tools/serve.py          Local preview server (port 5180)
_tools/resize_images.py  Makes the phone (1080px) and tablet/desktop (1600px) copies of screenshots
_tools/devices.html      Local only: preview a page at desktop and phone size side by side
_tools/resume/           The resume as HTML, and a script that prints it to PDF with Chrome
assets/styles.css        All styles. Theme colours are CSS variables at the top (dark in :root, light below)
assets/app.js            Theme toggle, menu, gallery filters, image viewer, contact form
assets/shots/            Screenshots (originals plus generated -1080 / -1600 copies)
*.html, projects/*.html  Generated pages: don't edit these by hand, rebuild instead
```

GitHub Pages doesn't serve folders that start with `_`, so the tools never appear on the live site. They are still in the repository, though: if your repo is public, everything in `_tools/` (including the resume source) is public too. Keep private notes and files outside the repo.

## Make it yours

1. **Settings.** Open `_tools/build.py`. The block marked `MAKE IT YOURS` at the top holds your address, social links, resume path, share image and contact-form key. Set `WEB3FORMS_KEY` to your own free key from [web3forms.com](https://web3forms.com), or to `''` to make the form open the visitor's mail app instead. If you keep this key, your visitors' messages go to the original owner.
2. **Content.** Further down the same file, each section is a plain Python list you can edit:
   `PROJECTS` (home cards), `SHOTS` (Work gallery), `SERV`, `TOOLS`, `EXP`, `AW`, `REC` (About page) `CASES` (case-study pages) and `POSTS` (blog posts). Your name, bio and page text sit next to them.
3. **Images.** Replace the photos, logos, screenshots, resume and share image in `assets/` with your own (see the licence below: the originals are not reusable). For big screenshots, run:
   ```bash
   pip install pillow
   python _tools/resize_images.py   # optional quality check uses ffmpeg if it is installed
   ```
   then rebuild. Pages pick up the copies automatically.
4. **Domain.** Put your domain in `CNAME` (or delete the file to use `username.github.io`), and update `sitemap.xml` and `robots.txt`.
5. **Look.** Colours, fonts and spacing are CSS variables and plain values at the top of `assets/styles.css`.

## Deploy on GitHub Pages

1. Push the repo to GitHub.
2. In **Settings → Pages**, choose **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. For a custom domain, add it there and point your DNS at GitHub Pages ([GitHub's guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site)).

Every push to `main` goes live in about a minute. Always run `python _tools/build.py` before you commit, because the HTML pages are what gets published.

## Licence

- **Code** (build tools, CSS, JS and page markup): [MIT](LICENSE). Use it for your own portfolio.
- **Content** (photos, resume, writing, case studies, award posters, screenshots): all rights reserved. Client names, logos and product screenshots belong to their owners and appear here only as portfolio work. Replace all of it with your own.
- **Third party:** [Lenis](https://github.com/darkroomengineering/lenis) smooth scroll (MIT, see `assets/vendor/LENIS-LICENSE`); fonts from Google Fonts (SIL Open Font License).

See [LICENSE](LICENSE) for the full terms.
