// Render each *_front.html in <dir> to a transparent vector PDF (86 x 119.5 mm).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const dir = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('_front.html'))) {
    await page.goto('file://' + path.resolve(dir, f));
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({
      path: path.resolve(dir, f.replace('.html', '.pdf')),
      width: '86mm', height: '119.5mm', printBackground: true, omitBackground: true,
      margin: { top: 0, right: 0, bottom: 0, left: 0 },
    });
  }
  await browser.close();
})();
