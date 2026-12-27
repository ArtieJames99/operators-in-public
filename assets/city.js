/* Background scroll animation: a city being built.
   As you scroll, roads go in, businesses open, buildings rise,
   power and a bridge connect them, and small "hired" and "+$" tags float up.
   Decorative only: no numbers here are data. Holds still with reduced motion. */
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cv = document.createElement('canvas');
  cv.className = 'city';
  cv.setAttribute('aria-hidden', 'true');
  document.body.prepend(cv);
  const g = cv.getContext('2d');
  const TEAL = '7,176,173', NAVY = '19,34,63', INK = '14,26,36';

  // seeded random so the city is the same on every page
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

  let W = 0, H = 0, DPR = 1, ground = 0, city = null;
  const SHOPS = ['Bakery', 'Repair', 'Studio', 'Café', 'Clinic', 'Print shop', 'Agency', 'Gym', 'Florist', 'Garage', 'Market', 'Tutor'];

  function plan() {
    seed = 7;
    const far = [], mid = [], shops = [], poles = [], trees = [];
    // far skyline: tall, pale, built late
    for (let x = -20; x < W + 40;) {
      const w = 28 + rnd() * 46, h = H * (.16 + rnd() * .26);
      far.push({ x, w, h, t: .35 + rnd() * .5 });
      x += w + 6 + rnd() * 18;
    }
    // mid buildings: outlined towers with windows
    for (let x = 10; x < W;) {
      const w = 40 + rnd() * 60, h = H * (.10 + rnd() * .2);
      mid.push({ x, w, h, t: .12 + rnd() * .75, floors: 3 + Math.floor(rnd() * 8) });
      x += w + 30 + rnd() * 70;
    }
    // storefronts along the street
    let i = 0;
    for (let x = 20 + rnd() * 40; x < W - 40; i++) {
      const w = 54 + rnd() * 26;
      shops.push({ x, w, h: 34 + rnd() * 10, t: .03 + (x / W) * .55 + rnd() * .12, name: SHOPS[i % SHOPS.length], tag: rnd() < .55 ? 'hired' : '+$' });
      x += w + 60 + rnd() * 110;
    }
    for (let x = 30; x < W; x += 140 + rnd() * 40) poles.push({ x, t: .2 + (x / W) * .3 });
    for (let x = 0; x < W; x += 70 + rnd() * 90) trees.push({ x, r: 7 + rnd() * 6, t: .45 + rnd() * .45 });
    city = { far, mid, shops, poles, trees, bridge: { x: W * (.62 + rnd() * .2), w: Math.min(W * .3, 320), t: .58 } };
  }

  function size() {
    DPR = Math.min(devicePixelRatio || 1, 2);
    W = innerWidth; H = innerHeight;
    cv.width = W * DPR; cv.height = H * DPR;
    cv.style.width = W + 'px'; cv.style.height = H + 'px';
    g.setTransform(DPR, 0, 0, DPR, 0, 0);
    ground = H - (W < 900 ? 96 : 40);
    plan();
  }

  const clamp = v => Math.max(0, Math.min(1, v));
  const ease = v => 1 - Math.pow(1 - v, 3);
  const pop = v => { const c = 1.9; return 1 + (c + 1) * Math.pow(v - 1, 3) + c * Math.pow(v - 1, 2); };
  const local = (P, t, span = .08) => clamp((P - t) / span);

  function draw(P) {
    g.clearRect(0, 0, W, H);
    const c = city;
    // far skyline
    for (const b of c.far) {
      const p = ease(local(P, b.t, .14));
      if (!p) continue;
      g.fillStyle = `rgba(${NAVY},${.05 * p})`;
      g.fillRect(b.x, ground - b.h * p, b.w, b.h * p);
    }
    // road, drawn left to right
    const road = ease(local(P, 0, .3));
    g.strokeStyle = `rgba(${NAVY},.18)`; g.lineWidth = 2;
    g.beginPath(); g.moveTo(0, ground); g.lineTo(W * road, ground); g.stroke();
    g.strokeStyle = `rgba(${TEAL},.35)`; g.lineWidth = 2; g.setLineDash([14, 12]);
    g.beginPath(); g.moveTo(0, ground + 14); g.lineTo(W * road, ground + 14); g.stroke(); g.setLineDash([]);
    // power line
    const live = c.poles.filter(p => P > p.t);
    g.strokeStyle = `rgba(${NAVY},.16)`; g.lineWidth = 1.5;
    for (const p of live) { g.beginPath(); g.moveTo(p.x, ground); g.lineTo(p.x, ground - 70); g.moveTo(p.x - 10, ground - 64); g.lineTo(p.x + 10, ground - 64); g.stroke(); }
    if (live.length > 1) {
      g.strokeStyle = `rgba(${TEAL},.35)`; g.beginPath();
      for (let i = 1; i < live.length; i++) {
        const a = live[i - 1], b = live[i], mx = (a.x + b.x) / 2;
        g.moveTo(a.x, ground - 64); g.quadraticCurveTo(mx, ground - 50, b.x, ground - 64);
      }
      g.stroke();
    }
    // bridge
    const br = c.bridge, bp = ease(local(P, br.t, .18));
    if (bp) {
      g.strokeStyle = `rgba(${NAVY},.2)`; g.lineWidth = 2;
      g.beginPath(); g.moveTo(br.x, ground - 4); g.lineTo(br.x + br.w * bp, ground - 4); g.stroke();
      g.strokeStyle = `rgba(${TEAL},.45)`; g.beginPath();
      const steps = 40;
      for (let i = 0; i <= steps * bp; i++) { const u = i / steps, x = br.x + br.w * u, y = ground - 4 - Math.sin(u * Math.PI) * 60; i ? g.lineTo(x, y) : g.moveTo(x, y); }
      g.stroke();
      g.strokeStyle = `rgba(${TEAL},.2)`; g.lineWidth = 1;
      for (let u = .1; u < bp; u += .1) { const x = br.x + br.w * u; g.beginPath(); g.moveTo(x, ground - 4); g.lineTo(x, ground - 4 - Math.sin(u * Math.PI) * 60); g.stroke(); }
    }
    // mid buildings with crane while building
    for (const b of c.mid) {
      const raw = local(P, b.t, .12), p = ease(raw);
      if (!raw) continue;
      const h = b.h * p, top = ground - h;
      g.fillStyle = `rgba(255,255,255,${.55 * p})`; g.fillRect(b.x, top, b.w, h);
      g.strokeStyle = `rgba(${TEAL},${.4 * p})`; g.lineWidth = 1.5; g.strokeRect(b.x + .5, top + .5, b.w - 1, h - 1);
      if (raw < 1) {
        g.strokeStyle = `rgba(${NAVY},.25)`; g.lineWidth = 1.5; g.beginPath();
        g.moveTo(b.x + b.w * .8, ground); g.lineTo(b.x + b.w * .8, top - 40); g.lineTo(b.x - 20, top - 40);
        g.moveTo(b.x + b.w * .8, top - 40); g.lineTo(b.x + b.w * .8 + 18, top - 40); g.stroke();
        g.beginPath(); g.moveTo(b.x + 4, top - 40); g.lineTo(b.x + 4, top - 14); g.stroke();
      } else {
        const lit = local(P, b.t + .12, .1);
        const rows = b.floors, fh = b.h / (rows + 1);
        for (let r = 0; r < rows; r++) for (let k = 0; k < 3; k++) {
          const on = ((r * 3 + k) * 7 % 10) / 10 < lit;
          g.fillStyle = on ? `rgba(${TEAL},.38)` : `rgba(${NAVY},.07)`;
          g.fillRect(b.x + 8 + k * ((b.w - 16) / 3), top + 10 + r * fh, (b.w - 16) / 3 - 6, fh * .45);
        }
      }
    }
    // trees
    for (const t of c.trees) {
      const p = ease(local(P, t.t, .06)); if (!p) continue;
      g.fillStyle = `rgba(${TEAL},${.22 * p})`; g.beginPath(); g.arc(t.x, ground - 10 - t.r * p, t.r * p, 0, 7); g.fill();
    }
    // storefronts pop open, then a tag floats up
    g.textBaseline = 'alphabetic';
    for (const s of c.shops) {
      const raw = local(P, s.t, .05); if (!raw) continue;
      const k = Math.max(.01, pop(raw));
      g.save(); g.translate(s.x + s.w / 2, ground); g.scale(k, k);
      g.fillStyle = 'rgba(255,255,255,.7)'; g.fillRect(-s.w / 2, -s.h, s.w, s.h);
      g.strokeStyle = `rgba(${NAVY},.25)`; g.lineWidth = 1.2; g.strokeRect(-s.w / 2, -s.h, s.w, s.h);
      g.fillStyle = `rgba(${TEAL},.55)`;
      for (let i = 0; i < 5; i++) { g.beginPath(); const x0 = -s.w / 2 + i * s.w / 5; g.moveTo(x0, -s.h); g.lineTo(x0 + s.w / 5, -s.h); g.lineTo(x0 + s.w / 10, -s.h + 9); g.closePath(); g.fill(); }
      g.fillStyle = `rgba(${NAVY},.12)`; g.fillRect(-7, -18, 14, 18);
      g.fillStyle = `rgba(${INK},.4)`; g.font = '600 10px "JetBrains Mono", monospace'; g.textAlign = 'center';
      g.fillText(s.name.toUpperCase(), 0, -s.h - 6);
      g.restore();
      const f = local(P, s.t + .05, .07);
      if (f > 0 && f < 1) {
        g.globalAlpha = Math.sin(f * Math.PI);
        g.fillStyle = s.tag === '+$' ? `rgba(${TEAL},1)` : `rgba(${NAVY},.8)`;
        g.font = '700 12px "JetBrains Mono", monospace'; g.textAlign = 'center';
        g.fillText(s.tag, s.x + s.w / 2, ground - s.h - 22 - f * 40);
        g.globalAlpha = 1;
      }
    }
  }

  let shown = 0, target = 0, raf = 0;
  const targetNow = () => {
    const max = Math.max(1, document.documentElement.scrollHeight - innerHeight);
    return .14 + .86 * clamp(scrollY / max);
  };
  function tick() {
    shown += (target - shown) * .12;
    if (Math.abs(target - shown) < .0005) shown = target;
    draw(shown);
    raf = shown !== target ? requestAnimationFrame(tick) : 0;
  }
  function kick() { if (still) { shown = target = 1; draw(1); return; } target = targetNow(); if (!raf) raf = requestAnimationFrame(tick); }
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', () => { size(); kick(); });
  size();
  if (still) { shown = 1; target = 1; draw(1); removeEventListener('scroll', kick); }
  else { shown = 0; kick(); }
  if (document.fonts) document.fonts.ready.then(() => draw(shown));
})();
