// Makes the PDF of a setup guide. guide.py runs it.
//     node tools/setup_pdf.js setup.html FILE.pdf        needs Playwright with Chromium
const [from_page, to_file] = process.argv.slice(2);
const { chromium } = require('playwright'), path = require('path'), { pathToFileURL } = require('url');
const site = path.resolve(__dirname, '..'), address = 'https://imagery-business-systems.com/vcp/' + from_page;
const print = `
  .skip, .band.top, footer, .as-pdf, .guide hr { display: none !important; }
  body { background: #fff !important; font-size: 10pt; line-height: 1.45; }
  .guide { max-width: none; padding: 0; }
  .guide > * { max-width: none !important; }
  h1 { font-size: 24pt; margin-top: 0; } 
  .guide h2 { font-size: 15pt; margin: 18pt 0 6pt; } .guide h3 { font-size: 12pt; margin: 12pt 0 4pt; }
  .guide p { margin-bottom: 6pt; } .guide ol[type] { margin-bottom: 0; } .guide h1 ~ ol:first-of-type { columns: 2; }
  .guide .table-wrap { margin: 4pt 0 10pt; overflow: visible; } .guide th, .guide td { padding: 4pt 8pt 4pt 0; } td:last-child code { white-space: nowrap; }
  .guide pre, .guide pre code { white-space: pre-wrap !important; overflow-wrap: anywhere; }
  .guide pre { padding: 5pt 9pt; margin-bottom: 7pt; } .guide blockquote { padding: 6pt 10pt; margin: 8pt 0; } .guide blockquote p { max-width: none; }
  .logo { display: block; height: 34pt; margin-bottom: 14pt; }
  h1, h2, h3 { break-after: avoid; }
  p, .table-wrap, pre, blockquote, img, li { break-inside: avoid; }
  p:has(+ pre), p:has(+ p > img), p:has(+ .table-wrap), p:has(+ blockquote) { break-after: avoid; }
  .guide img.shot { width: 54%; max-width: 54%; margin: 2pt 0 8pt; box-shadow: none; border: 1px solid #ccd; }`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.join(site, from_page)).href);
  await page.addStyleTag({ content: print });
  await page.evaluate(async address => {
    document.documentElement.setAttribute('data-theme', 'light');
    for (const a of document.querySelectorAll('.guide a')) {
      const to = a.getAttribute('href');
      if (!to.startsWith('#')) a.href = new URL(to, address).href;
    }
    const from = document.createElement('p');
    from.innerHTML = `The newest version of this guide is at <a href="${address}">${address.replace('https://', '')}</a>.`;
    document.querySelector('.guide h1').after(from);
    const logo = document.createElement('img');
    logo.src = 'images/imagery_mark.png'; logo.className = 'logo'; logo.alt = 'Imagery Business Systems';
    document.querySelector('.guide h1').before(logo);
    await Promise.all([...document.images].map(i => { i.loading = 'eager'; return i.decode().catch(() => {}); }));
  }, address);
  const line = text => `<div style="width:100%;font:8px sans-serif;color:#667;padding:0 18mm;display:flex;justify-content:space-between">${text}</div>`;
  await page.pdf({
    path: path.resolve(to_file), format: 'Letter', printBackground: true, outline: true, tagged: true,
    margin: { top: '16mm', bottom: '18mm', left: '18mm', right: '18mm' }, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: line('<span>&copy; 2026 Imagery Business Systems, LLC</span><span><span class="pageNumber"></span> of <span class="totalPages"></span></span>'),
  });
  await browser.close();
})();
