#!/usr/bin/env python3
"""Makes lite.html, its pictures and the sample's download from the VCP repository, where the guide is written.

    python3 tools/guide.py ../Visual-Control-Plane

Needs pandoc. Run it whenever docs/GETTING_STARTED_LITE.md or samples/northwind changes there.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
VCP = Path(sys.argv[1]).resolve()

text = (VCP / "docs/GETTING_STARTED_LITE.md").read_text(encoding="utf-8")
text = text.split("\n", 1)[1].replace("](images/lite/", "](images/guide/")
text = re.sub(r"^> \[!\w+\]\n", "", text, flags=re.M)
text = text.replace("https://thomasgpeters.github.io/imagery-vcp-site/#sample", "index.html#sample")
text = text.replace("<index.html#sample>", "[the sample on this site](index.html#sample)")
body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none", "--no-highlight"],
                      input=text, capture_output=True, text=True, check=True).stdout
body = re.sub(r"<figure>\s*|</figure>\s*|<figcaption.*?</figcaption>\s*", "", body, flags=re.S)
body = re.sub(r"<img ", '<img class="shot" loading="lazy" ', body)
body = re.sub(r"<table>", '<div class="table-wrap"><table>', body).replace("</table>", "</table></div>")

index = (SITE / "index.html").read_text(encoding="utf-8")
head = index[: index.index('<main id="main">')]
foot = index[index.index("<footer>"):]
head = re.sub(r"<title>.*?</title>", "<title>Getting started with VCP Lite</title>", head)
head = re.sub(r'(<meta name="description" content=").*?"', r'\1Every click, with pictures: open VCP Lite, run the Northwind sample, and upgrade to Professional."', head)
head = re.sub(r'(<meta property="og:title" content=").*?"', r'\1Getting started with VCP Lite"', head)
head = head.replace('/imagery-vcp-site/">', '/imagery-vcp-site/lite.html">')
head = head.replace('class="brand" href="#main"', 'class="brand" href="index.html"')
head = re.sub(r'<a href="#(how|today|sample|family|licence)"', r'<a href="index.html#\1"', head)

(SITE / "lite.html").write_text(
    head + '<main id="main"><div class="container guide">\n<h1>Getting started with VCP Lite</h1>\n' + body + "</div></main>\n" + foot,
    encoding="utf-8")

pictures = SITE / "images/guide"
shutil.rmtree(pictures, ignore_errors=True)
shutil.copytree(VCP / "docs/images/lite", pictures)
subprocess.run([VCP / "samples/pack.sh", "northwind", SITE / "downloads"], check=True)
