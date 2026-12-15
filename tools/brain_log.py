#!/usr/bin/env python3
"""Adds a short delta entry to memory/DAILY_LOG.md (newest first). Never rewrites the brain.

Usage: python3 tools/brain_log.py "Did: ..." "Changed: ..." "Decided: ..." "Open: ..."
Each argument is one line; at most 9 lines. Today's entry is extended if it already exists.
Never log secrets, passwords, tokens, account numbers or earnings: this repo is public.
"""
import datetime
import os
import sys

try:
    import fcntl
except ImportError:  # Windows: no lock, single writer assumed
    fcntl = None

path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "memory", "DAILY_LOG.md")
lines = [a.strip() for a in sys.argv[1:]]
lines = [l[2:].strip() if l.startswith("- ") else l for l in lines]
lines = [l for l in lines if l]
if not lines or len(lines) > 9:
    sys.exit(__doc__)
lock = open(path + ".lock", "w")
if fcntl:
    fcntl.flock(lock, fcntl.LOCK_EX)
text = open(path, encoding="utf-8").read()
lead = ""
if text.startswith("## "):
    text = "\n" + text  # heading at very start of file
    lead = "strip"
head, _, rest = text.partition("\n## ")
today = datetime.date.today().isoformat()
new = "".join(f"- {l}\n" for l in lines)
if rest.split("\n", 1)[0].strip() == today:
    title, _, body = rest.partition("\n")
    rest = f"{title}\n{new}{body}"
    out = head + "\n## " + rest
else:
    out = head + f"\n## {today}\n{new}" + ("\n## " + rest if rest else "")
if lead:
    out = out.lstrip("\n")
tmp = path + ".tmp"
with open(tmp, "w", encoding="utf-8") as fh:
    fh.write(out)
os.replace(tmp, path)
print("logged to memory/DAILY_LOG.md")
