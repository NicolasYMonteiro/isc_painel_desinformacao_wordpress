/**
 * V06 — Cards KPI claros em 1280 / 1920 / 375
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';
const VIEWPORTS = [
  { name: '1280', width: 1280, height: 720 },
  { name: '1920', width: 1920, height: 1080 },
  { name: '375', width: 375, height: 812 },
];
const JARGON = [/doc_count/i, /YoY/i, /Eventos 2024/i, /Engajamento soma/i];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const shots = {};

  for (const vp of VIEWPORTS) {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
    await page.waitForSelector('.dsn-kpis .dsn-kpi', { timeout: 20000 });
    const file = path.join(OUT, `v06-kpis-${vp.name}.png`);
    await page.locator('.dsn-kpis').screenshot({ path: file });
    shots[vp.name] = `docs/08-visual/assets/v06-kpis-${vp.name}.png`;
  }

  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  const metrics = await page.evaluate(() => {
    const cards = Array.from(document.querySelectorAll('.dsn-kpis .dsn-kpi'));
    const grid = document.querySelector('.dsn-kpis__grid');
    const csGrid = grid ? getComputedStyle(grid) : null;
    return {
      count: cards.length,
      cols: csGrid?.gridTemplateColumns?.split(' ').filter(Boolean).length || 0,
      cards: cards.map((card) => {
        const cs = getComputedStyle(card);
        const value = card.querySelector('.dsn-kpi__value');
        const label = card.querySelector('.dsn-kpi__label');
        const delta = card.querySelector('.dsn-kpi__delta');
        const csVal = value ? getComputedStyle(value) : null;
        const csLab = label ? getComputedStyle(label) : null;
        return {
          label: label?.textContent?.trim() || '',
          value: value?.textContent?.trim() || '',
          delta: delta?.textContent?.replace(/\s+/g, ' ').trim() || '',
          bg: cs.backgroundColor,
          border: cs.borderTopColor,
          radius: cs.borderRadius,
          padding: cs.padding,
          valueSize: csVal?.fontSize || null,
          valueColor: csVal?.color || null,
          valueWeight: csVal?.fontWeight || null,
          labelSize: csLab?.fontSize || null,
          labelColor: csLab?.color || null,
          hasUp: !!card.querySelector('.dsn-kpi__delta--up'),
          hasDown: !!card.querySelector('.dsn-kpi__delta--down'),
        };
      }),
    };
  });

  await page.screenshot({
    path: path.join(OUT, 'v06-kpis-contexto-1280.png'),
    fullPage: false,
  });

  const textBlob = metrics.cards.map((c) => `${c.label} ${c.delta}`).join(' | ');
  const jargonHits = JARGON.filter((re) => re.test(textBlob)).map((re) => re.source);
  const first = metrics.cards[0];
  const styleOk =
    first &&
    first.bg === 'rgb(255, 255, 255)' &&
    first.valueSize === '40px' &&
    first.valueColor === 'rgb(19, 81, 180)' &&
    Number(first.valueWeight) >= 700 &&
    first.labelSize === '14px' &&
    first.radius === '4px';

  const summary = {
    test: 'TEST-V06',
    count: metrics.count,
    desktopCols: metrics.cols,
    cards: metrics.cards,
    styleOk,
    jargonHits,
    shots,
    context: 'docs/08-visual/assets/v06-kpis-contexto-1280.png',
    pass:
      metrics.count >= 3 &&
      metrics.cols >= 3 &&
      styleOk &&
      jargonHits.length === 0 &&
      metrics.cards.every((c) => c.hasUp || c.hasDown || c.delta === ''),
  };

  fs.writeFileSync(path.join(OUT, 'v06-kpis-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
