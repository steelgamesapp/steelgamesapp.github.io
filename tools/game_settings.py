"""'Best settings' tab on game pages. Built only from the game's own saved Steam details plus general
system settings, and labelled as a starting point: nothing here claims the game was tested."""
import html, re

START, END = "<!--settings-->", "<!--/settings-->"
_e = lambda s: html.escape(str(s))


def _specs(rows):
    d = dict(rows or [])
    return [(label, d[k]) for label, k in (("Graphics", "Graphics"), ("Processor", "Processor"), ("Memory", "Memory")) if d.get(k)]


def _ol(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def section(m, appid):
    if not m or not appid:
        return ""
    name = m.get("name") or "this game"
    p = m.get("platforms") or {}
    need = ""
    for title, key in (("Minimum", "min"), ("Recommended", "rec")):
        s = _specs(m.get(key)) if p.get("windows") else []
        if s:
            need += f"<p><strong>{title}:</strong> " + "; ".join(f"{_e(k)}: {_e(v)}" for k, v in s) + "</p>"
    presets = ('<h3>In the game</h3>' + _ol([
        "<strong>Below the recommended specs:</strong> start on Low. Lower shadows first, then resolution or upscaling if offered.",
        "<strong>Meets the recommended specs:</strong> start on Medium or High at your screen's own resolution.",
        "<strong>Well above them:</strong> start on the highest preset, then set the frame limit to your screen's refresh rate.",
        "Stuttering? Lower one setting at a time (shadows, then effects, then anti-aliasing) and test again."]))
    tabs = []
    if p.get("windows"):
        tabs.append(("win", "Windows", need + _ol([
            "Settings &gt; Gaming &gt; Game Mode: On.",
            "Settings &gt; System &gt; Display &gt; Advanced display: pick your screen's highest refresh rate.",
            "Laptop or two graphics chips: Settings &gt; System &gt; Display &gt; Graphics, set the game to High performance.",
            "Update your graphics driver before changing anything else."]) + presets))
    if p.get("mac"):
        tabs.append(("mac", "Mac", _ol([
            "Plug in, and turn Low Power Mode off in System Settings &gt; Battery.",
            "Play full screen. Recent Apple silicon Macs turn on Game Mode by themselves.",
            "In the game, start on Medium. Raise it if it runs smoothly, lower resolution and shadows if not."])))
    deck = {"3": "Verified", "2": "Playable", "1": "Unsupported"}.get(str(m.get("deck")), "not rated")
    linux = _ol(["Press the <strong>&hellip;</strong> button, open Performance, and set a frame limit you can hold (40 or 30 saves battery).",
                 "Start the game on Medium at the Deck's own resolution; lower shadows first.",
                 f'Check player reports on <a rel="noopener" href="https://www.protondb.com/app/{_e(appid)}">ProtonDB</a>.'])
    tabs.append(("deck", "Steam Deck / Linux", f"<p><strong>Valve's Steam Deck rating:</strong> {deck}</p>" + linux))
    heads = "".join(f'<button type="button" class="tag" data-os="{k}" aria-pressed="{"true" if i == 0 else "false"}">{n}</button>' for i, (k, n, _) in enumerate(tabs))
    panes = "".join(f'<div data-pane="{k}"{"" if i == 0 else " hidden"}>{b}</div>' for i, (k, n, b) in enumerate(tabs))
    js = ("<script>(function(){var s=document.getElementById('settings');function show(k){"
          "if(!s.querySelector('[data-pane=\"'+k+'\"]'))return;"
          "s.querySelectorAll('[data-pane]').forEach(function(x){x.hidden=x.dataset.pane!==k});"
          "s.querySelectorAll('[data-os]').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.os===k)})}"
          "s.addEventListener('click',function(e){var b=e.target.closest('[data-os]');if(b)show(b.dataset.os)});"
          "var u=navigator.userAgent;if(/Android|iPhone|iPad/.test(u))return;"
          "show(/Windows/.test(u)?'win':/Mac OS/.test(u)?'mac':/Linux/.test(u)?'deck':'')})()</script>")
    return (f'{START}<section class="block" id="settings"><div class="wrap"><h2>Best settings for {_e(name)}</h2>'
            "<style>#settings [data-os]{cursor:pointer;font:inherit}#settings [aria-pressed=true]{background:#7c3aed;border-color:#ff7a18;color:#fff}</style>"
            f'<div class="tags">{heads}</div>{panes}'
            f'<p class="fine">A starting point from the game\'s listed specs and standard system settings, not a hands-on test of this game. '
            f'Per-game fixes: <a rel="noopener" href="https://www.pcgamingwiki.com/api/appid.php?appid={_e(appid)}">PCGamingWiki</a>.</p>'
            f"</div></section>{js}{END}\n")


def apply(page, m, appid):
    """Put (or refresh) the section just above the gear block. Returns the page unchanged if it can't."""
    sec = section(m, appid)
    page = re.sub(re.escape(START) + ".*?" + re.escape(END) + "\n?", "", page, flags=re.S)
    at = page.find("<!--gear-->")
    return page[:at] + sec + page[at:] if sec and at >= 0 else page
