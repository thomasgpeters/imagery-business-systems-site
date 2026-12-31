#!/usr/bin/env python3
"""Makes download.html, the three setup guides (also as PDFs), lite.html, their pictures and the sample's download from the VCP repository, where they are written.

    python3 tools/guide.py ../Visual-Control-Plane

Needs pandoc, and Node with Playwright. Run it whenever docs/DOWNLOAD.md, docs/SETUP_GUIDE*.md, docs/GETTING_STARTED_LITE.md or samples/northwind changes there.
The files that download.html names have to be published before this site is (macos/release.sh --publish there).
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
VCP = Path(sys.argv[1]).resolve()

# While the License Server does not sell VCP yet, the site names no prices. Set to True when it does.
ON_SALE = False
ASK_US = """### Get a key

Use **Get in touch** on [our page](index.html#licence). Tell us the name of your organization, and how many people will use VCP.
You get a license key back: one long line of letters and numbers.

"""

PDFS = {"setup.html": "VCP-Setup-Guide.pdf", "setup-windows.html": "VCP-Setup-Guide-Windows.pdf", "setup-ubuntu.html": "VCP-Setup-Guide-Ubuntu.pdf"}
PAGES = {  # guide: page, title, description
    "DOWNLOAD.md": ("download.html", "Download VCP",
                    "VCP for Mac, Windows and Linux, each for both kinds of processor, and how to find out which one is yours."),
    "SETUP_GUIDE.md": ("setup.html", "Set up VCP on your Mac",
                       "From the download to your first running application: the prerequisites, VCP, the first sign-in, updates and backups."),
    "SETUP_GUIDE_WINDOWS.md": ("setup-windows.html", "Set up VCP on Windows",
                               "From the setup program to your first running application, with pictures: Docker Desktop, VCP, the first sign-in, updates and backups."),
    "SETUP_GUIDE_UBUNTU.md": ("setup-ubuntu.html", "Set up VCP on Ubuntu",
                              "From the package to your first running application, on a computer with a screen or on a server."),
    "GETTING_STARTED_LITE.md": ("lite.html", "Getting started with VCP Lite",
                                "Every click, with pictures: open VCP Lite, run the Northwind sample, and upgrade to Professional."),
}

index = (SITE / "index.html").read_text(encoding="utf-8")
BACK = ('<a class="home" href="index.html" aria-label="Back to Visual Control Plane">'
        '<span aria-hidden="true">&larr;</span> VCP</a>')


def make(guide, page, title, description):
    text = (VCP / "docs" / guide).read_text(encoding="utf-8")
    text = text.split("\n", 1)[1].replace("](images/lite/", "](images/guide/").replace("](images/setup/", "](images/guide/")
    text = re.sub(r" The acceptance steps of each are in \[UAT_LITE\.md\].*?APP_TYPE_MATRIX\.md\)\.", "", text, flags=re.S)   # for us, not for customers
    text = re.sub(r"^> \[!\w+\]\n", "", text, flags=re.M)
    if not ON_SALE:
        text = re.sub(r"^### Get a key\n.*?(?=^### )", lambda _: ASK_US, text, flags=re.M | re.S)
    for other, (its_page, *_) in PAGES.items():
        text = text.replace(f"]({other}", f"]({its_page}")
    left = re.findall(r"\]\([^)]*\.md[^)]*\)", text)
    if left:
        sys.exit(f"{guide}: these links lead nowhere on the site: {left}")
    body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none", "--no-highlight"],
                          input=text, capture_output=True, text=True, check=True).stdout
    body = re.sub(r"<figure>\s*|</figure>\s*|<figcaption.*?</figcaption>\s*", "", body, flags=re.S)
    body = re.sub(r"<img ", '<img class="shot" loading="lazy" ', body)
    body = re.sub(r"<thead>\s*<tr[^>]*>\s*(<th></th>\s*)+</tr>\s*</thead>\s*", "", body)
    body = re.sub(r"<table>", '<div class="table-wrap"><table>', body).replace("</table>", "</table></div>")

    head = index[: index.index('<main id="main">')]
    foot = index[index.index("<footer>"):]
    head = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head)
    head = re.sub(r'(<meta name="description" content=").*?"', rf'\g<1>{description}"', head)
    head = re.sub(r'(<meta property="og:title" content=").*?"', rf'\g<1>{title}"', head)
    head = head.replace('/vcp/">', f'/vcp/{page}">')
    head = head.replace('class="brand" href="#main"', 'class="brand" href="index.html"')
    # One step back is VCP's own page; from there it is the site's
    head, found = re.subn(r'<a class="home".*?</a>', BACK, head)
    if found != 1:
        sys.exit("index.html: the link in the masthead that goes back is not there")
    head = re.sub(r'<a href="#(how|today|sample|family|licence)"', r'<a href="index.html#\1"', head)
    pdf = f'<p class="as-pdf"><a href="../downloads/vcp/{PDFS[page]}">This guide as a PDF</a></p>\n' if page in PDFS else ""
    (SITE / page).write_text(
        head + f'<main id="main"><div class="container guide">\n<h1>{title}</h1>\n' + pdf + body + "</div></main>\n" + foot,
        encoding="utf-8")


for guide, about in PAGES.items():
    make(guide, *about)

pictures = SITE / "images/guide"
shutil.rmtree(pictures, ignore_errors=True)
shutil.copytree(VCP / "docs/images/lite", pictures)
shutil.copytree(VCP / "docs/images/setup", pictures, dirs_exist_ok=True)
for page, pdf in PDFS.items():
    subprocess.run(["node", SITE / "tools/setup_pdf.js", page, SITE.parent / "downloads/vcp" / pdf], check=True)
subprocess.run([VCP / "samples/pack.sh", "northwind", SITE / "downloads"], check=True)
