#!/usr/bin/env python3
"""Keyword search over the brain topics and daily log. Prints only matching lines (never whole files).

Usage: python3 tools/brain_search.py <keyword> [more keywords]
"""
import glob
import os
import sys

root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "memory")
words = [w.strip().lower() for w in sys.argv[1:] if w.strip()]
if not words:
    sys.exit(__doc__)
files = sorted(glob.glob(os.path.join(root, "topics", "*.md"))) + [os.path.join(root, "DAILY_LOG.md"), os.path.join(root, "BRAIN_INDEX.md")]
hits = 0
read_ok = 0
skipped = 0
for f in files:
    try:
        text = open(f, encoding="utf-8").read().split("\n")
    except OSError as e:
        print(f"WARNING: could not open {os.path.relpath(f, root)} ({e.strerror}); it was skipped")
        skipped += 1
        continue
    except UnicodeDecodeError:
        print(f"WARNING: could not read {os.path.relpath(f, root)} (not UTF-8); it was skipped")
        skipped += 1
        continue
    read_ok += 1
    for i, line in enumerate(text, 1):
        if any(w in line.lower() for w in words):
            print(f"{os.path.relpath(f, root)}:{i}: {line.strip()[:200] + (' ...[cut]' if len(line.strip()) > 200 else '')}")
            hits += 1
if not read_ok:
    sys.exit("ERROR: no memory file could be read. Check the memory/ folder.")
print(f"{hits} matching lines" if hits else ("No match in the files that could be read, but %d file(s) were skipped (see warnings): the answer may be there." % skipped if skipped else "No match. Tell the owner which section is missing from the index; do not read everything."))
