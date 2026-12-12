#!/usr/bin/env python3
"""Keyword search over the brain topics and daily log. Prints only matching lines (never whole files).

Usage: python3 tools/brain_search.py <keyword> [more keywords]
"""
import glob
import os
import sys

root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "memory")
words = [w.lower() for w in sys.argv[1:]]
if not words:
    sys.exit(__doc__)
files = sorted(glob.glob(os.path.join(root, "topics", "*.md"))) + [os.path.join(root, "DAILY_LOG.md"), os.path.join(root, "BRAIN_INDEX.md")]
hits = 0
for f in files:
    for i, line in enumerate(open(f, encoding="utf-8"), 1):
        if any(w in line.lower() for w in words):
            print(f"{os.path.relpath(f, root)}:{i}: {line.strip()[:200]}")
            hits += 1
print(f"{hits} matching lines" if hits else "No match. Tell the owner which section is missing from the index; do not read everything.")
