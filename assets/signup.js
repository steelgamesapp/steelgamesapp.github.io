/* Deal-alert signup box. Shows once per page just above the footer, on pages that load this file.
   Settings live in /data/signup.json. With a Buttondown username set it shows an email form (Buttondown's
   plain HTML embed, no server of ours involved); with none set it shows the Discord link only.
   Counts views and signups in GoatCounter as events (no personal data). */
(function () {
  if (window.__sgSignup || document.getElementById('sg-signup') || !document.querySelector('footer.site-footer')) return;
  window.__sgSignup = true;
  var p = location.pathname;
  if (/^\/(app|cart|wishlist|sync|privacy|terms|embed)(\/|\.html|$)/.test(p)) return;
  function count(path) {
    try { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: path, title: p, event: true }); } catch (e) {}
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  fetch('/data/signup.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
    if (!c) return;
    var user = String(c.buttondown_username || '').trim();
    if (user && !/^[A-Za-z0-9_-]+$/.test(user)) { user = ''; try { console.warn('SteelGames signup: buttondown_username has unsupported characters; email form disabled.'); } catch (e) {} } // never post to a different account
    if (!user && !c.discord) return;
    var box = document.createElement('section');
    box.id = 'sg-signup';
    box.setAttribute('aria-label', 'Deal alerts');
    box.style.cssText = 'max-width:1100px;margin:32px auto;padding:20px 22px;background:#1B1245;border:1px solid #3A2C7A;border-radius:16px;color:#fff;font-family:Inter,system-ui,sans-serif';
    var head = user ? (c.heading || 'Get deal alerts') : 'Get live deal alerts on Discord';
    var sub = user ? (c.sub || '') : 'Real game deals and gear picks, posted as they happen.';
    var html = '<h2 style="margin:0 0 6px;font-size:20px">' + esc(head) + '</h2><p style="margin:0 0 12px;color:#CFC8F0;font-size:15px">' + esc(sub) + '</p>';
    if (user) {
      html += '<form id="sg-signup-form" action="https://buttondown.com/api/emails/embed-subscribe/' + user + '" method="post" target="sgsignup" ' +
        'style="display:flex;gap:8px;flex-wrap:wrap"><input type="email" name="email" required placeholder="you@example.com" aria-label="Email address" ' +
        'style="flex:1 1 240px;min-height:46px;padding:0 14px;border-radius:12px;border:1px solid #3A2C7A;background:#140D33;color:#fff;font:inherit;font-size:16px">' +
        '<input type="hidden" value="1" name="embed"><button type="submit" style="min-height:46px;padding:0 18px;border-radius:12px;border:0;background:#FF7A1A;color:#140D33;font:700 16px Inter,system-ui,sans-serif;cursor:pointer">Send me deals</button></form>' +
        '<p style="margin:8px 0 0;color:#9d95c9;font-size:12px">We use your email only to send these deals. See our <a href="/privacy.html" style="color:#FF8A1A">privacy policy</a>.</p>';
    }
    if (c.discord) html += '<p style="margin:' + (user ? '10px' : '0') + ' 0 0;font-size:14px">' + (user ? 'Prefer chat? ' : '') + '<a href="' + esc(c.discord) + '" rel="noopener" style="color:#FF8A1A;font-weight:700">Join the SteelGames Discord for live deal alerts</a></p>';
    box.innerHTML = html;
    var f = document.querySelector('footer.site-footer');
    f.parentNode.insertBefore(box, f);
    count('signup/view');
    var form = document.getElementById('sg-signup-form');
    if (form) form.addEventListener('submit', function () {
      count('signup/submit');
      window.open('about:blank', 'sgsignup', 'scrollbars=yes,width=800,height=600');
    });
  }).catch(function () {});
})();
