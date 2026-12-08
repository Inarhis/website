/* Lantern Market
   A cozy night-market shop game. Forest spirits come to the stall with picture
   requests; combine items whose icons match the bubble before their patience
   runs out. Three nights, new items and spirits each night, and a bestiary. */
'use strict';
if (new URLSearchParams(location.search).has('embed')) document.documentElement.classList.add('embed');

// ---------------------------------------------------------------------------
// Pixel art: each sprite is a grid of characters mapped to a palette
// ---------------------------------------------------------------------------
function makeSprite(rows, pal, scale = 1) {
  const w = Math.max(...rows.map(r => r.length)), h = rows.length;
  const c = document.createElement('canvas');
  c.width = w * scale; c.height = h * scale;
  const g = c.getContext('2d');
  rows.forEach((row, y) => [...row].forEach((ch, x) => {
    if (ch === '.' || !pal[ch]) return;
    g.fillStyle = pal[ch];
    g.fillRect(x * scale, y * scale, scale, scale);
  }));
  return c;
}
// Lay feature rows over a base grid ('.' leaves the base pixel alone)
function overlay(base, layer, top = 0) {
  const out = base.map(r => r.padEnd(16, '.').split(''));
  layer.forEach((row, i) => [...row].forEach((ch, x) => { if (ch !== '.' && out[top + i]) out[top + i][x] = ch; }));
  return out.map(r => r.join(''));
}

// Two base bodies: a round hamster and a wide pond frog
const HAMSTER = [
  '................',
  '...oo......oo...',
  '..okko....okko..',
  '..obbbbbbbbbbo..',
  '.obllbbbbbbbbbo.',
  '.obbEebbbbEebbo.',
  '.obbeebbbbeebbo.',
  '.owwbbbnnbbbwwo.',
  '.owwwwwmmwwwwwo.',
  'obbwwwwwwwwwwbbo',
  'obbwwwwwwwwwwbbo',
  'obbwwppwwppwwbbo',
  'obdbwwwwwwwwbdbo',
  '.obdbbbbbbbbdbo.',
  '.obobbobbobbobo.',
  '..o.oo.oo.oo.o..',
];
const FROG = [
  '................',
  '...ooo....ooo...',
  '..owwwo..owwwo..',
  '..owewo..owewo..',
  '..obbbbbbbbbbo..',
  '.obllbbbbbbbbbo.',
  '.obbbbbbbbbbbbo.',
  '.obcbbbbbbbbcbo.',
  '.obmbbbbbbbbmbo.',
  '.obbmmmmmmmmbbo.',
  'obbbbyyyyyybbbbo',
  'obbbyyyyyyyybbbo',
  'obdbyyyyyyyybdbo',
  '.obdbbbbbbbbdbo.',
  '.obobbobbobbobo.',
  '..o.oo.oo.oo.o..',
];

// Spirits have a wispy tail instead of feet; frame 2 shifts the wisps so it flutters
const TAIL_B = ['.oobbobbobbobbo.', '..oo.oo.oo.oo...'];
const tailB = rows => rows.slice(0, -2).concat(TAIL_B);

const SPIRITS = [
  {
    id: 'honey-hamster', name: 'Honey Hamster', night: 1, wants: 'warm', also: ['sweet', 'glow'], glow: '#ffc070',
    blurb: 'The ghost of a hamster who never finished its last sunflower seed. Still stuffs its see-through cheeks with anything warm.',
    rows: HAMSTER,
    pal: { o: '#5a3a5a', b: '#f2c890', l: '#fff0cc', d: '#c89a70', w: '#fff8ee', e: '#3a1a40', E: '#ffe8a0', k: '#f0a0b8', n: '#ff8aa8', m: '#8a5a6a', p: '#f0a0b8' },
  },
  {
    id: 'lantern-frog', name: 'Lantern Frog', night: 1, wants: 'glow', also: ['sweet', 'cool'], glow: '#d8ffb0',
    blurb: 'A will-o’-the-wisp that took the shape of a frog. Travellers who follow its glowing belly end up back at the market.',
    rows: FROG,
    pal: { o: '#1e3a3a', b: '#a8e8a0', l: '#e0ffd0', d: '#70b48a', w: '#f4fff0', e: '#2ad0c0', c: '#ffb0c0', m: '#1e3a3a', y: '#fff8b0' },
  },
  {
    id: 'cocoa-hamster', name: 'Cocoa Hamster', night: 1, wants: 'sweet', also: ['warm', 'earthy'], glow: '#e0a0ff',
    blurb: 'Has haunted the market for a hundred years. Floats through the counter to nap on the till and always orders something sweet.',
    rows: HAMSTER,
    pal: { o: '#3a1e4a', b: '#b48aa0', l: '#d8b8c8', d: '#86607a', w: '#f4e8f0', e: '#1a0a24', E: '#f0c0ff', k: '#e89ac0', n: '#ff8ab0', m: '#5a3a5a', p: '#e89ac0' },
  },
  {
    id: 'moss-frog', name: 'Moss Frog', night: 2, wants: 'earthy', also: ['glow', 'sweet'], glow: '#90e0a0',
    blurb: 'Rises from the bog on foggy nights, dripping pond weed. Prefers food that tastes of the forest floor.',
    rows: overlay(FROG, ['.....d....d.....', '...d....d....d..'], 5),
    pal: { o: '#1a2e24', b: '#7aa878', l: '#b4dca0', d: '#4a7a58', w: '#f0fff0', e: '#c8ff60', c: '#e8a0a0', m: '#1a2e24', y: '#d8e0b0' },
  },
  {
    id: 'snow-hamster', name: 'Snow Hamster', night: 3, wants: 'cool', also: ['earthy', 'sweet'], glow: '#b0e8ff',
    blurb: 'A cold little phantom that leaves frost on the lanterns wherever it floats. Likes everything a little chilly.',
    rows: overlay(HAMSTER, ['.......gg.......', '.......gg.......', '.......gg.......'], 3),
    pal: { o: '#2a3444', b: '#eef2f8', l: '#ffffff', d: '#b0bccc', w: '#ffffff', e: '#1a2a40', E: '#a0f0ff', k: '#f0b0c8', n: '#ff9ab0', m: '#7a8698', p: '#f0b0c8', g: '#90a8c8' },
  },
];

const TAGS = {
  warm: { name: 'warm', rows: ['...f...', '..ff...', '..fFf..', '.fFFff.', '.fFyFf.', '.fFyFf.', '..fff..'], pal: { f: '#e8693a', F: '#ffa040', y: '#ffe08a' } },
  sweet: { name: 'sweet', rows: ['.hh.hh.', 'hHhhhhh', 'hHhhhhh', 'hhhhhhh', '.hhhhh.', '..hhh..', '...h...'], pal: { h: '#ff7fa0', H: '#ffd0dc' } },
  glow: { name: 'glowing', rows: ['...s...', '..sss..', 'sssSsss', '.sSSSs.', '..sss..', '.ss.ss.', 's.....s'], pal: { s: '#ffd86b', S: '#fff4c0' } },
  earthy: { name: 'earthy', rows: ['....ll.', '..lllLl', '.llLlll', '.lLllll', 'lLllll.', 'lllll..', 'l......'], pal: { l: '#6cc070', L: '#b8f0a0' } },
  cool: { name: 'cool', rows: ['...c...', '.c.c.c.', '..ccc..', 'ccCCCcc', '..ccc..', '.c.c.c.', '...c...'], pal: { c: '#9fe8ff', C: '#ffffff' } },
};

const ITEMS = [
  { id: 'tea', name: 'Ember Tea', tag: 'warm', night: 1,
    rows: ['...s..s.....', '....s..s....', '...s..s.....', '............', '.oooooooo...', '.otttttto...', '.owwwwwwooo.', '.owwwwwwo.o.', '.owwwwwwooo.', '..owwwwo....', '...oooo.....', '..pppppppp..'],
    pal: { s: '#cfcce6', o: '#3a1e14', t: '#c8762e', w: '#e85d4a', p: '#8a5a3a' } },
  { id: 'bun', name: 'Honey Bun', tag: 'sweet', night: 1,
    rows: ['............', '............', '....oooo....', '..oohhhhoo..', '.ohhyyyyhho.', '.ohyyhhyyho.', 'ohhyhhhhyhho', 'ohhhyyyyhhho', 'ohhhhhhhhhho', '.obbbbbbbbo.', '..oooooooo..', '............'],
    pal: { o: '#4a2a12', h: '#d99a4e', y: '#ffd36b', b: '#a8692e' } },
  { id: 'jar', name: 'Firefly Jar', tag: 'glow', night: 1,
    rows: ['...oooooo...', '...occcco...', '..oooooooo..', '.ogGGGGGGgo.', '.oGGFGGGGGo.', '.oGFfFGGGGo.', '.oGGFGGFGGo.', '.oGGGGFfFGo.', '.oGFGGGFGGo.', '.oFfFGGGGGo.', '.ogFGGGGGgo.', '..oooooooo..'],
    pal: { o: '#1e1a40', c: '#8a5a3a', g: '#9ec7e0', G: '#2a3a6a', F: '#c8b85a', f: '#fff2a0' } },
  { id: 'moss', name: 'Moss Cake', tag: 'earthy', night: 2,
    rows: ['.....r......', '....rr......', '..mmmmmmmm..', '.mMmmmMmmMm.', '.mmmmmmmmmm.', '.occcccccco.', '.oCCCCCCCCo.', '.occcccccco.', '.oCCCCCCCCo.', '.occcccccco.', '..oooooooo..', '............'],
    pal: { m: '#5fa05a', M: '#8ad07a', c: '#b98a5a', C: '#f0dcb0', o: '#3a2414', r: '#e04a5a' } },
  { id: 'mint', name: 'Frost Mint', tag: 'cool', night: 3,
    rows: ['............', '...oooooo...', '..oWWmmmmo..', '.oWmmmmmmmo.', '.oWmwmmwmmo.', '.ommmmmmmmo.', '.ommwmmmwmo.', '.ommmmmmmmo.', '.ommmwmmmMo.', '..ommmmmMo..', '...oooooo...', '............'],
    pal: { m: '#8fe0d8', W: '#ffffff', w: '#d8fff8', M: '#5ab0a8', o: '#1e4a50' } },
];

const NIGHTS = [
  { dur: 60, goal: 12, patience: 21, spawn: [3.2, 5.5], pairs: 0.25 },
  { dur: 65, goal: 22, patience: 19, spawn: [2.8, 4.8], pairs: 0.5 },
  { dur: 70, goal: 32, patience: 17, spawn: [2.4, 4.2], pairs: 0.65 },
];
const SLOTS = [72, 160, 248];

// Build sprite canvases once
SPIRITS.forEach(s => { s.img = makeSprite(s.rows, s.pal); s.img2 = makeSprite(tailB(s.rows), s.pal); s.big = makeSprite(s.rows, s.pal, 4); });
Object.values(TAGS).forEach(t => { t.img = makeSprite(t.rows, t.pal); t.url = makeSprite(t.rows, t.pal, 3).toDataURL(); });
ITEMS.forEach(i => { i.url = makeSprite(i.rows, i.pal, 4).toDataURL(); });

// ---------------------------------------------------------------------------
// Sound: tiny WebAudio chimes, no files to load
// ---------------------------------------------------------------------------
let actx = null, muted = localStorage.getItem('lm-muted') === '1';
function tone(freq, dur = .12, type = 'triangle', vol = .08, delay = 0) {
  if (muted) return;
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    const t0 = actx.currentTime + delay, o = actx.createOscillator(), g = actx.createGain();
    o.type = type; o.frequency.value = freq;
    g.gain.setValueAtTime(0, t0);
    g.gain.linearRampToValueAtTime(vol, t0 + .01);
    g.gain.exponentialRampToValueAtTime(.0001, t0 + dur);
    o.connect(g).connect(actx.destination); o.start(t0); o.stop(t0 + dur + .02);
  } catch { /* audio unavailable */ }
}
const sfx = {
  add: () => tone(620, .08),
  clear: () => tone(300, .08, 'sine', .06),
  good: () => [659, 784, 988, 1319].forEach((f, i) => tone(f, .22, 'triangle', .07, i * .07)),
  bad: () => { tone(220, .18, 'square', .04); tone(175, .22, 'square', .04, .1); },
  leave: () => tone(196, .35, 'sine', .05),
  night: () => [392, 494, 587].forEach((f, i) => tone(f, .4, 'sine', .06, i * .12)),
};

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------
const $ = id => document.getElementById(id);
const cv = $('screen'), ctx = cv.getContext('2d');
ctx.imageSmoothingEnabled = false;
const W = 320, H = 180;
const rand = (a, b) => a + Math.random() * (b - a);
const pick = a => a[Math.floor(Math.random() * a.length)];

let mode = 'title';              // title | play | summary | end
let night = 0, coins = 0, coinsAtStart = 0, total = 0, timeLeft = 0, spawnIn = 0;
let spirits = [];                // { type, slot, x, y, req[], patience, max, state, t, phase }
let target = null, basket = [], particles = [], t = 0;
const met = new Set(JSON.parse(localStorage.getItem('lm-met-2') || '[]'));
const cover = new URLSearchParams(location.search).has('cover');

const unlockedItems = () => ITEMS.filter(i => i.night <= night + 1);
const unlockedTags = () => unlockedItems().map(i => i.tag);

// ---------------------------------------------------------------------------
// Background, painted once to an offscreen canvas
// ---------------------------------------------------------------------------
const bg = document.createElement('canvas'); bg.width = W; bg.height = H;
(function paintBackground() {
  const g = bg.getContext('2d');
  ['#0b0a22', '#0e0c2a', '#121033', '#16133d', '#1b1748', '#211c55'].forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * 22, W, 22); });
  g.fillStyle = '#211c55'; g.fillRect(0, 132, W, 48);
  // moon
  g.fillStyle = '#f4ecc8';
  for (let y = -9; y <= 9; y++) for (let x = -9; x <= 9; x++) if (x * x + y * y <= 81) g.fillRect(203 + x, 55 + y, 1, 1);
  g.fillStyle = '#ddd2a4'; [[199, 51, 3], [207, 59, 2], [204, 49, 1]].forEach(([x, y, r]) => g.fillRect(x, y, r, r));
  // pine layers
  const pine = (x, base, h, col) => {
    g.fillStyle = col;
    for (let i = 0; i < h; i++) { const w = Math.floor(1 + i * .42) * 2 + 1; g.fillRect(Math.round(x - w / 2), base - h + i, w, 1); }
    g.fillRect(x - 1, base, 3, 4);
  };
  for (let x = -10; x < W + 20; x += 17) pine(x + (x * 7) % 9, 118, 34 + (x * 13) % 16, '#191643');
  for (let x = -4; x < W + 20; x += 23) pine(x + (x * 5) % 11, 132, 44 + (x * 11) % 18, '#120f33');
  g.fillStyle = '#100d2c'; g.fillRect(0, 132, W, 48);
})();
const stars = Array.from({ length: 46 }, (_, i) => ({ x: (i * 73) % W, y: (i * 37) % 70 + 3, p: i * 1.7 }));
const flies = Array.from({ length: 14 }, (_, i) => ({ x: rand(0, W), y: rand(60, 140), p: rand(0, 6), s: rand(.3, .8) }));

// ---------------------------------------------------------------------------
// Drawing
// ---------------------------------------------------------------------------
function glowDot(x, y, r, col, a) {
  const gr = ctx.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.globalAlpha = a; ctx.globalCompositeOperation = 'lighter';
  ctx.fillStyle = gr; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}

function drawScene() {
  ctx.drawImage(bg, 0, 0);
  for (const s of stars) if (Math.sin(t * 1.3 + s.p) > -.3) { ctx.fillStyle = Math.sin(t * 2 + s.p) > .6 ? '#fff6d8' : '#8f89c8'; ctx.fillRect(s.x, s.y, 1, 1); }
  for (const f of flies) {
    const x = (f.x + Math.sin(t * f.s + f.p) * 14 + W) % W, y = f.y + Math.cos(t * f.s * 1.3 + f.p) * 8;
    if (Math.sin(t * 2.2 + f.p) > 0) { glowDot(x, y, 5, '#fff2a0', .5); ctx.fillStyle = '#fff2a0'; ctx.fillRect(Math.round(x), Math.round(y), 1, 1); }
  }
  // string of lanterns
  ctx.fillStyle = '#2a2250';
  for (let x = 0; x < W; x++) ctx.fillRect(x, Math.round(24 + Math.sin(Math.PI * x / W) * 10), 1, 1);
  for (let i = 0; i < 8; i++) {
    const x0 = 20 + i * 40, y0 = Math.round(24 + Math.sin(Math.PI * x0 / W) * 10), sw = Math.round(Math.sin(t * 1.6 + i) * 1.5);
    const x = x0 + sw, col = i % 2 ? '#e2bd72' : '#e8865a';
    glowDot(x + 3, y0 + 8, 16, col, .28);
    ctx.fillStyle = '#2a2250'; ctx.fillRect(x0, y0, 1, 3);
    ctx.fillStyle = '#3a2a3a'; ctx.fillRect(x + 1, y0 + 3, 5, 1);
    ctx.fillStyle = col; ctx.fillRect(x, y0 + 4, 7, 8);
    ctx.fillStyle = '#fff2c8'; ctx.fillRect(x + 2, y0 + 6, 3, 4);
    ctx.fillStyle = '#3a2a3a'; ctx.fillRect(x + 1, y0 + 12, 5, 1);
  }
  // awning
  for (let x = 0; x < W; x += 16) {
    ctx.fillStyle = (x / 16) % 2 ? '#6a3f8f' : '#e2bd72';
    ctx.fillRect(x, 0, 16, 9);
    ctx.fillRect(x + 2, 9, 12, 2); ctx.fillRect(x + 4, 11, 8, 1);
  }
  ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.fillRect(0, 7, W, 2);
  // posts
  ctx.fillStyle = '#5b3a26'; ctx.fillRect(0, 9, 7, H); ctx.fillRect(W - 7, 9, 7, H);
  ctx.fillStyle = '#6d4630'; ctx.fillRect(1, 9, 2, H); ctx.fillRect(W - 6, 9, 2, H);

  spirits.forEach(drawSpirit);
  drawParticles();

  // counter in front of the spirits
  ctx.fillStyle = '#8a5a3a'; ctx.fillRect(0, 146, W, 4);
  ctx.fillStyle = '#a8724a'; ctx.fillRect(0, 146, W, 1);
  ctx.fillStyle = '#5b3a26'; ctx.fillRect(0, 150, W, 30);
  ctx.fillStyle = '#4a2e1e'; for (let x = 20; x < W; x += 44) ctx.fillRect(x, 150, 1, 30);
  ctx.fillRect(0, 164, W, 1);
}

function drawSpirit(s) {
  const T = SPIRITS[s.type];
  let x = s.x, y = s.y + Math.round(Math.sin(t * 2.4 + s.phase) * 2), a = 1;
  if (s.state === 'enter') { a = Math.min(1, s.t / .5); }
  if (s.state === 'happy') { y -= Math.round(Math.abs(Math.sin(s.t * 9)) * 6 * Math.max(0, 1 - s.t)) + Math.max(0, s.t - .9) * 60; a = Math.max(0, 1.6 - s.t); }
  if (s.state === 'sad') { y += s.t * 18; a = Math.max(0, 1 - s.t / 1.1); }
  if (s.state === 'oops') { x += Math.round(Math.sin(s.t * 50) * 2 * Math.max(0, 1 - s.t * 2.5)); }
  y += 1 - Math.round(Math.abs(Math.sin(t * 1.3 + s.phase)) * 2);   // spirits drift up and down a little
  ctx.globalAlpha = a;
  if (T.glow) glowDot(x, y + 26, 34, T.glow, .4 + Math.sin(t * 3 + s.phase) * .08);
  ctx.globalAlpha = a * (.84 + Math.sin(t * 2 + s.phase) * .06);   // a little see-through, flickering
  ctx.drawImage(Math.sin(t * 5 + s.phase) > 0 ? T.img : T.img2, Math.round(x - 24), Math.round(y), 48, 48);
  ctx.globalAlpha = 1;
  if (s.state !== 'wait' && s.state !== 'oops' && s.state !== 'enter') return;

  // request bubble
  const n = s.req.length, bw = 8 + n * 16, bx = Math.round(x - bw / 2), by = Math.round(s.y - 28);
  const frac = s.patience / s.max, sel = s === target;
  ctx.globalAlpha = a;
  ctx.fillStyle = sel ? '#e2bd72' : '#7e79c4'; ctx.fillRect(bx - 1, by - 1, bw + 2, 26);
  ctx.fillStyle = '#f4f1ff'; ctx.fillRect(bx, by, bw, 24);
  ctx.fillStyle = sel ? '#e2bd72' : '#7e79c4'; ctx.fillRect(Math.round(x) - 2, by + 25, 4, 2); ctx.fillRect(Math.round(x) - 1, by + 27, 2, 2);
  s.req.forEach((tag, i) => ctx.drawImage(TAGS[tag].img, bx + 5 + i * 16, by + 3, 14, 14));
  ctx.fillStyle = '#d6d2ee'; ctx.fillRect(bx + 3, by + 19, bw - 6, 3);
  ctx.fillStyle = frac > .5 ? '#6cc070' : frac > .25 ? '#e2bd72' : '#e8604a';
  ctx.fillRect(bx + 3, by + 19, Math.max(1, Math.round((bw - 6) * frac)), 3);
  if (sel) {
    const ay = by - 8 + Math.round(Math.sin(t * 6) * 1.5);
    ctx.fillStyle = '#e2bd72'; ctx.fillRect(Math.round(x) - 3, ay, 7, 2); ctx.fillRect(Math.round(x) - 2, ay + 2, 5, 1); ctx.fillRect(Math.round(x) - 1, ay + 3, 3, 1); ctx.fillRect(Math.round(x), ay + 4, 1, 1);
  }
  ctx.globalAlpha = 1;
}

function burst(x, y, col, n = 14) {
  for (let i = 0; i < n; i++) particles.push({ x, y, vx: rand(-40, 40), vy: rand(-70, -20), life: rand(.5, 1), col });
}
function drawParticles() {
  for (const p of particles) { ctx.globalAlpha = Math.min(1, p.life * 2); ctx.fillStyle = p.col; ctx.fillRect(Math.round(p.x), Math.round(p.y), 2, 2); }
  ctx.globalAlpha = 1;
}

function floatText(x, y, text, bad = false) {
  const el = document.createElement('div');
  el.className = 'float' + (bad ? ' bad' : '');
  el.textContent = text;
  el.style.left = (x / W * 100) + '%'; el.style.top = (y / H * 100) + '%';
  $('floats').appendChild(el);
  setTimeout(() => el.remove(), 1200);
}

// ---------------------------------------------------------------------------
// Simulation
// ---------------------------------------------------------------------------
function makeRequest(type) {
  const T = SPIRITS[type], tags = unlockedTags(), cfg = NIGHTS[night];
  const req = [T.wants];
  if (Math.random() < cfg.pairs) {
    const opts = T.also.filter(a => tags.includes(a));
    req.push(Math.random() < .2 || !opts.length ? T.wants : pick(opts));
  }
  return req;
}

function spawn() {
  const free = SLOTS.map((x, i) => i).filter(i => !spirits.some(s => s.slot === i));
  if (!free.length) return;
  const types = SPIRITS.map((s, i) => i).filter(i => SPIRITS[i].night <= night + 1 && unlockedTags().includes(SPIRITS[i].wants));
  const type = pick(types), slot = pick(free), max = NIGHTS[night].patience * rand(.9, 1.15);
  const s = { type, slot, x: SLOTS[slot], y: 98, req: makeRequest(type), patience: max, max, state: 'enter', t: 0, phase: rand(0, 6) };
  spirits.push(s);
  if (!target || target.state !== 'wait') target = s;
}

function update(dt) {
  t += dt;
  for (const p of particles) { p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 120 * dt; p.life -= dt; }
  particles = particles.filter(p => p.life > 0);
  if (mode !== 'play' || $('book').open) return;

  timeLeft -= dt;
  spawnIn -= dt;
  if (spawnIn <= 0 && timeLeft > 4) { spawn(); spawnIn = rand(...NIGHTS[night].spawn); }

  for (const s of spirits) {
    s.t += dt;
    if (s.state === 'enter' && s.t > .5) { s.state = 'wait'; s.t = 0; }
    if (s.state === 'oops' && s.t > .4) { s.state = 'wait'; s.t = 0; }
    if (s.state === 'wait' || s.state === 'oops') {
      s.patience -= dt;
      if (s.patience <= 0) { s.state = 'sad'; s.t = 0; sfx.leave(); floatText(s.x, s.y - 10, 'Drifted off', true); }
    }
  }
  spirits = spirits.filter(s => !((s.state === 'happy' && s.t > 1.6) || (s.state === 'sad' && s.t > 1.1)));
  if (target && !['wait', 'oops', 'enter'].includes(target.state)) target = null;
  if (!target) target = spirits.filter(s => s.state === 'wait').sort((a, b) => a.slot - b.slot)[0] || null;

  if (timeLeft <= 0) endNight();
  updateHud();
}

// ---------------------------------------------------------------------------
// Player actions
// ---------------------------------------------------------------------------
function addItem(i) {
  const it = unlockedItems()[i];
  if (mode !== 'play' || !it || basket.length >= 2) { if (basket.length >= 2) floatText(160, 140, 'Basket holds 2', true); return; }
  basket.push(it); sfx.add(); renderBasket();
}
function clearBasket() { if (!basket.length) return; basket = []; sfx.clear(); renderBasket(); }

function give() {
  if (mode !== 'play') return;
  const s = target;
  if (!s || !['wait', 'oops'].includes(s.state)) { floatText(160, 80, 'Tap a spirit first', true); return; }
  if (!basket.length) { floatText(s.x, s.y - 10, 'Basket is empty', true); return; }
  const want = [...s.req].sort().join(), got = basket.map(b => b.tag).sort().join();
  if (want === got) {
    const earned = s.req.length * 2 + Math.ceil((s.patience / s.max) * 3);
    coins += earned; total += earned;
    s.state = 'happy'; s.t = 0; sfx.good();
    burst(s.x, s.y + 10, '#e2bd72'); burst(s.x, s.y + 10, '#ff9ab8', 8);
    floatText(s.x, s.y - 6, '+' + earned);
    const id = SPIRITS[s.type].id;
    if (!met.has(id)) { met.add(id); localStorage.setItem('lm-met-2', JSON.stringify([...met])); setTimeout(() => floatText(s.x, s.y - 30, 'New bestiary entry!'), 300); }
    target = null;
  } else {
    s.patience = Math.max(.5, s.patience - 3); s.state = 'oops'; s.t = 0; sfx.bad();
    floatText(s.x, s.y - 6, 'Not quite…', true);
  }
  basket = []; renderBasket(); updateHud();
}

function cycleTarget(d) {
  const w = spirits.filter(s => s.state === 'wait' || s.state === 'oops').sort((a, b) => a.slot - b.slot);
  if (!w.length) return;
  const i = w.indexOf(target);
  target = w[(i + d + w.length) % w.length];
}

// ---------------------------------------------------------------------------
// Nights and screens
// ---------------------------------------------------------------------------
function startNight(n) {
  night = n; coins = 0; coinsAtStart = total; timeLeft = NIGHTS[n].dur; spawnIn = .8;
  spirits = []; target = null; basket = [];
  mode = 'play'; hideOverlay(); renderShelf(); renderBasket(); updateHud(); sfx.night();
}

function endNight() {
  mode = 'summary';
  const cfg = NIGHTS[night], ok = coins >= cfg.goal;
  spirits.forEach(s => { if (s.state === 'wait' || s.state === 'oops') { s.state = 'sad'; s.t = 0; } });
  if (!ok) {
    total = coinsAtStart;
    return showOverlay(`<h2>Night ${night + 1}: not quite</h2><p>You earned <b>${coins}</b> of the <b>${cfg.goal}</b> moonstones needed to keep the stall open.</p><p>Tip: serve the spirit whose patience bar is lowest first.</p><button class="act give" data-go="retry">Try night ${night + 1} again</button>`);
  }
  if (night === NIGHTS.length - 1) {
    mode = 'end';
    return showOverlay(`<h1>Market closed</h1><p>The last lanterns go out and the spirits drift home.</p><p class="big">${total} moonstones</p><p>Spirits in your bestiary: <b>${met.size} / ${SPIRITS.length}</b></p><button class="act give" data-go="restart">Play again</button> <button class="act" data-go="book">Open bestiary</button>`);
  }
  const next = ITEMS.filter(i => i.night === night + 2), newSpirits = SPIRITS.filter(s => s.night === night + 2);
  showOverlay(`<h2>Night ${night + 1} complete</h2><p class="big">+${coins} moonstones</p>
    ${next.map(i => `<p><img src="${i.url}" width="40" height="40" alt="" style="image-rendering:pixelated;vertical-align:middle"> New on the shelf: <b>${i.name}</b> <img src="${TAGS[i.tag].url}" width="18" height="18" alt="${TAGS[i.tag].name}" style="vertical-align:middle"></p>`).join('')}
    ${newSpirits.map(s => `<p>A new spirit has heard about your stall…</p>`).join('')}
    <button class="act give" data-go="next">Start night ${night + 2} ▶</button>`);
}

function showOverlay(html) { $('panel').innerHTML = html; $('overlay').hidden = false; $('panel').querySelector('button')?.focus(); }
function hideOverlay() { $('overlay').hidden = true; }

function titleScreen() {
  mode = 'title';
  showOverlay(`<h1>Lantern Market</h1>
    <p>You run a stall at the forest's night market. Spirits arrive with picture requests.</p>
    <p>Tap a spirit, add up to two items whose icons match its bubble, then press <b>Give</b>. Keep enough moonstones to last three nights.</p>
    <button class="act give" data-go="start">Open the stall ▶</button>`);
}

$('overlay').addEventListener('click', e => {
  const go = e.target.closest('[data-go]')?.dataset.go;
  if (go === 'start' || go === 'restart') { total = 0; startNight(0); }
  if (go === 'retry') startNight(night);
  if (go === 'next') startNight(night + 1);
  if (go === 'book') openBook();
});

// ---------------------------------------------------------------------------
// HTML UI
// ---------------------------------------------------------------------------
function renderShelf() {
  $('shelf').innerHTML = ITEMS.map((it, i) => {
    const open = it.night <= night + 1;
    return `<button class="item" type="button" data-i="${i}" ${open ? '' : 'disabled'} aria-label="${it.name}, ${TAGS[it.tag].name}${open ? '' : ', unlocks on night ' + it.night}">
      <kbd>${i + 1}</kbd><img src="${it.url}" alt=""><span>${open ? it.name : 'Night ' + it.night}</span></button>`;
  }).join('');
}
function renderBasket() {
  $('basket').innerHTML = basket.map(b => `<img src="${b.url}" alt="${b.name}">`).join('');
}
function updateHud() {
  $('hud-night').textContent = night + 1;
  $('hud-coins').textContent = coins;
  $('hud-goal').textContent = NIGHTS[night].goal;
  $('hud-time').style.width = Math.max(0, timeLeft / NIGHTS[night].dur * 100) + '%';
}
function openBook() {
  $('entries').innerHTML = SPIRITS.map(s => {
    const known = met.has(s.id);
    return `<div class="entry ${known ? '' : 'locked'}"><img src="${s.big.toDataURL()}" alt="">
      <div><h3>${known ? s.name : '???'}</h3><p>${known ? s.blurb : 'Serve this spirit to fill in its page.'}</p>
      ${known ? `<div class="likes">Likes: ${[s.wants, ...s.also].map(tg => `<img src="${TAGS[tg].url}" alt="${TAGS[tg].name}" title="${TAGS[tg].name}">`).join('')}</div>` : ''}</div></div>`;
  }).join('');
  $('book').showModal();
}

$('shelf').addEventListener('click', e => { const b = e.target.closest('.item'); if (b) addItem(+b.dataset.i); });
$('btn-give').addEventListener('click', give);
$('btn-clear').addEventListener('click', clearBasket);
$('btn-book').addEventListener('click', openBook);
const book = $('book');
$('book-close').addEventListener('click', () => book.close());
$('book-x').addEventListener('click', () => book.close());
// clicking the dark area around the bestiary closes it too (the dialog itself has no padding,
// so a click whose target is the dialog element can only be on the backdrop)
book.addEventListener('click', e => { if (e.target === book) book.close(); });
book.addEventListener('close', () => $('btn-book').focus());
// ---------------------------------------------------------------------------
// Spooky background music, all synthesized: a low wavering drone, a slow
// music-box melody in A minor with an echo, and the odd ghostly whistle.
// Starts on the first tap or key press (browsers block audio before that).
// ---------------------------------------------------------------------------
const N = n => 440 * 2 ** ((n - 69) / 12);   // MIDI note number to Hz
// two phrases, 16 beats each; null is a rest. The D# and G# give it an uneasy pull.
const MELODY = [
  [69, null, 72, 76, 75, null, 76, 72, 71, null, 68, null, 69, null, null, null],
  [64, null, 65, 64, 63, null, 64, null, 72, 71, 69, 68, 69, null, null, null],
];
const BASS = [45, 45, 41, 40];   // A, A, F, E: one per 8 beats
let music = null;

function startMusic() {
  if (muted || music || document.body.classList.contains('cover')) return;
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    if (actx.state === 'suspended') actx.resume();
    const now = actx.currentTime;
    const out = actx.createGain();
    out.gain.setValueAtTime(0, now); out.gain.linearRampToValueAtTime(.55, now + 4);
    out.connect(actx.destination);

    // echo for the melody
    const echo = actx.createDelay(1.5), fb = actx.createGain(), dark = actx.createBiquadFilter();
    echo.delayTime.value = .63; fb.gain.value = .42; dark.type = 'lowpass'; dark.frequency.value = 1400;
    echo.connect(dark).connect(fb).connect(echo); dark.connect(out);

    // drone: two slightly detuned low saws through a slowly breathing filter
    const droneF = actx.createBiquadFilter(), droneG = actx.createGain(), lfo = actx.createOscillator(), lfoG = actx.createGain();
    droneF.type = 'lowpass'; droneF.frequency.value = 260; droneF.Q.value = 6;
    lfo.frequency.value = .06; lfoG.gain.value = 120; lfo.connect(lfoG).connect(droneF.frequency);
    droneG.gain.value = .045; droneF.connect(droneG).connect(out);
    const oscs = [lfo];
    for (const f of [N(33), N(33) * 1.007, N(40) * .997]) {
      const o = actx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.connect(droneF); oscs.push(o);
    }
    oscs.forEach(o => o.start());

    music = { out, echo, oscs, beat: 0, timer: 0, next: now + .2 };
    music.timer = setInterval(scheduleMusic, 100);
  } catch { music = null; }
}

// music-box note: a bell-like triangle plus a quiet octave, long fade, sent dry and into the echo
function bell(freq, at, vol = .05, len = 1.6) {
  const g = actx.createGain();
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + .008); g.gain.exponentialRampToValueAtTime(.0001, at + len);
  g.connect(music.out); g.connect(music.echo);
  [[freq, 'triangle', 1], [freq * 2, 'sine', .35]].forEach(([f, type, v]) => {
    const o = actx.createOscillator(), og = actx.createGain();
    o.type = type; o.frequency.value = f; og.gain.value = v;
    o.connect(og).connect(g); o.start(at); o.stop(at + len + .05);
  });
}

// a ghostly whistle that slides between two notes with a shaky vibrato
function whistle(at) {
  const o = actx.createOscillator(), g = actx.createGain(), vib = actx.createOscillator(), vg = actx.createGain();
  const a = N(81 + [0, 3, -2][Math.floor(Math.random() * 3)]);
  o.type = 'sine'; o.frequency.setValueAtTime(a, at); o.frequency.exponentialRampToValueAtTime(a * .75, at + 2.6);
  vib.frequency.value = 5.5; vg.gain.value = a * .012; vib.connect(vg).connect(o.frequency);
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(.018, at + .8); g.gain.linearRampToValueAtTime(0, at + 2.8);
  o.connect(g); g.connect(music.out); g.connect(music.echo);
  o.start(at); vib.start(at); o.stop(at + 3); vib.stop(at + 3);
}

const BEAT = .42;   // seconds per beat: slow and drifting
function scheduleMusic() {
  if (!music) return;
  while (music.next < actx.currentTime + .3) {   // schedule a little ahead so timing stays steady
    const b = music.beat, phrase = MELODY[Math.floor(b / 16) % 2], note = phrase[b % 16];
    if (note) bell(N(note), music.next, .045);
    if (b % 8 === 0) bell(N(BASS[(b / 8) % 4]), music.next, .05, 3.2);
    if (b % 64 === 40) whistle(music.next);
    music.beat++; music.next += BEAT;
  }
}

function stopMusic() {
  if (!music) return;
  const m = music, now = actx.currentTime; music = null;
  clearInterval(m.timer);
  m.out.gain.cancelScheduledValues(now); m.out.gain.setValueAtTime(m.out.gain.value, now); m.out.gain.linearRampToValueAtTime(0, now + .6);
  setTimeout(() => { m.oscs.forEach(o => { try { o.stop(); } catch { /* already stopped */ } }); m.out.disconnect(); }, 800);
}
addEventListener('pointerdown', startMusic);
addEventListener('keydown', startMusic);
// pause the music when the tab is hidden, pick it back up when it returns
document.addEventListener('visibilitychange', () => { if (document.hidden) stopMusic(); });

const soundBtn = $('btn-sound');
const syncSound = () => { soundBtn.setAttribute('aria-pressed', muted); soundBtn.setAttribute('aria-label', muted ? 'Unmute sound' : 'Mute sound'); };
soundBtn.addEventListener('click', () => { muted = !muted; localStorage.setItem('lm-muted', muted ? '1' : '0'); syncSound(); if (muted) stopMusic(); else startMusic(); });
syncSound();

cv.addEventListener('pointerdown', e => {
  const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * W, y = (e.clientY - r.top) / r.height * H;
  const hit = spirits.filter(s => s.state === 'wait' || s.state === 'oops').find(s => Math.abs(s.x - x) < 34 && y > s.y - 34 && y < s.y + 50);
  if (hit) { target = hit; tone(880, .05, 'sine', .04); }
});

document.addEventListener('keydown', e => {
  if ($('book').open) return;
  if (mode !== 'play') return;
  if (/^[1-5]$/.test(e.key)) addItem(+e.key - 1);
  else if (e.key === 'Enter') { e.preventDefault(); give(); }
  else if (e.key === 'Backspace' || e.key === 'Delete') clearBasket();
  else if (e.key === 'ArrowRight') cycleTarget(1);
  else if (e.key === 'ArrowLeft') cycleTarget(-1);
  else if (e.key.toLowerCase() === 'b') openBook();
});

// ---------------------------------------------------------------------------
// Main loop
// ---------------------------------------------------------------------------
let last = performance.now();
function frame(now) {
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  if (!document.hidden) update(dt);
  drawScene();
  requestAnimationFrame(frame);
}

if (cover) {
  // Staged scene for the portfolio cover image
  document.body.classList.add('cover');
  night = 2; mode = 'cover';
  [[0, ['glow', 'sweet']], [1, ['warm']], [3, ['earthy', 'glow']]].forEach(([type, req], slot) => {
    spirits.push({ type, slot, x: SLOTS[slot], y: 98, req, patience: [16, 9, 4][slot], max: 17, state: 'wait', t: 0, phase: slot * 2 });
  });
  target = spirits[1];
  renderShelf();
} else {
  renderShelf(); renderBasket(); updateHud(); titleScreen();
}
requestAnimationFrame(frame);
