#!/usr/bin/env python3
"""Generates GG.deals/Steam-style verified 3-Q&A Buying & Compatibility FAQs for every tracked game
in SteelGames using batched FreeLLMAPI calls (5 games per call) + smart 429 backoff (zero paid tokens),
saved to data/game_faqs.json, and injects them (+ FAQPage JSON-LD) cleanly into game/*/index.html.

Usage:
  python tools/enrich_game_faqs_free.py --limit 1200 --batch 5 --workers 2 --inject
"""
import argparse
import concurrent.futures
import glob
import html as html_lib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAQS_PATH = os.path.join(ROOT, "data", "game_faqs.json")
META_DIR = os.path.join(ROOT, "data", "meta")
KEY_PATH = os.path.expanduser("~/.freellmapi-key")
API_URL = "http://127.0.0.1:31415/v1/chat/completions"

START_MARK = "<!--sg-game-faq-start-->"
END_MARK = "<!--sg-game-faq-end-->"


def load_key():
    with open(KEY_PATH, "r", encoding="utf-8-sig") as f:
        return f.readline().lstrip("\ufeff").strip()


FAST_MODELS = ["gpt-oss-120b", "nemotron-3.5-lightning", "qwen3.8-27b", "nemotron-3-ultra-550b", "gemma-4-31b-it", "auto"]


def call_free_batch(key, items, idx=0):
    deck_map = {1: "Unsupported", 2: "Playable", 3: "Verified"}
    lines = []
    for sid, meta in items:
        deck = deck_map.get(meta.get("deck"), "Not rated yet")
        plats = [k.upper() for k, v in (meta.get("plat") or {}).items() if v]
        lines.append(
            f"ID={sid} | Title={meta.get('name')} | Genres={', '.join(meta.get('genres') or [])} | "
            f"Features={', '.join((meta.get('features') or [])[:6])} | Platforms={','.join(plats) or 'WIN'} | "
            f"Deck={deck} | Dev={', '.join(meta.get('dev') or [])} | Released={meta.get('released') or 'Unknown'} | "
            f"DRM={meta.get('drm') or 'Steam'} | Desc={str(meta.get('desc') or '')[:200]}"
        )
    user_prompt = (
        "Generate 3 concise factual FAQ Q&As for EACH game below.\n"
        "Return ONLY valid JSON mapping string ID to array of 3 objects: "
        '{"12345": [{"q":"...","a":"..."},{"q":"...","a":"..."},{"q":"...","a":"..."}], ...}.\n\n'
        + "\n".join(lines)
    )

    for attempt in range(5):
        model = FAST_MODELS[(idx + attempt) % len(FAST_MODELS)] if attempt < 4 else "auto"
        body = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": (
                    "You write 3 factual FAQ Q&As per PC game for SteelGames comparison pages using ONLY provided Steam metadata.\n"
                    "STRICT RULES:\n"
                    "- NEVER invent prices ($), discount percentages (%), review scores, or FPS numbers.\n"
                    "- NEVER claim SteelGames tested or played the game.\n"
                    "- NEVER mention Steam Wallet discounts.\n"
                    "- Q1: Genre, gameplay style & controller/multiplayer features.\n"
                    "- Q2: Platform, Steam Deck / handheld compatibility, or DRM details.\n"
                    "- Q3: How to compare official PC store prices and seasonal sales on SteelGames.\n"
                    "- Keep each answer 1-2 crisp sentences (20-45 words). Output ONLY raw JSON."
                )},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.35,
            "max_tokens": 3500,
        }).encode("utf-8")
        req = urllib.request.Request(
            API_URL,
            data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                data = json.load(r)
            raw = (data["choices"][0]["message"]["content"] or "").strip()
            raw = re.sub(r"<think>[\s\S]*?</think>", "", raw).strip()
            m = re.search(r"\{[\s\S]*\}", raw)
            if m:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, dict) and parsed:
                    return parsed
        except urllib.error.HTTPError as e:
            time.sleep(5 if e.code == 429 else 1.5)
        except Exception:
            time.sleep(1.5)
    return {}


def render_faq_block(title, qa_list):
    e = html_lib.escape
    items_html = "".join(
        f'<details style="background:rgba(31,22,80,.55);border:1px solid rgba(218,212,247,.16);border-radius:12px;padding:12px 14px;margin:8px 0">'
        f'<summary style="cursor:pointer;font-weight:600;color:#fff">{e(x["q"])}</summary>'
        f'<p style="margin:8px 0 0;color:#DAD4F7;line-height:1.55">{e(x["a"])}</p></details>'
        for x in qa_list
    )
    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}}
            for x in qa_list
        ],
    }, ensure_ascii=False).replace("<", "\\u003c")
    return (
        f"{START_MARK}\n"
        f'<section class="block" id="game-faq"><div class="wrap">'
        f'<h2>{e(title)} — Quick FAQ &amp; Buying Guide</h2>'
        f'<div class="faq">{items_html}</div>'
        f'<p class="fine" style="margin-top:10px">Playing on console too? Check <a href="/gift-cards/">discounted PlayStation, Xbox &amp; eShop gift cards</a> or browse our <a href="/shop/">recommended gaming gear</a>.</p>'
        f'</div></section>\n'
        f'<script type="application/ld+json">{ld}</script>\n'
        f"{END_MARK}\n"
    )


def inject_all(faqs):
    updated = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "game", "*", "index.html"))):
        page = open(f, "r", encoding="utf-8", errors="ignore").read()
        m = re.search(r'data-steam="(\d+)"', page)
        if not m or m.group(1) not in faqs:
            continue
        sid = m.group(1)
        mp = os.path.join(META_DIR, f"{sid}.json")
        title = "This Game"
        if os.path.exists(mp):
            try:
                title = (json.load(open(mp, "r", encoding="utf-8")).get("d") or {}).get("name") or title
            except Exception:
                pass
        block = render_faq_block(title, faqs[sid])
        if START_MARK in page and END_MARK in page:
            new_page = re.sub(re.escape(START_MARK) + r"[\s\S]*?" + re.escape(END_MARK) + r"\n?", block, page, count=1)
        else:
            anchor = page.find("<!--gear-->")
            if anchor < 0:
                anchor = page.find("</main>")
            if anchor < 0:
                continue
            new_page = page[:anchor] + block + page[anchor:]
        if new_page != page and len(new_page) > 1000:
            with open(f, "w", encoding="utf-8") as out:
                out.write(new_page)
            updated += 1
    print(f"Injected/refreshed FAQ + FAQPage JSON-LD on {updated} game pages.", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=1200)
    ap.add_argument("--batch", type=int, default=5)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--inject", action="store_true")
    args = ap.parse_args()

    key = load_key()
    faqs = json.load(open(FAQS_PATH, "r", encoding="utf-8")) if os.path.exists(FAQS_PATH) else {}

    missing = []
    seen = set()
    for f in sorted(glob.glob(os.path.join(ROOT, "game", "*", "index.html"))):
        page = open(f, "r", encoding="utf-8", errors="ignore").read()
        m = re.search(r'data-steam="(\d+)"', page)
        if not m or m.group(1) == "0" or m.group(1) in faqs or m.group(1) in seen:
            continue
        sid = m.group(1)
        seen.add(sid)
        mp = os.path.join(META_DIR, f"{sid}.json")
        if not os.path.exists(mp):
            continue
        meta = json.load(open(mp, encoding="utf-8")).get("d") or {}
        if not meta.get("name"):
            continue
        missing.append((sid, meta))

    target = missing[:args.limit]
    chunks = [target[i:i + args.batch] for i in range(0, len(target), args.batch)]
    print(f"Found {len(missing)} games missing FAQs; running {len(target)} in {len(chunks)} batches of {args.batch} ({args.workers} paced workers)...", flush=True)

    lock = threading.Lock()
    added = 0

    def save_now():
        with open(FAQS_PATH, "w", encoding="utf-8") as f:
            json.dump(faqs, f, indent=2, ensure_ascii=False, sort_keys=True)

    def run_chunk(idx, chunk):
        if idx > 0:
            time.sleep(0.8)
        res = call_free_batch(key, chunk, idx=idx)
        ok = 0
        with lock:
            nonlocal added
            for sid, _ in chunk:
                arr = res.get(sid)
                if not isinstance(arr, list) or len(arr) != 3:
                    continue
                clean = []
                bad = False
                for item in arr:
                    q = str(item.get("q", "")).strip()
                    a = str(item.get("a", "")).strip()
                    if not q or not a or "$" in a or "%" in a or "we tested" in a.lower() or "steam wallet" in a.lower():
                        bad = True
                        break
                    clean.append({"q": q, "a": a})
                if not bad and len(clean) == 3:
                    faqs[sid] = clean
                    added += 1
                    ok += 1
            if ok:
                save_now()
            if (idx + 1) % 5 == 0 or idx + 1 == len(chunks):
                print(f"  [batch {idx+1}/{len(chunks)}] total_added={added}, total_faqs={len(faqs)}", flush=True)

    if chunks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            list(ex.map(lambda p: run_chunk(*p), enumerate(chunks)))
        print(f"DONE FAQs: added={added}, total_faqs={len(faqs)}", flush=True)

    if args.inject:
        inject_all(faqs)


if __name__ == "__main__":
    main()
