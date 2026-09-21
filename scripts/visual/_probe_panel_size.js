/**
 * Probe: tamanho real dos painéis vs canvas Vega no embed T1
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const G =
    "(filters:!(),refreshInterval:(pause:!t,value:0),time:(from:'2021-01-01T00:00:00.000Z',to:'2025-01-01T00:00:00.000Z'))";
  const url =
    `http://localhost:5601/app/dashboards#/view/dsn-mosaic-t1` +
    `?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true&_g=${G}`;
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForTimeout(15000);
  const info = await page.evaluate(() => {
    const panels = [...document.querySelectorAll('.embPanel')];
    const canvases = [...document.querySelectorAll('canvas.marks')];
    const titles = [...document.querySelectorAll('.embPanel__title, [class*="embeddablePanelTitle"], .embPanel__titleText')].map(
      (el) => (el.textContent || '').trim()
    );
    const box = (el) => {
      const r = el.getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height) };
    };
    return {
      titles,
      titleCount: titles.filter(Boolean).length,
      panels: panels.map(box),
      canvases: canvases.map(box),
      fill: canvases.map((c, i) => {
        const p = panels[i] || c.closest('.embPanel');
        if (!p) return null;
        const pb = p.getBoundingClientRect();
        const cb = c.getBoundingClientRect();
        return {
          widthPct: Math.round((cb.width / pb.width) * 100),
          heightPct: Math.round((cb.height / pb.height) * 100),
        };
      }),
    };
  });
  const out = path.join(__dirname, '../../docs/08-visual/assets/v10-panel-size.json');
  fs.writeFileSync(out, JSON.stringify(info, null, 2));
  console.log(JSON.stringify(info, null, 2));
  await page.screenshot({
    path: path.join(__dirname, '../../docs/08-visual/assets/v10-kibana-labels-1280.png'),
  });
  await browser.close();
  const titlesOk = info.titleCount >= 3;
  const fillOk = info.fill.every((f) => f && f.widthPct >= 75 && f.heightPct >= 60);
  process.exit(titlesOk && fillOk ? 0 : 2);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
