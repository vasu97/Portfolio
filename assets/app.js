/* Analytics: named events for PostHog (when the site has a PostHog token). Never send names, emails or message text. */
window.track = (name, props) => { try { if (window.posthog && posthog.capture) posthog.capture(name, props); } catch (e) {} };
document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href]');
  if (!a) return;
  const href = a.getAttribute('href');
  if (/\.pdf($|\?)/i.test(href)) track('resume_clicked', { from: location.pathname });
  else if (href.startsWith('mailto:')) track('email_clicked', { from: location.pathname });
  else if (a.classList.contains('card')) track('project_card_clicked', { project: (a.querySelector('.cap b') || {}).textContent, to: href, from: location.pathname });
});

(() => {
  const root = document.documentElement;
  const page = location.pathname.split('/').pop() || 'index.html';

  /* ---------- theme ---------- */
  const setTheme = t => { root.dataset.theme = t; localStorage.setItem('vg-theme', t); };
  document.querySelectorAll('[data-theme-toggle]').forEach(b => b.addEventListener('click', () =>
    setTheme(root.dataset.theme === 'light' ? 'dark' : 'light')));
  /* no choice saved yet: follow the system theme, live */
  const sys = window.matchMedia && matchMedia('(prefers-color-scheme: light)');
  if (sys) sys.addEventListener('change', e => {
    let saved = null; try { saved = localStorage.getItem('vg-theme'); } catch (_) {}
    if (!saved) root.dataset.theme = e.matches ? 'light' : 'dark';
  });

  /* ---------- Seasons, by the visitor's own date, every year with nothing to change:
     December = Christmas (lights button, Santa hat, lights on Home, snow on every page; assets/festive.js).
     1 to 7 January = New Year fireworks on Home only (assets/newyear.js), desktop only, off for reduced motion.
     At midnight on 31 December an open page switches from Christmas to New Year by itself.
     To preview a season: localStorage 'vg-season' = 'xmas' | 'newyear' | 'none' (remove it afterwards). ---------- */
  const seasonOf = d => {
    let force = null; try { force = localStorage.getItem('vg-season'); } catch (_) {}
    if (force === 'xmas' || force === 'newyear' || force === 'none') return force;
    return d.getMonth() === 11 ? 'xmas' : d.getMonth() === 0 && d.getDate() <= 7 ? 'newyear' : 'none';
  };
  const season = seasonOf(new Date());
  const nySrc = (document.querySelector('[data-newyear-src]') || { dataset: {} }).dataset.newyearSrc;
  const newYear = () => {
    if (!nySrc || !document.querySelector('.hat-u')) return;   // Home only
    const mm = q => window.matchMedia && matchMedia(q).matches;
    if (mm('(prefers-reduced-motion: reduce)') || !mm('(hover: hover) and (pointer: fine)') || innerWidth < 1100) return;
    // Landed on Home (first visit, reload, or a link from another site), or first Home visit this session:
    // the first rocket bursts into "Happy New Year". Moving around the site and back to Home, it does not.
    let seen = false; try { seen = sessionStorage.getItem('vg-ny-land') === '1'; sessionStorage.setItem('vg-ny-land', '1'); } catch (_) {}
    let same = false; try { same = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch (_) {}
    const nav = performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
    const greet = !seen || !nav || nav.type === 'reload' || (nav.type === 'navigate' && !same);
    const s = document.createElement('script'); s.src = nySrc; s.onload = () => window.vgNewYear && window.vgNewYear.on(greet); document.head.appendChild(s);
  };
  if (season === 'newyear') newYear();
  const fest = document.querySelector('[data-festive]');
  if (fest && season === 'xmas') {
    // Page left open into 1 January: Christmas goes away at midnight and the New Year starts.
    const now = new Date();
    if (now.getMonth() === 11 && now.getDate() === 31) {
      const ms = new Date(now.getFullYear() + 1, 0, 1) - now;
      setTimeout(() => {
        if (seasonOf(new Date()) !== 'newyear') return;
        fest.hidden = true;
        if (window.vgFestive) window.vgFestive.off(); else root.classList.remove('fest-on');
        newYear();
      }, ms + 500);
    }
    let on = true; try { on = localStorage.getItem('vg-festive') !== 'off'; } catch (_) {}
    let loading = null;
    const load = () => loading || (loading = new Promise(res => {
      if (window.vgFestive) return res();
      const s = document.createElement('script'); s.src = document.querySelector('[data-festive-src]').dataset.festiveSrc;
      s.onload = res; document.head.appendChild(s);
    }));
    // The string drops in and flickers on when the visitor lands on Home (first visit, reload, or a link from
    // another site) and the first time they reach Home in a visit; moving between pages here, it is already up.
    // On a landing the hat drops with the lights, after the page's intro, so it stays hidden until then.
    let seen = false; try { seen = sessionStorage.getItem('vg-fest-drop') === '1'; } catch (_) {}
    let same = false; try { same = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch (_) {}
    const nav = performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
    const landing = !nav || nav.type === 'reload' || (nav.type === 'navigate' && !same);
    const dropOnLoad = !!document.querySelector('.hat-u') && (landing || !seen);
    const set = (v, user) => {
      on = v; fest.setAttribute('aria-pressed', String(v));
      try { localStorage.setItem('vg-festive', v ? 'on' : 'off'); } catch (_) {}
      // html.fest-on shows the hat at once (before first paint), so it is in the page-change snapshot with the text.
      if (v) { if (user || !dropOnLoad) root.classList.add('fest-on'); load().then(() => on && window.vgFestive.on(user, user || dropOnLoad)); }
      else if (window.vgFestive) window.vgFestive.off(); else root.classList.remove('fest-on');
      if (user) track('festive_toggled', { on: v, from: location.pathname });
    };
    fest.hidden = false;
    fest.addEventListener('click', () => set(!on, true));
    if (on) set(true, false);
  }

  /* ---------- clock (Ahmedabad time) ---------- */
  const clock = document.getElementById('clock');
  const tick = () => {
    if (!clock) return;
    const d = new Date();
    const opt = { timeZone: 'Asia/Kolkata' };
    const date = d.toLocaleDateString('en-US', { ...opt, month: 'short', day: 'numeric' });
    const time = d.toLocaleTimeString('en-US', { ...opt, hour: 'numeric', minute: '2-digit' });
    clock.textContent = `${date}, ${time} IST`;
  };
  tick(); setInterval(tick, 20000);

  /* ---------- mobile menu ---------- */
  const menuBtn = document.querySelector('.menu-btn');
  menuBtn && menuBtn.addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    menuBtn.setAttribute('aria-expanded', open);
  });
  document.querySelectorAll('.sheet a').forEach(a => a.addEventListener('click', () => document.body.classList.remove('menu-open')));
  document.addEventListener('keydown', e => {   // Esc closes the menu and returns focus to its button
    if (e.key !== 'Escape' || !document.body.classList.contains('menu-open')) return;
    document.body.classList.remove('menu-open'); menuBtn && (menuBtn.setAttribute('aria-expanded', 'false'), menuBtn.focus());
  });

  /* ---------- copy buttons ---------- */
  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const label = b.querySelector('span');
    try { await navigator.clipboard.writeText(b.dataset.copy); label.textContent = 'Copied'; }
    catch { label.textContent = 'Select it'; }
    b.classList.add('ok');
    setTimeout(() => { label.textContent = 'Copy'; b.classList.remove('ok'); }, 1600);
  }));

  /* ---------- contact form ---------- */
  const form = document.querySelector('[data-form]');
  if (form) {
    const sent = document.querySelector('.sent');
    const btn = form.querySelector('[type=submit]');
    const formErr = form.querySelector('.form-err');
    if (!form.dataset.endpoint) form.querySelector('.send .note').textContent = 'Opens your mail app with the message filled in.';
    const rules = {
      name: v => !v.trim() ? 'Please add your name.'
        : /\p{L}/u.test(v) ? '' : 'Please use letters for your name.',
      email: v => !v.trim() ? 'Please add your email so I can reply.'
        : /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? '' : 'That email doesn’t look right.',
      phone: v => {   // optional; if given: digits with + - ( ) and spaces, 7 to 15 digits (the international limit)
        if (!v.trim()) return '';
        if (!/^\+?[\d\s().-]+$/.test(v.trim())) return 'Use digits only, with + for the country code.';
        const n = v.replace(/\D/g, '').length;
        return n >= 7 && n <= 15 ? '' : 'That phone number doesn’t look right.';
      },
      message: v => v.trim().length >= 10 ? '' : 'Please write a short message (at least 10 characters).',
    };
    // Phone: drop letters and symbols as they are typed or pasted; a + is kept only at the start.
    // Length is capped here, after cleaning, so pasting "Phone: +91 …" keeps every digit.
    const tel = form.querySelector('[name=phone]');
    if (tel) tel.addEventListener('input', () => {
      const v = tel.value, clean = v.replace(/[^\d\s()+.-]/g, '').replace(/^\s+/, '').replace(/(?!^)\+/g, '').slice(0, 20);
      if (clean !== v) { const p = Math.max(0, Math.min(clean.length, tel.selectionStart - (v.length - clean.length))); tel.value = clean; tel.setSelectionRange(p, p); }
    });
    const check = el => {
      const rule = rules[el.name]; if (!rule) return true;
      const msg = rule(el.value);
      el.setAttribute('aria-invalid', msg ? 'true' : 'false');
      const err = document.getElementById('e-' + el.name);
      err.textContent = msg;
      const help = document.getElementById('h-' + el.name);
      const ids = [help && help.id, msg && err.id].filter(Boolean).join(' ');
      if (ids) el.setAttribute('aria-describedby', ids); else el.removeAttribute('aria-describedby');
      return !msg;
    };
    form.querySelectorAll('.inp').forEach(el => {
      el.addEventListener('blur', () => { if (el.value) check(el); });
      el.addEventListener('input', () => { if (el.getAttribute('aria-invalid') === 'true') check(el); });
    });
    const done = (title, text) => {
      sent.querySelector('[data-sent-title]').textContent = title;
      sent.querySelector('[data-sent-text]').innerHTML = text;
      form.hidden = true; sent.hidden = false; sent.focus();
    };
    form.addEventListener('submit', async e => {
      e.preventDefault();
      formErr.textContent = '';
      const bad = [...form.querySelectorAll('.inp')].filter(el => !check(el));
      if (bad.length) { bad[0].focus(); return; }
      const data = new FormData(form);
      if (data.get('botcheck')) return;   // honeypot: only bots tick it
      data.delete('botcheck');
      const name = data.get('name').trim(), email = data.get('email').trim();
      const safe = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
      const endpoint = form.dataset.endpoint;
      if (!endpoint) {
        const body = `${data.get('message').trim()}\n\n${name}\n${email}${data.get('phone') ? '\n' + data.get('phone') : ''}`;
        location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent('Portfolio enquiry from ' + name)}&body=${encodeURIComponent(body)}`;
        done('Your mail app should open with the message ready.',
          `If it didn’t, copy my email above and send it from your inbox: <b>${safe(form.dataset.to)}</b>`);
        return;
      }
      btn.disabled = true; btn.querySelector('span').textContent = 'Sending…';
      try {
        data.set('subject', `Portfolio enquiry from ${name}`);
        const r = await fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } });
        const res = await r.json().catch(() => ({}));
        if (!r.ok || res.success === false) throw new Error(res.message || r.status);
        track('contact_form_sent');
        done(`Thanks, ${name.split(' ')[0]}! Your message is on its way.`, `I’ll reply to <b>${safe(email)}</b>.`);
        form.reset();
      } catch {
        track('contact_form_failed');
        formErr.textContent = `Couldn’t send just now. Please email me at ${form.dataset.to} instead.`;
      } finally {
        btn.disabled = false; btn.querySelector('span').textContent = 'Send message';
      }
    });
    sent.querySelector('[data-again]').addEventListener('click', () => {
      sent.hidden = true; form.hidden = false; form.querySelector('.inp').focus();
    });
  }

  document.querySelectorAll('[data-year]').forEach(e => e.textContent = new Date().getFullYear());
  const day = new Date().toLocaleDateString('en-US', { weekday: 'long' });
  document.querySelectorAll('[data-day]').forEach(e => e.textContent = day);

})();

/* Work page: shot gallery viewer (native <dialog>: focus trap + Esc built in) */
(() => {
  const lb = document.querySelector('dialog.lb');
  if (!lb || !document.querySelector('.shot-open')) return;   // case studies drive the same viewer below
  const all = [...document.querySelectorAll('.shot')];
  let shots = all;   // the viewer browses only the shots the filter shows
  const img = lb.querySelector('.lb-img'), n = lb.querySelector('.lb-n');
  const t = lb.querySelector('.shot-t'), m = lb.querySelector('.shot-m'), b = lb.querySelector('.shot-b');
  let cur = 0, opener = null;
  // each shot's box takes its image's real shape (the <img> carries its width and height)
  all.forEach(s => {
    const ph = s.querySelector('.ph'), im = ph.querySelector('img');
    if (im && im.getAttribute('width')) { ph.style.aspectRatio = `${im.getAttribute('width')}/${im.getAttribute('height')}`; ph.dataset.ar = ph.style.aspectRatio; }
  });
  const show = i => {
    cur = (i + shots.length) % shots.length;
    const s = shots[cur], ph = s.querySelector('.ph');
    const has = ph.classList.contains('has-img');
    img.classList.toggle('has-img', has);
    img.style.backgroundImage = !has ? '' : `url("${ph.dataset.full || ph.querySelector('img').currentSrc}")`;   // viewer: full-size original
    img.style.setProperty('--ar', ph.style.aspectRatio || '16/10');
    img.querySelector('span').textContent = ph.textContent;
    img.setAttribute('role', 'img');
    img.setAttribute('aria-label', s.querySelector('.shot-t').textContent);
    t.textContent = s.querySelector('.shot-t').textContent;
    const sb = s.querySelector('.shot-b');   // optional badge, e.g. "Client project"
    if (b) { b.textContent = sb ? sb.textContent : ''; b.hidden = !sb; }
    m.textContent = [...s.querySelectorAll('.shot-m > span:not(.shot-dot)')].map(e => e.textContent.trim()).filter(Boolean).join(' · ');
    n.innerHTML = `<b>${cur + 1}</b> / ${shots.length}`;
  };
  all.forEach(s => s.querySelector('.shot-open').addEventListener('click', e => {
    shots = all.filter(x => !x.hidden);
    opener = e.currentTarget; show(shots.indexOf(s)); lb.showModal();
    track('shot_opened', { shot: s.querySelector('.shot-t').textContent });
  }));
  // filters (left column): show one type, update the heading and count
  const title = document.querySelector('[data-shots-title]'), count = document.querySelector('[data-shots-count]');
  document.querySelectorAll('.filters [data-f]').forEach(b => b.addEventListener('click', () => {
    const f = b.dataset.f;
    document.querySelectorAll('.filters [data-f]').forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
    all.forEach(s => { s.hidden = f !== 'all' && s.dataset.type !== f; });
    const n = all.filter(s => !s.hidden).length;
    if (title) title.textContent = f === 'all' ? 'All shots' : b.children[1].textContent;
    if (count) count.textContent = `(${n})`;
  }));
  lb.querySelector('.lb-close').addEventListener('click', () => lb.close());
  lb.querySelectorAll('.lb-nav').forEach(b => b.addEventListener('click', () => show(cur + +b.dataset.d)));
  lb.addEventListener('click', e => { if (e.target === lb || e.target.classList.contains('lb-stage')) lb.close(); });
  lb.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1); }
  });
  let x0 = null;
  lb.addEventListener('touchstart', e => { x0 = lb.classList.contains('zoomed') ? null : e.touches[0].clientX; }, { passive: true });   // zoomed: a swipe pans the shot
  lb.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1));
  });
  lb.addEventListener('close', () => { if (opener) opener.focus(); });
})();

/* Case studies: click a screenshot to open it full size in the shared viewer; arrows, keys and swipe browse the page's shots */
(() => {
  const lb = document.querySelector('dialog.lb');
  const opens = [...document.querySelectorAll('.cs-open')];
  if (!lb || !opens.length) return;
  const img = lb.querySelector('.lb-img'), n = lb.querySelector('.lb-n');
  const t = lb.querySelector('.shot-t'), m = lb.querySelector('.shot-m'), b = lb.querySelector('.shot-b');
  let cur = 0, opener = null;
  const show = i => {
    cur = (i + opens.length) % opens.length;
    const o = opens[cur], im = o.querySelector('img');
    img.classList.add('has-img');
    img.style.backgroundImage = `url("${o.dataset.full}")`;
    img.style.setProperty('--ar', `${im.getAttribute('width')}/${im.getAttribute('height')}`);
    img.setAttribute('role', 'img');
    img.setAttribute('aria-label', im.alt);
    t.textContent = o.dataset.t || im.alt;
    if (b) { b.textContent = o.dataset.b || ''; b.hidden = !o.dataset.b; }
    m.textContent = o.dataset.m || '';
    n.innerHTML = `<b>${cur + 1}</b> / ${opens.length}`;
  };
  opens.forEach((o, i) => o.addEventListener('click', () => { opener = o; show(i); lb.showModal(); }));
  lb.querySelector('.lb-close').addEventListener('click', () => lb.close());
  lb.querySelectorAll('.lb-nav').forEach(x => x.addEventListener('click', () => show(cur + +x.dataset.d)));
  lb.addEventListener('click', e => { if (e.target === lb || e.target.classList.contains('lb-stage')) lb.close(); });
  lb.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1); }
  });
  let x0 = null;
  lb.addEventListener('touchstart', e => { x0 = lb.classList.contains('zoomed') ? null : e.touches[0].clientX; }, { passive: true });   // zoomed: a swipe pans the shot
  lb.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1));
  });
  lb.addEventListener('close', () => { if (opener) opener.focus(); });
})();

/* Shared viewer zoom (Work and case studies): click the shot, the zoom button or Z to see it at a readable size,
   scrolling inside the frame; browsing to another shot or closing zooms back out */
(() => {
  const lb = document.querySelector('dialog.lb');
  if (!lb) return;
  const img = lb.querySelector('.lb-img'), view = lb.querySelector('.lb-view'), btn = lb.querySelector('.lb-zoom');
  const sizes = {};   // natural size per image url
  const url = () => (/url\(["']?(.*?)["']?\)/.exec(img.style.backgroundImage || '') || [])[1];
  const set = (on, fx = .5, fy = 0) => {
    const u = url(), nat = u && sizes[u];
    on = on && !!nat;
    lb.classList.toggle('zoomed', on);
    btn.setAttribute('aria-pressed', on);
    btn.setAttribute('aria-label', on ? 'Zoom out' : 'Zoom in');
    if (!on) { view.scrollTop = view.scrollLeft = 0; return; }
    // readable size: at least the image's own pixels, and small images up to twice that, filling the frame width
    const w = Math.round(Math.max(nat.w, Math.min(view.clientWidth, nat.w * 2)));
    img.style.setProperty('--zw', `${w}px`);
    img.style.setProperty('--zh', `${Math.round(w * nat.h / nat.w)}px`);
    requestAnimationFrame(() => {   // keep the clicked spot in view
      view.scrollLeft = fx * view.scrollWidth - view.clientWidth / 2;
      view.scrollTop = fy * view.scrollHeight - view.clientHeight / 2;
    });
  };
  let shown = null;
  const load = () => {   // each new shot opens fitted; learn its size so zoom knows how big to go
    const u = url(), key = `${u}|${img.classList.contains('has-img')}`;
    if (key === shown) return;   // our own size changes also touch style: ignore those
    shown = key;
    set(false);
    lb.classList.toggle('no-zoom', !u || !img.classList.contains('has-img'));
    if (u && !sizes[u]) { const im = new Image(); im.onload = () => { sizes[u] = { w: im.naturalWidth, h: im.naturalHeight }; }; im.src = u; }
  };
  new MutationObserver(load).observe(img, { attributes: true, attributeFilter: ['style', 'class'] });
  img.addEventListener('click', e => {
    if (lb.classList.contains('no-zoom')) return;
    if (lb.classList.contains('zoomed')) return set(false);
    const r = img.getBoundingClientRect();
    set(true, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
  });
  btn.addEventListener('click', () => set(!lb.classList.contains('zoomed')));
  lb.addEventListener('keydown', e => { if ((e.key === 'z' || e.key === 'Z') && !e.metaKey && !e.ctrlKey) set(!lb.classList.contains('zoomed')); });
  lb.addEventListener('close', () => { set(false); shown = null; });
})();

/* Home photo: click / tap / Enter crossfades to the second photo (data-reveal) and swaps the title under it.
   The hover magnifier was removed; its drawing code stays dormant (show never rises above 0).
   Frame-rate independent; draws only while moving; instant under reduced motion. */
(() => {
  const root = document.querySelector('.photo.lens');
  if (!root) return;
  const cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
  const mask = document.createElement('canvas'), tmp = document.createElement('canvas');
  const mc = mask.getContext('2d'), tc = tmp.getContext('2d');
  const reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const dpr = Math.min(3, Math.max(2, window.devicePixelRatio || 1));   // at least 2x so the revealed photo stays sharp
  const editing = () => document.body.classList.contains('editing');
  const PAD = 4;   // CSS px the canvas extends past the card on each side; clip-path trims it, so its soft scaled edge is never visible
  const CSSPAD = 5;   // the canvas's CSS inset (styles.css: inset -5px)
  const Z = 1.35;     // magnification inside the glass
  let W = 1, H = 1, D = 1, raf = 0, last = 0;
  // Glass layer: a sibling of the photo (the photo's clip-path would cut the handle off at the card edge)
  const host = root.parentElement;
  if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
  const gl = document.createElement('canvas'); gl.className = 'lens-glass'; gl.setAttribute('aria-hidden', 'true');
  root.after(gl);
  const gc = gl.getContext('2d');
  let M = 0, cw = 1, ch = 1;   // M: CSS px the glass layer reaches past the card; cw/ch: card size in CSS px
  // The main photo stays as the element's own CSS background, at full quality; the canvas only paints the second photo on top.
  // The stage photo is only needed once someone reaches the card, so it waits until the page has loaded
  // (or the first hover / focus / touch, if sooner) and never competes with the first paint.
  const B = new Image(); B.onload = () => kick();
  const loadB = () => { if (!B.src) B.src = root.dataset.reveal; };
  ['pointerenter', 'focus', 'touchstart'].forEach(ev => root.addEventListener(ev, loadB, { once: true, passive: true }));
  const later = () => (window.requestIdleCallback ? requestIdleCallback(loadB, { timeout: 2000 }) : setTimeout(loadB, 200));
  if (document.readyState === 'complete') later(); else addEventListener('load', later, { once: true });
  const p = { x: 0, y: 0, tx: 0, ty: 0, vx: 0, vy: 0 };
  let pinned = false, show = 0, showTo = 0, full = 0, fullTo = 0, fx0 = 0, fy0 = 0;
  const K = 120, DAMP = 21, R = .3;
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const approach = (c, t, rate, dt) => reduce ? t : c + (t - c) * (1 - Math.exp(-rate * dt));
  function size() {
    W = Math.max(1, Math.round((root.offsetWidth + 2 * PAD) * dpr)); H = Math.max(1, Math.round((root.offsetHeight + 2 * PAD) * dpr)); D = Math.hypot(W, H);
    [cv, mask, tmp].forEach(c => { c.width = W; c.height = H; });
    [ctx, tc].forEach(c => { c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; });
    cw = root.offsetWidth; ch = root.offsetHeight; M = Math.ceil(cw * .42);
    gl.width = Math.round((cw + 2 * M) * dpr); gl.height = Math.round((ch + 2 * M) * dpr);
    Object.assign(gl.style, { left: (root.offsetLeft - M) + 'px', top: (root.offsetTop - M) + 'px', width: (cw + 2 * M) + 'px', height: (ch + 2 * M) + 'px' });
  }
  function cover(c, img, z, cx, cy) {   // cover-fit; z > 1 scales it about (cx, cy)
    if (!img.naturalWidth) return;
    // Bleed 3 device px past every edge: a scaled image's outermost pixels are half-transparent, which let the main photo show as a hairline.
    const bw = W + 6, bh = H + 6;
    const r = Math.max(bw / img.naturalWidth, bh / img.naturalHeight), w = img.naturalWidth * r, h = img.naturalHeight * r;
    c.save();
    if (z && z !== 1) { c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy); }
    c.drawImage(img, (W - w) / 2, (H - h) / 2, w, h);
    c.restore();
  }
  // lens-canvas device px -> glass-canvas device px (the lens canvas is drawn at card+2*PAD, shown at card+2*CSSPAD)
  const gx = v => ((v / dpr) * (cw + 2 * CSSPAD) / (cw + 2 * PAD) - CSSPAD + M) * dpr;
  const gy = v => ((v / dpr) * (ch + 2 * CSSPAD) / (ch + 2 * PAD) - CSSPAD + M) * dpr;
  function glass(x, y, R, a) {   // rim, glint and handle, in glass-canvas device px
    const u = cw / 169 * dpr, rim = 1.8 * u;
    gc.save(); gc.globalAlpha = a;
    // handle first, so the rim sits on top of its collar
    const ang = Math.PI / 4;
    gc.translate(x, y); gc.rotate(ang);
    const r0 = R + rim * .5, cl = .16 * R, g0 = r0 + cl, g1 = g0 + .58 * R, cwid = .15 * R, hw = .13 * R;
    gc.fillStyle = 'rgba(0,0,0,.45)';
    gc.beginPath(); gc.roundRect(r0 - u * .5, -cwid / 2 - u, cl + u, cwid + 2 * u, u); gc.fill();
    gc.beginPath(); gc.roundRect(g0 - u * .5, -hw / 2 - u, g1 - g0 + 2 * u, hw + 2 * u, hw / 2 + u); gc.fill();
    gc.fillStyle = '#c9cdca'; gc.beginPath(); gc.roundRect(r0, -cwid / 2, cl, cwid, u * .6); gc.fill();          // collar
    gc.fillStyle = '#edefee'; gc.beginPath(); gc.roundRect(g0, -hw / 2, g1 - g0, hw, hw / 2); gc.fill();          // grip
    gc.fillStyle = 'rgba(0,0,0,.12)'; gc.beginPath(); gc.roundRect(g0, 0, g1 - g0, hw / 2, [0, 0, hw / 2, hw / 2]); gc.fill();
    gc.rotate(-ang); gc.translate(-x, -y);
    // rim: dark hairline outside, light band, so it reads on light and dark parts of the photo
    gc.lineWidth = rim + 1.2 * u; gc.strokeStyle = 'rgba(0,0,0,.42)'; gc.beginPath(); gc.arc(x, y, R, 0, 7); gc.stroke();
    gc.lineWidth = rim; gc.strokeStyle = 'rgba(237,239,238,.95)'; gc.beginPath(); gc.arc(x, y, R, 0, 7); gc.stroke();
    // glint on the glass, upper left, kept to the photo so it never floats over the page
    gc.beginPath(); gc.roundRect(M * dpr, M * dpr, cw * dpr, ch * dpr, 8 * dpr); gc.clip();
    gc.lineCap = 'round'; gc.lineWidth = 1.6 * u; gc.strokeStyle = 'rgba(255,255,255,.38)';
    gc.beginPath(); gc.arc(x, y, R * .8, Math.PI * 1.08, Math.PI * 1.36); gc.stroke();
    gc.lineWidth = 1.2 * u; gc.strokeStyle = 'rgba(255,255,255,.22)';
    gc.beginPath(); gc.arc(x, y, R * .8, Math.PI * 1.43, Math.PI * 1.5); gc.stroke();
    gc.restore();
  }
  function soft(c, x, y, r, edge) {
    if (r <= .5) return;
    const g = c.createRadialGradient(x, y, Math.max(0, r * (1 - edge)), x, y, r);
    g.addColorStop(0, '#fff'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
  }
  function local(e) {
    const r = root.getBoundingClientRect(), k = root.offsetWidth / (r.width || 1);
    return [((e.clientX - r.left) * k + PAD) * dpr, ((e.clientY - r.top) * k + PAD) * dpr];
  }
  function tick(t) {
    raf = 0;
    const dt = Math.min(.05, last ? (t - last) / 1000 : .016); last = t;
    show = approach(show, showTo, showTo > show ? 9 : 16, dt); full = approach(full, fullTo, 14, dt);   // click: whole-card crossfade, ~0.25s
    if (show < .004 && showTo === 0) show = 0; if (full < .004 && fullTo === 0) full = 0; if (full > .996 && fullTo === 1) full = 1;
    if (reduce) { p.x = p.tx; p.y = p.ty; p.vx = p.vy = 0; }
    else {
      p.vx += ((p.tx - p.x) * K - p.vx * DAMP) * dt; p.vy += ((p.ty - p.y) * K - p.vy * DAMP) * dt;
      p.x += p.vx * dt; p.y += p.vy * dt;
    }
    const moving = Math.abs(show - showTo) > .001 || Math.abs(full - fullTo) > .001 || Math.hypot(p.vx, p.vy) > 2 || Math.hypot(p.tx - p.x, p.ty - p.y) > .5;
    ctx.clearRect(0, 0, W, H); gc.clearRect(0, 0, gl.width, gl.height);
    const a = show * (1 - full);   // the glass fades out as the full reveal comes in
    if (full === 1) { cover(ctx, B, 1); }
    else if (show > 0 || full > 0) {
      if (full > 0) { ctx.globalAlpha = full; cover(ctx, B, 1); ctx.globalAlpha = 1; }   // uniform fade over the whole card: no edge at any point
      if (a > .002) {
        const r = R * root.offsetWidth * dpr * (reduce ? 1 : .86 + .14 * ease(show));   // settles from 86% to full size as it appears
        mc.clearRect(0, 0, W, H); mc.globalAlpha = a; soft(mc, p.x, p.y, r, .05); mc.globalAlpha = 1;
        tc.globalCompositeOperation = 'source-over'; tc.clearRect(0, 0, W, H); cover(tc, B, Z, p.x, p.y);
        tc.globalCompositeOperation = 'destination-in'; tc.drawImage(mask, 0, 0); tc.globalCompositeOperation = 'source-over';
        ctx.drawImage(tmp, 0, 0);
        const v = ctx.createRadialGradient(p.x, p.y, r * .55, p.x, p.y, r);   // edge darkening toward the rim
        v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(.82, `rgba(0,0,0,${.16 * a})`); v.addColorStop(1, `rgba(0,0,0,${.34 * a})`);
        ctx.fillStyle = v; ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, 7); ctx.fill();
        glass(gx(p.x), gy(p.y), r * (cw + 2 * CSSPAD) / (cw + 2 * PAD), a);
      }
    }
    if (moving) kick();
  }
  function kick() { if (!raf) raf = requestAnimationFrame(tick); }
  // Hovering the photo, or clicking to pin the stage photo, swaps the title under it: Product Designer -> Natural Bodybuilder.
  // The title stays swapped while either is true, so unpinning under the pointer keeps it until the pointer leaves.
  const col = root.closest('aside') || document.body;
  let hovering = false;
  const syncRole = () => role(hovering || pinned);
  function role(v) {
    col.classList.toggle('alt-role', v);
    const a = col.querySelector('.role-a'), b = col.querySelector('.role-b');
    if (a && b) { a.setAttribute('aria-hidden', String(v)); b.setAttribute('aria-hidden', String(!v)); }
  }
  function setPinned(v, x, y) {
    pinned = v; root.setAttribute('aria-pressed', String(v)); root.classList.add('was-seen'); root.classList.toggle('pinned', v);
    syncRole();
    fx0 = x ?? W / 2; fy0 = y ?? H / 2; fullTo = v ? 1 : 0; kick();
  }
  // No hover reveal (removed 2026-12-29): the photo only changes on click / tap / Enter. The pointer cursor says it's clickable.
  root.addEventListener('click', e => { if (editing()) return; const [x, y] = local(e); setPinned(!pinned, x, y); });
  root.addEventListener('keydown', e => {
    if (editing() || (e.key !== 'Enter' && e.key !== ' ')) return;
    e.preventDefault(); setPinned(!pinned);
  });
  new MutationObserver(() => { if (editing()) { showTo = show = 0; fullTo = full = 0; pinned = false; hovering = false; root.setAttribute('aria-pressed', 'false'); role(false); kick(); } })
    .observe(document.body, { attributes: true, attributeFilter: ['class'] });
  if (window.ResizeObserver) new ResizeObserver(() => { size(); kick(); }).observe(root);
  size(); kick();
})();

/* Info: award rows with posters. Hover / focus open a row (CSS); a tap toggles it on touch screens.
   A thumbnail opens the poster in a native <dialog> (Esc and focus return built in). */
(() => {
  const rows = document.querySelectorAll('.aw.has-p');
  const pv = document.querySelector('dialog.pv');
  if (!rows.length || !pv) return;
  const img = pv.querySelector('.pv-img'), cap = pv.querySelector('.pv-cap');
  rows.forEach(r => r.addEventListener('click', e => {
    if (e.target.closest('.aw-th, a')) return;
    const was = r.classList.contains('open');
    rows.forEach(x => x.classList.remove('open'));
    if (!was) r.classList.add('open');
    else if (r.contains(document.activeElement)) document.activeElement.blur();   // focus inside would keep it open
  }));
  let opener = null;
  pv.addEventListener('close', () => { if (opener) opener.focus({ preventScroll: true }); opener = null; });
  document.querySelectorAll('.aw-th').forEach(t => t.addEventListener('click', () => {
    opener = t;
    img.style.backgroundImage = `url(${t.dataset.full})`;
    img.style.setProperty('--ar', t.style.aspectRatio || '9/16');
    img.setAttribute('aria-label', t.dataset.cap);
    cap.textContent = t.dataset.cap;
    pv.showModal();
  }));
  pv.addEventListener('click', e => { if (e.target === pv || e.target.closest('[data-close]')) pv.close(); });
})();

/* Back link: return to the page the visitor came from on this site (Home, or another case study); otherwise go Home */
(function(){
  var b=document.querySelector('[data-back]'); if(!b) return;
  b.addEventListener('click',function(e){
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0) return;
    var r=document.referrer, same=false;
    try{ same=r && new URL(r).origin===location.origin && new URL(r).pathname!==location.pathname; }catch(_){}
    if(same && history.length>1){ e.preventDefault(); history.back(); }
  });
})();

/* ---------- smooth scroll (Lenis 1.3.30, MIT, assets/vendor) ----------
   One instance for every page. Off under reduced motion; paused while a dialog
   (lightbox, poster) or the mobile menu is open so the page behind stays put. */
(function(){
  if (!window.Lenis || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
  var lenis = new Lenis({ autoRaf: true, anchors: true, lerp: 0.1 });
  window.lenis = lenis;
  function sync(){
    var locked = document.body.classList.contains('menu-open') || !!document.querySelector('dialog[open]');
    locked ? lenis.stop() : lenis.start();
  }
  new MutationObserver(sync).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['open', 'class'] });
  document.querySelectorAll('dialog').forEach(function(d){ d.setAttribute('data-lenis-prevent', ''); });
})();

/* About: recommendations. Without JS the full text shows; with JS a long one is clamped behind "Show more".
   A short one (fits inside the clamp height) is left whole, with no button. */
(function(){
  document.querySelectorAll('.rec').forEach(function(card){
    var t=card.querySelector('.rec-t'), b=card.querySelector('.rec-more'); if(!t||!b) return;
    t.classList.add('clamped');
    if(t.scrollHeight<=t.clientHeight+4){ t.classList.remove('clamped'); return; }
    b.hidden=false;
    b.addEventListener('click',function(){
      var open=b.getAttribute('aria-expanded')!=='true';
      b.setAttribute('aria-expanded',String(open)); t.classList.toggle('clamped',!open);
    });
  });
})();

/* Case studies, desktop: if a sticky side column is taller than the window, let it scroll with the page
   and stick when its bottom reaches the window bottom (one scroll, nothing cut off). Columns that fit are left alone. */
(function(){
  if(!document.body.classList.contains('case')) return;
  var cols=[].slice.call(document.querySelectorAll('.case .col-l,.case .col-r')); if(!cols.length) return;
  var mq=matchMedia('(min-width:1200px)'), raf=0;
  function fit(){
    raf=0;
    cols.forEach(function(c){
      c.classList.remove('tall'); c.style.removeProperty('--stick');
      if(!mq.matches || c.scrollHeight<=c.clientHeight+1) return;
      c.classList.add('tall');
      c.style.setProperty('--stick', (window.innerHeight-c.offsetHeight)+'px');
    });
  }
  function soon(){ if(!raf) raf=requestAnimationFrame(fit); }
  fit();
  window.addEventListener('resize', soon);
  window.addEventListener('load', soon);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(soon);
  if(mq.addEventListener) mq.addEventListener('change', soon);
})();

/* Case-study screenshot rows: when a label is wider than its screenshot's frame, stack that row one under another.
   Rows whose labels fit stay side by side. Rows of phone screens are handled in CSS. */
(function(){
  var rows=[].slice.call(document.querySelectorAll('.cs-row.two:not(.phones)')); if(!rows.length) return;
  var raf=0;
  function fit(){ raf=0;
    rows.forEach(function(r){ r.classList.remove('stack'); });
    rows.forEach(function(r){
      var tight=[].some.call(r.querySelectorAll('.cs-open'), function(o){
        var b=o.querySelector('.badge'); if(!b||getComputedStyle(b).display==='none') return false;
        return o.getBoundingClientRect().right-b.getBoundingClientRect().right<8; });
      if(tight) r.classList.add('stack'); }); }
  function soon(){ if(!raf) raf=requestAnimationFrame(fit); }
  fit(); window.addEventListener('resize', soon); window.addEventListener('load', soon);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(soon);
})();

/* Work: the "Jump to" list scrolls to a section, and marks the section being read */
(function(){
  var bs=[].slice.call(document.querySelectorAll('[data-jump]'));
  if(!bs.length) return;
  var secs=bs.map(function(b){ return document.getElementById(b.dataset.jump); });
  bs.forEach(function(b,i){ b.addEventListener('click',function(){
    var s=secs[i]; if(!s) return;
    if(window.lenis) window.lenis.scrollTo(s,{offset:-parseFloat(getComputedStyle(s).scrollMarginTop||0)}); else s.scrollIntoView({behavior:'smooth'});
  }); });
  var tick=false;
  function upd(){
    tick=false;
    var off=innerHeight*0.4, cur=0;
    secs.forEach(function(s,i){ if(s && s.getBoundingClientRect().top - off <= 0) cur=i; });
    bs.forEach(function(b,i){ b.setAttribute('aria-pressed', i===cur ? 'true' : 'false'); });
  }
  addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(upd); } },{passive:true});
  upd();
})();

/* Blog: topic filters on the list; on a post, the "On this page" list follows the reading position, with a progress bar */
(function(){
  var bf=document.querySelectorAll('[data-bf]');
  if(bf.length){
    var rows=[].slice.call(document.querySelectorAll('.bl-row')), t=document.querySelector('[data-blog-title]'), c=document.querySelector('[data-blog-count]');
    bf.forEach(function(b){ b.addEventListener('click',function(){
      var f=b.dataset.bf; bf.forEach(function(x){ x.setAttribute('aria-pressed', x===b?'true':'false'); });
      rows.forEach(function(r){ r.hidden = f!=='all' && r.dataset.topic!==f; });
      if(t) t.textContent = f==='all' ? 'All posts' : b.children[1].textContent;
      if(c) c.textContent = '('+rows.filter(function(r){return !r.hidden}).length+')';
    }); });
  }
  var cp=document.querySelector('[data-share-copy]');
  if(cp) cp.addEventListener('click',function(){
    var l=cp.querySelector('span'), done=function(s){ l.textContent=s; cp.classList.add('ok'); setTimeout(function(){ l.textContent='Copy link'; cp.classList.remove('ok'); },1600); };
    if(navigator.clipboard) navigator.clipboard.writeText(cp.dataset.shareCopy).then(function(){done('Copied')},function(){done('Copy failed')}); else done('Copy failed');
  });
  var art=document.querySelector('.bl-art'), links=[].slice.call(document.querySelectorAll('.toc a')), bar=document.querySelector('.prog i');
  if(!art||!links.length) return;
  var heads=links.map(function(a){ return document.getElementById(a.getAttribute('href').slice(1)); });
  var tick=false;
  function upd(){
    tick=false;
    var off=innerHeight*0.3, cur=0;
    heads.forEach(function(h,i){ if(h && h.getBoundingClientRect().top - off <= 0) cur=i; });
    links.forEach(function(a,i){ if(i===cur) a.setAttribute('aria-current','true'); else a.removeAttribute('aria-current'); });
    if(bar){ var r=art.getBoundingClientRect(), p=Math.min(1,Math.max(0,(innerHeight - r.top)/(r.height + innerHeight*0.2))); bar.style.width=(p*100).toFixed(1)+'%'; }
  }
  addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(upd); } },{passive:true});
  addEventListener('resize',upd); upd();
})();
