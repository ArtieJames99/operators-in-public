/* Home page 3D screen device. Draws the screens from data-screens.
   three.js is fetched only after the page has shown, so it never holds up the first view.
   Until then (or without WebGL, or on Save-Data), the static phone stays. */
(() => {
  const el = document.getElementById('device');
  if (!el) return;
  const conn = navigator.connection || {};
  if (conn.saveData) return;
  const THREE_URL = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';
  const load = () => {
    if (window.THREE) return start();
    const sc = document.createElement('script'); sc.src = THREE_URL; sc.async = true; sc.onload = start;
    document.head.appendChild(sc);
  };
  const idle = window.requestIdleCallback || (f => setTimeout(f, 200));
  if (document.readyState === 'complete') idle(load, { timeout: 1500 });
  else addEventListener('load', () => idle(load, { timeout: 1500 }), { once: true });

  function start() {
  if (!window.THREE) return;
  let screens;
  try { screens = JSON.parse(el.dataset.screens); } catch (err) { return; }
  if (!screens.length) return;
  let renderer;
  const lowEnd = (navigator.deviceMemory && navigator.deviceMemory <= 4) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4);
  try { renderer = new THREE.WebGLRenderer({ antialias: !lowEnd, alpha: true, powerPreference: 'low-power' }); } catch (err) { return; }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  renderer.setPixelRatio(Math.min(devicePixelRatio, lowEnd ? 1 : 1.75));
  el.prepend(renderer.domElement);
  el.classList.add('live');
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(32, 1, .1, 100);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xcfe3ea, 1.05));
  const key = new THREE.DirectionalLight(0xffffff, .8); key.position.set(4, 6, 8); scene.add(key);
  const rim = new THREE.PointLight(0x07b0ad, 1.4, 30); rim.position.set(-5, 2, -3); scene.add(rim);

  const rounded = (w, h, r) => {
    const s = new THREE.Shape();
    s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
    s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2);
    s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
    return s;
  };
  const W = 3.1, H = 5.9, R = .42;
  const dev = new THREE.Group(); scene.add(dev);
  const body = new THREE.Mesh(
    new THREE.ExtrudeGeometry(rounded(W, H, R), { depth: .26, bevelEnabled: true, bevelThickness: .06, bevelSize: .06, bevelSegments: 4, curveSegments: 16 }),
    lowEnd ? new THREE.MeshStandardMaterial({ color: 0xf7fafc, roughness: .3, metalness: .1 }) : new THREE.MeshPhysicalMaterial({ color: 0xf7fafc, roughness: .25, metalness: .1, clearcoat: 1, clearcoatRoughness: .2 }));
  body.position.z = -.16; dev.add(body);

  const cv = document.createElement('canvas'); cv.width = 540; cv.height = 1040;
  const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.anisotropy = 4;
  const sw = W - .22, sh = H - .22;
  const sGeo = new THREE.ShapeGeometry(rounded(sw, sh, R - .1), 16);
  const pos = sGeo.attributes.position, uv = sGeo.attributes.uv;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / sw + .5, pos.getY(i) / sh + .5);
  const screen = new THREE.Mesh(sGeo, new THREE.MeshBasicMaterial({ map: tex }));
  screen.position.z = .17; dev.add(screen);

  // optional real video for a "video" screen (muted, looping, from the site itself)
  let video = null;
  const vs = screens.find(s => s.video);
  if (vs) {
    video = document.createElement('video');
    Object.assign(video, { src: vs.video, muted: true, loop: true, playsInline: true, preload: 'metadata' });
    video.setAttribute('muted', ''); video.setAttribute('playsinline', '');
  }

  const SG = '"Space Grotesk", sans-serif', JM = '"JetBrains Mono", monospace';
  const wrap = (txt, x, y, maxW, lh, maxLines = 6) => {
    let line = '', yy = y, n = 0;
    for (const w of String(txt).split(' ')) {
      const t = line ? line + ' ' + w : w;
      if (g.measureText(t).width > maxW && line) { g.fillText(line, x, yy); line = w; yy += lh; if (++n >= maxLines - 1) { } } else line = t;
    }
    g.fillText(line, x, yy); return yy;
  };
  const bg = now => {
    const gr = g.createLinearGradient(0, 0, cv.width, cv.height);
    gr.addColorStop(0, '#13223F'); gr.addColorStop(1, '#0B3B4A'); g.fillStyle = gr; g.fillRect(0, 0, cv.width, cv.height);
    const rg = g.createRadialGradient(cv.width * .8, cv.height * .15 + Math.sin(now / 900) * 30, 10, cv.width * .8, cv.height * .15, 520);
    rg.addColorStop(0, 'rgba(7,176,173,.55)'); rg.addColorStop(1, 'rgba(7,176,173,0)'); g.fillStyle = rg; g.fillRect(0, 0, cv.width, cv.height);
    g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 1;
    for (let x = 0; x < cv.width; x += 36) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, cv.height); g.stroke(); }
    for (let y = 0; y < cv.height; y += 36) { g.beginPath(); g.moveTo(0, y); g.lineTo(cv.width, y); g.stroke(); }
  };
  const kicker = (txt, y) => { g.fillStyle = '#07B0AD'; g.fillRect(44, y - 14, 40, 5); g.fillStyle = 'rgba(255,255,255,.75)'; g.font = `700 22px ${JM}`; g.fillText(String(txt).toUpperCase(), 98, y - 5); };
  const paintScreen = (s, t) => {
    if (s.video && video && video.readyState >= 2) {
      const vw = video.videoWidth, vh = video.videoHeight, sc = Math.max(cv.width / vw, cv.height / vh);
      g.drawImage(video, (cv.width - vw * sc) / 2, (cv.height - vh * sc) / 2, vw * sc, vh * sc);
      g.fillStyle = 'rgba(11,20,30,.55)'; g.fillRect(0, cv.height - 170, cv.width, 170);
      g.fillStyle = '#fff'; g.font = `600 28px ${SG}`; wrap(s.t, 44, cv.height - 110, 450, 36, 2);
      return;
    }
    kicker(s.k, 150);
    g.fillStyle = '#fff'; g.font = `700 60px ${SG}`;
    const end = wrap(s.t, 44, 250, 452, 68);
    if (s.s) { g.fillStyle = 'rgba(255,255,255,.75)'; g.font = `500 30px ${SG}`; wrap(s.s, 44, end + 90, 440, 42); }
    if (typeof s.bars === 'number') {
      const n = Math.max(s.bars, 0), show = Math.min(n, 12);
      for (let i = 0; i < 12; i++) {
        const y = 900 - i * 34, on = i < show, top = on && i === show - 1;
        g.fillStyle = top ? `rgba(7,176,173,${.45 + .55 * Math.min(1, t / 600)})` : on ? 'rgba(255,255,255,.55)' : 'rgba(255,255,255,.1)';
        g.fillRect(44, y, 452, 24);
      }
    }
  };
  const foot = () => { g.fillStyle = 'rgba(255,255,255,.45)'; g.font = `600 18px ${JM}`; g.fillText('OPERATORS IN PUBLIC', 44, cv.height - 48); };

  const now_ = document.getElementById('devNow');
  let idx = 0, start = performance.now();
  const setLink = () => {
    const s = screens[idx];
    if (now_) { now_.href = s.href || '#'; now_.textContent = (s.go || 'Open') + ' →'; }
    if (video) { if (s.video) video.play().catch(() => {}); else video.pause(); }
  };
  const go = d => { idx = (idx + d + screens.length) % screens.length; start = performance.now(); setLink(); draw(); };
  document.getElementById('devPrev')?.addEventListener('click', () => go(-1));
  document.getElementById('devNext')?.addEventListener('click', () => go(1));

  let px = 0, py = 0, dragX = null, yaw = 0, visible = true;
  el.addEventListener('pointermove', ev => {
    const r = el.getBoundingClientRect(); px = (ev.clientX - r.left) / r.width - .5; py = (ev.clientY - r.top) / r.height - .5;
    if (dragX != null) { yaw += (ev.clientX - dragX) * .01; dragX = ev.clientX; }
    if (still) draw();
  });
  el.addEventListener('pointerdown', ev => { dragX = ev.clientX; });
  addEventListener('pointerup', () => { dragX = null; });
  el.addEventListener('pointerleave', () => { px = py = 0; });
  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible && !still) run(); }).observe(el);

  function size() {
    const w = el.clientWidth, h = el.clientHeight;
    renderer.setSize(w, h, false); cam.aspect = w / h;
    cam.position.set(0, 0, w / h < .8 ? 13.5 : 11.5); cam.updateProjectionMatrix(); draw();
  }
  function draw() {
    const now = performance.now();
    let t = now - start;
    if (!still && t > 4000) { idx = (idx + 1) % screens.length; start = now; t = 0; setLink(); }
    bg(now); paintScreen(screens[idx], still ? 4000 : t); foot(); tex.needsUpdate = true;
    if (!still) {
      dev.position.y = Math.sin(now / 1400) * .18;
      dev.rotation.y = -.32 + Math.sin(now / 2600) * .22 + px * .5 + yaw;
      dev.rotation.x = .06 + Math.sin(now / 3100) * .05 + py * .3;
      dev.rotation.z = Math.sin(now / 3700) * .03;
    } else dev.rotation.set(.06, -.28 + yaw, 0);
    renderer.render(scene, cam);
  }
  new ResizeObserver(size).observe(el);
  if (document.fonts) document.fonts.ready.then(draw);
  setLink(); size();
  // the loop stops entirely while the screen is scrolled away or the tab is hidden
  let looping = false, lastF = 0;
  function run() {
    if (looping) return; looping = true;
    const loop = now => {
      if (!visible || document.hidden) { looping = false; return; }
      if (!lowEnd || now - lastF > 32) { draw(); lastF = now; }   // older devices: about 30 frames a second
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden && !still) run(); });
  if (!still) run();
  }
})();
