#!/usr/bin/env python3
"""Writes copy-paste text for every numbered video in data/videos.json: a description opener and a pinned comment.

The point: YouTube Shorts links are not clickable, so every video must (1) say the number out loud, (2) put the
link on the FIRST line of the description and (3) pin a comment with the same link. Output: content/youtube-copy.md
Run: python3 tools/yt_copy.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "videos.json"), encoding="utf-8") as fh:
    vids = json.load(fh)["videos"]
lines = ["# YouTube and TikTok link copy (generated, do not edit by hand)\n",
         "Disclosure line to keep under every description: *Some links on our site are affiliate links. We may earn a commission at no extra cost to you.*\n"]
for v in sorted(vids, key=lambda x: x["n"]):
    pick = (v.get("pick") or {}).get("name") or "see the page"
    lines.append(f"## #{v['n']} {v['title']}\n")
    lines.append(f"**Description, first line:** Gear from this video (#{v['n']}): https://steelgamesapp.com/s/#{v['n']}\n")
    lines.append(f"**Pinned comment:** Gear from this video: https://steelgamesapp.com/s/#{v['n']} (our pick: {pick}). Gift ideas for Christmas: steelgamesapp.com/gifts\n")
    lines.append(f"**Say out loud near the end:** \"Gear from this video is number {v['n']} on steelgamesapp dot com slash s.\"\n")
with open(os.path.join(ROOT, "content", "youtube-copy.md"), "w", encoding="utf-8") as fh:
    fh.write("".join(l if l.endswith("\n") else l + "\n" for l in lines).replace("\n\n\n", "\n\n"))
print(f"wrote content/youtube-copy.md for {len(vids)} videos")
