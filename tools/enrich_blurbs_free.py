#!/usr/bin/env python3
"""Enriches SteelGames data/blurbs.json using the local FreeLLMAPI router (127.0.0.1:31415).
Batches 6 games per API call + smart 429 backoff + paced workers = high token throughput, zero 429 waste.
Usage: python tools/enrich_blurbs_free.py [--limit 500] [--batch 6] [--workers 2]
"""
import argparse
import concurrent.futures
import glob
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLURBS_PATH = os.path.join(ROOT, "data", "blurbs.json")
META_DIR = os.path.join(ROOT, "data", "meta")
KEY_PATH = os.path.expanduser("~/.freellmapi-key")
API_URL = "http://127.0.0.1:31415/v1/chat/completions"


def load_key():
    with open(KEY_PATH, "r", encoding="utf-8-sig") as f:
        return f.readline().lstrip("\ufeff").strip()


FAST_MODELS = ["gpt-oss-120b", "nemotron-3.5-lightning", "qwen3.8-27b", "nemotron-3-ultra-550b", "gemma-4-31b-it", "auto"]


def call_free_batch(key, items, idx=0):
    lines = []
    for sid, meta in items:
        lines.append(
            f"ID={sid} | Title={meta.get('name')} | Genres={', '.join(meta.get('genres') or [])} | "
            f"Features={', '.join((meta.get('features') or [])[:6])} | Dev={', '.join(meta.get('dev') or [])} | "
            f"Released={meta.get('released') or 'Unknown'} | SteamDesc={str(meta.get('desc') or '')[:260]}"
        )
    user_prompt = (
        "Write a clean 2-paragraph summary (90-115 words, paragraphs separated by \\n\\n) in our own words "
        "for EACH game below. Return ONLY a JSON object mapping string ID to summary text: {\"12345\": \"para1\\n\\npara2\", ...}.\n\n"
        + "\n".join(lines)
    )

    for attempt in range(5):
        model = FAST_MODELS[(idx + attempt) % len(FAST_MODELS)] if attempt < 4 else "auto"
        body = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": (
                    "You write concise, accurate 2-paragraph game summaries (90-115 words each) for SteelGames. "
                    "Use ONLY provided facts. NEVER invent prices ($), percentages (%), review scores, or claim we tested/played the game. "
                    "Output ONLY valid raw JSON mapping each Steam ID string to its 2-paragraph plain text summary."
                )},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.4,
            "max_tokens": 3200,
        }).encode("utf-8")
        req = urllib.request.Request(
            API_URL,
            data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=500)
    ap.add_argument("--batch", type=int, default=6)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    key = load_key()
    blurbs = json.load(open(BLURBS_PATH, "r", encoding="utf-8")) if os.path.exists(BLURBS_PATH) else {}

    missing = []
    seen = set()
    for f in sorted(glob.glob(os.path.join(ROOT, "game", "*", "index.html"))):
        page = open(f, encoding="utf-8", errors="ignore").read()
        m = re.search(r'data-steam="(\d+)"', page)
        if not m or m.group(1) == "0" or m.group(1) in blurbs or m.group(1) in seen:
            continue
        sid = m.group(1)
        seen.add(sid)
        mp = os.path.join(META_DIR, f"{sid}.json")
        if not os.path.exists(mp):
            continue
        meta = json.load(open(mp, encoding="utf-8")).get("d") or {}
        if not meta.get("desc"):
            continue
        missing.append((sid, meta))

    target = missing[:args.limit]
    chunks = [target[i:i + args.batch] for i in range(0, len(target), args.batch)]
    print(f"Found {len(missing)} missing blurbs; running {len(target)} in {len(chunks)} batches of {args.batch} ({args.workers} paced workers)...", flush=True)
    if not chunks:
        return

    lock = threading.Lock()
    added = 0

    def save_now():
        with open(BLURBS_PATH, "w", encoding="utf-8") as f:
            json.dump(blurbs, f, indent=2, ensure_ascii=False, sort_keys=True)

    def run_chunk(idx, chunk):
        if idx > 0:
            time.sleep(0.6)
        res = call_free_batch(key, chunk, idx=idx)
        ok = 0
        with lock:
            nonlocal added
            for sid, _ in chunk:
                txt = str(res.get(sid) or "").strip()
                words = len(txt.split())
                if 50 <= words <= 220 and "$" not in txt and "we tested" not in txt.lower():
                    blurbs[sid] = txt
                    added += 1
                    ok += 1
            if ok:
                save_now()
            print(f"  [batch {idx+1}/{len(chunks)}] +{ok}/{len(chunk)} blurbs (total added={added}, all={len(blurbs)})", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        list(ex.map(lambda p: run_chunk(*p), enumerate(chunks)))

    print(f"DONE Blurbs: added={added}, total_blurbs={len(blurbs)}", flush=True)


if __name__ == "__main__":
    main()
