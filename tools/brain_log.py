#!/usr/bin/env python3
"""Adds a dated entry to memory/BRAIN.md, the shared project memory any AI reads at the start of a session.

Usage: python3 tools/brain_log.py "what happened and what is next"
Never log secrets, passwords, tokens, account numbers or earnings: this repo is public.
"""
import datetime
import os
import sys

path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "memory", "BRAIN.md")
if len(sys.argv) < 2 or not sys.argv[1].strip():
    sys.exit(__doc__)
today = datetime.date.today().isoformat()
with open(path, "a", encoding="utf-8") as f:
    f.write(f"\n- **{today}**: {sys.argv[1].strip()}\n")
print("logged to memory/BRAIN.md")
