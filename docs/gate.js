/* Password lock for the whole site.
   The lock screen lives on the home page, where visitors land first. Every other
   page checks whether the site has been unlocked; if not, it sends the visitor
   to the home page, and after the right password they continue to the page they
   asked for.

   GitHub Pages can only serve static files, so this check runs in the browser:
   it keeps casual visitors out, but anyone who reads the page source or knows a
   file's direct address can still get to it. Not for anything truly secret.

   The password is stored as a SHA-256 hash rather than plain text.
   To change it, hash the new password and replace HASH below, for example in
   a browser console:
     [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('new password')))].map(b => b.toString(16).padStart(2, '0')).join('')
*/
(function () {
  'use strict';
  var HASH = '6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b';
  var KEY = 'inarhis-unlocked-session';
  var root = document.documentElement;

  // The unlock lasts for this visit only (sessionStorage), so opening the site in a new
  // tab or window, or after closing the browser, asks for the password again.
  try { localStorage.removeItem('inarhis-unlocked'); } catch (e) { /* clear unlocks saved by the older version */ }
  try { if (sessionStorage.getItem(KEY) === HASH) return; } catch (e) { /* storage blocked: ask every time */ }

  // Hide the page before anything paints.
  root.classList.add('site-locked');
  var hideNow = document.createElement('style');
  hideNow.textContent = 'html.site-locked body > *:not(#site-gate) { display: none !important; }';
  document.head.appendChild(hideNow);

  // gate.js sits at the site root, so its own address tells us where home is
  var base = new URL('.', document.currentScript.src);
  var home = new URL('index.html', base);
  var here = location.pathname;
  var isHome = here === base.pathname || here === home.pathname;
  if (!isHome) {
    // not on the home page: go there to unlock, remembering where the visitor was headed
    var rest = here.slice(base.pathname.length) + location.search + location.hash;
    location.replace(home.pathname + '?next=' + encodeURIComponent(rest));
    return;
  }
  // only follow ?next= to a page on this site
  var next = new URLSearchParams(location.search).get('next') || '';
  if (!/^[\w\-./?=&#%]*$/.test(next) || next.indexOf('//') !== -1 || next.charAt(0) === '/') next = '';

  var css = document.createElement('style');
  css.textContent =
    'html.site-locked body > *:not(#site-gate) { display: none !important; }' +
    'html.site-locked body { overflow: hidden; }' +
    '#site-gate, #site-gate * { box-sizing: border-box; }' +
    '#site-gate { position: fixed; inset: 0; z-index: 9999; display: grid; place-items: center; padding: 1.5rem;' +
    '  background: #110f33 radial-gradient(ellipse at 50% 30%, #26216a 0%, #110f33 70%);' +
    '  font-family: Poppins, system-ui, -apple-system, "Segoe UI", sans-serif; color: #ecebf7; }' +
    '#site-gate form { width: min(100%, 22rem); background: #1b1850; border: 3px solid #e2bd72;' +
    '  box-shadow: 6px 6px 0 #0a0826; padding: 1.75rem 1.5rem; text-align: center; }' +
    '#site-gate .lock { width: 40px; height: 40px; margin: 0 auto 1rem; image-rendering: pixelated; }' +
    '#site-gate h1 { font-size: 1.3rem; margin: 0 0 .35rem; color: #e2bd72; letter-spacing: .02em; }' +
    '#site-gate p { margin: 0 0 1.2rem; font-size: .92rem; color: #b9b6dc; line-height: 1.5; }' +
    '#site-gate label { display: block; text-align: left; font-size: .8rem; font-weight: 600; margin-bottom: .35rem; }' +
    '#site-gate input { width: 100%; box-sizing: border-box; font: inherit; font-size: 1rem; padding: .65rem .75rem;' +
    '  background: #110f33; color: #ecebf7; border: 2px solid #4a4596; outline: none; }' +
    '#site-gate input:focus { border-color: #e2bd72; }' +
    '#site-gate button { width: 100%; margin-top: .9rem; font: inherit; font-weight: 700; font-size: .95rem; padding: .7rem;' +
    '  background: #e2bd72; color: #110f33; border: 0; box-shadow: 3px 3px 0 #0a0826; cursor: pointer;' +
    '  transition: transform .15s ease, box-shadow .15s ease; }' +
    '#site-gate button:hover { transform: translate(-1px, -1px); box-shadow: 4px 4px 0 #0a0826; }' +
    '#site-gate button:active { transform: translate(2px, 2px); box-shadow: 1px 1px 0 #0a0826; }' +
    '#site-gate .err { min-height: 1.3em; margin: .7rem 0 0; font-size: .85rem; color: #ff9aa8; }' +
    '#site-gate form.shake { animation: gate-shake .35s; }' +
    '@keyframes gate-shake { 20%, 60% { transform: translateX(-6px); } 40%, 80% { transform: translateX(6px); } }' +
    '@media (prefers-reduced-motion: reduce) { #site-gate form.shake { animation: none; } }';
  document.head.appendChild(css);

  // a little pixel padlock
  var LOCK = ['..xxxx..', '.x....x.', '.x....x.', 'gggggggg', 'gGGGGGGg', 'gGGkkGGg', 'gGGkkGGg', 'gggggggg'];
  function lockIcon() {
    var c = document.createElement('canvas'); c.width = 8; c.height = 8; c.className = 'lock';
    var g = c.getContext('2d'), pal = { x: '#b9b6dc', g: '#a8823e', G: '#e2bd72', k: '#110f33' };
    LOCK.forEach(function (row, y) { row.split('').forEach(function (ch, x) { if (pal[ch]) { g.fillStyle = pal[ch]; g.fillRect(x, y, 1, 1); } }); });
    return c;
  }

  function sha256(text) {
    return crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)).then(function (buf) {
      return Array.prototype.map.call(new Uint8Array(buf), function (b) { return b.toString(16).padStart(2, '0'); }).join('');
    });
  }

  function unlock() {
    try { sessionStorage.setItem(KEY, HASH); } catch (e) { /* remember for this page only */ }
    if (next) { location.replace(base.pathname + next); return; }
    var gate = document.getElementById('site-gate');
    if (gate) gate.remove();
    root.classList.remove('site-locked');
    if (location.search) history.replaceState(null, '', home.pathname);
  }

  function build() {
    var gate = document.createElement('div');
    gate.id = 'site-gate';
    gate.innerHTML =
      '<form novalidate>' +
      '<h1>Private portfolio</h1>' +
      '<p>This site is password protected. Enter the password to continue.</p>' +
      '<label for="site-gate-pw">Password</label>' +
      '<input id="site-gate-pw" type="password" autocomplete="current-password" required />' +
      '<button type="submit">Enter ▶</button>' +
      '<p class="err" role="alert" aria-live="assertive"></p>' +
      '</form>';
    var form = gate.querySelector('form'), input = gate.querySelector('input'), err = gate.querySelector('.err');
    form.insertBefore(lockIcon(), form.firstChild);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      sha256(input.value).then(function (h) {
        if (h === HASH) return unlock();
        err.textContent = 'That password is not right. Try again.';
        form.classList.remove('shake'); void form.offsetWidth; form.classList.add('shake');
        input.select();
      });
    });
    document.body.appendChild(gate);
    input.focus();
  }

  // unlocking in one tab or in the page around an embedded game unlocks this page too
  addEventListener('storage', function (e) { if (e.key === KEY && e.newValue === HASH) unlock(); });
  if (document.body) build(); else document.addEventListener('DOMContentLoaded', build);
})();
