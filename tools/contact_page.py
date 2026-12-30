"""/contact.html, built with the shared layout."""
import os

import layout

SITE = "https://steelgamesapp.com"


def build():
    return (layout.head("Contact SteelGames", "How to reach SteelGames: price errors, privacy requests, advertising and general questions.", f"{SITE}/contact.html")
            + layout.header()
            + """<main>
<section class="hero"><div class="wrap"><h1>Contact us</h1>
<p class="lede">Email <a href="mailto:steelgames.app@outlook.com">steelgames.app@outlook.com</a>. A real person reads it.</p></div></section>
<section class="block"><div class="wrap">
<h2>What to write about</h2>
<ul>
<li><strong>A wrong price or broken link:</strong> send the page address and what you saw at the store.</li>
<li><strong>Privacy:</strong> ask what we hold about you, or ask us to remove it. See the <a href="/privacy.html">privacy policy</a>.</li>
<li><strong>Advertising and partnerships:</strong> see <a href="/advertise.html">advertise with us</a>.</li>
<li><strong>Orders and refunds:</strong> we don't sell games. Contact the store you bought from.</li>
</ul>
<p>SteelGames is a product of Lonestar PPS, LLC, a veteran-owned company.</p>
</div></section>
</main>
""" + layout.footer())


if __name__ == "__main__":
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "contact.html"), "w", encoding="utf-8") as fh:
        fh.write(build())
