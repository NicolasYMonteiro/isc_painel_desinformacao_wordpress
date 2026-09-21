/**
 * V13 — Mosaico slides no layout vertical (≥3 KPI + barra + linha; Grid 12; 100vh)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';

async function measureSlide(page, label) {
  return page.evaluate((lab) => {
    const slide = document.querySelector('.dsn-slide--institutional.swiper-slide-active')
      || document.querySelector('.dsn-slide--institutional');
    const mosaic = slide && slide.querySelector('.dsn-mosaic-inst');
    const kpis = slide ? slide.querySelectorAll('.dsn-kpi').length : 0;
      const iframe = slide && slide.querySelector('.dsn-embed-iframe');
      const iframeBox = iframe ? iframe.getBoundingClientRect() : null;
      const slots = slide
        ? [...slide.querySelectorAll('.dsn-charts__slot')].map((el) => ({
            kind: el.getAttribute('data-chart-kind'),
            title: (el.querySelector('.dsn-charts__slot-title')?.textContent || '').trim(),
          }))
        : [];
      const cs = mosaic ? getComputedStyle(mosaic) : null;
      const gridCols = cs ? cs.gridTemplateColumns.split(' ').filter(Boolean).length : 0;
      const swiper = document.querySelector('.dsn-swiper--institutional');
      const swiperH = swiper ? swiper.getBoundingClientRect().height : 0;
      const slideOverflow = slide ? slide.scrollHeight - slide.clientHeight : 0;
      const mosaicOverflow = mosaic ? mosaic.scrollHeight - mosaic.clientHeight : 0;
      return {
        label: lab,
        kpis,
        hasBars: mosaic?.getAttribute('data-has-bars') === '1',
        hasLine: mosaic?.getAttribute('data-has-line') === '1',
        pattern: mosaic?.getAttribute('data-mosaic-pattern') || null,
        slice: mosaic?.getAttribute('data-slice-dimension') || null,
        iframeSrc: iframe ? iframe.getAttribute('src') || '' : '',
        iframeOk: !!(iframe && (iframe.getAttribute('src') || '').includes('theme:light')),
        iframeH: iframeBox ? Math.round(iframeBox.height) : 0,
        gridCols,
        slots,
        viewport: { w: window.innerWidth, h: window.innerHeight },
        swiperH,
        slideOverflow,
        mosaicOverflow,
        pageScrollY: window.scrollY,
      };
  }, label);
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const results = [];

  for (const vp of [
    { w: 1280, h: 720 },
    { w: 1920, h: 1080 },
  ]) {
    await page.setViewportSize({ width: vp.w, height: vp.h });
    await page.goto(`${BASE}/por-tema/`, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await page.waitForSelector('.dsn-mosaic-inst', { timeout: 30000 });
    await page.waitForTimeout(6000);

    for (let i = 0; i < 3; i++) {
      if (i > 0) {
        await page.click('.dsn-swiper--institutional .swiper-button-next');
        await page.waitForTimeout(900);
      }
      const m = await measureSlide(page, `tema-slide-${i + 1}-${vp.w}`);
      results.push(m);
      await page.locator('.dsn-slide--institutional.swiper-slide-active').screenshot({
        path: path.join(OUT, `v13-slide-${i + 1}-${vp.w}.png`),
      });
    }
  }

  // Collage representativa 1280 (3 slides)
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForSelector('.dsn-mosaic-inst', { timeout: 30000 });
  await page.waitForTimeout(5000);
  await page.screenshot({
    path: path.join(OUT, 'v13-slide-1-contexto-1280.png'),
    fullPage: false,
  });

  const at1280 = results.filter((r) => r.viewport.w === 1280);
  const at1920 = results.filter((r) => r.viewport.w === 1920);

  const structureOk = at1280.every(
    (r) =>
      r.kpis >= 3 &&
      r.hasBars &&
      r.hasLine &&
      r.iframeOk &&
      r.iframeH >= 240 &&
      r.gridCols === 12 &&
      r.slots.some((s) => s.kind === 'bars') &&
      r.slots.some((s) => s.kind === 'line')
  );

  // 100vh: slide/mosaic sem overflow interno relevante; swiper ≤ viewport
  const vhOk = [...at1280, ...at1920].every(
    (r) => r.slideOverflow <= 8 && r.swiperH > 0 && r.swiperH <= r.viewport.h + 2
  );

  const summary = {
    test: 'TEST-V13',
    structureOk,
    vhOk,
    pass: structureOk && vhOk,
    slides: results,
    artifacts: {
      s1: 'docs/08-visual/assets/v13-slide-1-1280.png',
      s2: 'docs/08-visual/assets/v13-slide-2-1280.png',
      s3: 'docs/08-visual/assets/v13-slide-3-1280.png',
      s1_1920: 'docs/08-visual/assets/v13-slide-1-1920.png',
      contexto: 'docs/08-visual/assets/v13-slide-1-contexto-1280.png',
    },
  };

  fs.writeFileSync(path.join(OUT, 'v13-mosaic-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
