/* Background story, seen from above, built into the page itself so it scrolls with
   the content and never jumps. A car drives a road down the page after you scroll,
   at a slow set speed, trailing behind and catching up. As it passes, empty lots
   become places (a bakery, a clinic, a park), each with a rank tag of up chevrons
   that grows as the street grows. Cards and buttons pop in once the car reaches them,
   and stay. Scrolling back up changes nothing, and the car never drives back.
   Decorative only: no numbers here are data. Reduced motion shows it finished and still. */
(() => {
  window.__journey = true;
  const root = document.documentElement, body = document.body;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const nav = navigator, conn = nav.connection || {};
  const low = (nav.deviceMemory && nav.deviceMemory <= 4) || (nav.hardwareConcurrency && nav.hardwareConcurrency <= 4) || conn.saveData === true;
  if (low) root.classList.add('low');
  const TEAL = '7,176,173', NAVY = '19,34,63', LEAF = '84,170,120';
  const SPEED = 170;      // the car's top speed, px per second
  const ACCEL = 140;      // how quickly it speeds up, px per second squared
  const BRAKE = 55;       // how gently it slows down: lower is a longer, softer stop
  const DELAY = 350;      // the car waits this long after you scroll before it pulls away (ms)
  const SVGNS = 'http://www.w3.org/2000/svg';

  const REVEAL = '.card, .btn, .panel, .stats, .flow li, .stage, .empty, .step, .bm, .filters';
  const items = still ? [] : [...document.querySelectorAll('main ' + REVEAL.split(', ').join(', main '))];
  items.forEach(el => el.classList.add('rv'));
  const show = el => { if (!el._shown) { el._shown = true; el.classList.add('in'); } };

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
  /* each kind of place is drawn once, then shown as a plain picture */
  const pics = new Map();
  function pic(kind, v) {
    const key = kind.k + kind.w + 'x' + kind.h + ':' + v;
    if (pics.has(key)) return pics.get(key);
    const pad = 6, s = 2, c = document.createElement('canvas');
    c.width = (kind.w + pad * 2) * s; c.height = (kind.h + pad * 2) * s;
    const x = c.getContext('2d'); x.scale(s, s); x.translate(pad, pad);
    paint(x, kind.k, kind.w, kind.h, v);
    const url = c.toDataURL('image/png'); pics.set(key, url); return url;
  }
  // rank tags: a small white tab with 1 to 3 teal up chevrons
  const RANK = [1, 2, 3].map(n => {
    const h = 9 + n * 4;
    let chev = '';
    for (let i = 0; i < n; i++) { const y = h - 6 - i * 4; chev += `M3.5 ${y}L8 ${y - 3}L12.5 ${y}`; }
    return 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="${SVGNS}" width="16" height="${h + 4}" viewBox="0 0 16 ${h + 4}"><path d="M.5 .5H15.5V${h}L8 ${h + 3.5}L.5 ${h}Z" fill="#fff" stroke="rgba(${NAVY},.25)"/><path d="${chev}" fill="none" stroke="rgb(${TEAL})" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
  });
  const CAR = `<svg xmlns="${SVGNS}" width="30" height="20" viewBox="-15 -10 30 20" aria-hidden="true">${low ? '' : `<ellipse cx="2" cy="3" rx="13" ry="8" fill="rgba(${NAVY},.18)"/>`}<rect x="-12" y="-7" width="24" height="14" rx="4" fill="rgb(${NAVY})"/><rect x="3" y="-5" width="5" height="10" fill="rgb(${TEAL})"/><rect x="-8" y="-5" width="4" height="10" fill="rgba(255,255,255,.85)"/><rect x="11" y="-6" width="2" height="3" fill="rgba(255,240,180,.95)"/><rect x="11" y="3" width="2" height="3" fill="rgba(255,240,180,.95)"/></svg>`;

  /* ---------- the layer: absolutely placed in the page, so it scrolls with it ---------- */
  const layer = document.createElement('div');
  layer.className = 'journey'; layer.setAttribute('aria-hidden', 'true');
  body.prepend(layer);

  let W = 0, docH = 0, pts = [], lens = [], total = 0, lots = [], notes = [], wide = false;
  let roadDone = [], clipRect = null, car = null, lotNext = 0, noteNext = 0;
  function at(y) {
    if (!pts.length) return 0;
    let lo = 0, hi = pts.length - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; if (pts[m].y < y) lo = m + 1; else hi = m; }
    return lo;
  }
  function el(tag, cls, css) { const e = document.createElement(tag); if (cls) e.className = cls; if (css) Object.assign(e.style, css); return e; }

  function build() {
    layer.textContent = '';
    W = root.clientWidth;
    layer.style.height = '0px';
    docH = Math.max(root.scrollHeight, body.scrollHeight);
    layer.style.height = docH + 'px';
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
    for (let i = 1; i < way.length; i++) {
      const a = way[i - 1], b = way[i], n = Math.max(6, Math.round((b.y - a.y) / 8));
      for (let k = (i === 1 ? 0 : 1); k <= n; k++) { const u = k / n, s = (1 - Math.cos(u * Math.PI)) / 2; pts.push({ x: +(a.x + (b.x - a.x) * s).toFixed(1), y: +(a.y + (b.y - a.y) * u).toFixed(1) }); }
    }
    lens = [0]; for (let i = 1; i < pts.length; i++) lens.push(lens[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y));
    total = lens[lens.length - 1] || 1;
    const d = 'M' + pts.map(p => p.x + ' ' + p.y).join('L');

    // the road: a dashed plan for the whole way, and the paved part that grows behind the car
    const svg = document.createElementNS(SVGNS, 'svg');
    svg.setAttribute('width', W); svg.setAttribute('height', docH); svg.setAttribute('class', 'jr');
    const line = (stroke, width, extra) => { const p = document.createElementNS(SVGNS, 'path'); p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', stroke); p.setAttribute('stroke-width', width); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); if (extra) for (const k in extra) p.setAttribute(k, extra[k]); svg.appendChild(p); return p; };
    roadDone = [line('rgba(255,255,255,.92)', 16), line(`rgba(${NAVY},.05)`, 16), line(`rgba(${TEAL},.7)`, 3)];
    // the paved road is cut off at the car's height, so it can never show ahead of the car
    const defs = document.createElementNS(SVGNS, 'defs'), clip = document.createElementNS(SVGNS, 'clipPath');
    clip.setAttribute('id', 'jclip'); clipRect = document.createElementNS(SVGNS, 'rect');
    clipRect.setAttribute('x', -20); clipRect.setAttribute('y', -20); clipRect.setAttribute('width', W + 40); clipRect.setAttribute('height', 0);
    clip.appendChild(clipRect); defs.appendChild(clip); svg.insertBefore(defs, svg.firstChild);
    const paved = document.createElementNS(SVGNS, 'g'); paved.setAttribute('clip-path', 'url(#jclip)');
    roadDone.forEach(p => paved.appendChild(p)); svg.appendChild(paved);
    layer.appendChild(svg);

    // places along the road: dotted plot first, then the building with its rank tag
    seed = 11; lots = []; notes = []; lotNext = 0; noteNext = 0;
    let i = 0, n2 = 0;
    const gap = low ? 130 : 90;
    for (let y = 120; y < docH - 40; y += gap + rnd() * 70) {
      const p = pts[at(y)], outer = p.x < W / 2 ? -1 : 1;
      const kind = KINDS[i++ % KINDS.length], w = kind.w, h = kind.h;
      const room = outer < 0 ? p.x - 6 : W - p.x - 6;
      let x = p.x + outer * (16 + rnd() * 14);
      if (room < w + 22) x = p.x + (outer < 0 ? 16 : -16 - w); else if (outer < 0) x -= w;
      const v = Math.floor(rnd() * 5), tag = rnd() < .5 ? 'hired' : '+$';
      const box = el('div', 'jl', { left: x + 'px', top: (y - h / 2) + 'px', width: w + 'px', height: h + 'px' });
      const drive = el('i', 'jd');
      const dx = p.x - (x + w / 2), dy = 0;
      Object.assign(drive.style, { width: Math.abs(dx) + 'px', left: (dx < 0 ? dx + w / 2 : w / 2) + 'px', top: (h / 2 - 1.5) + 'px' });
      const img = el('img', 'jb'); img.alt = ''; img.decoding = 'async'; img.src = pic(kind, v);
      img.width = w + 12; img.height = h + 12;
      const rk = el('img', 'jk'); rk.alt = ''; rk.src = RANK[0];
      box.append(drive, img, rk);
      if (kind.name && (wide || W > 520)) { const nm = el('b', 'jn'); nm.textContent = kind.name; box.appendChild(nm); }
      let fl = null;
      if (kind.name) { fl = el('em', 'jt' + (tag === '+$' ? ' money' : '')); fl.textContent = tag; box.appendChild(fl); }
      layer.appendChild(box);
      lots.push({ at: y, box, rk, level: 0 });
    }
    if (wide) for (let y = 260; y < docH - 200 && n2 < NOTES.length; y += Math.max(420, docH / (NOTES.length + 1))) {
      const p = pts[at(y)], onLeft = p.x < W / 2;
      const nt = el('div', 'jm' + (onLeft ? '' : ' r'), onLeft ? { left: '14px', top: (y - 30) + 'px' } : { right: '14px', top: (y - 30) + 'px' });
      nt.textContent = NOTES[n2++]; layer.appendChild(nt); notes.push({ at: y, el: nt });
    }
    car = el('div', 'jc'); car.innerHTML = CAR; layer.appendChild(car);
    for (const it of items) { const r = it.getBoundingClientRect(); it._at = r.top + scrollY + Math.min(r.height * .25, 80); }
    items.sort((a, b) => a._at - b._at);
    place(head, true);
  }

  /* ---------- move the car and grow the street up to y ---------- */
  let shownCount = 0;
  function place(y, all) {
    const i = at(y);
    if (!pts[i]) return;
    // smooth position between road points, so a slow car glides instead of stepping
    const q = pts[Math.max(0, i - 1)], r0 = pts[i], span = r0.y - q.y;
    const u = span > 0 ? Math.max(0, Math.min(1, (y - q.y) / span)) : 1;
    const px = q.x + (r0.x - q.x) * u, py = Math.min(y, r0.y);
    clipRect.setAttribute('height', Math.max(0, py + 20 - 2));   // paved road stops just under the car
    const a = pts[Math.max(0, i - 3)], b = pts[Math.min(pts.length - 1, i + 3)];
    const ang = Math.atan2(b.y - a.y, b.x - a.x) || Math.PI / 2;
    car.style.transform = `translate(${(px - 15).toFixed(2)}px,${(py - 10).toFixed(2)}px) rotate(${ang.toFixed(3)}rad)`;
    for (let k = all ? 0 : Math.max(0, lotNext - 40); k < lots.length; k++) {
      const L = lots[k], d = y - L.at;
      if (d < -70) break;
      if (d >= 0 && !L.built) { L.built = true; L.box.classList.add('on'); }
      const lv = d > 900 ? 3 : d > 400 ? 2 : d >= 0 ? 1 : 0;
      if (lv > L.level) { L.level = lv; L.rk.src = RANK[lv - 1]; if (lv > 1) { L.rk.classList.remove('up'); void L.rk.offsetWidth; L.rk.classList.add('up'); } }
      if (d >= 0 && k >= lotNext) lotNext = k + 1;
    }
    while (noteNext < notes.length && y >= notes[noteNext].at) notes[noteNext++].el.classList.add('on');
    while (shownCount < items.length && y >= items[shownCount]._at) show(items[shownCount++]);
  }

  /* ---------- motion: waits for you to scroll, then drives at a set speed, only forward ---------- */
  let head = 0, target = 0, raf = 0, last = 0, moved = 0, vel = 0;
  const want = () => scrollY + innerHeight * .75;   // the car can go as far as 3/4 down the screen, never further
  function tick(now) {
    raf = 0;
    const dt = Math.min(.05, last ? (now - last) / 1000 : .016); last = now;
    let busy = false;
    if ((vel > 0 || now - moved >= DELAY) && head < target) {   // waits only from a standstill, never stops short mid-drive
      const gap = target - head;
      // ease in up to top speed, then brake early enough to ease to a stop on the spot
      // speed up gently, and never go faster than lets it roll softly to a stop at the target
      vel = Math.min(SPEED, vel + ACCEL * dt, Math.sqrt(2 * BRAKE * gap) + 3);
      head = Math.min(target, head + vel * dt);
      if (head >= target - .15) { head = target; vel = 0; }
      place(head); busy = true;
    } else if (head < target) busy = true;
    else vel = 0;
    // anything that has sat on screen for a while shows even if the car is still behind
    const vt = scrollY, vb = vt + innerHeight;
    for (let k = shownCount; k < items.length; k++) {
      const it = items[k];
      if (it._shown) continue;
      if (it._at > vb) break;
      if (it._at > vt) { it._seen = it._seen || now; busy = true; if (now - it._seen > 1800) show(it); }
    }
    if (busy) raf = requestAnimationFrame(tick); else last = 0;
  }
  function wake() { if (!raf) raf = requestAnimationFrame(tick); }
  function onScroll() { if (still) return; const t = want(); if (t > target) { target = t; moved = performance.now(); } wake(); }

  let rt = 0, lastW = 0;
  const rebuild = () => { clearTimeout(rt); rt = setTimeout(() => { build(); wake(); }, 200); };
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', () => { if (root.clientWidth !== lastW) { lastW = root.clientWidth; rebuild(); } });  // phones resize height while scrolling: ignore that
  if ('ResizeObserver' in window) new ResizeObserver(() => { if (Math.abs(Math.max(root.scrollHeight, body.scrollHeight) - docH) > 40) rebuild(); }).observe(document.querySelector('main') || body);
  document.addEventListener('focusin', ev => { const e = ev.target.closest && ev.target.closest('.rv'); if (e) show(e); });
  document.addEventListener('visibilitychange', () => { last = 0; });

  lastW = root.clientWidth;
  if (still) { head = target = 1e9; build(); place(docH, true); items.forEach(show); }
  else { head = Math.min(scrollY + 40, innerHeight * .2); target = want(); moved = performance.now() - DELAY; build(); wake(); }
  if (document.fonts) document.fonts.ready.then(() => { build(); if (still) place(docH, true); });
  setTimeout(() => { if (!pts.length) items.forEach(show); }, 2500);
})();
