/**
 * V03 — Screenshot + verificação do esqueleto institucional (7 blocos)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';
const SECTIONS = [
  'header.dsn-site',
  '.dsn-panel-header',
  'section.dsn-title',
  'section.dsn-filters',
  'section.dsn-kpis',
  'section.dsn-charts',
  'footer.dsn-footer',
];

const FORBIDDEN = ['nav.dsn-breadcrumb', '.dsn-breadcrumb'];

function luminance(cssColor) {
  if (!cssColor) return null;
  const m = cssColor.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
  if (!m) return null;
  const [r, g, b] = [m[1], m[2], m[3]].map((x) => Number(x) / 255);
  const lin = (c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

async function measure(page) {
  return page.evaluate(({ sels, forbiddenSels }) => {
    function lum(cssColor) {
      const m = cssColor.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
      if (!m) return null;
      const [r, g, b] = [m[1], m[2], m[3]].map((x) => Number(x) / 255);
      const lin = (c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
      return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    }
    const container = document.querySelector('.dsn-container');
    const dash = document.querySelector('.dsn-dashboard--institutional');
    const header = document.querySelector('.dsn-panel-header');
    const footer = document.querySelector('footer.dsn-footer');
    const present = sels.map((s) => ({
      sel: s,
      ok: !!document.querySelector(s),
    }));
    const forbidden = forbiddenSels.map((s) => ({
      sel: s,
      absent: !document.querySelector(s),
    }));
    const blocks = sels.map((s) => {
      const el = document.querySelector(s);
      if (!el) return { sel: s, missing: true };
      const cs = getComputedStyle(el);
      return {
        sel: s,
        bg: cs.backgroundColor,
        lum: lum(cs.backgroundColor),
        h: Math.round(el.getBoundingClientRect().height),
      };
    });
    const darkHits = [];
    document.querySelectorAll('.dsn-dashboard--institutional *').forEach((n) => {
      const cs = getComputedStyle(n);
      const bg = cs.backgroundColor || '';
      if (/rgba?\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0\s*\)/i.test(bg) || bg === 'transparent') {
        return;
      }
      const L = lum(bg);
      if (L !== null && L < 0.3) {
        const allowed =
          n.closest('.dsn-footer') ||
          n.classList.contains('dsn-footer') ||
          n.closest('.dsn-site') ||
          n.closest('.dsn-panel-header') ||
          n.classList.contains('dsn-panel-header') ||
          n.classList.contains('dsn-filters__submit') ||
          n.classList.contains('dsn-panel-header__link') ||
          n.classList.contains('dsn-site-nav__btn');
        if (!allowed) {
          darkHits.push({
            tag: n.tagName,
            cls: String(n.className).slice(0, 80),
            bg,
            L: Math.round(L * 1000) / 1000,
          });
        }
      }
    });
    const inlineStyles = Array.from(
      document.querySelectorAll('.dsn-dashboard--institutional [style]')
    ).map((n) => ({ tag: n.tagName, style: n.getAttribute('style') }));
    const title = document.querySelector('section.dsn-title');
    const csContainer = container ? getComputedStyle(container) : null;
    const csTitle = title ? getComputedStyle(title) : null;
    const headerBg = header ? getComputedStyle(header).backgroundColor : null;
    const footerBg = footer ? getComputedStyle(footer).backgroundColor : null;
    const cw = container ? container.getBoundingClientRect().width : 0;
    const vw = window.innerWidth;
    return {
      hasInstitutional: !!dash,
      theme: dash?.getAttribute('data-dsn-theme'),
      present,
      forbidden,
      blocks,
      darkHits: darkHits.slice(0, 20),
      inlineStyles,
      containerPaddingLeft: csContainer?.paddingLeft || null,
      containerPaddingRight: csContainer?.paddingRight || null,
      sectionPaddingLeft: csTitle?.paddingLeft || null,
      sectionPaddingRight: csTitle?.paddingRight || null,
      headerBg,
      footerBg,
      headerFooterSameBlue: headerBg && footerBg && headerBg === footerBg,
      containerWidth: Math.round(cw),
      viewportWidth: vw,
      containerPct: vw ? Math.round((cw / vw) * 1000) / 10 : null,
      bodyClass: document.body.className,
    };
  }, { sels: SECTIONS, forbiddenSels: FORBIDDEN });
}

async function capture(page, url, stem, viewport) {
  await page.setViewportSize(viewport);
  await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-dashboard--institutional', { timeout: 20000 });
  const png = path.join(OUT, `${stem}.png`);
  await page.screenshot({ path: png, fullPage: true });
  const chartCount = await page.locator('.dsn-charts__placeholder').count();
  const data = await measure(page);
  data.chartCount = chartCount;
  data.url = url;
  data.viewport = viewport;
  data.screenshot = path.relative(path.join(__dirname, '../..'), png).replace(/\\/g, '/');
  fs.writeFileSync(path.join(OUT, `${stem}.json`), JSON.stringify(data, null, 2));
  return data;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  const r1280 = await capture(
    page,
    `${BASE}/por-tema/`,
    'v03-esqueleto-por-tema-1280',
    { width: 1280, height: 720 }
  );
  const r375 = await capture(
    page,
    `${BASE}/por-tema/`,
    'v03-esqueleto-por-tema-375',
    { width: 375, height: 812 }
  );
  const rPlat = await capture(
    page,
    `${BASE}/por-plataforma/`,
    'v03-esqueleto-por-plataforma-1280',
    { width: 1280, height: 720 }
  );

  const padOk =
    parseFloat(r1280.sectionPaddingLeft) >= 24 &&
    parseFloat(r1280.sectionPaddingRight) >= 24;
  const breadcrumbGone = (r1280.forbidden || []).every((f) => f.absent);
  const summary = {
    test: 'TEST-V03',
    sectionsOk: r1280.present.every((p) => p.ok),
    breadcrumbGone,
    headerFooterSameBlue: !!r1280.headerFooterSameBlue,
    sectionPadding: {
      left: r1280.sectionPaddingLeft,
      right: r1280.sectionPaddingRight,
      ok: padOk,
    },
    darkHitsNonFooter: r1280.darkHits.length,
    inlineStyles: r1280.inlineStyles.length,
    containerPct1280: r1280.containerPct,
    containerPct375: r375.containerPct,
    tema: r1280,
    mobile: { containerPct: r375.containerPct, sectionsOk: r375.present.every((p) => p.ok) },
    plataforma: {
      sectionsOk: rPlat.present.every((p) => p.ok),
      containerPct: rPlat.containerPct,
    },
    chartCount: r1280.chartCount,
    chartsOk: r1280.chartCount >= 4 && r1280.chartCount <= 5,
    pass:
      r1280.present.every((p) => p.ok) &&
      breadcrumbGone &&
      !!r1280.headerFooterSameBlue &&
      padOk &&
      r1280.chartCount >= 4 &&
      r1280.chartCount <= 5 &&
      r1280.darkHits.length === 0 &&
      r1280.inlineStyles.length === 0 &&
      r1280.containerPct >= 79 &&
      r1280.containerPct <= 81 &&
      r375.containerPct >= 99,
  };
  fs.writeFileSync(path.join(OUT, 'v03-skeleton-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
