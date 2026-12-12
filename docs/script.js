// Image viewers: one large image, thumbnails and ◀ ▶ to switch
const viewers = [...document.querySelectorAll('[data-viewer]')];
viewers.forEach(v => {
  const slides = [...v.querySelectorAll('.slide')];
  const thumbs = [...v.querySelectorAll('.thumb')];
  if (slides.length < 2) return;
  let cur = 0;
  v.show = i => {
    cur = (i + slides.length) % slides.length;
    slides.forEach((s, j) => s.classList.toggle('is-active', j === cur));
    thumbs.forEach((t, j) => {
      t.classList.toggle('is-active', j === cur);
      if (j === cur) {
        t.setAttribute('aria-current', 'true');
        // Slide the thumbnail strip (not the page) so the active thumb is centered
        const strip = t.parentElement;
        strip.scrollTo({ left: t.offsetLeft - strip.offsetLeft - (strip.clientWidth - t.offsetWidth) / 2, behavior: 'smooth' });
      }
      else t.removeAttribute('aria-current');
    });
  };
  v.step = d => v.show(cur + d);
  thumbs.forEach((t, j) => t.addEventListener('click', () => v.show(j)));
  v.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => v.step(+b.dataset.step)));
  v.addEventListener('mouseenter', () => (activeViewer = v));
  v.addEventListener('focusin', () => (activeViewer = v));
});
let activeViewer = viewers.find(v => v.step);
document.addEventListener('keydown', e => {
  if (!activeViewer || !activeViewer.step || document.querySelector('dialog[open]')) return;
  if (e.key === 'ArrowRight') activeViewer.step(1);
  if (e.key === 'ArrowLeft') activeViewer.step(-1);
});

// Lightbox: click a gallery image to see it larger
const shots = document.querySelectorAll('.shot');
if (shots.length) {
  const box = document.createElement('dialog');
  box.className = 'lightbox px light';
  box.innerHTML = '<button class="btn close" aria-label="Close">✕</button><img alt=""><p></p>';
  document.body.appendChild(box);
  const img = box.querySelector('img');
  const cap = box.querySelector('p');
  shots.forEach(btn => {
    btn.addEventListener('click', () => {
      const src = btn.querySelector('img');
      img.src = src.currentSrc || src.src;
      img.alt = src.alt;
      img.className = src.className;
      cap.textContent = src.alt;
      box.showModal();
    });
  });
  box.addEventListener('click', e => { if (e.target !== img) box.close(); });
}

// Copy email button
document.querySelectorAll('[data-copy]').forEach(btn => {
  btn.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(btn.dataset.copy);
      const old = btn.textContent;
      btn.textContent = 'Copied!';
      setTimeout(() => (btn.textContent = old), 1600);
    } catch { /* clipboard unavailable */ }
  });
});

// Footer year
document.querySelectorAll('[data-year]').forEach(el => (el.textContent = new Date().getFullYear()));

// Projects page: filter cards by focus, hide years with nothing left
const filterBtns = document.querySelectorAll('.filter[data-filter]');
filterBtns.forEach(btn => btn.addEventListener('click', () => {
  const f = btn.dataset.filter;
  filterBtns.forEach(b => { const on = b === btn; b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', on); });
  document.querySelectorAll('.project-card[data-cats]').forEach(card => {
    card.classList.toggle('is-hidden', f !== 'all' && !card.dataset.cats.split(' ').includes(f));
  });
  document.querySelectorAll('.year-group').forEach(group => {
    const empty = !group.querySelector('.project-card:not(.is-hidden)');
    group.classList.toggle('year-hidden', empty);
    const title = group.previousElementSibling;
    if (title && title.classList.contains('year-title')) title.classList.toggle('year-hidden', empty);
  });
}));
