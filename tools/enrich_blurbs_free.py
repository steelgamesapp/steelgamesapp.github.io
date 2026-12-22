#!/usr/bin/env python3
"""Enriches SteelGames data/blurbs.json using the local FreeLLMAPI router (127.0.0.1:31415).
Zero paid tokens. Only uses verified Steam metadata from data/meta/*.json — never invents prices or scores.
Usage: python tools/enrich_blurbs_free.py [--limit 15]
"""
import argparse
import glob
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLURBS_PATH = os.path.join(ROOT, "data", "blurbs.json")
META_DIR = os.path.join(ROOT, "data", "meta")
KEY_PATH = os.path.expanduser("~/.freellmapi-key")
API_URL = "http://127.0.0.1:31415/v1/chat/completions"


def load_key():
    with open(KEY_PATH, "r", encoding="utf-8") as f:
        return f.readline().strip()


def call_free(key, prompt):
    body = json.dumps({
        "model": "auto",
        "messages": [
            {"role": "system", "content": (
                "You write concise, accurate 2-paragraph game summaries (90-115 words total) for SteelGames. "
                "Use ONLY the provided facts (title, genres, features, developer, release date, official summary). "
                "Never invent prices, discounts, review scores, or claim we played/tested the game. "
                "Output ONLY the two plain paragraphs separated by a blank line. No headings, no markdown bullets, no emojis."
            )},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
        "max_tokens": 800,
    }).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as r:
        data = json.load(r)
    text = (data["choices"][0]["message"]["content"] or "").strip()
    text = re.sub(r"^#+\s+.*?\n+", "", text).strip()
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=15)
    args = ap.parse_args()

    key = load_key()
    blurbs = json.load(open(BLURBS_PATH, "r", encoding="utf-8")) if os.path.exists(BLURBS_PATH) else {}

    missing = []
    for f in sorted(glob.glob(os.path.join(ROOT, "game", "*", "index.html"))):
        page = open(f, encoding="utf-8").read()
        m = re.search(r'data-steam="(\d+)"', page)
        if not m or m.group(1) == "0" or m.group(1) in blurbs:
            continue
        sid = m.group(1)
        mp = os.path.join(META_DIR, f"{sid}.json")
        if not os.path.exists(mp):
            continue
        meta = json.load(open(mp, encoding="utf-8")).get("d") or {}
        if not meta.get("desc"):
            continue
        missing.append((sid, meta))

    print(f"Found {len(missing)} games with metadata missing a SteelGames blurb; processing up to {args.limit}.")
    added = 0
    for sid, meta in missing[:args.limit]:
        prompt = (
            f"Title: {meta.get('name')}\n"
            f"Genres: {', '.join(meta.get('genres') or [])}\n"
            f"Features: {', '.join((meta.get('features') or [])[:8])}\n"
            f"Developer: {', '.join(meta.get('dev') or [])}\n"
            f"Released: {meta.get('released') or 'Unknown'}\n"
            f"Official Steam Summary: {meta.get('desc')}\n\n"
            "Write a clean 2-paragraph summary (90-115 words) in our own words explaining what the game is and who it fits."
        )
        try:
            txt = call_free(key, prompt)
            words = len(txt.split())
            if 55 <= words <= 180 and "$" not in txt:
                blurbs[sid] = txt
                added += 1
                print(f"  + {sid} ({meta.get('name')}): {words} words")
            else:
                print(f"  ! skipped {sid} ({meta.get('name')}): guardrail check (words={words})")
        except Exception as ex:
            print(f"  ! error {sid}: {ex}")

    if added:
        with open(BLURBS_PATH, "w", encoding="utf-8") as f:
            json.dump(blurbs, f, indent=2, ensure_ascii=False, sort_keys=True)
        print(f"Saved {added} new blurbs to data/blurbs.json (total: {len(blurbs)}).")
    else:
        print("No new blurbs added.")


if __name__ == "__main__":
    main()
