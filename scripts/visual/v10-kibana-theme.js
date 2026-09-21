/**
 * V10 — Kibana embed em tema claro (fundo #FFFFFF, query theme:light)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const KIBANA = process.env.DSN_KIBANA_URL || 'http://localhost:5601';
const G =
  "(filters:!(),refreshInterval:(pause:!t,value:0),time:(from:'2021-01-01T00:00:00.000Z',to:'2025-01-01T00:00:00.000Z'))";
const EMBED =
  `${KIBANA}/app/dashboards#/view/dsn-mosaic-t1` +
  `?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true&_g=${G}`;

function parseRgb(s) {
  const m = String(s || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/i);
  if (!m) return null;
  const a = m[4] === undefined ? 1 : +m[4];
  return { r: +m[1], g: +m[2], b: +m[3], a };
}

function isOpaque(c) {
  return c && c.a > 0.05;
}

function isNearWhite(c, tol = 24) {
  return isOpaque(c) && c.r >= 255 - tol && c.g >= 255 - tol && c.b >= 255 - tol;
}

function isDark(c) {
  if (!isOpaque(c)) return false;
  const L = (0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b) / 255;
  return L < 0.35;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(EMBED, { waitUntil: 'domcontentloaded', timeout: 90000 });

  // Vega/canvas pode demorar a pintar
  await page.waitForTimeout(12000);
  try {
    await page.waitForSelector('canvas, .vgaVis, .vega-embed', { timeout: 30000 });
  } catch (_) {
    /* ainda amostramos o chrome */
  }
  await page.waitForTimeout(3000);

  const metrics = await page.evaluate(() => {
    const pick = (sel) => {
      const el = document.querySelector(sel);
      if (!el) return null;
      return getComputedStyle(el).backgroundColor;
    };
    const body = getComputedStyle(document.body).backgroundColor;
    const html = getComputedStyle(document.documentElement).backgroundColor;
    const candidates = [
      body,
      html,
      pick('.euiPage'),
      pick('.euiPageBody'),
      pick('[data-test-subj="dashboardViewport"]'),
      pick('.dshDashboardViewport'),
      pick('.react-grid-layout'),
      pick('.euiPanel'),
      pick('.vgaVis'),
      pick('.vega-embed'),
    ].filter(Boolean);

    const canvases = document.querySelectorAll('canvas').length;
    const vega = document.querySelectorAll('.vgaVis, .vega-embed').length;
    const text = (document.body.innerText || '').replace(/\s+/g, ' ').slice(0, 200);
    return { candidates, body, html, canvases, vega, text, href: location.href };
  });

  const colors = metrics.candidates.map(parseRgb).filter(Boolean);
  const whiteHits = colors.filter((c) => isNearWhite(c)).length;
  const darkHits = colors.filter((c) => isDark(c)).length;
  const bodyWhite = isNearWhite(parseRgb(metrics.body)) || isNearWhite(parseRgb(metrics.html));
  const queryLight = /theme:light=true/.test(metrics.href || EMBED);
  const hasViz = metrics.canvases > 0 || metrics.vega > 0;

  await page.screenshot({
    path: path.join(OUT, 'v10-kibana-embed-1280.png'),
    fullPage: false,
  });

  // Amostra crop da área de charts (centro)
  const clip = { x: 40, y: 40, width: 1200, height: 700 };
  await page.screenshot({
    path: path.join(OUT, 'v10-kibana-embed-crop-1280.png'),
    clip,
  });

  const summary = {
    test: 'TEST-V10',
    embedUrl: EMBED,
    queryLight,
    body: metrics.body,
    html: metrics.html,
    bodyWhite,
    whiteHits,
    darkHits,
    canvases: metrics.canvases,
    vega: metrics.vega,
    hasViz,
    textSample: metrics.text,
    candidates: metrics.candidates,
    pass: queryLight && bodyWhite && darkHits === 0 && hasViz,
    artifacts: {
      full: 'docs/08-visual/assets/v10-kibana-embed-1280.png',
      crop: 'docs/08-visual/assets/v10-kibana-embed-crop-1280.png',
      doc: 'scripts/visual/kibana-theme.md',
    },
  };

  fs.writeFileSync(path.join(OUT, 'v10-kibana-theme-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
