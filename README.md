# Imagery Business Systems website

The company's site, with every product in a folder of its own.
Address: <https://imagery-business-systems.com/> (`tools/address.txt`)

Plain files, nothing to build. No cookies, no tracking, nothing loaded from another server. The contact form sends what a visitor typed to our
License Server, which emails it to us (its `docs/WEBSITE_FORMS.md`); nothing is sent before they press Send.

## Where to change what

| Page | Change it in |
|---|---|
| `index.html`, `ecm/`, `bpm/`, `api-in-a-box/`, `filemaker/`, `data-transformation/`, `press/` | here |
| `logicbank-studio/`, `mydocuments/`, `vcp/` | here |
| `fleet/`, `service-center/`, `buildforce/`, `overview/` | the private source, `marketing/site`, then bring in |
| `futurebasic/` | `Api_Logic_Client`, `tools/make_site.py`, then bring in |

Bring in builds the pages from the private repository cloned beside this one, as it is there at that moment, and replaces the folder here.
It points the links into this site and uses this site's contact form:

```bash
python3 tools/site.py bring-in fleet
```

For the FutureBasic pages there is one command on the Mac that does it all and publishes: `tools/publish_site.sh` in `Api_Logic_Client`.

## Files to download

Every DMG, zip, PDF and sample database (.sqlite) is in `downloads/<product>/`. `tools/site.py finish` moves them there from a product's folder and points the pages to them.

The download buttons are counted (2026-12-30): `tools/site.py finish` points every link to a file in `downloads/<product>/` at the
download counter named in `tools/counter.txt` (`https://license.imagery-business-systems.com/download/`), which logs it and sends the
visitor on to the same file here. The counter runs on server-01 (imagery-license-server: `scripts/install_downloads.sh`, and
`scripts/download_report.py` for the numbers). If server-01 is down the buttons fail: empty `tools/counter.txt` and run
`python3 tools/site.py finish`, and they point straight at the files again.
Don't put an `index.html` in `downloads/`: without one GitHub Pages answers "not found" for the folder, and only the exact address of a file works.
That hides the list on the website, not in this public repository, so put nothing here that isn't for everyone.

GitHub refuses a file of 100 MB or more in a repository. Such a DMG (Studio) is attached to a release of this repository instead, and the page's button leads there.

## The old addresses

Until 2026-12 each product had a site of its own at `thomasgpeters.github.io/imagery-<product>-site/`, and those addresses are in posts and PDFs.
The folders here with those names (`imagery-fb-site/` and so on) only forward to the new pages; `404.html` forwards the files. `tools/site.py finish`
writes them, so don't edit them. It works because this repository is named `thomasgpeters.github.io`, which makes GitHub send every address there to
this site. Keep that name, and don't make a repository named like one of those folders.

## Add a press release

Open `press/index.html` and copy the block in the comment. It says what to fill in, and what to remove the first time.

## Files

| File | What it is |
|---|---|
| `css/themes.css` | colours only: Base (follows the computer), Light, Dark, Colorful |
| `css/site.css` | layout and type of the pages made here; no colours. `.photo` is the picture that stays behind while the page scrolls over it |
| `js/theme.js` | the theme menu; remembers the choice in the browser |
| `js/contact.js`, `css/contact.css` | the contact form of every page. A new product goes in the list at the top of `contact.js`. `tools/copy_contact_form.py` copies it to the private sources |
| `CNAME` | the domain, for GitHub Pages; keep it |
| `tools/site.py` | brings pages in; writes  `sitemap.xml`, `robots.txt`, `404.html`'s address and the pages that forward old addresses; changes the site's address |
| `images/`, `fonts/`, `vendor/bootstrap/` | pictures with sample data, Overpass (OFL), Bootstrap 5.3.3 (MIT) |

After any change to a page, a style or a script here: `python3 tools/site.py finish`. It also marks the css and js links (`site.css?v=…`), so visitors see
the change at once and not a saved copy. A new page made here goes in `OWN_PAGES` at the top of `tools/site.py`.

## Look at it on your computer

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## Keep it true

Say what works today and what doesn't. Check each claim against the product before changing it. No customer names, and no prices or promises the company hasn't made.

© 2026 Imagery Business Systems, LLC. The Imagery name and logos are not licensed for reuse.
