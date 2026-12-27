/* Background story, seen from above: a car drives a road down the page as you scroll.
   The car has a set top speed, so it trails behind a fast scroll and catches up.
   Behind it, empty lots become places (a bakery, a clinic, a park), each with a
   rank tag of up chevrons that grows as the street grows. Cards and buttons pop in
   once the car reaches them, and stay. Scrolling back up changes nothing.
   Decorative only: no numbers here are data. Reduced motion shows it finished and still. */
(() => {
  window.__journey = true;
  const root = document.documentElement;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const nav = navigator, conn = nav.connection || {};
  const low = (nav.deviceMemory && nav.deviceMemory <= 4) || (nav.hardwareConcurrency && nav.hardwareConcurrency <= 4) || conn.saveData === true;
  if (low) root.classList.add('low');
  const TEAL = '7,176,173', NAVY = '19,34,63', INK = '14,26,36', LEAF = '84,170,120';
  const SPEED = low ? 620 : 520;          // car top speed, px per second
  const FRAME = low ? 1000 / 30 : 0;      // cap older devices at 30 frames a second

  const cv = document.createElement('canvas');
  cv.className = 'journey'; cv.setAttribute('aria-hidden', 'true');
  document.body.prepend(cv);
  const g = cv.getContext('2d', { alpha: true });

  const REVEAL = '.card, .btn, .panel, .stats, .flow li, .stage, .empty, .step, .bm, .filters';
  const items = still ? [] : [...document.querySelectorAll('main ' + REVEAL.split(', ').join(', main '))];
  items.forEach(el => el.classList.add('rv'));

  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const NOTES = ['Empty lot', 'First idea', 'First customer', 'First hire', 'Paid back', 'New street', 'Second location', 'Team of ten', 'City block'];
  const KINDS = [
    { k: 'bakery', name: 'Bakery', w: 30, h: 24 }, { k: 'house', name: '', w: 24, h: 20 },
    { k: 'cafe', name: 'Café', w: 32, h: 24 }, { k: 'repair', name: 'Repair', w: 28, h: 22 },
    { k: 'park', name: '', w: 34, h: 28 }, { k: 'clinic', name: 'Clinic', w: 32, h: 28 },
    { k: 'gym', name: 'Gym', w: 36, h: 24 }, { k: 'house', name: '', w: 22, h: 20 },
    { k: 'florist', name: 'Florist', w: 26, h: 22 }, { k: 'garage', name: 'Garage', w: 36, h: 26 },
    { k: 'lot', name: '', w: 34, h: 24 }, { k: 'market', name: 'Market', w: 38, h: 28 },
    { k: 'print', name: 'Print shop', w: 28, h: 24 }, { k: 'office', name: 'Agency', w: 30, h: 34 },
    { k: 'house', name: '', w: 24, h: 20 }, { k: 'studio', name: 'Studio', w: 30, h: 24 },
    { k: 'tutor', name: 'Tutor', w: 26, h: 22 }, { k: 'office', name: 'Offices', w: 34, h: 38 }
  ];

  let W = 0, H = 0, DPR = 1, docH = 0, pts = [], lots = [], notes = [], wide = false;
  const ease = v => 1 - Math.pow(1 - v, 3);
  const clamp = v => Math.max(0, Math.min(1, v));

  /* ---------- each place drawn once from above, kept as a small picture ---------- */
  const sprites = new Map();
  function sprite(L) {
    const key = L.kind.k + L.w + 'x' + L.h + ':' + L.v;
    let s = sprites.get(key);
    if (s) return s;
    const pad = 6, c = document.createElement('canvas');
    c.width = Math.ceil((L.w + pad * 2) * DPR); c.height = Math.ceil((L.h + pad * 2) * DPR);
    const x = c.getContext('2d'); x.scale(DPR, DPR); x.translate(pad, pad);
    paint(x, L.kind.k, L.w, L.h, L.v);
    s = { c, pad }; sprites.set(key, s); return s;
  }
  function roof(x, w, h, fill = '#fff', line = `rgba(${TEAL},.6)`) {
    if (!low) { x.fillStyle = `rgba(${NAVY},.10)`; x.fillRect(3, 3, w, h); }
    x.fillStyle = fill; x.fillRect(0, 0, w, h);
    x.strokeStyle = line; x.lineWidth = 1.2; x.strokeRect(.6, .6, w - 1.2, h - 1.2);
  }
  function awning(x, w, n) { for (let i = 0; i < n; i++) { x.fillStyle = i % 2 ? '#fff' : `rgba(${TEAL},.75)`; x.fillRect(i * w / n, 0, w / n, 5); } }
  function rrect(x, a, b, w, h, r) { x.beginPath(); if (x.roundRect) x.roundRect(a, b, w, h, r); else x.rect(a, b, w, h); }
  function paint(x, k, w, h, v) {
    const cx = w / 2, cy = h / 2, T = `rgb(${TEAL})`, N = `rgba(${NAVY},.75)`;
    x.lineCap = 'round'; x.lineJoin = 'round';
    const st = (lw, col) => { x.lineWidth = lw; x.strokeStyle = col; x.stroke(); };
    switch (k) {
      case 'bakery': // striped awning, a loaf on the roof
        roof(x, w, h); awning(x, w, 6);
        x.beginPath(); x.ellipse(cx, cy + 3, 8, 4.5, 0, 0, 7); x.fillStyle = 'rgba(214,160,92,.9)'; x.fill();
        for (let i = -1; i <= 1; i++) { x.beginPath(); x.moveTo(cx + i * 4 - 1.5, cy + 1); x.lineTo(cx + i * 4 + 1.5, cy + 5); st(1, 'rgba(255,255,255,.9)'); }
        break;
      case 'cafe': // awning, a cup, two tables out front
        roof(x, w, h - 6); awning(x, w, 6);
        x.beginPath(); x.rect(cx - 4, cy - 4, 8, 7); st(1.5, N);
        x.beginPath(); x.arc(cx + 5, cy - 1, 2.2, -1.4, 1.4); st(1.3, N);
        x.fillStyle = `rgba(${TEAL},.6)`; [w * .25, w * .75].forEach(tx => { x.beginPath(); x.arc(tx, h - 2, 2.4, 0, 7); x.fill(); });
        break;
      case 'repair': // wrench
        roof(x, w, h);
        x.beginPath(); x.moveTo(cx - 6, cy + 5); x.lineTo(cx + 3, cy - 3); st(2.4, N);
        x.beginPath(); x.arc(cx + 5, cy - 5, 3, 0.9, 5.4); st(2, N);
        break;
      case 'clinic': // cross on the roof inside a helipad ring
        roof(x, w, h);
        x.beginPath(); x.arc(cx, cy, Math.min(w, h) * .38, 0, 7); st(1, `rgba(${TEAL},.4)`);
        x.fillStyle = T; x.fillRect(cx - 2, cy - 7, 4, 14); x.fillRect(cx - 7, cy - 2, 14, 4);
        break;
      case 'gym': // dumbbell
        roof(x, w, h);
        x.beginPath(); x.moveTo(cx - 8, cy); x.lineTo(cx + 8, cy); st(2, N);
        x.fillStyle = N; [-10, 7.5].forEach(dx => x.fillRect(cx + dx, cy - 5, 2.5, 10));
        break;
      case 'florist': // a flower on the roof, flower boxes out front
        roof(x, w, h - 5);
        x.fillStyle = `rgba(${LEAF},.5)`; x.fillRect(1, h - 5, w - 2, 4);
        for (let i = 0; i < 4; i++) { x.fillStyle = i % 2 ? 'rgba(232,120,150,.85)' : 'rgba(250,190,70,.9)'; x.beginPath(); x.arc(4 + i * (w - 8) / 3, h - 3, 2, 0, 7); x.fill(); }
        x.fillStyle = 'rgba(232,120,150,.7)';
        for (let a = 0; a < 5; a++) { const r = a * 1.2566; x.beginPath(); x.arc(cx + Math.cos(r) * 3, cy - 2 + Math.sin(r) * 3, 2.2, 0, 7); x.fill(); }
        x.beginPath(); x.arc(cx, cy - 2, 1.6, 0, 7); x.fillStyle = 'rgb(250,190,70)'; x.fill();
        break;
      case 'garage': // two bay doors and a car out front
        roof(x, w, h - 8);
        x.fillStyle = `rgba(${NAVY},.15)`; x.fillRect(4, h - 13, w / 2 - 6, 4); x.fillRect(w / 2 + 2, h - 13, w / 2 - 6, 4);
        x.fillStyle = `rgba(${TEAL},.8)`; rrect(x, 5, h - 7, 11, 6, 2); x.fill();
        break;
      case 'market': // rows of stalls
        roof(x, w, h, 'rgba(255,255,255,.95)');
        for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { x.fillStyle = (i + j) % 2 ? `rgba(${TEAL},.35)` : 'rgba(250,190,70,.55)'; x.fillRect(4 + i * (w - 8) / 3, 4 + j * (h - 8) / 2, (w - 8) / 3 - 2, (h - 8) / 2 - 2); }
        break;
      case 'print': // a stack of printed sheets
        roof(x, w, h);
        x.strokeStyle = N; x.lineWidth = 1;
        [[3, -2], [0, 0]].forEach(([dx, dy]) => { x.fillStyle = '#fff'; x.fillRect(cx - 5 + dx, cy - 6 + dy, 10, 12); x.strokeRect(cx - 5 + dx, cy - 6 + dy, 10, 12); });
        x.fillStyle = `rgba(${TEAL},.8)`; x.fillRect(cx - 3, cy - 3, 6, 1.5); x.fillRect(cx - 3, cy, 6, 1.5);
        break;
      case 'office': // tower roof with lit windows
        roof(x, w, h, `rgba(${NAVY},.85)`, `rgb(${NAVY})`);
        for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) { x.fillStyle = (i * 7 + j * 3 + v) % 3 ? `rgba(${TEAL},.85)` : 'rgba(255,255,255,.25)'; x.fillRect(4 + i * (w - 8) / 3, 4 + j * (h - 8) / 4, (w - 8) / 3 - 3, (h - 8) / 4 - 3); }
        break;
      case 'studio': // play button
        roof(x, w, h);
        x.beginPath(); x.arc(cx, cy, 7, 0, 7); st(1.2, `rgba(${TEAL},.5)`);
        x.beginPath(); x.moveTo(cx - 2.5, cy - 4); x.lineTo(cx + 4.5, cy); x.lineTo(cx - 2.5, cy + 4); x.closePath(); x.fillStyle = T; x.fill();
        break;
      case 'tutor': // open book
        roof(x, w, h);
        x.beginPath(); x.moveTo(cx, cy - 4); x.quadraticCurveTo(cx - 4, cy - 6, cx - 8, cy - 4); x.lineTo(cx - 8, cy + 4); x.quadraticCurveTo(cx - 4, cy + 2, cx, cy + 4); x.quadraticCurveTo(cx + 4, cy + 2, cx + 8, cy + 4); x.lineTo(cx + 8, cy - 4); x.quadraticCurveTo(cx + 4, cy - 6, cx, cy - 4); x.closePath(); x.fillStyle = '#fff'; x.fill(); st(1.2, N);
        x.beginPath(); x.moveTo(cx, cy - 4); x.lineTo(cx, cy + 4); st(1, N);
        break;
      case 'house': // pitched roof from above and a small yard
        x.fillStyle = `rgba(${LEAF},.18)`; x.fillRect(-3, -3, w + 6, h + 6);
        roof(x, w, h, v % 2 ? 'rgba(255,255,255,.95)' : 'rgba(226,240,240,.95)');
        x.beginPath(); x.moveTo(0, 0); x.lineTo(w * .3, cy); x.lineTo(0, h); x.moveTo(w, 0); x.lineTo(w * .7, cy); x.lineTo(w, h); x.moveTo(w * .3, cy); x.lineTo(w * .7, cy); st(1, `rgba(${NAVY},.25)`);
        break;
      case 'park': // grass, a path, trees
        x.fillStyle = `rgba(${LEAF},.22)`; rrect(x, 0, 0, w, h, 6); x.fill();
        x.beginPath(); x.moveTo(0, h * .7); x.quadraticCurveTo(cx, h * .2, w, h * .55); st(2, 'rgba(255,255,255,.9)');
        [[.22, .3], [.7, .78], [.8, .25], [.35, .8]].forEach(([a, b], i) => { x.beginPath(); x.arc(w * a, h * b, 3.6 + (i % 2), 0, 7); x.fillStyle = `rgba(${LEAF},.75)`; x.fill(); });
        break;
      default: // parking lot
        x.fillStyle = `rgba(${NAVY},.06)`; x.fillRect(0, 0, w, h);
        for (let i = 1; i < 5; i++) { x.beginPath(); x.moveTo(i * w / 5, 0); x.lineTo(i * w / 5, h * .4); x.moveTo(i * w / 5, h); x.lineTo(i * w / 5, h * .6); st(1, 'rgba(255,255,255,.95)'); }
        x.fillStyle = `rgba(${TEAL},.6)`; x.fillRect(w * .2 + 2, 2, w / 5 - 4, h * .35);
    }
  }
  // rank tag: up chevrons on a small white tab above each place
  function rank(cx, top, n, a) {
    const tw = 16, th = 7 + n * 4;
    g.globalAlpha = a;
    g.fillStyle = 'rgba(255,255,255,.96)'; g.strokeStyle = `rgba(${NAVY},.25)`; g.lineWidth = 1;
    g.beginPath(); g.moveTo(cx - tw / 2, top - th); g.lineTo(cx + tw / 2, top - th); g.lineTo(cx + tw / 2, top - 2); g.lineTo(cx, top + 2); g.lineTo(cx - tw / 2, top - 2); g.closePath(); g.fill(); g.stroke();
    g.strokeStyle = `rgb(${TEAL})`; g.lineWidth = 2; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath();
    for (let i = 0; i < n; i++) { const y = top - 3 - i * 4; g.moveTo(cx - 4.5, y); g.lineTo(cx, y - 3); g.lineTo(cx + 4.5, y); }
    g.stroke(); g.globalAlpha = 1;
  }

  /* ---------- layout ---------- */
  function at(y) {
    if (!pts.length) return { x: W / 2, y, i: 0 };
    let lo = 0, hi = pts.length - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; if (pts[m].y < y) lo = m + 1; else hi = m; }
    return { x: pts[lo].x, y: pts[lo].y, i: lo };
  }
  function layout() {
    DPR = low ? 1 : Math.min(devicePixelRatio || 1, 1.75);
    sprites.clear();
    W = innerWidth; H = innerHeight;
    cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR); cv.style.width = W + 'px'; cv.style.height = H + 'px';
    docH = root.scrollHeight;
    const wrap = document.querySelector('main .wrap');
    const left = wrap ? wrap.getBoundingClientRect().left + 18 : 18;
    wide = left > 110;
    const gutter = wide ? left / 2 : 9;
    let secs = [...document.querySelectorAll('main > *')].filter(s => s.offsetHeight > 40);
    if (secs.length < 4) secs = [...document.querySelectorAll('main h2, main h3, main .note, main nav')].filter(s => s.offsetHeight > 0);
    const way = [{ x: W / 2, y: 0 }];
    secs.forEach((s, i) => { const r = s.getBoundingClientRect(); way.push({ x: i % 2 ? W - gutter : gutter, y: r.top + scrollY + r.height / 2 }); });
    way.push({ x: W / 2, y: docH });
    way.sort((a, b) => a.y - b.y);
    pts = [];
    const stepY = low ? 10 : 6;
    for (let i = 1; i < way.length; i++) {
      const a = way[i - 1], b = way[i];
      const n = Math.max(6, Math.round((b.y - a.y) / stepY));
      for (let k = (i === 1 ? 0 : 1); k <= n; k++) { const u = k / n, s = (1 - Math.cos(u * Math.PI)) / 2; pts.push({ x: a.x + (b.x - a.x) * s, y: a.y + (b.y - a.y) * u }); }
    }
    seed = 11; lots = []; notes = [];
    let i = 0, note = 0;
    const gap = low ? 130 : 85;
    for (let y = 120; y < docH - 40; y += gap + rnd() * 70) {
      const p = at(y), outer = p.x < W / 2 ? -1 : 1;
      const kind = KINDS[i++ % KINDS.length], w = kind.w, h = kind.h;
      const room = outer < 0 ? p.x - 6 : W - p.x - 6;
      let x = p.x + outer * (16 + rnd() * 14);
      if (room < w + 22) x = p.x + (outer < 0 ? 16 : -16 - w); else if (outer < 0) x -= w;
      lots.push({ x, y: y - h / 2, w, h, at: y, kind, v: Math.floor(rnd() * 5), tag: rnd() < .5 ? 'hired' : '+$', px: p.x, py: y });
    }
    if (wide) for (let y = 260; y < docH - 200 && note < NOTES.length; y += Math.max(420, docH / (NOTES.length + 1))) {
      const p = at(y); notes.push({ text: NOTES[note++], x: p.x < W / 2 ? 14 : W - 14, align: p.x < W / 2 ? 'left' : 'right', y: y - 26, at: y });
    }
    for (const el of items) { const r = el.getBoundingClientRect(); el._at = r.top + scrollY + Math.min(r.height * .25, 80); }
  }

  /* ---------- one frame ---------- */
  function path(from, to, top, bot) {
    g.beginPath(); let s = false;
    for (let i = from; i <= to && i < pts.length; i++) { const p = pts[i]; if (p.y < top) continue; if (p.y > bot) break; if (s) g.lineTo(p.x, p.y); else { g.moveTo(p.x, p.y); s = true; } }
  }
  function draw() {
    const off = scrollY;
    g.setTransform(DPR, 0, 0, DPR, 0, 0);
    g.clearRect(0, 0, W, H);
    g.translate(0, -off);
    const top = off - 60, bot = off + H + 60, hp = at(head);
    g.lineCap = 'round'; g.lineJoin = 'round';
    path(hp.i, pts.length - 1, top, bot);              // road still ahead
    g.strokeStyle = `rgba(${NAVY},.12)`; g.lineWidth = 2; g.setLineDash([3, 9]); g.stroke(); g.setLineDash([]);
    path(0, hp.i, top, bot);                           // road travelled
    g.strokeStyle = 'rgba(255,255,255,.92)'; g.lineWidth = 16; g.stroke();
    g.strokeStyle = `rgba(${NAVY},.05)`; g.stroke();
    g.strokeStyle = `rgba(${TEAL},.7)`; g.lineWidth = 3; g.stroke();
    g.textBaseline = 'middle';
    for (const L of lots) {
      if (L.y + L.h + 14 < top || L.y - 40 > bot) continue;
      const d = head - L.at;
      if (d < -70) continue;
      if (d < 0) { g.setLineDash([3, 4]); g.strokeStyle = `rgba(${NAVY},.18)`; g.lineWidth = 1; g.strokeRect(L.x, L.y, L.w, L.h); g.setLineDash([]); continue; }
      const b = ease(clamp(d / 50)), cx = L.x + L.w / 2, cy = L.y + L.h / 2;
      g.strokeStyle = `rgba(${NAVY},${.12 * b})`; g.lineWidth = 3;
      g.beginPath(); g.moveTo(L.px, L.py); g.lineTo(cx, cy); g.stroke();
      const sp = sprite(L), sc = .6 + .4 * b, sw = (L.w + sp.pad * 2) * sc, sh = (L.h + sp.pad * 2) * sc;
      g.globalAlpha = b; g.drawImage(sp.c, cx - sw / 2, cy - sh / 2, sw, sh); g.globalAlpha = 1;
      if (d > 35) {
        // one chevron when it opens, more as the street keeps growing past it
        rank(cx, L.y - 3, d > 900 ? 3 : d > 400 ? 2 : 1, clamp((d - 35) / 30));
        if (L.kind.name && (wide || W > 520)) {
          g.font = '600 9px "JetBrains Mono", monospace'; g.textAlign = 'center';
          g.fillStyle = `rgba(${INK},${.45 * clamp((d - 45) / 30)})`;
          g.fillText(L.kind.name.toUpperCase(), cx, L.y + L.h + 10);
        }
        const f = clamp((d - 80) / 100);
        if (L.kind.name && f > 0 && f < 1) {
          g.globalAlpha = Math.sin(f * Math.PI);
          g.fillStyle = L.tag === '+$' ? `rgb(${TEAL})` : `rgba(${NAVY},.8)`;
          g.font = '700 11px "JetBrains Mono", monospace'; g.textAlign = 'center';
          g.fillText(L.tag, cx + 16, L.y - 20 - f * 24); g.globalAlpha = 1;
        }
      }
    }
    g.font = '600 11px "JetBrains Mono", monospace';
    for (const n of notes) {
      const v = clamp((head - n.at) / 60);
      if (!v || n.y < top || n.y > bot) continue;
      g.globalAlpha = v; g.textAlign = n.align; g.fillStyle = `rgba(${NAVY},.55)`;
      g.fillText(n.text.toUpperCase(), n.x, n.y);
      g.fillStyle = `rgb(${TEAL})`; g.fillRect(n.align === 'left' ? n.x : n.x - 18, n.y + 9, 18, 2);
      g.globalAlpha = 1;
    }
    if (hp.y > top && hp.y < bot) {                    // the car, facing along the road
      const a = pts[Math.max(0, hp.i - 3)], c = pts[Math.min(pts.length - 1, hp.i + 3)];
      g.save(); g.translate(hp.x, hp.y); g.rotate(Math.atan2(c.y - a.y, c.x - a.x) || Math.PI / 2);
      if (!low) { g.fillStyle = `rgba(${NAVY},.18)`; g.beginPath(); g.ellipse(2, 3, 13, 8, 0, 0, 7); g.fill(); }
      g.fillStyle = `rgb(${NAVY})`; rrect(g, -12, -7, 24, 14, 4); g.fill();
      g.fillStyle = `rgb(${TEAL})`; g.fillRect(3, -5, 5, 10);
      g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(-8, -5, 4, 10);
      g.fillStyle = 'rgba(255,240,180,.95)'; g.fillRect(11, -6, 2, 3); g.fillRect(11, 3, 2, 3);
      g.restore();
    }
  }

  /* ---------- motion: a car with a set top speed that only goes forward ---------- */
  let head = 0, target = 0, raf = 0, last = 0, lastDraw = 0, dirty = true;
  const want = () => scrollY + H * .72;
  function reveal(now) {
    let waiting = false;
    const vt = scrollY, vb = vt + H;
    for (const el of items) {
      if (el._shown) continue;
      if (head >= el._at) { el._shown = true; el.classList.add('in'); continue; }
      // never keep something hidden for long while it sits on screen
      if (el._at > vt && el._at < vb) {
        el._seen = el._seen || now; waiting = true;
        if (now - el._seen > 1600) { el._shown = true; el.classList.add('in'); }
      } else el._seen = 0;
    }
    return waiting;
  }
  function tick(now) {
    raf = 0;
    const dt = Math.min(.05, last ? (now - last) / 1000 : .016); last = now;
    const gap = target - head;
    if (gap > .5) {
      // lazy start and a gentle stop, never faster than SPEED
      head += Math.min(gap, SPEED * dt, Math.max(40 * dt, gap * 3 * dt));
      dirty = true;
    } else if (gap > 0) { head = target; dirty = true; }
    const waiting = reveal(now);
    if (dirty && (!FRAME || now - lastDraw >= FRAME)) { draw(); lastDraw = now; dirty = false; }
    if (head < target || dirty || waiting) raf = requestAnimationFrame(tick);
    else last = 0;
  }
  function wake() { if (!raf) raf = requestAnimationFrame(tick); }
  function onScroll() { if (!still) target = Math.max(target, want()); dirty = true; wake(); }
  function relayout() { layout(); if (still) head = target = docH; else target = Math.max(target, want()); dirty = true; wake(); }

  addEventListener('scroll', onScroll, { passive: true });
  let rt = 0;
  const later = () => { clearTimeout(rt); rt = setTimeout(relayout, 150); };
  addEventListener('resize', later);
  if ('ResizeObserver' in window) new ResizeObserver(() => { if (Math.abs(root.scrollHeight - docH) > 4) later(); }).observe(document.body);
  document.addEventListener('focusin', ev => { const el = ev.target.closest && ev.target.closest('.rv'); if (el) { el._shown = true; el.classList.add('in'); } });
  document.addEventListener('visibilitychange', () => { last = 0; });

  layout();
  if (still) { head = target = docH; draw(); }
  else { head = Math.min(scrollY + 40, H * .2); target = want(); wake(); }
  if (document.fonts) document.fonts.ready.then(relayout);
  setTimeout(() => { if (!pts.length) items.forEach(el => el.classList.add('in')); }, 2500);
})();
