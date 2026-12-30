"""Which /game/ pages search engines may list. Slugs live in data/indexed_games.json.
Run on its own to apply the rule to the pages on disk; build_seo.py also runs it on every build."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TAG = '<meta name="robots" content="noindex,follow">\n'


def hidden(slug, keep=None):
    if keep is None:
        keep = set(json.load(open(os.path.join(ROOT, "data", "indexed_games.json")))["slugs"])
    return slug not in keep


def apply():
    """Add or remove the noindex tag on every game page. Returns the hidden slugs."""
    keep = set(json.load(open(os.path.join(ROOT, "data", "indexed_games.json")))["slugs"])
    base = os.path.join(ROOT, "game")
    out = set()
    for slug in os.listdir(base):
        path = os.path.join(base, slug, "index.html")
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new = text.replace(TAG, "")
        if hidden(slug, keep):
            new = new.replace("</head>", TAG + "</head>", 1)
            out.add(slug)
        if new != text:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(new)
    return out


if __name__ == "__main__":
    print(len(apply()), "game pages hidden from search")
