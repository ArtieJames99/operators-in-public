/* Progressive enhancement only: the site reads fine without it. */
{
  // Copy SKILL.md
  for (const b of document.querySelectorAll('button.copy[data-copy]')) {
    if (!navigator.clipboard) continue;
    b.hidden = false;
    b.addEventListener('click', async () => {
      const el = document.getElementById(b.dataset.copy);
      try { await navigator.clipboard.writeText(el.textContent); b.textContent = 'Copied'; }
      catch (err) { b.textContent = 'Select and copy'; }
      setTimeout(() => { b.textContent = 'Copy'; }, 2000);
    });
  }
  // Library search and filters
  const lib = document.getElementById('lib');
  const box = document.getElementById('filters');
  if (lib && box) {
    box.hidden = false;
    const q = document.getElementById('q');
    const sels = [['fb', 'business'], ['fc', 'category'], ['ft', 'type']]
      .map(([id, key]) => [document.getElementById(id), key]).filter(([el]) => el);
    const count = document.getElementById('count');
    const cards = [...lib.querySelectorAll('.card')];
    const run = () => {
      const t = (q.value || '').trim().toLowerCase();
      let n = 0;
      for (const c of cards) {
        const ok = (!t || c.dataset.text.includes(t)) && sels.every(([el, k]) => !el.value || c.dataset[k] === el.value);
        c.hidden = !ok; if (ok) n++;
      }
      count.textContent = n === cards.length ? '' : `${n} of ${cards.length} days shown`;
    };
    q.addEventListener('input', run);
    for (const [el] of sels) el.addEventListener('change', run);
  }
}

// Tap a YouTube video card to play it in place. The player (youtube-nocookie) loads only after the tap.
// Without JavaScript the card is still a link that opens the video on YouTube.
document.addEventListener('click', (ev) => {
  const a = ev.target.closest && ev.target.closest('a.vthumb[data-yt]');
  if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
  ev.preventDefault();
  const f = document.createElement('iframe');
  f.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(a.dataset.yt)}?autoplay=1&rel=0&playsinline=1`;
  f.title = a.getAttribute('aria-label') || 'Video';
  f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
  f.allowFullscreen = true;
  f.referrerPolicy = 'strict-origin-when-cross-origin';
  a.replaceChildren(f);
  a.removeAttribute('href');
});
