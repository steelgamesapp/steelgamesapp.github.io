---
description: Draft and queue today's posts and videos for SteelGames (asks the owner before anything goes live)
---
1. Read `AGENTS.md`, then `memory/BRAIN_INDEX.md` and today's entry in `memory/DAILY_LOG.md` only (never the full brain).
2. Pick the topic: the best-performing gear or settings Short from `data/videos.json`, or a Christmas gift idea from /gifts/.
3. Draft: a 30 to 45 second Short script (hook in 2 seconds), a caption, and the link copy from `content/youtube-copy.md`.
4. Show the owner the draft and wait for a yes. Do not publish before then.
5. After approval, publish or schedule it, add the new video to `data/videos.json` with the next number, and run
   `python3 tools/videos_page.py` and `python3 tools/yt_copy.py`.
6. Log it: `python3 tools/brain_log.py "Did: posted <title>, video #<n>"` and commit.
