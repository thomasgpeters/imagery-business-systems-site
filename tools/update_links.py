#!/usr/bin/env python3
# Copyright (c) 2026 Imagery Business Systems, LLC.
"""Point every stop at its site, if that site is live; otherwise at its card, marked "opening soon". Run it after a site goes live, then commit.
    python3 tools/update_links.py            # asks each address
    python3 tools/update_links.py --check    # changes nothing; exit 1 if index.html is out of date
"""
import html, pathlib, re, sys, urllib.error, urllib.request

PAGE = pathlib.Path(__file__).resolve().parent.parent / "index.html"
BASE = "https://thomasgpeters.github.io/"
MOVED = {}      # a site with an address of its own, e.g. "imagery-fleet-site": "https://www.example.com/"


def address(site):
    return MOVED.get(site, f"{BASE}{site}/")


def is_live(site):
    try:
        with urllib.request.urlopen(urllib.request.Request(address(site), headers={"User-Agent": "link-check"}), timeout=20) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def main():
    text = PAGE.read_text(encoding="utf-8")
    sites = sorted(set(re.findall(r"<!--(?:stop|go):([\w-]+)\|", text)))
    try:
        live = {s: is_live(s) for s in sites}
    except (urllib.error.URLError, OSError) as e:       # no answer is not the same as "not live": change nothing
        sys.exit(f"could not ask about the sites ({e}); index.html was not changed")

    def stop(m):
        site, card, name = m.group(1, 2, 3)
        return f'<!--stop:{site}|{card}|{name}--><a href="{address(site) if live[site] else card}">{html.escape(name)}</a><!--/stop-->'

    def go(m):
        site, label = m.group(1, 2)
        return f"<!--go:{site}|{label}-->" + (f'<a href="{address(site)}">{html.escape(label)}</a>' if live[site] else "Its site is opening soon") + "<!--/go-->"

    new = re.sub(r"<!--stop:([\w-]+)\|([^|]+)\|([^>]+?)-->.*?<!--/stop-->", stop, text, flags=re.S)
    new = re.sub(r"<!--go:([\w-]+)\|([^>]+?)-->.*?<!--/go-->", go, new, flags=re.S)
    for s in sites:
        print(f"{'live        ' if live[s] else 'opening soon'}  {address(s)}")
    if new == text:
        print("index.html is up to date")
    elif "--check" in sys.argv[1:]:
        sys.exit("index.html is out of date: run this without --check")
    else:
        PAGE.write_text(new, encoding="utf-8")
        print("index.html updated")


if __name__ == "__main__":
    main()
