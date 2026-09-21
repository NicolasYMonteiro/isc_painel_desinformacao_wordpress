/**
 * V09 — Footer institucional (full-bleed, azul primary, links/créditos)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-footer', { timeout: 20000 });

  const metrics = await page.evaluate(() => {
    const footer = document.querySelector('.dsn-footer');
    const panel = document.querySelector('.dsn-panel-header');
    const csF = footer ? getComputedStyle(footer) : null;
    const csP = panel ? getComputedStyle(panel) : null;
    const links = Array.from(document.querySelectorAll('.dsn-footer__link')).map((a) =>
      a.textContent.trim()
    );
    const outsideContainer = !footer?.closest('.dsn-container');
    return {
      bg: csF?.backgroundColor || null,
      panelBg: csP?.backgroundColor || null,
      sameBlue: csF && csP && csF.backgroundColor === csP.backgroundColor,
      color: csF?.color || null,
      linkCount: links.length,
      links,
      hasBrand: !!document.querySelector('.dsn-footer__title'),
      hasCredits: !!document.querySelector('.dsn-footer__credits'),
      hasBar: !!document.querySelector('.dsn-footer__bar'),
      outsideContainer,
      fullBleed: footer ? Math.round(footer.getBoundingClientRect().width) : 0,
      viewport: window.innerWidth,
    };
  });

  await page.locator('.dsn-footer').scrollIntoViewIfNeeded();
  await page.locator('.dsn-footer').screenshot({
    path: path.join(OUT, 'v09-footer-1280.png'),
  });
  await page.screenshot({
    path: path.join(OUT, 'v09-footer-contexto-1280.png'),
    fullPage: false,
  });

  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.locator('.dsn-footer').scrollIntoViewIfNeeded();
  await page.locator('.dsn-footer').screenshot({
    path: path.join(OUT, 'v09-footer-375.png'),
  });

  const summary = {
    test: 'TEST-V09',
    ...metrics,
    fullBleedOk: metrics.fullBleed >= metrics.viewport - 2,
    pass:
      metrics.sameBlue &&
      metrics.bg === 'rgb(19, 81, 180)' &&
      metrics.linkCount >= 4 &&
      metrics.hasBrand &&
      metrics.hasCredits &&
      metrics.hasBar &&
      metrics.outsideContainer &&
      metrics.fullBleed >= metrics.viewport - 2,
    artifacts: {
      desktop: 'docs/08-visual/assets/v09-footer-1280.png',
      mobile: 'docs/08-visual/assets/v09-footer-375.png',
      context: 'docs/08-visual/assets/v09-footer-contexto-1280.png',
    },
  };

  fs.writeFileSync(path.join(OUT, 'v09-footer-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
