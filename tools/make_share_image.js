// Copyright (c) 2026 Imagery Business Systems, LLC.
// Remakes images/share.png (1200 x 630) from the page itself. Serve the folder on port 8123 first; needs Playwright.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({ viewport: { width: 1200, height: 630 }, reducedMotion: 'reduce' });
  const p = await c.newPage();
  await p.goto('http://127.0.0.1:8123/index.html');
  await p.addStyleTag({ content: '.masthead nav,.legend,.stops span,.opening .lead{display:none!important}.lower{padding-top:6.2rem}.opening{padding-block:0}.opening h1{font-size:3.9rem}.map{padding-block:0;margin-top:-1.2rem}.map .plan{width:940px;margin:auto}' });
  await p.waitForTimeout(400);
  await p.screenshot({ path: require('path').join(__dirname, '../images/share.png') });
  await b.close();
})();
