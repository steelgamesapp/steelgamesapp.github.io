"""Builds bundles/index.html: this week's game bundles from Humble Bundle and Fanatical.

Data comes from data/bundles.json. These links are kept off the game deal buttons on purpose: game prices on
SteelGames come from CheapShark, which requires its own redirect for the stores it tracks (Humble and Fanatical
among them). This page uses no CheapShark data, so each bundle can carry the store's own affiliate link once the
store approves SteelGames (fill data/bundles.json "affiliate"). Until then the buttons go straight to the store.
Run: python3 tools/bundles_page.py
"""
import html
import json
import os
import urllib.parse
from datetime import date

import layout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "bundles.json")
OUT = os.path.join(ROOT, "bundles", "index.html")
e = html.escape

CSS = """<style>
.bd-grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));margin:16px 0 28px}
.bd-card{background:#18113A;border:1px solid #2E2463;border-radius:14px;padding:18px;display:flex;flex-direction:column;gap:10px}
.bd-kind{font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:#8FB4E3;margin:0}
.bd-card h3{margin:0;font-size:1.15rem}
.bd-price{font-family:'Space Grotesk',sans-serif;font-size:1.4rem;font-weight:700;color:#FF7A1A;margin:0}
.bd-card ul{margin:0;padding-left:18px}
.bd-card li{margin:2px 0}
.bd-games{color:#C9C2EC;font-size:.92rem;margin:0}
.bd-ends{font-size:.85rem;color:#DAD4F7;margin:0}
.bd-buy{margin-top:auto;display:inline-block;text-align:center;background:#FF7A1A;color:#0F0A24;font-weight:700;border-radius:10px;padding:11px 14px;text-decoration:none}
.bd-buy:hover{filter:brightness(1.08)}
.bd-store{color:#C9C2EC;margin-top:-6px}
</style>"""

JS = """<script>
document.addEventListener('click',function(ev){var a=ev.target.closest('.bd-buy');if(!a||!a.dataset.bd||!window.goatcounter||!goatcounter.count)return;
 goatcounter.count({path:'bundle-click-'+a.dataset.bd,event:true})});
</script>"""


def link(d, b):
    tpl = (d.get("affiliate") or {}).get(b["store"], "")
    if tpl:
        return tpl.replace("{url}", urllib.parse.quote(b["url"], safe="")), True
    return b["url"], False


def slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")[:60]


def nice_date(iso):
    y, m, dd = (int(x) for x in iso.split("-"))
    return date(y, m, dd).strftime("%B %-d, %Y")


def card(d, b):
    href, aff = link(d, b)
    store = d["stores"][b["store"]]["name"]
    tiers = "".join(f"<li>{e(t)}</li>" for t in b.get("tiers", []))
    games = ", ".join(e(g) for g in b.get("games", []))
    ends = f'<p class="bd-ends">Ends {e(nice_date(b["ends"]))}</p>' if b.get("ends") else '<p class="bd-ends">Check the store for the end date</p>'
    rel = "sponsored noopener" if aff else "noopener"
    return f"""<article class="bd-card">
<p class="bd-kind">{e(b.get("kind", "Bundle"))}</p>
<h3>{e(b["name"])}</h3>
<p class="bd-store fine">{e(store)}</p>
<p class="bd-price">{e(b["price"])}</p>
<ul class="fine">{tiers}</ul>
<p class="bd-games">Includes {games}{" and more" if games else ""}.</p>
{ends}
<a class="bd-buy" href="{e(href)}" rel="{rel}" target="_blank" data-bd="{e(b['store'] + '-' + slug(b['name']))}">See the bundle at {e(store)}</a>
</article>"""


def build():
    d = json.load(open(DATA))
    today = date.today().isoformat()
    live = [b for b in d["bundles"] if not b.get("ends") or b["ends"] >= today]
    sections = ""
    for sid, s in d["stores"].items():
        mine = [b for b in live if b["store"] == sid]
        if not mine:
            continue
        sections += (f'<section class="block" id="{sid}"><h2>{e(s["name"])} bundles</h2><p>{e(s["about"])}</p>'
                     f'<div class="bd-grid">{"".join(card(d, b) for b in mine)}</div></section>')
    body = f"""<main id="main"><div class="wrap">
<section class="hero">
<p class="crumbs"><a href="/">Home</a> / <a href="/games.html">Games</a> / Bundles</p>
<p class="eyebrow">Game bundles this week</p>
<h1>The best PC game bundles right now</h1>
<p class="lede">Bundles are the cheapest way to fill a Steam library: several games for the price of one. Here are the ones worth a look from Humble Bundle and Fanatical, checked {e(nice_date(d["checked"]))}.</p>
</section>
{sections}
<section class="block" id="tips">
<h2>Before you buy a bundle</h2>
<ul class="gc-tips fine">
<li>Check which games you already own. Most bundles give Steam keys, and a key for a game you own is wasted (you can gift it to a friend instead).</li>
<li>Look at the tiers. The top tier is often only a few dollars more and adds the best games.</li>
<li>Redeem your keys soon. Some bundles set a deadline to claim them.</li>
</ul>
<p class="fine">We may earn a commission when you buy through these links, at no extra cost to you. Prices and games are the stores' own on the date above and can change.</p>
</section>
</div></main>
"""
    page = (layout.head("Best PC game bundles this week: Humble Bundle and Fanatical | SteelGames",
                        "This week's best PC game bundles from Humble Bundle and Fanatical, with prices, tiers and end dates.",
                        layout.SITE + "/bundles/", CSS) + layout.header("bundles") + body + JS + layout.footer())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(page)
    print(f"wrote {OUT}: {len(live)} bundles")


if __name__ == "__main__":
    build()
