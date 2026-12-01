const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const cfg = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const out = process.argv[3];
(async () => {
  fs.mkdirSync(out, { recursive: true });
  let html = fs
    .readFileSync(path.join(__dirname, "overlay.html"), "utf8")
    .replace("__BEATS__", JSON.stringify(cfg.beats))
    .replace("__DIM__", JSON.stringify(cfg.dim));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.setContent(html);
  await p.evaluate(() => document.fonts.ready);
  const ok = await p.evaluate(() => document.fonts.check('900 100px "Inter Display"'));
  console.log("font ok", ok);
  let prev = null,
    prevFile = null,
    shots = 0;
  for (let f = 0; f < cfg.frames; f++) {
    const st = await p.evaluate((f) => window.render(f), f);
    const file = path.join(out, String(f).padStart(4, "0") + ".png");
    if (st === prev) {
      fs.copyFileSync(prevFile, file);
    } else {
      await p.screenshot({ path: file, omitBackground: true });
      shots++;
    }
    prev = st;
    prevFile = file;
  }
  console.log("frames", cfg.frames, "screenshots", shots);
  await b.close();
})();
