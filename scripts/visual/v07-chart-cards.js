/**
 * V07 — Wrappers .dsn-chart-card (4–5 cards, barra azul, placeholder claro)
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
  await page.waitForSelector('.dsn-chart-card', { timeout: 20000 });

  const metrics = await page.evaluate(() => {
    const cards = Array.from(document.querySelectorAll('.dsn-chart-card'));
    return {
      count: cards.length,
      cards: cards.map((card) => {
        const title = card.querySelector('.dsn-chart-card__title');
        const sub = card.querySelector('.dsn-chart-card__subtitle');
        const ph = card.querySelector('.dsn-chart-card__placeholder');
        const cs = getComputedStyle(card);
        const csTitle = title ? getComputedStyle(title) : null;
        const csPh = ph ? getComputedStyle(ph) : null;
        return {
          title: title?.textContent?.trim() || '',
          subtitle: sub?.textContent?.trim() || '',
          bg: cs.backgroundColor,
          border: cs.borderTopColor,
          radius: cs.borderRadius,
          padding: cs.padding,
          titleSize: csTitle?.fontSize || null,
          titleWeight: csTitle?.fontWeight || null,
          titleBorderLeft: csTitle?.borderLeftWidth || null,
          titleBorderColor: csTitle?.borderLeftColor || null,
          placeholderBg: csPh?.backgroundColor || null,
          hasPlaceholder: !!ph,
        };
      }),
    };
  });

  await page.locator('.dsn-charts').screenshot({
    path: path.join(OUT, 'v07-chart-cards-1280.png'),
  });
  await page.screenshot({
    path: path.join(OUT, 'v07-chart-cards-contexto-1280.png'),
    fullPage: false,
  });

  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-chart-card', { timeout: 20000 });
  await page.locator('.dsn-charts').screenshot({
    path: path.join(OUT, 'v07-chart-cards-375.png'),
  });

  const first = metrics.cards[0];
  const styleOk =
    first &&
    first.bg === 'rgb(255, 255, 255)' &&
    first.titleSize === '18px' &&
    Number(first.titleWeight) >= 700 &&
    first.titleBorderLeft === '4px' &&
    first.titleBorderColor === 'rgb(19, 81, 180)' &&
    first.placeholderBg === 'rgb(248, 248, 248)' &&
    first.radius === '4px';

  const summary = {
    test: 'TEST-V07',
    count: metrics.count,
    countOk: metrics.count >= 4 && metrics.count <= 5,
    styleOk,
    titles: metrics.cards.map((c) => c.title),
    cards: metrics.cards,
    artifacts: {
      desktop: 'docs/08-visual/assets/v07-chart-cards-1280.png',
      mobile: 'docs/08-visual/assets/v07-chart-cards-375.png',
      context: 'docs/08-visual/assets/v07-chart-cards-contexto-1280.png',
    },
    pass: metrics.count >= 4 && metrics.count <= 5 && styleOk,
  };

  fs.writeFileSync(path.join(OUT, 'v07-chart-cards-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
