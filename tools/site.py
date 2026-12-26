#!/usr/bin/env python3
# Copyright (c) 2026 Imagery Business Systems, LLC.
"""Puts the product sites into this one, each in its own folder, and writes the files that list the pages.

    python3 tools/site.py bring-in                 every product, from origin/main of the repositories cloned beside this one
    python3 tools/site.py bring-in fleet vcp       only these
    python3 tools/site.py bring-in fleet --from X  from folder X (a site just built, not merged yet)
    python3 tools/site.py finish                   after any change here: sitemap.xml, robots.txt, 404.html, the forwarding pages and the marks on css and js
    python3 tools/site.py address https://NEW/     the site has moved: change its address everywhere, then finish

A product folder is replaced whole: change the product's source, not the copy here (README.md, "Where to change what").
"""
import hashlib, html, io, pathlib, re, shutil, subprocess, sys, tarfile, tempfile
from urllib.parse import quote

HERE = pathlib.Path(__file__).resolve().parent.parent
BESIDE = [HERE.parent, HERE.parent.parent]
ADDRESS_FILE = HERE / "tools" / "address.txt"
OLD = "https://thomasgpeters.github.io/"
FRONT = "imagery-business-systems-site"
PRODUCTS = {   # folder here: the repository of its own site
    "fleet": "imagery-fleet-site", "service-center": "imagery-service-center-site", "buildforce": "imagery-buildforce-site",
    "futurebasic": "imagery-fb-site", "logicbank-studio": "imagery-logicbank-site", "mydocuments": "imagery-mydocuments-site",
    "vcp": "imagery-vcp-site", "overview": "imagery-overview-site",
}
FORWARDS = {   # pages of the website before this one, and names people may type: where they lead
    "visual-control-plane": "vcp/", "apilogicserver": "api-in-a-box/", "hybrid-data-storage": "api-in-a-box/", "catalogue": "api-in-a-box/",
    "tower-enclosures": "api-in-a-box/", "desktop-enclosures": "api-in-a-box/", "transformation": "data-transformation/",
    "solutions": "#services", "media": "press/", "products": "#applications",
}
OWN_PAGES = ["index.html", "404.html", "api-in-a-box/index.html", "filemaker/index.html", "data-transformation/index.html", "press/index.html"]
NOT_NEEDED = {"README.md", ".gitignore", ".nojekyll", "robots.txt", "sitemap.xml", "404.html"}   # one of each for the whole site


def address():
    return ADDRESS_FILE.read_text().strip()


def rewritten(text, folder, depth):
    """One page's text with every address of ours pointing into this site: links relative, the rest (previews, search engines) in full."""
    up = "../" * depth
    home = address()
    places = dict({v: k + "/" for k, v in PRODUCTS.items()}, **{FRONT: ""})

    def link(m):
        return f'{m[1]}{up}{places[m[2]]}{m[3]}"' if m[2] in places else m[0]
    # a link to follow: relative, so the site works at any address
    text = re.sub(r'(<a\b[^>]*?\shref=")' + re.escape(OLD) + r'([\w-]+)/?([^"]*)"', link, text)
    text = re.sub(r'(<a\b[^>]*?\shref=")https://(?:www\.)?imagery-business-systems\.com/?"', lambda m: f'{m[1]}{up}"', text)
    # everything else that names a page of ours
    text = re.sub(re.escape(OLD) + r"([\w-]+)(/|(?=[\"<\s]))", lambda m: home + places[m[1]] if m[1] in places else m[0], text)
    # share links carry the address in web form: https%3A%2F%2F...
    text = re.sub(re.escape(quote(OLD, safe="")) + r"([\w-]+)(%2F)?", lambda m: quote(home + places[m[1]], safe="") if m[1] in places else m[0], text)
    # one contact form for the whole site
    text = re.sub(r'(href|src)="[^"]*contact\.(css|js)"', lambda m: f'{m[1]}="{up}{m[2]}/contact.{m[2]}"', text)
    return text


def bring_in(names, source=None):
    for name in names:
        with tempfile.TemporaryDirectory() as t:
            new = pathlib.Path(t) / "site"
            if source:
                shutil.copytree(source, new, ignore=shutil.ignore_patterns(".git"))
                what = str(source)
            else:
                repo = next((b / PRODUCTS[name] for b in BESIDE if (b / PRODUCTS[name] / ".git").exists()), None)
                if not repo:
                    sys.exit(f"{PRODUCTS[name]} is not cloned beside this repository")
                subprocess.run(["git", "-C", repo, "fetch", "-q", "origin", "main"], check=True)
                tar = subprocess.run(["git", "-C", repo, "archive", "FETCH_HEAD"], check=True, capture_output=True).stdout
                tarfile.open(fileobj=io.BytesIO(tar)).extractall(new, filter="data")
                what = subprocess.run(["git", "-C", repo, "rev-parse", "--short", "FETCH_HEAD"], check=True, capture_output=True, text=True).stdout.strip()
            for f in sorted(new.rglob("*")):
                rel = f.relative_to(new)
                if f.is_dir():
                    continue
                if str(rel) in NOT_NEEDED or f.name in ("contact.js", "contact.css"):
                    f.unlink()
                elif f.suffix == ".html":
                    f.write_text(rewritten(f.read_text(encoding="utf-8"), name, len(rel.parts)), encoding="utf-8")
            if not (new / "index.html").is_file():
                sys.exit(f"{name}: no index.html in {what}; nothing changed")
            shutil.rmtree(HERE / name, ignore_errors=True)
            shutil.copytree(new, HERE / name)
        print(f"{name}: {PRODUCTS[name]} {what}")


def stamp():
    """css/site.css?v=1a2b3c4d: the mark changes with the file, so a browser never shows a new page with a saved, older style."""
    def mark(m):
        return f'{m[1]}?v={hashlib.sha256((HERE / m[2]).read_bytes()).hexdigest()[:8]}"'
    for name in OWN_PAGES:
        f = HERE / name
        f.write_text(re.sub(r'((?:href|src)="(?:\.\./)?((?:css|js)/[\w.-]+\.(?:css|js)))(?:\?v=\w+)?"', mark, f.read_text(encoding="utf-8")), encoding="utf-8")


def finish():
    stamp()
    home, path = address(), re.sub(r"^https?://[^/]+", "", address())
    for old, to in FORWARDS.items():
        target = html.escape("../" + to)
        (HERE / old).mkdir(exist_ok=True)
        (HERE / old / "index.html").write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>This page has moved: Imagery Business Systems</title>
<link rel="canonical" href="{home}{to}">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body><p>This page has moved. <a href="{target}">Go to the new page</a>.</p></body>
</html>
""", encoding="utf-8")
    page = HERE / "404.html"
    page.write_text(re.sub(r'<base href="[^"]*">', f'<base href="{path}">', page.read_text(encoding="utf-8")), encoding="utf-8")
    pages = []
    for f in sorted(HERE.rglob("*.html")):
        rel = f.relative_to(HERE).as_posix()
        if rel == "404.html" or "noindex" in f.read_text(encoding="utf-8")[:4000]:
            continue
        pages.append(home + re.sub(r"(^|/)index\.html$", r"\1", rel))
    (HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{html.escape(p)}</loc></url>\n" for p in pages) + "</urlset>\n")
    (HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {home}sitemap.xml\n")
    print(f"{len(pages)} pages in sitemap.xml, {len(FORWARDS)} forwarding pages, address {home}")


def move(new):
    if not re.fullmatch(r"https://[\w.-]+/([\w-]+/)*", new):
        sys.exit("give the whole address, with https:// and a / at the end")
    old = address()
    for f in HERE.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        moved = s.replace(old, new).replace(quote(old, safe=""), quote(new, safe=""))
        if moved != s:
            f.write_text(moved, encoding="utf-8")
    ADDRESS_FILE.write_text(new + "\n")
    finish()


a = sys.argv[1:]
if a[:1] == ["bring-in"]:
    folder = pathlib.Path(a[a.index("--from") + 1]).resolve() if "--from" in a else None
    names = [x for x in (a[1:a.index("--from")] if folder else a[1:])] or list(PRODUCTS)
    if set(names) - set(PRODUCTS) or (folder and len(names) != 1):
        sys.exit("products: " + ", ".join(PRODUCTS) + ("; --from takes one product" if folder else ""))
    bring_in(names, folder)
    finish()
elif a == ["finish"]:
    finish()
elif a[:1] == ["address"] and len(a) == 2:
    move(a[1])
else:
    sys.exit(__doc__)
