# Imagery Business Systems website

The company's site, with every product in a folder of its own.
Address: <https://imagery-business-systems.com/> (`tools/address.txt`)

Plain files, nothing to build. No cookies, no tracking, nothing loaded from another server. The contact form sends what a visitor typed to our
License Server, which emails it to us (its `docs/WEBSITE_FORMS.md`); nothing is sent before they press Send.

## Where to change what

| Page | Change it in |
|---|---|
| `index.html`, `api-in-a-box/`, `filemaker/`, `data-transformation/`, `press/` | here |
| `logicbank-studio/`, `mydocuments/`, `vcp/` | `imagery-logicbank-site`, `imagery-mydocuments-site`, `imagery-vcp-site`, then bring in |
| `fleet/`, `service-center/`, `buildforce/`, `overview/` | the private source, `marketing/site`, then the product's own site, then bring in |
| `futurebasic/` | `Api_Logic_Client`, `tools/make_site.py`, then `imagery-fb-site`, then bring in |

While the products still have sites of their own, their folders here are copies. After a product's site has changed on `main`, with its repository
cloned beside this one:

```bash
python3 tools/site.py bring-in fleet
```

Without a name it brings in all of them. It replaces the folder, points the links into this site and uses this site's contact form.
When the old sites have become forwarding pages, Studio, MyDocuments and VCP are changed here.

## Add a press release

Open `press/index.html` and copy the block in the comment. It says what to fill in, and what to remove the first time.

## Files

| File | What it is |
|---|---|
| `css/themes.css` | colours only: Base (follows the computer), Light, Dark, Colorful |
| `css/site.css` | layout and type of the pages made here; no colours. `.photo` is the picture that stays behind while the page scrolls over it |
| `js/theme.js` | the theme menu; remembers the choice in the browser |
| `js/contact.js`, `css/contact.css` | the contact form of every page. A new product goes in the list at the top of `contact.js`. `tools/copy_contact_form.py` copies it to the old sites |
| `CNAME` | the domain, for GitHub Pages; keep it |
| `tools/site.py` | brings products in; writes `sitemap.xml`, `robots.txt`, `404.html`'s address and the pages that forward old addresses; changes the site's address |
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
