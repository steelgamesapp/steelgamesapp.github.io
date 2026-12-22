#!/usr/bin/env python3
"""Injects a clean, idempotent, topic-matched SteelGames Gear & Gift-Card CTA box
into every /guides/*/index.html that lacks in-article /shop/ and /gift-cards/ CTAs.
Zero invented prices, zero tested-by-us claims.
"""
import glob
import html as html_lib
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START_MARK = "<!--sg-guide-cta-start-->"
END_MARK = "<!--sg-guide-cta-end-->"


def pick_topic(slug):
    s = slug.lower()
    if any(k in s for k in ("mouse", "dpi", "edpi")):
        return ("mouse", "Lightweight Gaming Mice", "https://www.amazon.com/s?k=lightweight+wireless+gaming+mouse&tag=steelgames-20")
    if any(k in s for k in ("controller", "deadzone", "dualsense")):
        return ("controller", "Low-Latency Hall Effect Controllers", "https://www.amazon.com/s?k=hall+effect+gaming+controller&tag=steelgames-20")
    if any(k in s for k in ("keyboard", "rapid-trigger")):
        return ("keyboard", "Mechanical & Hall Effect Keyboards", "https://www.amazon.com/s?k=hall+effect+gaming+keyboard&tag=steelgames-20")
    if any(k in s for k in ("headset", "audio", "mic")):
        return ("audio", "Low-Latency Gaming Headsets", "https://www.amazon.com/s?k=wireless+gaming+headset&tag=steelgames-20")
    if any(k in s for k in ("monitor", "tv", "hdr", "120hz", "240hz")):
        return ("monitor", "High-Refresh Gaming Monitors & HDMI 2.1", "https://www.amazon.com/s?k=1440p+180hz+gaming+monitor&tag=steelgames-20")
    if any(k in s for k in ("ally", "steam-deck", "handheld")):
        return ("ally", "Handheld Docks, Cases & Storage", "https://www.amazon.com/s?k=rog+ally+x+steam+deck+dock&tag=steelgames-20")
    if any(k in s for k in ("gpu", "fps", "ram", "ssd", "pc", "windows", "cs2", "valorant", "apex", "warzone", "fortnite", "battlefield")):
        return ("fps", "FPS Upgrade Gear (Mice, Monitors & SSDs)", "https://www.amazon.com/s?k=pc+gaming+upgrade+gear&tag=steelgames-20")
    return ("deals", "Curated Gaming Gear on Amazon", "https://www.amazon.com/s?k=pc+gaming+accessories&tag=steelgames-20")


def build_box(slug):
    topic, label, amz_url = pick_topic(slug)
    e = html_lib.escape
    return (
        f"\n{START_MARK}\n"
        '<section class="sg-cta-box" style="max-width:960px;margin:20px auto;background:linear-gradient(135deg,#1F1650 0%,#261B5C 65%,#35288A 100%);border:1px solid rgba(255,138,26,.45);border-radius:16px;padding:18px 20px;color:#fff">'
        '<p style="margin:0 0 6px;font:700 11px/1.2 Space Grotesk,sans-serif;text-transform:uppercase;letter-spacing:.8px;color:#FFB020">SteelGames Upgrade &amp; Savings Stack</p>'
        '<h2 style="margin:0 0 8px;font-size:clamp(18px,2.8vw,23px);color:#fff">Upgrade Your Setup or Stack Extra Savings on Console Games</h2>'
        '<p style="margin:0 0 14px;color:#DAD4F7;font-size:14px;line-height:1.55">Compare curated gaming gear picks based on published specs, or stack discounted PlayStation, Xbox, and Nintendo eShop gift cards before buying your next digital game.</p>'
        '<div style="display:flex;gap:10px;flex-wrap:wrap">'
        f'<a href="{amz_url}" target="_blank" rel="sponsored nofollow noopener" style="padding:10px 15px;border-radius:10px;background:#FF8A1A;color:#1A0E04;text-decoration:none;font-weight:700;font-size:14px">Shop {e(label)} on Amazon &rarr;</a>'
        f'<a href="/shop/?topic={e(topic)}" style="padding:10px 15px;border-radius:10px;background:rgba(15,10,36,.75);border:1px solid rgba(218,212,247,.3);color:#fff;text-decoration:none;font-weight:600;font-size:14px">Browse SteelGames Shop &rarr;</a>'
        '<a href="/gift-cards/" style="padding:10px 15px;border-radius:10px;background:rgba(15,10,36,.75);border:1px solid rgba(255,138,26,.45);color:#FFB020;text-decoration:none;font-weight:600;font-size:14px">Discounted PSN / Xbox / eShop Gift Cards &rarr;</a>'
        '<a href="/deals/" style="padding:10px 15px;border-radius:10px;background:rgba(15,10,36,.75);border:1px solid rgba(218,212,247,.25);color:#DAD4F7;text-decoration:none;font-weight:600;font-size:14px">Today&rsquo;s PC Game Deals &rarr;</a>'
        '</div>'
        '</section>\n'
        f"{END_MARK}\n"
    )


def main():
    updated = 0
    skipped = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "guides", "*", "index.html"))):
        slug = os.path.basename(os.path.dirname(f))
        page = open(f, "r", encoding="utf-8", errors="ignore").read()
        if START_MARK in page:
            skipped += 1
            continue
        if "/gift-cards/" in page and "/shop/" in page:
            skipped += 1
            continue
        anchor = page.rfind("</main>")
        if anchor < 0:
            continue
        box = build_box(slug)
        new_page = page[:anchor] + box + page[anchor:]
        with open(f, "w", encoding="utf-8") as out:
            out.write(new_page)
        updated += 1
    print(f"Monetized {updated} legacy guides with /shop/ + /gift-cards/ + Amazon CTAs (skipped {skipped} already monetized).")


if __name__ == "__main__":
    main()
