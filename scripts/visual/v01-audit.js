/**
 * V01 — Auditoria visual: referência PCDaS + dashboard DSN atual
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const REF_URL =
  'https://pcdas.icict.fiocruz.br/conjunto-de-dados/sistema-de-informacao-sobre-nascidos-vivos/analise-visual/';

function luminance(cssColor) {
  if (!cssColor) return null;
  const m = cssColor.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
  if (!m) return null;
  const [r, g, b] = [m[1], m[2], m[3]].map((x) => Number(x) / 255);
  const lin = (c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

function pickStyle(cs, keys) {
  const o = {};
  for (const k of keys) o[k] = cs[k];
  return o;
}

const STYLE_KEYS = [
  'backgroundColor',
  'color',
  'fontFamily',
  'fontSize',
  'fontWeight',
  'width',
  'maxWidth',
  'margin',
  'padding',
  'borderTopColor',
  'borderBottomColor',
  'display',
  'height',
  'minHeight',
];

async function extractBlock(page, label, selectors) {
  for (const sel of selectors) {
    const el = page.locator(sel).first();
    if ((await el.count()) === 0) continue;
    try {
      const data = await el.evaluate(
        (node, keys) => {
          const cs = getComputedStyle(node);
          const rect = node.getBoundingClientRect();
          const out = { tag: node.tagName, className: node.className, text: (node.innerText || '').slice(0, 120) };
          for (const k of keys) out[k] = cs[k];
          out.rect = { w: Math.round(rect.width), h: Math.round(rect.height), y: Math.round(rect.top) };
          return out;
        },
        STYLE_KEYS
      );
      return { label, selector: sel, ...data, luminance: luminance(data.backgroundColor) };
    } catch {
      /* try next */
    }
  }
  return { label, error: 'not found', tried: selectors };
}

async function darkScan(page) {
  return page.evaluate(() => {
    function lum(cssColor) {
      const m = cssColor.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
      if (!m) return 1;
      const [r, g, b] = [m[1], m[2], m[3]].map((x) => Number(x) / 255);
      const lin = (c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
      return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    }
    const hits = [];
    const nodes = document.querySelectorAll('body *');
    for (const n of nodes) {
      const cs = getComputedStyle(n);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const L = lum(cs.backgroundColor);
      if (L < 0.3 && cs.backgroundColor !== 'rgba(0, 0, 0, 0)') {
        const r = n.getBoundingClientRect();
        if (r.width < 20 || r.height < 10) continue;
        hits.push({
          tag: n.tagName,
          class: String(n.className).slice(0, 80),
          bg: cs.backgroundColor,
          L: Math.round(L * 1000) / 1000,
          w: Math.round(r.width),
          h: Math.round(r.height),
        });
        if (hits.length >= 40) break;
      }
    }
    return hits;
  });
}

async function auditReference(page) {
  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.goto(REF_URL, { waitUntil: 'domcontentloaded', timeout: 120000 });
  await page.waitForTimeout(8000);
  await page.screenshot({
    path: path.join(OUT, 'v01-referencia-pcdas-1920x1080.png'),
    fullPage: true,
  });
  await page.screenshot({
    path: path.join(OUT, 'v01-referencia-pcdas-viewport-1920x1080.png'),
    fullPage: false,
  });

  const blocks = [];
  blocks.push(
    await extractBlock(page, 'header', [
      'header',
      '.site-header',
      '#masthead',
      '.br-header',
      'nav.navbar',
      '[class*="header"]',
    ])
  );
  blocks.push(
    await extractBlock(page, 'breadcrumb', [
      '.breadcrumb',
      'nav[aria-label*="breadcrumb" i]',
      '.br-breadcrumb',
      '[class*="breadcrumb"]',
    ])
  );
  blocks.push(
    await extractBlock(page, 'titulo', ['h1', '.page-title', 'main h1', 'article h1'])
  );
  blocks.push(
    await extractBlock(page, 'filtros', [
      'form',
      '.filters',
      '[class*="filtro"]',
      '[class*="filter"]',
      'select',
    ])
  );
  blocks.push(
    await extractBlock(page, 'kpi_card', [
      '.card',
      '[class*="kpi"]',
      '[class*="indicador"]',
      '[class*="metric"]',
      '.br-card',
    ])
  );
  blocks.push(
    await extractBlock(page, 'grafico_wrapper', [
      'iframe',
      '.chart',
      '[class*="grafico"]',
      '[class*="chart"]',
      'canvas',
      'svg',
    ])
  );
  blocks.push(
    await extractBlock(page, 'footer', ['footer', '.site-footer', '#colophon', '.br-footer'])
  );

  const container = await page.evaluate(() => {
    const candidates = [
      document.querySelector('main'),
      document.querySelector('.container'),
      document.querySelector('[class*="container"]'),
      document.querySelector('article'),
      document.body,
    ].filter(Boolean);
    return candidates.slice(0, 5).map((n) => {
      const cs = getComputedStyle(n);
      const r = n.getBoundingClientRect();
      return {
        tag: n.tagName,
        class: String(n.className).slice(0, 100),
        width: cs.width,
        maxWidth: cs.maxWidth,
        margin: cs.margin,
        padding: cs.padding,
        bg: cs.backgroundColor,
        rectW: Math.round(r.width),
        pctOfViewport: Math.round((r.width / window.innerWidth) * 100),
      };
    });
  });

  const domOrder = await page.evaluate(() => {
    const labels = [];
    const walk = [
      { name: 'header', sel: 'header, .br-header, .site-header' },
      { name: 'breadcrumb', sel: '.breadcrumb, .br-breadcrumb, nav[aria-label*="breadcrumb" i]' },
      { name: 'h1', sel: 'h1' },
      { name: 'filters', sel: 'form, .filters, [class*="filtro"]' },
      { name: 'cards', sel: '.card, .br-card, [class*="kpi"]' },
      { name: 'charts', sel: 'iframe, canvas, svg, [class*="chart"]' },
      { name: 'footer', sel: 'footer, .br-footer' },
    ];
    for (const w of walk) {
      const el = document.querySelector(w.sel);
      if (el) {
        const y = el.getBoundingClientRect().top + window.scrollY;
        labels.push({ name: w.name, y: Math.round(y) });
      }
    }
    return labels.sort((a, b) => a.y - b.y);
  });

  return { blocks, container, domOrder, darkHits: await darkScan(page), url: REF_URL };
}

async function auditCurrent(page, pagePath, shotPrefix) {
  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.goto(`http://localhost:8080${pagePath}`, {
    waitUntil: 'domcontentloaded',
    timeout: 60000,
  });
  await page.waitForSelector('.dsn-dashboard', { timeout: 30000 });
  await page.waitForTimeout(5000);
  await page.screenshot({
    path: path.join(OUT, `${shotPrefix}-1920x1080.png`),
    fullPage: false,
  });

  await page.setViewportSize({ width: 1280, height: 720 });
  await page.waitForTimeout(800);
  await page.screenshot({
    path: path.join(OUT, `${shotPrefix}-1280x720.png`),
    fullPage: false,
  });

  await page.setViewportSize({ width: 375, height: 812 });
  await page.waitForTimeout(800);
  await page.screenshot({
    path: path.join(OUT, `${shotPrefix}-375x812.png`),
    fullPage: false,
  });

  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.waitForTimeout(500);

  const tokens = await page.evaluate(() => {
    const root = getComputedStyle(document.documentElement);
    const keys = [
      '--dsn-color-bg',
      '--dsn-color-surface',
      '--dsn-color-accent',
      '--dsn-color-text',
      '--dsn-font-family',
      '--dsn-embed-pad',
    ];
    const o = {};
    keys.forEach((k) => {
      o[k] = root.getPropertyValue(k).trim();
    });
    const dash = document.querySelector('.dsn-dashboard');
    const dcs = dash ? getComputedStyle(dash) : null;
    return {
      tokens: o,
      dashboard: dcs
        ? {
            bg: dcs.backgroundColor,
            color: dcs.color,
            width: dcs.width,
            maxWidth: dcs.maxWidth,
            position: dcs.position,
            padding: dcs.padding,
            height: dcs.height,
          }
        : null,
      bodyClasses: document.body.className,
      htmlClasses: document.documentElement.className,
      headerDisplay: (() => {
        const h = document.querySelector('header, .wp-site-blocks > header');
        return h ? getComputedStyle(h).display : 'absent';
      })(),
      footerDisplay: (() => {
        const f = document.querySelector('footer, .wp-site-blocks > footer');
        return f ? getComputedStyle(f).display : 'absent';
      })(),
      domOrder: (() => {
        const items = [];
        document.querySelectorAll('.dsn-shell-header, .dsn-nav, .dsn-mosaic__title, .dsn-kpi-row, .dsn-embed-iframe, .dsn-swiper').forEach((el) => {
          const r = el.getBoundingClientRect();
          items.push({
            cls: el.className.slice(0, 60),
            y: Math.round(r.top),
            w: Math.round(r.width),
            h: Math.round(r.height),
          });
        });
        return items.sort((a, b) => a.y - b.y);
      })(),
      iframeSrc: [...document.querySelectorAll('.dsn-embed-iframe')].slice(0, 2).map((f) => f.src),
      kpiSample: [...document.querySelectorAll('.dsn-kpi')].slice(0, 4).map((k) => ({
        label: k.querySelector('.dsn-kpi__label')?.textContent?.trim(),
        value: k.querySelector('.dsn-kpi__value')?.textContent?.trim(),
        period: k.querySelector('.dsn-kpi__period')?.textContent?.trim(),
      })),
    };
  });

  const darkHits = await darkScan(page);

  // container width % at 1920
  const widthInfo = await page.evaluate(() => {
    const dash = document.querySelector('.dsn-dashboard');
    if (!dash) return null;
    const r = dash.getBoundingClientRect();
    return {
      viewport: window.innerWidth,
      dashW: Math.round(r.width),
      pct: Math.round((r.width / window.innerWidth) * 100),
    };
  });

  return { tokens, darkHits, widthInfo, pagePath };
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  console.log('Auditing reference…');
  const ref = await auditReference(page);
  fs.writeFileSync(path.join(OUT, 'v01-referencia-css.json'), JSON.stringify(ref, null, 2));

  console.log('Auditing /por-tema/…');
  const tema = await auditCurrent(page, '/por-tema/', 'v01-atual-por-tema');
  fs.writeFileSync(path.join(OUT, 'v01-atual-por-tema.json'), JSON.stringify(tema, null, 2));

  console.log('Auditing /por-plataforma/…');
  const plat = await auditCurrent(page, '/por-plataforma/', 'v01-atual-por-plataforma');
  fs.writeFileSync(path.join(OUT, 'v01-atual-por-plataforma.json'), JSON.stringify(plat, null, 2));

  // Inspect Kibana iframe theme briefly
  await page.goto('http://localhost:8080/por-tema/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(10000);
  let kibanaTheme = { error: 'no frame' };
  const frame = page.frames().find((f) => f.url().includes('5601'));
  if (frame) {
    kibanaTheme = await frame.evaluate(() => {
      const body = document.body;
      const cs = getComputedStyle(body);
      const canvas = document.querySelectorAll('canvas').length;
      return {
        bodyBg: cs.backgroundColor,
        bodyColor: cs.color,
        title: document.title,
        canvas,
        textSample: (body.innerText || '').replace(/\s+/g, ' ').slice(0, 200),
      };
    }).catch((e) => ({ error: String(e) }));
  }
  fs.writeFileSync(path.join(OUT, 'v01-kibana-iframe-theme.json'), JSON.stringify(kibanaTheme, null, 2));

  await browser.close();
  console.log('V01 capture done →', OUT);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
