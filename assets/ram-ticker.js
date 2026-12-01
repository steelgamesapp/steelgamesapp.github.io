/* SteelGames site-wide "LIVE RAM" scrolling price strip.
   Shown under the site header on every page. Reads /data/ram.json (refreshed every two hours by
   .github/workflows/pros-live.yml) and re-checks every 5 minutes while the page is open.
   The Pro setups page already has its own strip (#ramTape), so this script does nothing there. */
(() => {
  'use strict';
  if (window.__sgRamTicker) return;
  window.__sgRamTicker = true;

  const SERIES = [
    { id: 'DDR5', name: 'DDR5 16Gb' },
    { id: 'DDR4', name: 'DDR4 16Gb' },
    { id: 'DDR4-8', name: 'DDR4 8Gb' },
    { id: 'GDDR6', name: 'GDDR6 8Gb' },
  ];
  const money = (v, d = 2) => '$' + Number(v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function css() {
    const st = document.createElement('style');
    st.textContent =
      '.sg-rt{position:relative;overflow:hidden;background:#0A0619;border-bottom:1px solid #3A2C7A;font:600 14px/1 "Space Grotesk",Inter,system-ui,sans-serif;white-space:nowrap}' +
      '.sg-rt-lab{position:absolute;left:0;top:0;bottom:0;z-index:2;display:flex;align-items:center;padding:0 14px;background:#0A0619;box-shadow:12px 0 12px #0A0619;color:#FF8A1A;letter-spacing:1.5px;font-size:12px;text-decoration:none}' +
      '.sg-rt-run{display:inline-flex;align-items:center;gap:18px;padding:11px 0 11px 110px;animation:sgrt 60s linear infinite}' +
      '.sg-rt:hover .sg-rt-run{animation-play-state:paused}' +
      '@keyframes sgrt{to{transform:translateX(-50%)}}' +
      '.sg-rt .tk{color:#fff;text-decoration:none}.sg-rt .tk b{color:#B9B1E0;font-weight:600;margin-right:4px}.sg-rt .tk i{font-style:normal;margin-left:4px}' +
      '.sg-rt .up{color:#7CF0A8}.sg-rt .dn{color:#FF8FA6}.sg-rt .fl{color:#B9B1E0}.sg-rt .sep{color:#3A2C7A}' +
      '@media (prefers-reduced-motion:reduce){.sg-rt-run{animation:none}}';
    document.head.appendChild(st);
  }

  function build(data) {
    const cells = [];
    for (const s of SERIES) {
      const t = (data.today || {})[s.id];
      if (!t) continue;
      const up = t.chg > 0, flat = !t.chg;
      cells.push(`<a class="tk" href="/pros/#ram"><b>${esc(s.name)}</b> ${money(t.avg, 3)} <i class="${flat ? 'fl' : up ? 'up' : 'dn'}">${flat ? '■' : up ? '▲' : '▼'} ${Math.abs(t.chg).toFixed(2)}%</i></a>`);
    }
    // Amazon's Associates rules: no copied Amazon prices on our pages, so kits show a "check price" link only.
    for (const k of (data.kits || []).slice(0, 8)) {
      cells.push(`<a class="tk" href="${esc(k.url)}" target="_blank" rel="sponsored nofollow noopener"><b>${esc(k.gen)} ${k.gb || ''}GB</b> ${esc(String(k.short || '').replace(/ (DDR[45]|RAM).*/i, ''))} <i class="fl">check price on Amazon</i></a>`);
    }
    return cells;
  }

  let el;
  async function load() {
    try {
      const r = await fetch('/data/ram.json', { cache: 'no-cache' });
      if (!r.ok) return;
      const cells = build(await r.json());
      if (!cells.length) return;
      if (!el) {
        el = document.createElement('div');
        el.className = 'sg-rt';
        el.setAttribute('aria-label', 'Live RAM prices');
        const header = document.querySelector('header.site-header') || document.querySelector('header');
        if (header && header.parentNode) header.parentNode.insertBefore(el, header.nextSibling);
        else document.body.insertBefore(el, document.body.firstChild);
      }
      const sep = '<span class="sep" aria-hidden="true">•</span>';
      const row = cells.join(sep);
      el.innerHTML = `<a class="sg-rt-lab" href="/pros/#ram">LIVE RAM</a><div class="sg-rt-run">${row}${sep}${row}${sep}</div>`;
      el.querySelector('.sg-rt-run').style.animationDuration = Math.max(30, cells.length * 6) + 's';
    } catch (e) { /* offline or blocked: leave the page as it is */ }
  }

  function start() {
    if (document.getElementById('ramTape')) return; // Pro setups page has its own strip
    css();
    load();
    setInterval(load, 5 * 60 * 1000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();

/* Store click counter: this file loads on every page, so it records each click on an Amazon or
   other store link as a GoatCounter event, with the page it came from as the title.
   Amazon clicks show as "amazon/<product id>"; every other store shows as "store/<store>"
   (for example store/kinguin, store/cheapshark for game deal buttons, store/gameseal).
   Links themselves are not changed, so affiliate tags stay as they are. No personal data is sent. */
(function () {
  var NOT_STORE = /(^|\.)(steelgamesapp\.com|steamstatic\.com|googleapis\.com|gstatic\.com|google\.com|tiktok\.com|instagram\.com|facebook\.com|youtube\.com|youtu\.be|twitch\.tv|discord\.gg|discord\.com|x\.com|twitter\.com|reddit\.com|github\.com|pexels\.com|rtings\.com|pcgamer\.com|bgr\.com|tomshardware\.com|techradar\.com|ign\.com|theverge\.com|wikipedia\.org|goatcounter\.com)$|\.gov$/;
  function asin(href) {
    var m = /\/(?:dp|gp\/product)\/([A-Z0-9]{10})/.exec(href);
    if (m) return m[1];
    if (/\/blackfriday/.test(href)) return 'blackfriday';
    if (/\/s\?/.test(href)) return 'search';
    return 'other';
  }
  function store(a) {
    var h = (a.hostname || '').toLowerCase().replace(/^www\./, '');
    if (!h || NOT_STORE.test(h)) return '';
    if (/(^|\.)cheapshark\.com$/.test(h)) return /\/redirect/.test(a.pathname) ? 'cheapshark' : '';
    var parts = h.split('.');
    if (/\.(sjv\.io|pxf\.io|pvxt\.net|ojrq\.net)$/.test(h)) return parts[0] === 'go' ? 'impact' : parts[0];
    if (parts[0] === 'impact' && parts.length > 2) return parts[1];
    if (/(^|\.)awin1\.com$/.test(h)) { var m = /awinmid=(\d+)/.exec(a.href); return 'awin-' + (m ? m[1] : 'x'); }
    return parts.length > 1 ? parts[parts.length - 2] : h;
  }
  function send(path, title, tries) {
    try {
      if (window.goatcounter && window.goatcounter.count) { window.goatcounter.count({ path: path, title: title, event: true }); return; }
    } catch (e) { return; }
    if ((tries || 0) < 3) setTimeout(function () { send(path, title, (tries || 0) + 1); }, 500);
  }
  function onClick(e) {
    if (e.type === 'auxclick' && e.button !== 1) return;
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a || !/^https?:$/.test(a.protocol)) return;
    if (/(^|\.)amazon\.[a-z.]+$|(^|\.)amzn\.to$/.test(a.hostname)) { send('amazon/' + asin(a.href), location.pathname); return; }
    var s = store(a);
    if (s) send('store/' + s, location.pathname);
  }
  document.addEventListener('click', onClick, true);
  document.addEventListener('auxclick', onClick, true);
})();

;/* sg-shop-nav: add Shop link to the menu on every page */
(function(){try{var n=document.querySelector('nav.nav');if(!n||n.querySelector('a[href^="/shop"]'))return;var a=document.createElement('a');a.href='/shop/';a.textContent='Shop';var g=n.querySelector('a[href="/gear.html"]');if(g)n.insertBefore(a,g);else n.appendChild(a);}catch(e){}})();

;/* sg-bf-bar: site-wide Black Friday / Cyber Monday bar linking to the live deals hub (hides after Dec 1, 2026) */
(function(){try{
  if(Date.now()>Date.parse('2026-12-01T23:59:59-06:00')||location.pathname.indexOf('/black-friday')===0)return;
  function go(){if(document.getElementById('sgBfBar'))return;
    var b=document.createElement('a');b.id='sgBfBar';b.href='/black-friday/';
    var cm=Date.now()>Date.parse('2026-11-29T00:00:00-06:00');
    b.innerHTML='<b>'+(cm?'CYBER MONDAY':'BLACK FRIDAY')+'</b> Live deals on gaming gear, PC games and gift cards &rarr;';
    b.style.cssText='display:block;text-align:center;padding:10px 14px;background:linear-gradient(90deg,#FF7A1A,#E0303A);color:#140D33;font:600 15px Inter,system-ui,sans-serif;text-decoration:none';
    b.addEventListener('click',function(){try{window.goatcounter&&goatcounter.count&&goatcounter.count({path:'bf-bar-click',title:location.pathname,event:true})}catch(e){}});
    var h=document.querySelector('header.site-header')||document.querySelector('header');
    if(h&&h.parentNode)h.parentNode.insertBefore(b,h);else document.body.insertBefore(b,document.body.firstChild);}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go();
}catch(e){}})();
