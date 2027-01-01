// Renders the 2 still covers in cover.html to renders/cover-h.png (1920x1080) and cover-v.png (1080x1920).
// Usage, from this folder: node render-covers.cjs   (needs playwright, pre-installed in cloud sessions)
const path = require("path");
const fs = require("fs");
const { chromium } = require("playwright");
(async () => {
  const out = path.join(__dirname, "renders");
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  for (const v of ["h", "v"]) {
    const size = v === "h" ? { width: 1920, height: 1080 } : { width: 1080, height: 1920 };
    const page = await browser.newPage({ viewport: size });
    await page.goto("file://" + path.join(__dirname, "cover.html") + "?v=" + v);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(out, "cover-" + v + ".png") });
  }
  await browser.close();
})();
