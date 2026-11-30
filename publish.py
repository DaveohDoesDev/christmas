#!/usr/bin/env python3
"""Publish a view-only copy of the list to GitHub Pages.

Run:  python3 publish.py

Bakes the current data.json into one self-contained page with editing turned
off, then force-pushes it as the only commit on the gh-pages branch, so old
copies of the list don't pile up in the repo's history.

Left out on purpose: the Gift ideas tab (public/suggestions.json has family
health details). Stocking ideas are included only for people who get a
stocking, because the Dashboard's stocking totals need them.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime

from server import HERE, load

MARKER = "<!-- publish.py puts the snapshot here -->"


def build(out_dir):
    data = load()
    stocking_ideas = []
    path = os.path.join(HERE, "public", "stocking-ideas.json")
    if os.path.exists(path):
        gets = {p["id"] for p in data["people"] if p.get("getsStocking")}
        with open(path) as f:
            stocking_ideas = [s for s in json.load(f) if s["person"] in gets]

    snapshot = {"updated": datetime.now().astimezone().isoformat(timespec="minutes"),
                "data": data, "stockingIdeas": stocking_ideas}
    # "<" only appears inside JSON strings, so escaping it keeps "</script>" in an idea from ending the tag
    js = json.dumps(snapshot).replace("<", "\\u003c")

    with open(os.path.join(HERE, "public", "index.html")) as f:
        html = f.read()
    if html.count(MARKER) != 1:
        sys.exit(f"index.html needs exactly one {MARKER!r} line")
    html = html.replace(MARKER, f"<script>window.SNAPSHOT = {js};</script>")

    with open(os.path.join(out_dir, "index.html"), "w") as f:
        f.write(html)
    open(os.path.join(out_dir, ".nojekyll"), "w").close()  # serve files as-is, no Jekyll build
    return snapshot["updated"]


def main():
    remote = subprocess.check_output(["git", "-C", HERE, "remote", "get-url", "origin"], text=True).strip()
    with tempfile.TemporaryDirectory() as tmp:
        updated = build(tmp)
        git = lambda *a: subprocess.run(["git", *a], cwd=tmp, check=True)
        git("init", "-q", "-b", "gh-pages")
        git("add", "-A")
        git("commit", "-q", "-m", f"View-only copy of the list, {updated}")
        git("push", "-q", "-f", remote, "gh-pages")
    owner, repo = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?$", remote).groups()
    print(f"Published. It shows up in a minute or two at https://{owner.lower()}.github.io/{repo}/")


if __name__ == "__main__":
    main()
