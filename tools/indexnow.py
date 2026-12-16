"""Tell Bing (and the other IndexNow search engines) about new and changed pages.

Bing's index also feeds ChatGPT search and Copilot, which already send us visitors.
Reads sitemap.xml, hashes each page's file, and submits only URLs that are new or whose file changed
since the last run. Game price pages (/game/) change every day, so those are only sent when they are new.
State is kept in data/indexnow-sent.json. The key file at the site root is public by design (IndexNow checks it).
Run by .github/workflows/indexnow.yml. Standard library only. Usage: python3 tools/indexnow.py [--all] [--dry]
"""
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HOST = "steelgamesapp.com"
KEY = "8dfcd77ce667d29a2affc6b8a232231d"
STATE = os.path.join(ROOT, "data", "indexnow-sent.json")
ENDPOINT = "https://api.indexnow.org/indexnow"


def page_file(url):
    path = url.split(HOST, 1)[1] or "/"
    if path.endswith("/"):
        path += "index.html"
    return os.path.join(ROOT, path.lstrip("/"))


def main():
    send_all, dry = "--all" in sys.argv, "--dry" in sys.argv
    if not os.path.exists(os.path.join(ROOT, KEY + ".txt")):
        print("Key file missing; nothing sent.")
        return 0
    urls = re.findall(r"<loc>(.*?)</loc>", open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read())
    try:
        state = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        state = {}
    todo, new_state = [], dict(state)
    for u in urls:
        f = page_file(u)
        if not os.path.exists(f):
            continue
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]
        old = state.get(u)
        new_state[u] = h
        if send_all or old is None or (old != h and "/game/" not in u):
            todo.append(u)
    print(f"{len(urls)} URLs in sitemap, {len(todo)} to send.")
    if not todo or dry:
        for u in todo[:20]:
            print(" ", u)
        return 0
    sent_ok = True
    for i in range(0, len(todo), 10000):
        body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt",
                           "urlList": todo[i:i + 10000]}).encode()
        req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                print("IndexNow answered", r.status)
        except urllib.error.HTTPError as ex:
            print("IndexNow answered", ex.code, ex.read()[:300], file=sys.stderr)
            sent_ok = ex.code in (200, 202)
        except Exception as ex:
            print("IndexNow failed:", ex, file=sys.stderr)
            sent_ok = False
    if sent_ok:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        json.dump(new_state, open(STATE, "w", encoding="utf-8"), indent=0, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
