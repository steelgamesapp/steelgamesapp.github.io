#!/usr/bin/env python3
"""High-throughput FreeLLMAPI SEO Guide Factory for SteelGames.
Uses model='auto' + smart 429 exponential backoff + paced workers (zero paid tokens).
Renders exact SteelGames HTML with FAQPage JSON-LD + /shop/ + /gift-cards/ CTAs.
"""
import argparse
import concurrent.futures
import html as html_lib
import json
import os
import re
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDES_DIR = os.path.join(ROOT, "guides")
KEY_PATH = os.path.expanduser("~/.freellmapi-key")
API_URL = "http://127.0.0.1:31415/v1/chat/completions"

TOPICS = [
    ("best-mouse-dpi-edpi-settings-fps-shooters", "Best Mouse DPI & eDPI Settings for Competitive FPS (2026 Guide)", "Mouse & eDPI Settings", "mouse", "https://www.amazon.com/s?k=lightweight+wireless+gaming+mouse&tag=steelgames-20", "Browse Lightweight Gaming Mice on Amazon"),
    ("best-windows-11-settings-for-gaming-fps", "Best Windows 11 Settings for Maximum Gaming FPS & Low Latency (2026)", "Windows 11 FPS Optimization", "fps", "https://www.amazon.com/s?k=nvme+gen4+gaming+ssd+2tb&tag=steelgames-20", "Upgrade Storage & PC Gear on Amazon"),
    ("best-ps5-pro-tv-settings-hdr-120hz-vrr", "Best PS5 Pro & PS5 TV Settings for 120Hz, VRR, and HDR (2026)", "PS5 & TV Display Settings", "ps5", "https://www.amazon.com/s?k=hdmi+2.1+certified+cable+48gbps&tag=steelgames-20", "Shop Certified HDMI 2.1 Cables on Amazon"),
    ("best-xbox-series-x-tv-settings-120hz-vrr", "Best Xbox Series X|S TV & Monitor Settings for 120Hz and Low Lag", "Xbox Series X Display Settings", "xbox", "https://www.amazon.com/s?k=xbox+hall+effect+controller&tag=steelgames-20", "Shop Xbox Low-Lag Controllers on Amazon"),
    ("best-rog-ally-x-settings-fps-battery-life", "Best ROG Ally X Settings for Higher FPS & Longer Battery Life (2026)", "ROG Ally X Handheld Settings", "ally", "https://www.amazon.com/s?k=rog+ally+x+dock+carrying+case&tag=steelgames-20", "Shop ROG Ally X Docks & Accessories on Amazon"),
    ("best-steam-deck-oled-settings-60fps-battery", "Best Steam Deck OLED Settings for Smooth Frame Pacing & Battery", "Steam Deck OLED Settings", "handheld", "https://www.amazon.com/s?k=steam+deck+microsd+card+1tb&tag=steelgames-20", "Shop Steam Deck Storage & Docks on Amazon"),
    ("best-nvidia-control-panel-settings-gaming-2026", "Best NVIDIA Control Panel & App Settings for Gaming FPS & Reflex", "NVIDIA GPU Settings", "gpu", "https://www.amazon.com/s?k=displayport+1.4+240hz+cable&tag=steelgames-20", "Shop High-Refresh Display Cables on Amazon"),
    ("best-amd-adrenalin-settings-fps-anti-lag", "Best AMD Adrenalin Settings for Gaming FPS, Anti-Lag & FSR (2026)", "AMD Radeon Settings", "gpu", "https://www.amazon.com/s?k=1440p+180hz+gaming+monitor&tag=steelgames-20", "Shop High-Refresh Gaming Monitors on Amazon"),
    ("how-to-fix-micro-stuttering-pc-games-windows-11", "How to Fix Micro-Stuttering & Frame Drops in PC Games (2026 Checklist)", "PC Stutter & Frame Pacing Fix", "fps", "https://www.amazon.com/s?k=ddr5+gaming+ram+32gb+6000mhz&tag=steelgames-20", "Shop Gaming RAM & Cooling on Amazon"),
    ("best-gaming-monitor-settings-overdrive-freesync-gsync", "Best Gaming Monitor Settings: Overdrive, G-Sync, FreeSync & Response Time", "Monitor & Refresh Rate Guide", "monitor", "https://www.amazon.com/s?k=oled+gaming+monitor+240hz&tag=steelgames-20", "Shop Gaming Monitors on Amazon"),
    ("best-gaming-headset-eq-settings-footsteps-fps", "Best Gaming Headset EQ Settings to Hear Footsteps Clearly in FPS Games", "Gaming Audio & EQ Guide", "audio", "https://www.amazon.com/s?k=wireless+gaming+headset+low+latency&tag=steelgames-20", "Shop Gaming Headsets on Amazon"),
    ("best-portable-gaming-monitor-setup-ps5-xbox-ally", "How to Set Up a Portable Gaming Monitor for PS5, Xbox & ROG Ally X", "Portable Monitor Setup Guide", "monitor", "https://www.amazon.com/s?k=uperfect+portable+gaming+monitor+120hz&tag=steelgames-20", "Shop Portable Gaming Monitors on Amazon"),
    ("best-hall-effect-keyboard-rapid-trigger-settings", "Best Hall Effect Keyboard Actuation & Rapid Trigger Settings for FPS", "Rapid Trigger Keyboard Guide", "keyboard", "https://www.amazon.com/s?k=hall+effect+rapid+trigger+gaming+keyboard&tag=steelgames-20", "Shop Rapid Trigger Keyboards on Amazon"),
    ("how-to-stack-console-gift-cards-psn-xbox-eshop", "How to Save Extra on PS5, Xbox & Switch Games With Gift Card Stacking", "Console Gift Card Stacking", "deals", "https://www.amazon.com/s?k=ps5+xbox+controller+charging+dock&tag=steelgames-20", "Shop Console Accessories on Amazon"),
    ("best-budget-pc-upgrades-for-higher-fps-2026", "Best High-Impact PC Upgrades for Higher FPS Without a Full Rebuild", "PC Upgrade Priorities", "pc", "https://www.amazon.com/s?k=pc+gaming+upgrade+ssd+ram&tag=steelgames-20", "Shop PC Upgrade Parts on Amazon"),
]


def load_key():
    with open(KEY_PATH, "r", encoding="utf-8-sig") as f:
        return f.readline().lstrip("\ufeff").strip()


FAST_MODELS = ["llama-4-scout", "llama-3.3-70b-fp8-fast", "gemma-4-31b-it", "gpt-oss-120b"]


def call_free(key, sys_prompt, user_prompt, idx=0):
    for attempt in range(5):
        model = FAST_MODELS[(idx + attempt) % len(FAST_MODELS)] if attempt < 4 else "auto"
        body = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.35,
            "max_tokens": 2400,
        }).encode("utf-8")
        req = urllib.request.Request(
            API_URL,
            data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=35) as r:
                data = json.load(r)
            raw = (data["choices"][0]["message"]["content"] or "").strip()
            raw = re.sub(r"<think>[\s\S]*?</think>", "", raw).strip()
            m = re.search(r"\{[\s\S]*\}", raw)
            if m:
                return json.loads(m.group(0))
        except urllib.error.HTTPError as e:
            time.sleep(5 if e.code == 429 else 1.5)
        except Exception:
            time.sleep(1.5)
    return None


def build_one(idx, spec, key):
    slug, title, eyebrow, shop_topic, amz_url, amz_label = spec
    out_dir = os.path.join(GUIDES_DIR, slug)
    out_file = os.path.join(out_dir, "index.html")
    if os.path.exists(out_file):
        return (slug, "exists")

    if idx > 0:
        time.sleep(2.0)

    sys_prompt = (
        "You are a senior gaming hardware & settings editor for SteelGames (steelgamesapp.com). "
        "Output ONLY a valid JSON object matching this exact schema:\n"
        "{\n"
        '  "meta_desc": "140-158 char SEO meta description",\n'
        '  "lede": "2 crisp sentences explaining why default settings hold gamers back and what this checklist fixes.",\n'
        '  "section1_title": "1. ...",\n'
        '  "table1": [["Setting", "Recommended Value", "Why It Matters"], ... 5 rows],\n'
        '  "section2_title": "2. ...",\n'
        '  "table2": [["Setting / Step", "Recommended Value", "Why It Matters"], ... 5 rows],\n'
        '  "pro_tips": ["3 crisp actionable tips"],\n'
        '  "faqs": [{"q": "...", "a": "..."}, {"q": "...", "a": "..."}, {"q": "...", "a": "..."}]\n'
        "}\n"
        "STRICT GUARDRAILS:\n"
        "- ZERO invented prices, dollar figures ($), discount percentages (%), or fake lab FPS benchmarks.\n"
        "- NEVER claim SteelGames tested or measured hardware in a lab.\n"
        "- NEVER recommend Steam Wallet gift cards (only PlayStation, Xbox, and Nintendo eShop gift cards on /gift-cards/).\n"
        "- Be concrete with real menu paths."
    )
    user_prompt = f"Write the complete structured SteelGames guide JSON for: {title} (category: {eyebrow})."
    data = call_free(key, sys_prompt, user_prompt, idx=idx)
    if not data or not data.get("table1") or not data.get("faqs"):
        return (slug, "failed_gen")

    blob = json.dumps(data)
    if "$" in blob or "we tested" in blob.lower() or "steam wallet" in blob.lower():
        audit_sys = "Sanitize this JSON: remove any dollar signs ($), invented percentages, 'we tested' claims, or 'Steam Wallet' mentions while preserving valid JSON with exact same keys. Output ONLY JSON."
        data = call_free(key, audit_sys, blob)
        if not data or "$" in json.dumps(data):
            return (slug, "failed_guardrail")

    e = html_lib.escape
    def render_rows(rows):
        out = []
        for r in rows:
            if isinstance(r, list) and len(r) >= 3:
                if r[0].lower() in ("setting", "setting / step"):
                    continue
                out.append(f"<tr><td><b>{e(str(r[0]))}</b></td><td>{e(str(r[1]))}</td><td>{e(str(r[2]))}</td></tr>")
        return "\n        ".join(out)

    tips_html = "".join(f"<li>{e(str(t))}</li>" for t in (data.get("pro_tips") or [])[:4])
    faqs = data.get("faqs") or []
    faq_details = "".join(
        f'<details style="background:rgba(31,22,80,.55);border:1px solid rgba(218,212,247,.16);border-radius:12px;padding:12px 14px;margin:8px 0">'
        f'<summary style="cursor:pointer;font-weight:600;color:#fff">{e(str(x["q"]))}</summary>'
        f'<p style="margin:8px 0 0;color:#DAD4F7;line-height:1.55">{e(str(x["a"]))}</p></details>'
        for x in faqs[:3]
    )
    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": str(x["q"]), "acceptedAnswer": {"@type": "Answer", "text": str(x["a"])}}
            for x in faqs[:3]
        ],
    }, ensure_ascii=False).replace("<", "\\u003c")

    url = f"https://steelgamesapp.com/guides/{slug}/"
    meta_desc = str(data.get("meta_desc") or title)
    lede = str(data.get("lede") or "")

    page_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)} | SteelGames</title>
<meta name="description" content="{e(meta_desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)} | SteelGames"><meta property="og:description" content="{e(meta_desc)}"><meta property="og:url" content="{url}">
<meta property="og:site_name" content="SteelGames"><meta property="og:image" content="https://steelgamesapp.com/assets/og-steelgames.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://steelgamesapp.com/assets/og-steelgames.png">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#0F0A24">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap">
<link rel="stylesheet" href="/assets/pages.css">
<meta name="google-adsense-account" content="ca-pub-3613204296597380">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3613204296597380" crossorigin="anonymous"></script>
<script data-goatcounter="https://steelgames.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script src="/assets/shop.js" defer></script>
<script src="/assets/ram-ticker.js" defer></script>
<style>
.sg-set{{max-width:960px;margin:0 auto;padding:24px 0 48px}}
.sg-set-hero{{background:linear-gradient(135deg,#1F1650 0%,#261B5C 60%,#35288A 100%);border:1px solid var(--line-strong);border-radius:18px;padding:24px;margin:12px 0 22px}}
.sg-set-hero h1{{margin:8px 0 10px;font-size:clamp(28px,4.5vw,42px)}}
.sg-box{{background:var(--surface);border:1px solid var(--line-strong);border-radius:16px;padding:18px 20px;margin:18px 0}}
.sg-box h2{{font-size:clamp(20px,3vw,26px);margin:0 0 12px;color:#fff}}
.sg-tbl{{width:100%;border-collapse:collapse;font-size:15px}}
.sg-tbl th,.sg-tbl td{{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
.sg-tbl th{{color:#FFB020;font:600 12px var(--display);text-transform:uppercase;letter-spacing:.7px}}
.sg-tbl tr:last-child td{{border-bottom:0}}
.sg-links{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}
.sg-links a{{padding:10px 15px;border-radius:10px;background:var(--bg);border:1px solid var(--line-strong);color:#DAD4F7;text-decoration:none;font-weight:600;font-size:14px}}
.sg-links a.primary{{background:#FF8A1A;color:#1A0E04;border-color:#FF8A1A}}
.sg-links a:hover{{border-color:#FF8A1A;color:#fff}}
.sg-links a.primary:hover{{background:#ff9f43;color:#1A0E04}}
@media (max-width:600px){{.sg-tbl{{font-size:14px}}.sg-tbl th,.sg-tbl td{{padding:8px 6px}}}}
</style>
<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="/assets/mobile.css"></head>
<body><a class="skip" href="#main" onclick="var m=document.querySelector('main');if(m){{m.setAttribute('tabindex','-1');m.focus();m.scrollIntoView();}}return false;">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="SteelGames home"><svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><path d="M16 2 28 9v14l-12 7L4 23V9z" fill="#261B5C" stroke="#DAD4F7" stroke-width="2" stroke-linejoin="round"/><path d="M20 11h-6a2.5 2.5 0 0 0 0 5h4a2.5 2.5 0 0 1 0 5h-6" fill="none" stroke="#FF7A1A" stroke-width="2.4" stroke-linecap="round"/></svg><span>STEELGAMES</span></a>
    <nav class="nav" aria-label="Site"><a href="/games.html">Games</a><a href="/keys.html">Keys</a><a href="/news.html">News</a><a href="/gear.html" aria-current="page">Gear</a><a href="/gifts/">Gifts</a><a href="/pros/">Pro setups</a><a href="/setups/">Setups</a><a href="/reviews.html">Reviews</a><a href="/community.html">Community</a><a href="/military.html">Veterans</a><a class="nav-cta" href="/app/#/account">Profile</a></nav>
  </div>
</header>
<main id="main"><div class="wrap sg-set">
  <p class="crumbs"><a href="/">Home</a> / <a href="/guides/">Guides</a> / {e(eyebrow)}</p>
  <section class="sg-set-hero">
    <p class="eyebrow">{e(eyebrow)} &bull; SteelGames Checklist</p>
    <h1>{e(title)}</h1>
    <p class="lede">{e(lede)}</p>
  </section>
  <section class="sg-box">
    <h2>{e(str(data.get("section1_title") or "1. Core Settings"))}</h2>
    <table class="sg-tbl">
      <thead><tr><th>Setting</th><th>Recommended</th><th>Why</th></tr></thead>
      <tbody>
        {render_rows(data.get("table1") or [])}
      </tbody>
    </table>
  </section>
  <section class="sg-box">
    <h2>{e(str(data.get("section2_title") or "2. Advanced Tuning"))}</h2>
    <table class="sg-tbl">
      <thead><tr><th>Setting</th><th>Recommended</th><th>Why</th></tr></thead>
      <tbody>
        {render_rows(data.get("table2") or [])}
      </tbody>
    </table>
  </section>
  <section class="sg-box">
    <h2>Quick Checklist Tips</h2>
    <ul style="line-height:1.7;color:#DAD4F7;padding-left:20px;margin:0">{tips_html}</ul>
    <div class="sg-links">
      <a class="primary" href="{amz_url}" target="_blank" rel="sponsored nofollow noopener">{e(amz_label)} &rarr;</a>
      <a href="/shop/?topic={e(shop_topic)}">SteelGames Curated Gear &rarr;</a>
      <a href="/gift-cards/">Discounted Console Gift Cards &rarr;</a>
      <a href="/deals/">Today&rsquo;s Best PC Game Deals &rarr;</a>
    </div>
    <p class="fine" style="margin-top:10px">Recommendations are based on published hardware specifications and community best practices, not hands-on lab tests. Prices can change at any time.</p>
  </section>
  <section class="sg-box">
    <h2>Frequently Asked Questions</h2>
    {faq_details}
  </section>
</div></main>
<footer class="site-footer">
  <div class="wrap">
    <span class="vet-badge"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#8FB4E3" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 15.4l-5.3 3 1.2-6L3.4 8.3l6-.7z"/></svg>Veteran-owned and operated</span>
    <div class="footer-links">
      <a href="/games.html">Games</a><a href="/game/">All game prices</a><a href="/keys.html">Key resellers</a><a href="/deals/">Deal lists</a><a href="/shop/">Shop gear</a><a href="/gift-cards/">Gift cards</a><a href="/pros/">Pro setups</a><a href="/military.html">Veteran discounts</a>
      <a href="/about.html">About</a><a href="/privacy.html">Privacy policy</a><a href="/terms.html">Terms of use</a>
      <a href="mailto:steelgames.app@outlook.com">Contact us</a><span>&copy; 2026 Lonestar PPS, LLC</span>
    </div>
    <p>As an Amazon Associate, SteelGames earns from qualifying purchases. We earn a commission from links on this site, at no extra cost to you. Prices can change at any time.</p>
    <p>SteelGames is a product of Lonestar PPS, LLC, a veteran-owned company. Not affiliated with Valve, Epic Games, Microsoft, Sony or Nintendo.</p>
  </div>
</footer>
</body>
</html>
"""
    os.makedirs(out_dir, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(page_html)
    return (slug, "created")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    key = load_key()
    print(f"Generating remaining high-intent SEO guides ({args.workers} paced workers, auto + 429 backoff)...", flush=True)
    created = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(build_one, i, spec, key) for i, spec in enumerate(TOPICS)]
        for fut in concurrent.futures.as_completed(futs):
            slug, status = fut.result()
            print(f"  [{status}] /guides/{slug}/", flush=True)
            if status == "created":
                created += 1
    print(f"DONE Guides: created={created}", flush=True)


if __name__ == "__main__":
    main()
