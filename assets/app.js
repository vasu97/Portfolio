(() => {
  const root = document.documentElement;
  const page = location.pathname.split('/').pop() || 'index.html';

  /* ---------- theme ---------- */
  const setTheme = t => { root.dataset.theme = t; localStorage.setItem('vg-theme', t); };
  document.querySelectorAll('[data-theme-toggle]').forEach(b => b.addEventListener('click', () =>
    setTheme(root.dataset.theme === 'light' ? 'dark' : 'light')));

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
      name: v => v.trim() ? '' : 'Please add your name.',
      email: v => !v.trim() ? 'Please add your email so I can reply.'
        : /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? '' : 'That email doesn’t look right.',
      message: v => v.trim().length >= 10 ? '' : 'Please write a short message (at least 10 characters).',
    };
    const check = el => {
      const rule = rules[el.name]; if (!rule) return true;
      const msg = rule(el.value);
      el.setAttribute('aria-invalid', msg ? 'true' : 'false');
      const err = document.getElementById('e-' + el.name);
      err.textContent = msg;
      if (msg) el.setAttribute('aria-describedby', err.id); else el.removeAttribute('aria-describedby');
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
      if (data.get('_gotcha')) return;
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
        const r = await fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } });
        if (!r.ok) throw new Error(r.status);
        done(`Thanks, ${name.split(' ')[0]}! Your message is on its way.`, `I’ll reply to <b>${safe(email)}</b>.`);
        form.reset();
      } catch {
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
  if (!lb) return;
  const all = [...document.querySelectorAll('.shot')];
  let shots = all;   // the viewer browses only the shots the filter shows
  const img = lb.querySelector('.lb-img'), n = lb.querySelector('.lb-n');
  const t = lb.querySelector('.shot-t'), m = lb.querySelector('.shot-m');
  let cur = 0, opener = null;
  // fit each shot's box to its real image once one is set (data-src or edit-mode upload)
  const fit = ph => {
    const u = /url\(["']?(.*?)["']?\)/.exec(ph.style.backgroundImage || '');
    if (!u || !ph.classList.contains('has-img')) return;
    const im = new Image();
    im.onload = () => { ph.style.aspectRatio = `${im.naturalWidth}/${im.naturalHeight}`; ph.dataset.ar = ph.style.aspectRatio; };
    im.src = u[1];
  };
  all.forEach(s => {
    const ph = s.querySelector('.ph');
    fit(ph);
    new MutationObserver(() => fit(ph)).observe(ph, { attributes: true, attributeFilter: ['style', 'class'] });
  });
  const show = i => {
    cur = (i + shots.length) % shots.length;
    const s = shots[cur], ph = s.querySelector('.ph');
    const has = ph.classList.contains('has-img');
    img.classList.toggle('has-img', has);
    img.style.backgroundImage = has ? ph.style.backgroundImage : '';
    img.style.setProperty('--ar', ph.style.aspectRatio || '16/10');
    img.querySelector('span').textContent = ph.textContent;
    img.setAttribute('role', 'img');
    img.setAttribute('aria-label', s.querySelector('.shot-t').textContent);
    t.textContent = s.querySelector('.shot-t').textContent;
    m.textContent = [...s.querySelectorAll('.shot-m > span:not(.shot-dot)')].map(e => e.textContent.trim()).filter(Boolean).join(' · ');
    n.innerHTML = `<b>${cur + 1}</b> / ${shots.length}`;
  };
  all.forEach(s => s.querySelector('.shot-open').addEventListener('click', e => {
    shots = all.filter(x => !x.hidden);
    opener = e.currentTarget; show(shots.indexOf(s)); lb.showModal();
  }));
  // filters (left column): show one type, update the heading and count
  const title = document.querySelector('[data-shots-title]'), count = document.querySelector('[data-shots-count]');
  document.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => {
    const f = b.dataset.f;
    document.querySelectorAll('.filters button').forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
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
  lb.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1));
  });
  lb.addEventListener('close', () => { if (opener) opener.focus(); });
})();

/* Home photo: soft-lens reveal. A soft-edged window follows the cursor on a spring and shows the
   second photo (data-reveal) through it. Click / tap / Enter pins the full reveal.
   Frame-rate independent; draws only while moving; instant swap under reduced motion. */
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
  let W = 1, H = 1, D = 1, raf = 0, last = 0;
  // The main photo stays as the element's own CSS background, at full quality; the canvas only paints the second photo on top.
  const B = new Image(); B.onload = () => kick(); B.src = root.dataset.reveal;
  const p = { x: 0, y: 0, tx: 0, ty: 0, vx: 0, vy: 0 };
  let pinned = false, show = 0, showTo = 0, full = 0, fullTo = 0, fx0 = 0, fy0 = 0;
  const K = 120, DAMP = 21, R = .3;
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const approach = (c, t, rate, dt) => reduce ? t : c + (t - c) * (1 - Math.exp(-rate * dt));
  function size() {
    W = Math.max(1, Math.round((root.offsetWidth + 2 * PAD) * dpr)); H = Math.max(1, Math.round((root.offsetHeight + 2 * PAD) * dpr)); D = Math.hypot(W, H);
    [cv, mask, tmp].forEach(c => { c.width = W; c.height = H; });
    [ctx, tc].forEach(c => { c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; });
  }
  function cover(c, img, z) {
    if (!img.naturalWidth) return;
    // Bleed 3 device px past every edge: a scaled image's outermost pixels are half-transparent, which let the main photo show as a hairline.
    const bw = W + 6, bh = H + 6;
    const r = Math.max(bw / img.naturalWidth, bh / img.naturalHeight) * (z || 1), w = img.naturalWidth * r, h = img.naturalHeight * r;
    c.drawImage(img, (W - w) / 2, (H - h) / 2, w, h);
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
    ctx.clearRect(0, 0, W, H);
    if (full === 1) { cover(ctx, B, 1); }
    else if (show > 0 || full > 0) {
      if (full > 0) { ctx.globalAlpha = full; cover(ctx, B, 1); ctx.globalAlpha = 1; }   // uniform fade over the whole card: no edge at any point
      mc.clearRect(0, 0, W, H);
      const st = 1 + Math.min(Math.hypot(p.vx, p.vy) / dpr / 1600, .22);
      mc.save(); mc.translate(p.x, p.y); mc.rotate(Math.atan2(p.vy, p.vx)); mc.scale(st, 1 / st);
      soft(mc, 0, 0, R * root.offsetWidth * dpr * ease(show) * (1 - full), .32); mc.restore();
      tc.globalCompositeOperation = 'source-over'; tc.clearRect(0, 0, W, H); cover(tc, B, 1.03);
      tc.globalCompositeOperation = 'destination-in'; tc.drawImage(mask, 0, 0); tc.globalCompositeOperation = 'source-over';
      ctx.drawImage(tmp, 0, 0);
    }
    if (moving) kick();
  }
  function kick() { if (!raf) raf = requestAnimationFrame(tick); }
  // Clicking to show the stage photo also swaps the title under it: Product Designer -> Natural Bodybuilder.
  const col = root.closest('aside') || document.body;
  function role(v) {
    col.classList.toggle('alt-role', v);
    const a = col.querySelector('.role-a'), b = col.querySelector('.role-b');
    if (a && b) { a.setAttribute('aria-hidden', String(v)); b.setAttribute('aria-hidden', String(!v)); }
  }
  function setPinned(v, x, y) {
    pinned = v; root.setAttribute('aria-pressed', String(v)); root.classList.add('was-seen');
    role(v);
    fx0 = x ?? W / 2; fy0 = y ?? H / 2; fullTo = v ? 1 : 0; kick();
  }
  root.addEventListener('pointerenter', e => {
    if (e.pointerType === 'touch' || editing()) return;
    const [x, y] = local(e);
    if (show < .02) { p.x = p.tx = x; p.y = p.ty = y; p.vx = p.vy = 0; }
    p.tx = x; p.ty = y; showTo = 1; root.classList.add('was-seen'); kick();
  });
  root.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch' || editing()) return;
    const [x, y] = local(e); p.tx = x; p.ty = y; kick();
  });
  root.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') { showTo = 0; kick(); } });
  root.addEventListener('click', e => { if (editing()) return; const [x, y] = local(e); setPinned(!pinned, x, y); });
  root.addEventListener('keydown', e => {
    if (editing() || (e.key !== 'Enter' && e.key !== ' ')) return;
    e.preventDefault(); setPinned(!pinned);
  });
  new MutationObserver(() => { if (editing()) { showTo = show = 0; fullTo = full = 0; pinned = false; root.setAttribute('aria-pressed', 'false'); role(false); kick(); } })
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
