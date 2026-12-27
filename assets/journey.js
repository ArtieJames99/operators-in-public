/* Background story, seen from above: a route travels down the page as you scroll.
   A small car leads it. Behind it, empty lots become buildings, shops open,
   roads branch off, and short milestone notes appear in the empty space.
   Cards and buttons pop in once the route reaches them.
   Decorative only: no numbers here are data. Reduced motion shows it finished and still. */
(() => {
  window.__journey = true;
  const root = document.documentElement;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const TEAL = '7,176,173', NAVY = '19,34,63', INK = '14,26,36';
  const cv = document.createElement('canvas');
  cv.className = 'journey'; cv.setAttribute('aria-hidden', 'true');
  document.body.prepend(cv);
  const g = cv.getContext('2d');

  // things that pop in when the route reaches them
  const REVEAL = '.card, .btn, .panel, .stats, .flow li, .stage, .empty, .step, .bm, .filters';
  const items = still ? [] : [...document.querySelectorAll('main ' + REVEAL.split(', ').join(', main '))];
  items.forEach(el => el.classList.add('rv'));

  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const NOTES = ['Empty lot', 'First idea', 'First customer', 'First hire', 'Paid back', 'New street', 'Second location', 'Team of ten', 'City block'];
  const SHOPS = ['Bakery', 'Repair', 'Studio', 'Café', 'Clinic', 'Print shop', 'Agency', 'Gym', 'Florist', 'Garage', 'Market', 'Tutor'];

  let W = 0, H = 0, DPR = 1, docH = 0, pts = [], lots = [], notes = [], gutter = 12, wide = false;

  const ease = v => 1 - Math.pow(1 - v, 3);
  const clamp = v => Math.max(0, Math.min(1, v));
  const pop = v => { const c = 1.7; return 1 + (c + 1) * Math.pow(v - 1, 3) + c * Math.pow(v - 1, 2); };

  function layout() {
    DPR = Math.min(devicePixelRatio || 1, 2);
    W = innerWidth; H = innerHeight;
    cv.width = W * DPR; cv.height = H * DPR; cv.style.width = W + 'px'; cv.style.height = H + 'px';
    docH = root.scrollHeight;
    const wrap = document.querySelector('main .wrap');
    const left = wrap ? wrap.getBoundingClientRect().left + 18 : 18;
    wide = left > 110;
    gutter = wide ? left / 2 : 9;
    // waypoints: alternate sides at each section's middle, centre at the very top
    let secs = [...document.querySelectorAll('main > *')].filter(s => s.offsetHeight > 40);
    if (secs.length < 4) secs = [...document.querySelectorAll('main h2, main h3, main .note, main nav')].filter(s => s.offsetHeight > 0);
    const way = [{ x: W / 2, y: 0 }];
    secs.forEach((s, i) => {
      const r = s.getBoundingClientRect(), y = r.top + scrollY + r.height / 2;
      way.push({ x: i % 2 ? W - gutter : gutter, y });
    });
    way.push({ x: W / 2, y: docH });
    // smooth S-curves between waypoints, sampled by y
    pts = [];
    for (let i = 1; i < way.length; i++) {
      const a = way[i - 1], b = way[i];
      const n = Math.max(8, Math.round((b.y - a.y) / 6));
      for (let k = (i === 1 ? 0 : 1); k <= n; k++) {
        const u = k / n, s = (1 - Math.cos(u * Math.PI)) / 2;
        pts.push({ x: a.x + (b.x - a.x) * s, y: a.y + (b.y - a.y) * u });
      }
    }
    // lots and notes along the route, on its outer side or in open space
    seed = 11; lots = []; notes = [];
    let shop = 0, note = 0;
    for (let y = 120; y < docH - 40; y += 70 + rnd() * 70) {
      const p = at(y), outer = p.x < W / 2 ? -1 : 1;
      const room = outer < 0 ? p.x - 6 : W - p.x - 6;
      const w = 18 + rnd() * 26, h = 14 + rnd() * 22;
      let x = p.x + outer * (14 + rnd() * 18);
      if (room < w + 20) x = p.x + (outer < 0 ? 16 : -16 - w); // tight: put it on the inner side
      else if (outer < 0) x -= w;
      const isShop = rnd() < .45;
      lots.push({ x, y: y - h / 2, w, h, at: y, shop: isShop ? SHOPS[shop++ % SHOPS.length] : null, tag: rnd() < .5 ? 'hired' : '+$', px: p.x, py: y });
    }
    if (wide) {
      for (let y = 260; y < docH - 200 && note < NOTES.length; y += Math.max(420, docH / (NOTES.length + 1))) {
        const p = at(y);
        notes.push({ text: NOTES[note++], x: p.x < W / 2 ? 14 : W - 14, align: p.x < W / 2 ? 'left' : 'right', y: y - 26, at: y });
      }
    }
    // reveal thresholds
    for (const el of items) {
      const r = el.getBoundingClientRect();
      el._at = r.top + scrollY + Math.min(r.height * .25, 80);
    }
  }

  function at(y) {
    if (!pts.length) return { x: W / 2, y, i: 0 };
    let lo = 0, hi = pts.length - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; if (pts[m].y < y) lo = m + 1; else hi = m; }
    return { x: pts[lo].x, y: pts[lo].y, i: lo };
  }

  function draw(head) {
    const off = scrollY;
    g.setTransform(DPR, 0, 0, DPR, 0, 0);
    g.clearRect(0, 0, W, H);
    g.translate(0, -off);
    const top = off - 40, bot = off + H + 40;
    const hp = at(head);
    // planned route ahead: faint dashes
    g.lineCap = 'round'; g.lineJoin = 'round';
    g.strokeStyle = `rgba(${NAVY},.12)`; g.lineWidth = 2; g.setLineDash([3, 9]);
    g.beginPath(); let started = false;
    for (let i = hp.i; i < pts.length; i++) { const p = pts[i]; if (p.y < top) continue; if (p.y > bot) break; started ? g.lineTo(p.x, p.y) : (g.moveTo(p.x, p.y), started = true); }
    g.stroke(); g.setLineDash([]);
    // road travelled: wide pale road with a teal line in the middle
    const road = (width, style) => {
      g.strokeStyle = style; g.lineWidth = width; g.beginPath(); let s = false;
      for (let i = 0; i <= hp.i && i < pts.length; i++) { const p = pts[i]; if (p.y < top) continue; if (p.y > bot) break; s ? g.lineTo(p.x, p.y) : (g.moveTo(p.x, p.y), s = true); }
      g.stroke();
    };
    road(16, 'rgba(255,255,255,.9)');
    road(16, `rgba(${NAVY},.05)`);
    road(3, `rgba(${TEAL},.7)`);
    // lots: plotted, then built, then open
    g.font = '600 10px "JetBrains Mono", monospace'; g.textBaseline = 'middle';
    for (const L of lots) {
      if (L.y + L.h < top || L.y > bot) continue;
      const d = head - L.at;
      if (d < -60) continue;
      if (d < 0) { g.setLineDash([3, 4]); g.strokeStyle = `rgba(${NAVY},.18)`; g.lineWidth = 1; g.strokeRect(L.x, L.y, L.w, L.h); g.setLineDash([]); continue; }
      const b = ease(clamp(d / 50));
      // driveway to the route
      g.strokeStyle = `rgba(${NAVY},${.12 * b})`; g.lineWidth = 3;
      g.beginPath(); g.moveTo(L.px, L.py); g.lineTo(L.x + L.w / 2, L.y + L.h / 2); g.stroke();
      // roof from above with a soft shadow
      g.fillStyle = `rgba(${NAVY},${.08 * b})`; g.fillRect(L.x + 3, L.y + 3, L.w, L.h);
      g.fillStyle = `rgba(255,255,255,${.95 * b})`; g.fillRect(L.x, L.y, L.w, L.h);
      g.strokeStyle = `rgba(${TEAL},${.55 * b})`; g.lineWidth = 1.2; g.strokeRect(L.x + .5, L.y + .5, L.w - 1, L.h - 1);
      g.strokeStyle = `rgba(${TEAL},${.25 * b})`; g.beginPath(); g.moveTo(L.x, L.y + L.h / 2); g.lineTo(L.x + L.w, L.y + L.h / 2); g.stroke();
      if (L.shop) {
        const k = Math.max(.01, pop(clamp((d - 30) / 40)));
        if (d > 30) {
          const cx = L.x + L.w / 2, cy = L.y - 8;
          g.save(); g.translate(cx, cy); g.scale(k, k);
          g.fillStyle = `rgb(${TEAL})`; g.beginPath(); g.arc(0, 0, 5, 0, 7); g.fill();
          g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 2, 0, 7); g.fill();
          if (wide || W > 520) { g.fillStyle = `rgba(${INK},.5)`; g.textAlign = 'center'; g.fillText(L.shop.toUpperCase(), 0, -12); }
          g.restore();
          const f = clamp((d - 70) / 90);
          if (f > 0 && f < 1) {
            g.globalAlpha = Math.sin(f * Math.PI);
            g.fillStyle = L.tag === '+$' ? `rgb(${TEAL})` : `rgba(${NAVY},.8)`;
            g.font = '700 11px "JetBrains Mono", monospace'; g.textAlign = 'center';
            g.fillText(L.tag, cx, cy - 26 - f * 26);
            g.font = '600 10px "JetBrains Mono", monospace'; g.globalAlpha = 1;
          }
        }
      }
    }
    // milestone notes in the margins (wide screens only)
    g.font = '600 11px "JetBrains Mono", monospace';
    for (const n of notes) {
      const v = clamp((head - n.at) / 60);
      if (!v || n.y < top || n.y > bot) continue;
      g.globalAlpha = v; g.textAlign = n.align; g.fillStyle = `rgba(${NAVY},.55)`;
      g.fillText(n.text.toUpperCase(), n.x, n.y);
      g.fillStyle = `rgb(${TEAL})`; g.fillRect(n.align === 'left' ? n.x : n.x - 18, n.y + 9, 18, 2);
      g.globalAlpha = 1;
    }
    // the car at the head, facing along the route
    if (hp.i > 0 && hp.y > top && hp.y < bot) {
      const a = pts[Math.max(0, hp.i - 3)], b = pts[Math.min(pts.length - 1, hp.i + 3)];
      const ang = Math.atan2(b.y - a.y, b.x - a.x);
      g.save(); g.translate(hp.x, hp.y); g.rotate(ang);
      g.fillStyle = `rgba(${NAVY},.18)`; g.beginPath(); g.ellipse(2, 3, 13, 8, 0, 0, 7); g.fill();
      g.fillStyle = `rgb(${NAVY})`; g.beginPath(); g.roundRect ? g.roundRect(-12, -7, 24, 14, 4) : g.rect(-12, -7, 24, 14); g.fill();
      g.fillStyle = `rgb(${TEAL})`; g.fillRect(3, -5, 5, 10);
      g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(-8, -5, 4, 10);
      g.restore();
    }
  }

  let head = 0, target = 0, raf = 0;
  const targetNow = () => scrollY + H * .72;
  function reveal() {
    for (const el of items) if (!el._shown && head >= el._at) { el._shown = true; el.classList.add('in'); }
  }
  function tick() {
    head += (target - head) * .1;
    if (Math.abs(target - head) < .5) head = target;
    reveal(); draw(head);
    raf = head !== target ? requestAnimationFrame(tick) : 0;
  }
  function kick() {
    if (still) { head = docH; draw(head); return; }
    target = Math.max(target, targetNow());   // the journey only moves forward
    if (!raf) raf = requestAnimationFrame(tick); else draw(head);
  }
  function relayout() { layout(); if (still) head = docH; kick(); draw(head); }

  addEventListener('scroll', () => { if (!raf) draw(head); kick(); }, { passive: true });
  addEventListener('resize', relayout);
  new ResizeObserver(() => { if (Math.abs(root.scrollHeight - docH) > 4) relayout(); }).observe(document.body);
  // anchor jumps and keyboard focus: reveal what's in view at once
  document.addEventListener('focusin', ev => { const el = ev.target.closest('.rv'); if (el) { el._shown = true; el.classList.add('in'); } });
  layout();
  if (still) { head = docH; draw(head); }
  else { head = Math.min(scrollY + 40, H * .2); kick(); }
  if (document.fonts) document.fonts.ready.then(relayout);
  // safety: never leave content hidden if something goes wrong
  setTimeout(() => { if (!pts.length) items.forEach(el => el.classList.add('in')); }, 2500);
})();
