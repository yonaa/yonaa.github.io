// Shared by every demo: a quick way back to the main page. Loaded as <script defer src="../back.js"> (intro) or "../../back.js" (demo).
(() => {
  if (window.top !== window) return;
  let from = ''; try { from = sessionStorage.daftar === 'lainnya.html' ? 'lainnya.html' : ''; } catch {} // back to the list the visitor came from
  const home = new URL('./' + from, document.currentScript.src).href, bar = document.querySelector('header > .w > .logo');
  const a = document.createElement('a'), css = document.createElement('style');
  const label = () => { let en = false; try { en = localStorage.getItem('tb-lang') === 'en'; } catch {} a.firstElementChild.textContent = en ? 'All demos' : 'Semua demo'; a.lang = en ? 'en' : 'id'; a.setAttribute('aria-label', en ? 'Back to all demos' : 'Kembali ke semua demo'); };
  a.id = 'backhome'; a.href = home; a.innerHTML = '← <span></span>'; label();
  document.addEventListener('click', () => setTimeout(label)); addEventListener('storage', label); // the language can change while the page is open
  css.textContent = bar
    ? '#backhome{color:inherit;font-size:14px;font-weight:500;text-decoration:none;opacity:.75;white-space:nowrap;padding:10px 0;margin-inline-end:auto}#backhome:hover{opacity:1;text-decoration:underline}@media(max-width:480px){#backhome{font-size:0}#backhome::before{content:"←";font-size:20px;padding:8px}#backhome{margin-inline-end:0}}'
    : '#backhome{position:fixed;left:0;top:50%;z-index:2147483000;display:flex;align-items:center;height:48px;margin-top:-24px;padding:0 5px 0 3px;background:#1a1a1a;color:#fff;border:1px solid #6b6b6b;border-left:0;border-radius:0 10px 10px 0;font:500 13px/1 "Libre Franklin",system-ui,sans-serif;text-decoration:none;white-space:nowrap;opacity:.85}#backhome span{display:none;margin-left:6px}#backhome.open,#backhome:hover,#backhome:focus-visible{opacity:1;padding-right:14px}#backhome.open span,#backhome:hover span,#backhome:focus-visible span{display:inline}#backhome:focus-visible{outline:2px solid #f58020;outline-offset:2px}@media print{#backhome{display:none}}';
  let seen; try { seen = sessionStorage.backhome; sessionStorage.backhome = 1; } catch {}
  if (!bar && !seen) { a.className = 'open'; setTimeout(() => a.classList.remove('open'), 2500); } // label once per visit, then tucked into the margin so it covers nothing
  document.head.append(css);
  bar ? bar.before(a) : document.body.append(a);
})();
// Content glides in, one block after the other. Idea: React Bits AnimatedContent (reactbits.dev), David Haz, MIT + Commons Clause; plain JS here.
// Introduction pages: every group when it scrolls into view. Demos: only the blocks on screen when a page opens, short, so work is never held up.
(() => {
  if (window.top !== window || !Element.prototype.animate || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  const glide = (el, y, ms, wait) => el.animate([{ opacity: 0, translate: `0 ${y}px` }, { opacity: 1, translate: '0 0' }], { duration: ms, delay: wait, easing: 'cubic-bezier(.165,.84,.44,1)', fill: 'backwards' });
  if (document.querySelector('header > .w > .logo')) {
    const groups = new Map(), play = g => { (groups.get(g) || []).forEach(a => a.play()); groups.delete(g); see.unobserve(g); };
    const see = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && (e.target.tagName === 'FOOTER' ? [...groups.keys()].forEach(play) : play(e.target))), { rootMargin: '0px 0px -10% 0px' });
    for (const box of document.querySelectorAll('main > *, main .f, main .g')) {
      const kids = [...box.children].filter(k => !k.matches('.f, .g')); if (!kids.length) continue;
      groups.set(box, kids.map((k, i) => { const a = glide(k, 100, 800, i * 80); a.pause(); return a; })); see.observe(box);
    }
    const foot = document.querySelector('footer'); if (foot) see.observe(foot); // end of the page: nothing may stay hidden
    addEventListener('beforeprint', () => [...groups.keys()].forEach(play));
    return;
  }
  const once = /\/(flowos-radial|akar-map)\//.test(location.pathname); // these maps already move on their own
  // a section or tab, never one item: "#d-s5" and "#d-s6" are both "d", "#isu/7" is "isu", so opening the next file or record stays still
  const page = () => { const h = location.hash.replace(/^#\/?/, '').split(/[/?]/)[0].replace(/-[^-]*\d.*$/, ''); return location.pathname + '#' + (h || ([...document.querySelectorAll('[aria-current=page]')].find(e => e.offsetWidth)?.textContent || '').replace(/\d/g, '')); }; // or the current menu item when an app keeps one address
  // the blocks a page is made of: open up wrappers that fill most of the screen
  const blocks = (el, out = [], top = 1) => { for (const k of el.children) { const r = k.getBoundingClientRect(), p = getComputedStyle(k).position; if (top && r.width && !r.height && k.children.length) { out.push([k, 1]); continue; } if (!r.width || !r.height || r.top > innerHeight || r.bottom < 0 || p === 'fixed' || p === 'absolute' && !top) continue; const big = r.width * Math.min(r.height, innerHeight) > innerWidth * innerHeight * .45; if (big && k.children.length > 0 && !k.matches('svg, canvas, table, form')) { const n = out.length; blocks(k, out, 0); if (out.length === n) out.push([k, big]); } else out.push([k, big]); } return out; };
  const enter = () => { const m = document.querySelector('main'), b = m ? blocks(m).slice(0, 14) : []; b.forEach(([el, big], i) => glide(el, big ? 0 : 20, 450, i * 40)); if (b.length) shown = performance.now(); return b.length > 0; };
  // an app may draw the new page before or after the address changes: move at once, or at the first change inside <main>
  let last = page(), drawn = 0, shown = -1e3, wait = !enter();
  const inMain = l => l.some(m => m.target.closest?.('main') || [...m.addedNodes].some(n => n.matches?.('main') || n.querySelector?.('main'))), mo = new MutationObserver(l => { if (!inMain(l)) return; drawn = performance.now(); if (page() !== last) moved(); else if (wait) wait = !enter(); });
  mo.observe(document.body, { childList: true, subtree: true });
  const moved = () => { if (page() === last) return; last = page(); if (!once && performance.now() - shown > 300) wait = !((inMain(mo.takeRecords()) || performance.now() - drawn < 50) && enter()); };
  addEventListener('hashchange', moved); addEventListener('popstate', moved); window.navigation?.addEventListener('currententrychange', moved);
})();
