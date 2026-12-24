/* Christmas decoration (December only; app.js loads this file only while the lights are on).
   Home: a string of glass bulbs hangs in swags under the header, drops in, flickers on and swings when the
   cursor brushes it, with a soft spill of colour on the page and a Santa hat on the u of "I'm Vasu."
   Every page: light snow. Turning off: the bulbs switch off left to right, the string lifts away, the snow fades. */
(() => {
  const root = document.documentElement;
  const rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)');
  const COLS = ['#ff4d4d', '#ffc43d', '#3ddc84', '#4d9dff'];
  // Size of the string. Phones (under 768px, where the title drops to 48px) get the same string at 55%:
  // swags 150px wide dipping 14px, so the lowest bulb ends about 27px under the header, clear of "Hello!".
  let SPAN = 240, SAG = 34, SC = 1, X0 = -60;
  const fit = W => { const ph = W < 768; SPAN = ph ? 150 : 240; SAG = ph ? 14 : 34; SC = ph ? .55 : 1; X0 = ph ? -30 : -60; };
  let cv = null, raf = 0, last = 0, on = false, leaving = null, frame = 0, dt = 0;
  let waiting = false, dropY, dropV, landed, landT, sagOff, sagV, sagA, ang, flakes, ptr = null, prev = null;

  const hash = a => { const s = Math.sin(a * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return 'rgba(' + (n >> 16) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')'; };
  const home = () => document.querySelector('.hat-u');
  const navBottom = () => { const n = document.querySelector('.nav'); return n ? Math.max(0, n.getBoundingClientRect().bottom) : 0; };
  // Start-up flicker, like PostHog's lights: once the string lands it stutters on and off for about a second, then stays lit.
  const flick = (t, j) => {
    if (t > 1.15) return 1; const u = t - hash(j) * .05;
    const seq = [[0, 0], [.04, 1], [.09, .08], [.18, .9], [.23, 0], [.40, .7], [.45, .12], [.54, 1], [.64, .35], [.70, 1], [.84, .75], [.90, 1]];
    let v = 0; for (const q of seq) if (u >= q[0]) v = q[1];
    return v * (.85 + .15 * hash(j * 3.1 + Math.floor(u * 30)));
  };
  const bulbs = W => {
    const out = [];
    for (let x0 = X0; x0 < W + SPAN; x0 += SPAN)
      for (let k = 1; k < 6; k++) { const u = k / 6; out.push({ x: x0 + u * SPAN, u, side: u < .5 ? -1 : 1, c: COLS[out.length % 4], ph: (out.length * 2.39) % 6.28, sp: .6 + ((out.length * 7) % 5) * .15 }); }
    return out;
  };
  const flake = (W, H, top) => ({ x: Math.random() * W, y: top ? -10 - Math.random() * H * .9 : Math.random() * H, r: .7 + Math.random() * 1.6, vy: 14 + Math.random() * 26, ph: Math.random() * 6.3, sw: .4 + Math.random() * .9, a: .35 + Math.random() * .5 });

  function reset(drop) {
    dropY = drop ? -95 : 0; dropV = 0; landed = !drop; landT = drop ? null : -1e9;
    sagOff = 0; sagV = 0; sagA = 0; ang = null; flakes = null;
  }

  function push(j, x, y) {
    // A bulb hangs from its socket at (x, y); its glass is the 14px below. If the cursor passes through it this frame, swing it.
    const P = ptr, Q = prev; if (!P || !Q || !landed) return;
    const cx = x, cy = y + 14 * SC, dx = P.x - Q.x, dy = P.y - Q.y, L2 = dx * dx + dy * dy;
    let t = L2 ? ((cx - Q.x) * dx + (cy - Q.y) * dy) / L2 : 0; t = Math.max(0, Math.min(1, t));
    const ex = Q.x + t * dx - cx, ey = Q.y + t * dy - cy;
    if (ex * ex + ey * ey > 169 * SC * SC) return;
    const q = ang[j]; if (q.hit === frame) return; q.hit = frame;
    q.v -= Math.max(-3, Math.min(3, dx / Math.max(dt, .008) * .0025));
  }

  function snow(c, W, H, t, still, k) {
    if (!flakes) { const n = Math.min(140, Math.round(90 * W * H / (1440 * 900))); flakes = []; for (let i = 0; i < n; i++) flakes.push(flake(W, H, landT === null)); }
    const col = root.dataset.theme === 'light' ? '120,108,92' : '255,255,255';
    for (const p of flakes) {
      if (!still) {
        p.y += p.vy * dt * (p.y < 0 ? 2.2 : 1); p.x += Math.sin(t / 1000 * p.sw + p.ph) * 12 * dt + 4 * dt;
        if (p.y > H + 4) { if (leaving) p.gone = true; else Object.assign(p, flake(W, H, false), { y: -6 }); }
        if (p.x > W + 4) p.x = -4;
      }
      if (p.gone || (leaving && p.y < 0)) continue;
      c.beginPath(); c.arc(p.x, p.y, p.r, 0, 6.283); c.fillStyle = 'rgba(' + col + ',' + p.a * (leaving ? Math.max(0, 1 - k) : 1) + ')'; c.fill();
    }
  }

  function lights(c, W, H, now, still, k, fa) {
    fit(W); const B = bulbs(W);
    if (!ang || ang.length !== B.length) ang = B.map(() => ({ a: 0, v: 0 }));
    // Physics: the string falls, the hooks catch it under the header, the swags stretch and spring back, every bulb swings.
    if (still) { dropY = 0; landed = true; landT = -1e9; sagOff = sagV = sagA = 0; ang.forEach(q => { q.a = 0; q.v = 0; }); }
    else for (let i = 0, h = dt / 4; i < 4; i++) {
      if (!landed) { dropV += 2600 * h; dropY += dropV * h;
        if (dropY >= 0) { dropY = 0; landed = true; landT = now; sagV = dropV * .34; ang.forEach(q => { q.v += (Math.random() - .5) * 7; }); } }
      const pv = sagV; sagV += (-170 * sagOff - 5.5 * sagV) * h; sagOff += sagV * h; sagA = (sagV - pv) / h;
      B.forEach((b, j) => { const q = ang[j]; q.v += (-42 * q.a - 2.6 * q.v - sagA * .0016 * b.side) * h; q.a += q.v * h; });
    }
    const nb = navBottom(), base = 44 - (window.scrollY || 0);   // hangs from the header's bottom edge and scrolls with the page
    const lift = leaving && !still ? 14 * Math.pow(Math.max(0, k - .55) / .45, 2) : 0;
    const top = base + dropY - lift, sag = SAG + sagOff - lift * .5;
    if (top + 2 * sag + 60 < nb) return;   // scrolled out of sight
    const light = root.dataset.theme === 'light';
    const litOf = j => (leaving ? 1 : (landed && landT !== null ? flick((now - landT) / 1000, j) : 0));
    const offOf = b => leaving ? Math.max(0, Math.min(1, (k * 1.2 - b.x / W * .45) / .18)) : 0;
    c.save(); c.beginPath(); c.rect(0, nb, W, H); c.clip(); c.globalAlpha = fa;
    // Light spill: each bulb throws a faint pool of its colour on the page, and the string warms the top with a soft band.
    let sum = 0; c.save(); c.globalCompositeOperation = light ? 'source-over' : 'lighter';
    B.forEach((b, j) => {
      const lit = litOf(j) * (1 - offOf(b)); sum += lit; if (lit < .02) return;
      const by = top + 4 * sag * b.u * (1 - b.u) + 16 * SC, r = (light ? 80 : 110) * (SC < 1 ? .7 : 1), g = c.createRadialGradient(b.x, by, 0, b.x, by, r);
      g.addColorStop(0, rgba(b.c, (light ? .05 : .11) * lit)); g.addColorStop(.4, rgba(b.c, (light ? .02 : .04) * lit)); g.addColorStop(1, rgba(b.c, 0));
      c.fillStyle = g; c.beginPath(); c.arc(b.x, by, r, 0, 6.283); c.fill();
    });
    const m = sum / B.length, band = c.createLinearGradient(0, base, 0, base + 240);
    band.addColorStop(0, (light ? 'rgba(255,180,90,' : 'rgba(255,205,150,') + .05 * m + ')'); band.addColorStop(1, 'rgba(255,205,150,0)');
    c.fillStyle = band; c.fillRect(0, base, W, 240); c.restore();
    // wire
    c.strokeStyle = light ? '#3b342d' : '#050505'; c.lineWidth = SC < 1 ? 1.2 : 1.6; c.beginPath();
    for (let x0 = X0; x0 < W + SPAN; x0 += SPAN) { c.moveTo(x0, top); c.quadraticCurveTo(x0 + SPAN / 2, top + 2 * sag, x0 + SPAN, top); }
    c.stroke();
    B.forEach((b, j) => {
      const off = offOf(b), lit = litOf(j);
      const tw = (still ? 1 : .72 + .28 * Math.sin(now / 1000 * b.sp * 2.2 + b.ph)) * (1 - off * .85) * lit;
      const by = top + 4 * sag * b.u * (1 - b.u); push(j, b.x, by);
      c.save(); c.translate(b.x, by); c.rotate(Math.atan(4 * sag * (1 - 2 * b.u) / SPAN) * .5 + ang[j].a); c.scale(SC, SC);
      const g = c.createRadialGradient(0, 15, 0, 0, 15, 22);
      g.addColorStop(0, rgba(b.c, (light ? .3 : .45) * tw)); g.addColorStop(.35, rgba(b.c, (light ? .08 : .12) * tw)); g.addColorStop(1, rgba(b.c, 0));
      c.globalCompositeOperation = light ? 'source-over' : 'lighter'; c.fillStyle = g; c.beginPath(); c.arc(0, 15, 22, 0, 6.283); c.fill();
      c.globalCompositeOperation = 'source-over';
      c.fillStyle = light ? '#2f4a36' : '#1d3324'; c.beginPath(); c.roundRect(-3.5, 0, 7, 7, 1.5); c.fill();   // socket
      c.globalAlpha = (.55 + .45 * tw) * fa;
      c.fillStyle = lit < .2 ? (light ? '#a7a299' : '#55564f') : b.c;   // glass
      c.beginPath(); c.moveTo(-4.5, 7); c.bezierCurveTo(-7, 12, -6, 21, 0, 23); c.bezierCurveTo(6, 21, 7, 12, 4.5, 7); c.closePath(); c.fill();
      c.globalAlpha = .55 * tw * fa; c.fillStyle = '#fff'; c.beginPath(); c.ellipse(-1.8, 12, 1.2, 3.2, -.2, 0, 6.283); c.fill();
      c.restore();
    });
    c.restore();
  }

  function tick(now) {
    raf = requestAnimationFrame(tick);
    dt = Math.min(.05, (now - last) / 1000); last = now; frame++;
    const W = innerWidth, H = innerHeight, d = window.devicePixelRatio || 1;
    if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); flakes = null; }
    const c = cv.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const still = !!(rm && rm.matches);
    let k = 0, fa = 1;
    if (leaving) {
      k = (now - leaving) / 1000 / (still ? .25 : 1.2);
      if (k >= 1) { stop(); return; }
      fa = Math.max(0, Math.min(1, (1 - k) / .4));
    }
    if (waiting && !root.classList.contains('vt-land') && now > 250) {
      waiting = false; const f = flakes; reset(true); flakes = f; root.classList.add('fest-on'); hatIn(true);
    }
    snow(c, W, H, now, still, k);
    if (home() && !waiting) lights(c, W, H, now, still, k, fa);
    prev = ptr;
  }

  function stop() { cancelAnimationFrame(raf); raf = 0; leaving = null; if (cv) cv.remove(); cv = null; }

  const move = e => { ptr = { x: e.clientX, y: e.clientY }; };
  addEventListener('pointermove', move, { passive: true });
  document.addEventListener('pointerleave', () => { ptr = prev = null; });

  // The hat is part of the Home page (build.py), shown by html.fest-on, so it rises in with the text on a page change.
  // It only drops in when the visitor turns the lights on, and lifts away when they turn them off.
  const hatEl = () => document.querySelector('.xhat');
  function hatIn(animate) {
    const h = hatEl(); if (!h) return;
    clearTimeout(hatT); h.classList.remove('out', 'drop');
    if (animate) { void h.getBoundingClientRect(); h.classList.add('drop'); }
  }
  let hatT = 0;

  window.vgFestive = {
    // user: true when the visitor just clicked the button. The string drops in on a click and on the first Home
    // visit of a session; after that it is simply there, so moving between pages doesn't replay it.
    on(user, drop) {
      if (on && !leaving) return;
      on = true; leaving = null;
      if (drop && home()) { try { sessionStorage.setItem('vg-fest-drop', '1'); } catch (_) {} }
      reset(drop);
      // On a landing, wait for the page's intro (html.vt-land) to finish before the string and hat drop in.
      waiting = !!drop && !user;
      if (!cv) { cv = document.createElement('canvas'); cv.className = 'fx'; cv.setAttribute('aria-hidden', 'true'); document.body.appendChild(cv); }
      if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); }
      if (!waiting) { root.classList.add('fest-on'); hatIn(!!user); }
    },
    off() {
      if (!on) return; on = false;
      leaving = performance.now();
      const h = hatEl(); if (h) { h.classList.remove('drop'); h.classList.add('out'); }
      hatT = setTimeout(() => { root.classList.remove('fest-on'); if (h) h.classList.remove('out'); }, 450);
    }
  };
})();
