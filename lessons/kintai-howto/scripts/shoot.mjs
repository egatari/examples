// Shoot each fictional screen in screens.html to figs/<id>.png (1120 wide, height fits the content).
// Usage: node scripts/shoot.mjs   (needs playwright-core; set PLAYWRIGHT_CORE to its path if it is not installed here)
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const here = path.dirname(fileURLToPath(import.meta.url));
const ids = ['home', 'fix', 'leave', 'mine', 'approve', 'close'];

const browser = await chromium.launch({ channel: process.env.CHROME_CHANNEL || 'chrome' });
const page = await browser.newPage({ viewport: { width: 1120, height: 640 }, deviceScaleFactor: 1 });
for (const id of ids) {
  await page.goto(pathToFileURL(path.join(here, 'screens.html')).href + '?s=' + id);
  await page.evaluate(() => document.fonts.ready);
  await page.locator('#' + id).screenshot({ path: path.join(here, '..', 'figs', id + '.png') });
  console.log('figs/' + id + '.png');
}
await browser.close();
