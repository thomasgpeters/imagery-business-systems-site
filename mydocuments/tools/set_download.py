#!/usr/bin/env python3
# Copyright (c) 2026 Imagery Business Systems, LLC.
"""Put a signed MyDocuments DMG on the page: copies it into the site's downloads/mydocuments/ and writes its button, size and SHA-256 into index.html.
    python3 tools/set_download.py ~/path/Imagery-MyDocuments-0.1.0.dmg --version 0.1.0 --mac "Apple Silicon"
A DMG of 100 MB or more cannot be in the repository: the button then leads to the GitHub release mydocuments-v<version>, where the file is uploaded by hand first.
"""
import argparse, hashlib, html, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASES = "https://github.com/thomasgpeters/imagery-business-systems-site/releases/download"
LIMIT = 100 * 1024 * 1024      # GitHub refuses a larger file


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dmg", type=pathlib.Path)
    p.add_argument("--version", required=True)
    p.add_argument("--mac", required=True, choices=["Apple Silicon", "Intel", "Apple Silicon and Intel"], help="the kind of Mac the DMG was built for")
    a = p.parse_args()
    dmg = a.dmg.expanduser().resolve()
    if dmg.suffix != ".dmg" or not dmg.is_file():
        sys.exit(f"not a DMG: {dmg}")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", dmg.name):
        sys.exit("the file's name may hold only letters, digits, dots, dashes and underscores")
    size = dmg.stat().st_size
    in_release = size >= LIMIT
    page = ROOT / "index.html"
    text = page.read_text(encoding="utf-8")
    block = re.compile(r"(<!-- download:start.*?-->\n).*?(\n *<!-- download:end -->)", re.S)
    if len(block.findall(text)) != 1:
        sys.exit("index.html: the download:start and download:end marks were not found once")
    target = ROOT.parent / "downloads" / ROOT.name / dmg.name
    if in_release and target.resolve() == dmg:
        sys.exit("move the DMG out of this repository first: GitHub refuses a push with a file of 100 MB or more")
    if not in_release and target.resolve() != dmg:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(dmg, target)
    digest = hashlib.sha256(dmg.read_bytes()).hexdigest()
    version = html.escape(a.version)
    where = f"{RELEASES}/mydocuments-v{version}/{dmg.name}" if in_release else f"../downloads/{ROOT.name}/{dmg.name}"
    new = (f'    <p><a class="btn-main" href="{where}">Download MyDocuments {version} (DMG, {max(1, round(size / 1e6))} MB)</a></p>\n'
           f'    <p class="soft">For {a.mac} Macs. SHA-256: <code>{digest}</code></p>')
    page.write_text(block.sub(lambda m: m.group(1) + new + m.group(2), text), encoding="utf-8")
    print(f"index.html now offers {where}\nSHA-256 {digest}")
    if in_release:
        print(f"Before this page goes live, make the release: tag mydocuments-v{a.version}, with {dmg.name} attached, at\n{RELEASES.rsplit('/', 1)[0]}/new?tag=mydocuments-v{a.version}")


if __name__ == "__main__":
    main()
