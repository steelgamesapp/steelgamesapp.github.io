/* Standalone copy of the store click counter in ram-ticker.js, for pages that do not load ram-ticker.js (the app). */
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

