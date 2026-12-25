# Imagery Business Systems website

The company's front page: what we make, how far along each thing is, and the way to each product's own site.
Address, once GitHub Pages is on: <https://thomasgpeters.github.io/imagery-business-systems-site/>

Plain files, nothing to build. No cookies, no tracking, nothing loaded from another server. The contact form sends what a visitor typed to our
License Server, which emails it to us (its `docs/WEBSITE_FORMS.md`); nothing is sent before they press Send.

| File | What it is |
|---|---|
| `index.html` | the page |
| `css/themes.css` | colours only: Base (follows the computer), Light, Dark, Colorful |
| `css/site.css` | layout and type; no colours |
| `js/theme.js` | the theme menu; remembers the choice in the browser |
| `js/contact.js`, `css/contact.css` | the contact form; **the master copy for every site**, copied by `tools/copy_contact_form.py`. A new product goes in the list at the top of `contact.js` |
| `tools/update_links.py` | points each stop at its site once that site is live |
| `images/`, `fonts/`, `vendor/bootstrap/` | pictures of the products with sample data, Overpass (OFL), Bootstrap 5.3.3 (MIT) |

## Look at it on your computer

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## When another site goes live

A site that isn't live yet shows "Its site is opening soon" and has no dead link. After turning its Pages on:

```bash
python3 tools/update_links.py
```

Commit the change to `index.html`. If a site moves to an address of its own, add it to `MOVED` in that script first.

## Turn on GitHub Pages

Settings, Pages, "Deploy from a branch", choose the branch and `/ (root)`, Save.

## Keep it true

Say what works today and what doesn't. Check each claim against the product before changing it. No customer names, and no prices or promises the company hasn't made.

© 2026 Imagery Business Systems, LLC. The Imagery name and logos are not licensed for reuse.
