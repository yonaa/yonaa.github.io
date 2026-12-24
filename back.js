// Shared by every demo: a quick way back to the main page. Loaded as <script defer src="../back.js"> (intro) or "../../back.js" (demo).
(() => {
  if (window.top !== window) return;
  const home = new URL('./', document.currentScript.src).href, bar = document.querySelector('header > .w > .logo');
  const a = document.createElement('a'), css = document.createElement('style');
  a.id = 'backhome'; a.href = home; a.innerHTML = '← <span>Semua demo</span>'; a.lang = 'id';
  css.textContent = bar
    ? '#backhome{color:inherit;font-size:14px;font-weight:500;text-decoration:none;opacity:.75;white-space:nowrap;padding:10px 0;margin-inline-end:auto}#backhome:hover{opacity:1;text-decoration:underline}@media(max-width:480px){#backhome{font-size:0}#backhome::before{content:"←";font-size:20px;padding:8px}#backhome{margin-inline-end:0}}'
    : '#backhome{position:fixed;left:0;top:50%;z-index:2147483000;display:flex;align-items:center;height:48px;margin-top:-24px;padding:0 5px 0 3px;background:#1a1a1a;color:#fff;border:1px solid #6b6b6b;border-left:0;border-radius:0 10px 10px 0;font:500 13px/1 "Libre Franklin",system-ui,sans-serif;text-decoration:none;white-space:nowrap;opacity:.85}#backhome span{display:none;margin-left:6px}#backhome.open,#backhome:hover,#backhome:focus-visible{opacity:1;padding-right:14px}#backhome.open span,#backhome:hover span,#backhome:focus-visible span{display:inline}#backhome:focus-visible{outline:2px solid #f58020;outline-offset:2px}@media print{#backhome{display:none}}';
  a.setAttribute('aria-label', 'Kembali ke semua demo');
  if (!bar) { a.className = 'open'; setTimeout(() => a.classList.remove('open'), 4000); } // show the label briefly, then tuck into the margin
  document.head.append(css);
  bar ? bar.before(a) : document.body.append(a);
})();
