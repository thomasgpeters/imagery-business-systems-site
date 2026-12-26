#!/usr/bin/env python3
# Copyright (c) 2026 Imagery Business Systems, LLC.
"""Copy the contact form (js/contact.js, css/contact.css) from here to the other sites, cloned beside this one.
    python3 tools/copy_contact_form.py           copy
    python3 tools/copy_contact_form.py --check   only say which copies differ
"""
import pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
SITES = {   # where each site keeps the two files
    "imagery-logicbank-site": ("js/contact.js", "css/contact.css"),
    "imagery-mydocuments-site": ("js/contact.js", "css/contact.css"),
    "imagery-vcp-site": ("js/contact.js", "css/contact.css"),
    "imagery-business-systems": ("marketing/site/shared/assets/contact/contact.js", "marketing/site/shared/assets/contact/contact.css"),   # builds the Fleet, BuildForce and Service Center sites
    "api_logic_client": ("docs/contact_form/contact.js", "docs/contact_form/contact.css"),   # builds imagery-fb-site
}

different = False
for site, targets in SITES.items():
    folder = HERE.parent / site
    if not folder.is_dir():
        print(f"{site}: not beside this folder, skipped")
        continue
    for source, target in zip(("js/contact.js", "css/contact.css"), targets):
        a, b = HERE / source, folder / target
        if b.is_file() and a.read_bytes() == b.read_bytes():
            continue
        different = True
        if "--check" not in sys.argv:
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(a, b)
        print(f"{site}: {target} {'differs' if '--check' in sys.argv else 'copied'}")
print("" if different else "all copies are the same")
sys.exit(1 if different and "--check" in sys.argv else 0)
