/* New Year fireworks (Home only, 1 to 7 January; assets/app.js decides when to load this).
   - Gold willow bursts go off in the empty space of the left and right columns.
   - A sparkler follows the visitor's own cursor anywhere on the page.
   - A click on empty space writes "Happy New Year" there; a new click replaces it. It holds about a second, then falls.
   - A cursor left still writes it too: first after 5 s, then after every 10 s without moving.
   - When the visitor lands on Home (first visit, reload, or a link from another site), the first rocket bursts into the greeting.
   The layer never takes a click (pointer-events:none) and never changes the click: links and buttons work as before.
   Desktop only (fine pointer, wide screen) and off for prefers-reduced-motion; app.js checks that before loading. */
(() => {
  if (window.vgNewYear) return;
  const root = document.documentElement;
  const HOLD = 1400, IDLE_FIRST = 5000, IDLE_NEXT = 10000;
  const WILLOW = { n: 64, sp: [90, 140], life: [2.3, 3.0], g: 46, d: 2.1, size: 1.9, tr: 12 };
  let cv = null, raf = 0, last = 0, on = false, W = 0, H = 0, dpr = 1;
  let greetFirst = false, P = [], R = [], F = [], next = 1, side = 0, ptr = null, word = null, lastAct = 0, idleN = 0, Z = [], zT = 0, mask = null, pts = null;
  const rnd = (a, b) => a + Math.random() * (b - a);
  const light = () => root.dataset.theme === 'light';
  const pal = () => light() ? { y: '#cf8a12', w: '#6a6258' } : { y: '#f7c65a', w: '#ffffff' };
  const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };

  // The empty space: left column between the heading and the Expertise list; right column between the
  // name/role block and the email. Measured from the page, so it follows the layout at any size.
  function zones() {
    const z = [], box = (col, top, bottom) => {
      const c = document.querySelector(col), t = c && c.querySelector(top), b = c && c.querySelector(bottom);
      if (!c || !t || !b) return;
      const r = c.getBoundingClientRect(), y0 = t.getBoundingClientRect().bottom + 24, y1 = b.getBoundingClientRect().top - 16;
      if (y1 - y0 > 140 && r.width > 160) z.push({ x0: r.left + 8, x1: r.right - 8, y0, y1 });
    };
    box('.col-l', 'h1', '.disc-h'); box('.col-r', '.ident', '.contact');
    Z = z; mask = null;
  }
  function getMask() {
    if (mask) return mask;
    const m = document.createElement('canvas'); m.width = cv.width; m.height = cv.height; const c = m.getContext('2d');
    c.filter = `blur(${18 * dpr}px)`; c.fillStyle = '#fff';
    for (const z of Z) c.fillRect((z.x0 + 14) * dpr, (z.y0 + 14) * dpr, (z.x1 - z.x0 - 28) * dpr, (z.y1 - z.y0 - 28) * dpr);
    return (mask = m);
  }
  function textPts() {
    if (pts) return pts;
    const w = 340, h = 150, t = document.createElement('canvas'); t.width = w; t.height = h; const c = t.getContext('2d');
    c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '700 58px Manrope, Inter, sans-serif';
    c.fillText('Happy', w / 2, 42); c.fillText('New Year', w / 2, 108);
    const d = c.getImageData(0, 0, w, h).data, out = [];
    for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4) if (d[(y * w + x) * 4 + 3] > 128) out.push([x - w / 2, y - 75]);
    return (pts = out);
  }

  function burst(x, y) {
    const o = WILLOW;
    for (let j = 0; j < o.n; j++) { const a = j / o.n * 6.283 + Math.random() * .25, s = rnd(o.sp[0], o.sp[1]) * Math.sqrt(.35 + .65 * Math.random());
      P.push({ z: 1, x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, age: 0, a0: 0, life: rnd(o.life[0], o.life[1]), k: 'y', size: o.size, g: o.g, d: o.d, tr: o.tr, tw: 1, h: [] }); }
    F.push({ z: 1, x, y, age: 0 });
  }
  function launch(z, greet) {
    // The greeting rocket goes up the middle of the space and bursts high enough for the words to fit there.
    const x = greet ? (z.x0 + z.x1) / 2 : rnd(z.x0 + 60, z.x1 - 60);
    const y = greet ? Math.min(z.y0 + 110, (z.y0 + z.y1) / 2) : rnd(z.y0 + 50, z.y0 + (z.y1 - z.y0) * .35);
    R.push({ x0: x + rnd(-14, 14), y0: z.y1 + 6, x1: x, y1: y, t: 0, dur: greet ? 1.2 : rnd(1.0, 1.3), h: [], greet });
  }
  function release() {
    for (const p of P) if (p.seek) { p.seek = 0; p.vx = rnd(-16, 16); p.vy = rnd(-14, 4); p.g = 60; p.d = 1; p.a0 = p.age; p.life = p.age + rnd(.9, 1.5); }
    word = null;
  }
  function spell(x, y) {
    release();
    const cx = Math.max(190, Math.min(W - 190, x)), cy = Math.max(100, Math.min(H - 100, y));
    for (const [px, py] of textPts()) P.push({ seek: 1, sx: x, sy: y, tx: cx + px, ty: cy + py, x, y, vx: 0, vy: 0, age: -Math.random() * .05, a0: 0, life: 99, k: Math.random() < .82 ? 'y' : 'w', size: 1.7, g: 0, d: 1, tr: 0, tw: 1, h: [] });
    F.push({ z: 0, x: cx, y: cy, age: 0 }); word = { t0: performance.now() };
  }
  function sparks(x, y, n) {
    for (let j = 0; j < n; j++) { const a = Math.random() * 6.283, s = rnd(40, 170);
      P.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 20, age: 0, a0: 0, life: rnd(.3, .7), k: Math.random() < .75 ? 'y' : 'w', size: 1.5, g: 160, d: 2.2, tr: 3, h: [] }); }
  }

  function step(dt) {
    const now = performance.now();
    if (now - zT > 1000) { zT = now; const before = JSON.stringify(Z); zones(); if (JSON.stringify(Z) !== before) mask = null; }
    next -= dt;
    if (next <= 0 && Z.length) { side = greetFirst ? 0 : (side + 1) % Z.length; launch(Z[side], greetFirst); greetFirst = false; next = rnd(3, 5); }
    if (word && now - word.t0 > HOLD) release();
    if (ptr && lastAct && now - lastAct > (idleN ? IDLE_NEXT : IDLE_FIRST)) { spell(ptr.x, ptr.y); idleN++; lastAct = now; }
    if (ptr) sparks(ptr.x, ptr.y, Math.round(dt * (word ? 90 : 240)));
    for (const r of R) { r.t += dt; const u = Math.min(1, r.t / r.dur), e = 1 - Math.pow(1 - u, 3);
      r.x = r.x0 + (r.x1 - r.x0) * e; r.y = r.y0 + (r.y1 - r.y0) * e; r.h.push([r.x, r.y]); if (r.h.length > 7) r.h.shift();
      if (Math.random() < .6) P.push({ z: 1, x: r.x, y: r.y, vx: rnd(-12, 12), vy: rnd(10, 40), age: 0, a0: 0, life: rnd(.2, .45), k: 'y', size: .9, g: 60, d: 1, tr: 0, h: [] });
      if (u >= 1) { r.done = 1; if (r.greet) { spell(r.x, r.y); lastAct = performance.now(); } else burst(r.x, r.y); } }
    R = R.filter(r => !r.done);
    for (const p of P) {
      p.age += dt;
      if (p.seek) { if (p.age < 0) continue;
        if (p.age < .4) { const e = 1 - Math.pow(1 - p.age / .4, 3); p.x = p.sx + (p.tx - p.sx) * e; p.y = p.sy + (p.ty - p.sy) * e; }
        else { p.x = p.tx + Math.sin(p.age * 9 + p.tx) * .4; p.y = p.ty; }
      } else {
        if (p.tr) { p.h.push([p.x, p.y]); if (p.h.length > p.tr) p.h.shift(); }
        const dr = Math.exp(-p.d * dt); p.vx *= dr; p.vy *= dr; p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt;
      }
    }
    P = P.filter(p => p.age < p.life);
    for (const f of F) f.age += dt; F = F.filter(f => f.age < .4);
    if (P.length > 3500) { const keep = P.filter(p => p.seek), rest = P.filter(p => !p.seek); P = keep.concat(rest.slice(-Math.max(0, 3500 - keep.length))); }
  }

  // Two passes on one canvas: first the side bursts, clipped to the empty space; then the cursor sparks and greeting on top.
  function paint(c, zl, Pc, lt) {
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.globalCompositeOperation = lt ? 'source-over' : 'lighter'; c.lineCap = 'round';
    for (const f of F) { if (!!f.z !== zl) continue; const a = 1 - f.age / .4, rr = 40 + f.age * 160, g = c.createRadialGradient(f.x, f.y, 0, f.x, f.y, rr);
      g.addColorStop(0, hexA(Pc.y, (lt ? .14 : .3) * a)); g.addColorStop(1, hexA(Pc.y, 0)); c.fillStyle = g; c.globalAlpha = 1; c.beginPath(); c.arc(f.x, f.y, rr, 0, 6.283); c.fill(); }
    if (zl) for (const r of R) { c.strokeStyle = Pc.y; c.lineWidth = 2.2; c.globalAlpha = .8; c.beginPath(); r.h.forEach((q, j) => j ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke();
      c.fillStyle = lt ? Pc.y : '#fff'; c.globalAlpha = 1; c.beginPath(); c.arc(r.x, r.y, 2.4, 0, 6.283); c.fill(); }
    for (const p of P) {
      if (p.age < 0 || !!p.z !== zl) continue;
      const u = Math.max(0, (p.age - p.a0) / (p.life - p.a0)); let a = p.seek ? Math.min(1, p.age / .15) : 1 - u * u;
      if (p.tw && (p.seek ? p.age > .9 : u > .45) && Math.random() < (p.seek ? .18 : .35)) a *= .3;
      const col = Pc[p.k];
      if (p.h.length > 1) { c.strokeStyle = col; c.globalAlpha = a * .45; c.lineWidth = p.size * 1.1; c.beginPath(); c.moveTo(p.h[0][0], p.h[0][1]); for (const q of p.h) c.lineTo(q[0], q[1]); c.lineTo(p.x, p.y); c.stroke(); }
      c.fillStyle = col; c.globalAlpha = a; c.beginPath(); c.arc(p.x, p.y, p.size, 0, 6.283); c.fill();
    }
  }
  let side2 = null;
  function draw() {
    const lt = light(), Pc = pal();
    cv.style.mixBlendMode = lt ? 'normal' : 'screen'; side2.style.mixBlendMode = cv.style.mixBlendMode;
    for (const [el, zl] of [[side2, true], [cv, false]]) {
      const c = el.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, el.width, el.height);
      paint(c, zl, Pc, lt);
      if (zl) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'destination-in'; c.drawImage(getMask(), 0, 0); c.globalCompositeOperation = 'source-over'; }
    }
  }
  function size() {
    dpr = Math.min(2, window.devicePixelRatio || 1); W = innerWidth; H = innerHeight;
    for (const el of [cv, side2]) { el.width = Math.round(W * dpr); el.height = Math.round(H * dpr); }
    zones();
  }
  function tick(now) {
    raf = on || P.length || R.length ? requestAnimationFrame(tick) : 0;
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    if (document.hidden) return;
    step(dt); draw();
  }

  // Listens only: never calls preventDefault or stopPropagation, so every click reaches the page as before.
  const onMove = e => { if (e.pointerType && e.pointerType !== 'mouse') return; const o = ptr;
    if (!o || Math.hypot(o.x - e.clientX, o.y - e.clientY) > 1.5) lastAct = performance.now(); ptr = { x: e.clientX, y: e.clientY }; };
  const onLeave = e => { if (!e.relatedTarget) ptr = null; };
  const onDown = e => {
    if (e.button !== 0 || (e.pointerType && e.pointerType !== 'mouse')) return;
    ptr = { x: e.clientX, y: e.clientY }; lastAct = performance.now();
    if (e.target.closest && e.target.closest('a, button, input, textarea, select, label, summary, [role=button], [tabindex], .ph, img')) return;
    spell(e.clientX, e.clientY);
  };
  const onResize = () => size();

  window.vgNewYear = {
    // greet: true when the visitor has just landed on Home; the first rocket then spells the greeting.
    on(greet) {
      if (on) return; on = true; greetFirst = !!greet;
      if (!cv) {
        const mk = () => { const el = document.createElement('canvas'); el.className = 'fx ny'; el.setAttribute('aria-hidden', 'true'); document.body.appendChild(el); return el; };
        side2 = mk(); cv = mk();
      }
      size(); textPts();
      if (document.fonts && document.fonts.load) document.fonts.load('700 58px Manrope').then(() => { pts = null; textPts(); });
      addEventListener('pointermove', onMove, { passive: true }); addEventListener('pointerdown', onDown, { passive: true });
      document.addEventListener('pointerout', onLeave, { passive: true }); addEventListener('resize', onResize, { passive: true });
      lastAct = performance.now(); next = 1;
      if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); }
    },
    off() {
      if (!on) return; on = false; release(); ptr = null;
      removeEventListener('pointermove', onMove); removeEventListener('pointerdown', onDown);
      document.removeEventListener('pointerout', onLeave); removeEventListener('resize', onResize);
    }
  };
})();
