#!/usr/bin/env python3
# Copyright (c) 2026 Imagery Business Systems, LLC.
"""Brings in the product pages that are built elsewhere, and writes the files that list the pages.

    python3 tools/site.py bring-in fleet           builds it from the private source cloned beside this one, as it is there now, and puts it here
    python3 tools/site.py bring-in                 every product that is built elsewhere: fleet, service-center, buildforce, overview, futurebasic
    python3 tools/site.py bring-in futurebasic --source DIR    from the clone in DIR (Api_Logic_Client, tools/publish_site.sh does this)
    python3 tools/site.py finish                   after any change here: sitemap.xml, robots.txt, 404.html, the forwarding pages (README.md, "The old addresses") and the marks on css and js
    python3 tools/site.py address https://NEW/     the site has moved: change its address everywhere, then finish

A folder brought in is replaced whole: change its source, not the copy here (README.md, "Where to change what").
"""
import hashlib, html, json, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
from urllib.parse import quote

HERE = pathlib.Path(__file__).resolve().parent.parent
BESIDE = [HERE.parent, HERE.parent.parent]
ADDRESS_FILE = HERE / "tools" / "address.txt"
COUNTER_FILE = HERE / "tools" / "counter.txt"   # the download counter on server-01 (imagery-license-server, scripts/install_downloads.sh); empty: off
OLD = "https://thomasgpeters.github.io/"
FRONT = "imagery-business-systems-site"
PRODUCTS = {   # folder here: the name its own site had, still in the links of the private sources
    "fleet": "imagery-fleet-site", "service-center": "imagery-service-center-site", "buildforce": "imagery-buildforce-site",
    "futurebasic": "imagery-fb-site", "logicbank-studio": "imagery-logicbank-site", "mydocuments": "imagery-mydocuments-site",
    "vcp": "imagery-vcp-site", "overview": "imagery-overview-site",
}
PRIVATE = ["fleet", "service-center", "buildforce", "overview"]   # imagery-business-systems, marketing/site/build.py
BUILT_ELSEWHERE = PRIVATE + ["futurebasic"]                       # and api_logic_client, tools/make_site.py
FILES = (".dmg", ".zip", ".pdf", ".pkg", ".sqlite")   # what visitors download: all in downloads/<product>/, however the product's own source arranges it
FILE_PLACES = {   # where they were until 2026-12-27; 404.html forwards these
    "futurebasic/downloads/": "downloads/futurebasic/", "futurebasic/briefs/": "downloads/futurebasic/", "logicbank-studio/downloads/": "downloads/logicbank-studio/",
    "mydocuments/downloads/": "downloads/mydocuments/", "buildforce/assets/img/": "downloads/buildforce/",
}
FORWARDS = {   # pages of the website before this one, and names people may type: where they lead
    "visual-control-plane": "vcp/", "apilogicserver": "api-in-a-box/", "hybrid-data-storage": "api-in-a-box/", "catalogue": "api-in-a-box/",
    "tower-enclosures": "api-in-a-box/", "desktop-enclosures": "api-in-a-box/", "transformation": "data-transformation/",
    "solutions": "#services", "media": "press/", "products": "#applications", "mcp": "bpm/#mcp",
}
OWN_PAGES = ["index.html", "404.html", "ecm/index.html", "bpm/index.html", "api-in-a-box/index.html", "filemaker/index.html", "data-transformation/index.html", "press/index.html"]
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


SOURCE = None   # --source


def source(name):
    """The clone, beside this one, that a product's pages are built from. The letters' case differs from one computer to another."""
    if SOURCE:
        return SOURCE
    for b in BESIDE:
        for f in sorted(b.iterdir()):
            if f.name.lower() == name and (f / ".git").exists():
                return f
    sys.exit(f"{name} is not cloned beside this repository")


def built(name, new):
    """Builds a product's pages into the folder new; answers what they were built from."""
    if name == "futurebasic":
        repo = source("api_logic_client")
        shutil.copytree(HERE / name, new)   # the videos and the signed DMGs live only on the site: the build keeps the ones it finds
        (new / "downloads").mkdir(exist_ok=True)
        for f in (HERE / "downloads" / name).glob("*.dmg"):
            shutil.copy2(f, new / "downloads" / f.name)
        (new / "briefs").mkdir(exist_ok=True)   # the build keeps what is here too: a brief that no page links to
        for f in (HERE / "downloads" / name).glob("FutureBasic-for-*.pdf"):
            shutil.copy2(f, new / "briefs" / f.name)
        subprocess.run([sys.executable, repo / "tools" / "make_site.py", new], check=True, stdout=subprocess.DEVNULL)
    else:
        repo = source("imagery-business-systems")
        site = repo / "marketing" / "site"
        subprocess.run([sys.executable, "build.py", name, "--publish"], cwd=site, check=True, stdout=subprocess.DEVNULL)
        shutil.copytree(site / "dist" / name, new)
    def git(*a):
        return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout.strip()
    return f"{repo.name} {git('rev-parse', '--short', 'HEAD')} ({git('rev-parse', '--abbrev-ref', 'HEAD')}{', with changes not committed' if git('status', '--porcelain') else ''})"


def packed(path):
    with zipfile.ZipFile(path) as z:
        return sorted((i.filename, i.CRC, i.file_size) for i in z.infolist())


def bring_in(names):
    for name in names:
        with tempfile.TemporaryDirectory() as t:
            new = pathlib.Path(t) / "site"
            what = built(name, new)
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
            for z in new.rglob("*.zip"):   # packed again with the same files in it: keep the one that is here, so nothing changes for nothing
                old = HERE / "downloads" / name / z.name
                if old.is_file() and packed(old) == packed(z):
                    shutil.copy2(old, next((HERE / name).rglob(z.name)))
            shutil.rmtree(HERE / "downloads" / name, ignore_errors=True)
        print(f"{name}: from {what}")


def collect():
    """Moves the files visitors download out of the product folders into downloads/<product>/, and points the pages there."""
    for name in PRODUCTS:
        moved = {}
        for f in sorted((HERE / name).rglob("*")):
            if f.suffix.lower() in FILES:
                to = HERE / "downloads" / name / f.name
                if to in moved.values():
                    sys.exit(f"{name}: two files are named {f.name}")
                to.parent.mkdir(parents=True, exist_ok=True)
                f.replace(to)
                moved[f] = to
        for f in {x.parent for x in moved}:
            if not any(f.iterdir()):
                f.rmdir()
        for page in (HERE / name).rglob("*.html") if moved else ():
            def link(m):
                to = moved.get(pathlib.Path(os.path.normpath(page.parent / m[2])))
                return f'{m[1]}{pathlib.Path(os.path.relpath(to, page.parent)).as_posix()}"' if to else m[0]
            s = page.read_text(encoding="utf-8")
            new = re.sub(r'((?:href|src)=")([^":?#]+)"', link, s)
            if new != s:
                page.write_text(new, encoding="utf-8")
        if moved:
            print(f"{name}: {len(moved)} files to downloads/{name}/")


def counted():
    """Every link to a file in downloads/<product>/ goes through the download counter (tools/counter.txt), which logs it and
    sends the visitor on to the same file here: GitHub Pages keeps no logs (owner, 2026-12-30: "let's do the server-01 download
    counter"). counter.txt empty: the links point straight at the files again. Only files that are here are counted."""
    counter = COUNTER_FILE.read_text().strip() if COUNTER_FILE.is_file() else ""
    exts = "|".join(x[1:] for x in FILES)
    n = 0
    for page in HERE.rglob("*.html"):
        if ".git" in page.parts:
            continue
        s = page.read_text(encoding="utf-8")

        def through(m):
            target = pathlib.Path(os.path.normpath(page.parent / m[2]))
            rel = target.relative_to(HERE).as_posix() if target.is_relative_to(HERE) else ""
            ok = re.fullmatch(r"downloads/[a-z0-9-]+/[^/]+", rel) and target.is_file()
            return f'{m[1]}{counter}{rel[len("downloads/"):]}"' if counter and ok else m[0]

        def straight(m):
            if m[2] == counter and counter:
                return m[0]
            target = HERE / "downloads" / m[3]
            return f'{m[1]}{pathlib.Path(os.path.relpath(target, page.parent)).as_posix()}"' if target.is_file() else m[0]
        new = re.sub(r'(href=")((?:\.\./)*downloads/[^"?#]+\.(?:' + exts + r'))"', through, s)
        # a counter's address that is not this one (counter.txt changed or emptied): straight to the file
        new = re.sub(r'(href=")(https://[^"]+/download/)([a-z0-9-]+/[^"/?#]+\.(?:' + exts + r'))"', straight, new)
        if new != s:
            page.write_text(new, encoding="utf-8")
            n += 1
    if n:
        print(f"{n} pages: downloads {'through ' + counter if counter else 'straight to the files'}")


def forwarding(to, canonical):
    keep = "" if "#" in to else f"<script>location.replace({json.dumps(to)} + location.search + location.hash)</script>\n"   # .../#sample stays #sample
    to = html.escape(to)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>This page has moved: Imagery Business Systems</title>
<link rel="canonical" href="{canonical}">
<meta http-equiv="refresh" content="0; url={to}">
{keep}</head>
<body><p>This page has moved. <a href="{to}">Go to the new page</a>.</p></body>
</html>
"""


def old_addresses():
    """A folder named like each product's old site, with a page for every page it had. 404.html forwards its files (downloads, pictures)."""
    home, n = address(), 0
    for folder, old in PRODUCTS.items():
        shutil.rmtree(HERE / old, ignore_errors=True)
        for f in sorted((HERE / folder).rglob("*.html")):
            rel = f.relative_to(HERE / folder)
            page = HERE / old / rel
            page.parent.mkdir(parents=True, exist_ok=True)
            to = folder + "/" + re.sub(r"(^|/)index\.html$", r"\1", rel.as_posix())
            page.write_text(forwarding("../" * len(rel.parts) + to, home + to), encoding="utf-8")
            n += 1
    (HERE / FRONT).mkdir(exist_ok=True)
    (HERE / FRONT / "index.html").write_text(forwarding("../", home), encoding="utf-8")
    page = HERE / "404.html"
    places = json.dumps({old: folder + "/" for folder, old in PRODUCTS.items()} | {FRONT: ""})
    script = f"""<!-- old addresses (tools/site.py) --><script>
(function () {{
  var places = {places}, path = location.pathname.slice({len(re.sub(r"^https?://[^/]+/", "", home)) + 1}).split("/"), to = places[path[0]];
  var page = (to === undefined ? path.join("/") : to + path.slice(1).join("/")), files = {json.dumps(FILE_PLACES)};
  for (var was in files) if (page.indexOf(was) === 0 && /\\.({"|".join(x[1:] for x in FILES)})$/i.test(page)) {{ page = files[was] + page.split("/").pop(); to = ""; break; }}
  if (to !== undefined) location.replace("{home}" + page + location.search + location.hash);
}})();
</script><!-- /old addresses -->
"""
    text = re.sub(r"<!-- old addresses .*?<!-- /old addresses -->\n", "", page.read_text(encoding="utf-8"), flags=re.S)
    page.write_text(text.replace("</head>", script + "</head>"), encoding="utf-8")
    return n + 1


def stamp():
    """css/site.css?v=1a2b3c4d: the mark changes with the file, so a browser never shows a new page with a saved, older style."""
    def mark(m):
        return f'{m[1]}?v={hashlib.sha256((HERE / m[2]).read_bytes()).hexdigest()[:8]}"'
    for name in OWN_PAGES:
        f = HERE / name
        f.write_text(re.sub(r'((?:href|src)="(?:\.\./)?((?:css|js)/[\w.-]+\.(?:css|js)))(?:\?v=\w+)?"', mark, f.read_text(encoding="utf-8")), encoding="utf-8")


def finish():
    collect()
    counted()
    stamp()
    home, path = address(), re.sub(r"^https?://[^/]+", "", address())
    for old, to in FORWARDS.items():
        (HERE / old).mkdir(exist_ok=True)
        (HERE / old / "index.html").write_text(forwarding("../" + to, home + to), encoding="utf-8")
    moved = old_addresses()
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
    print(f"{len(pages)} pages in sitemap.xml, {len(FORWARDS) + moved} forwarding pages, address {home}")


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
    if "--source" in a:
        i = a.index("--source")
        SOURCE = pathlib.Path(a[i + 1]).expanduser().resolve() if len(a) == 4 and i == 2 else None
        if not SOURCE or not (SOURCE / ".git").exists():
            sys.exit("--source takes one product and the folder of the repository it is built from")
        del a[i:]
    names = a[1:] or BUILT_ELSEWHERE
    if set(names) - set(BUILT_ELSEWHERE):
        sys.exit("built elsewhere: " + ", ".join(BUILT_ELSEWHERE) + ". Everything else is changed here.")
    bring_in(names)
    finish()
elif a == ["finish"]:
    finish()
elif a[:1] == ["address"] and len(a) == 2:
    move(a[1])
else:
    sys.exit(__doc__)
