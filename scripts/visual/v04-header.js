/**
 * V04 — Chrome institucional do SITE + header do PAINEL
 * Feedback: a barra azul é do painel; a página precisa de header geral rico (estilo PCDaS).
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';
const REF_PNG = path.join(OUT, 'v01-referencia-pcdas-viewport-1920x1080.png');

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-site', { timeout: 20000 });
  await page.waitForSelector('.dsn-panel-header', { timeout: 10000 });

  const metrics = await page.evaluate(() => {
    const site = document.querySelector('.dsn-site');
    const panel = document.querySelector('.dsn-panel-header');
    const layers = {
      gov: !!document.querySelector('.dsn-site-gov'),
      org: !!document.querySelector('.dsn-site-org'),
      strip: !!document.querySelector('.dsn-site-strip'),
      brand: !!document.querySelector('.dsn-site-brand'),
      nav: !!document.querySelector('.dsn-site-nav'),
    };
    const siteH = site ? Math.round(site.getBoundingClientRect().height) : 0;
    const panelH = panel ? Math.round(panel.getBoundingClientRect().height) : 0;
    const panelBg = panel ? getComputedStyle(panel).backgroundColor : null;
    const brandTitle = document.querySelector('.dsn-site-brand__title')?.textContent?.trim();
    const navCount = document.querySelectorAll('.dsn-site-nav__link').length;
    const panelLinks = Array.from(document.querySelectorAll('.dsn-panel-header__link')).map((a) =>
      a.textContent.trim()
    );
    return {
      layers,
      siteH,
      panelH,
      panelBg,
      brandTitle,
      navCount,
      panelLinks,
      breadcrumbAbsent: !document.querySelector('.dsn-breadcrumb'),
      dualHeader: !!site && !!panel,
    };
  });

  const siteCrop = path.join(OUT, 'v04-site-header-dsn-1280.png');
  await page.locator('.dsn-site').screenshot({ path: siteCrop });

  const panelCrop = path.join(OUT, 'v04-panel-header-dsn-1280.png');
  await page.locator('.dsn-panel-header').screenshot({ path: panelCrop });

  const contextPath = path.join(OUT, 'v04-header-contexto-1280.png');
  await page.screenshot({ path: contextPath, fullPage: false });

  const fullPath = path.join(OUT, 'v04-pagina-topo-1280.png');
  await page.screenshot({ path: fullPath, fullPage: true });

  const sidePath = path.join(OUT, 'v04-header-lado-a-lado.png');
  let sideOk = false;
  if (fs.existsSync(REF_PNG)) {
    const compose = await browser.newPage();
    const refB64 = fs.readFileSync(REF_PNG).toString('base64');
    const siteB64 = fs.readFileSync(siteCrop).toString('base64');
    await compose.setViewportSize({ width: 1400, height: 720 });
    await compose.setContent(`<!doctype html><html><body style="margin:0;font-family:system-ui;background:#f8f8f8">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px">
        <figure style="margin:0;background:#fff;border:1px solid #e6e6e6;padding:8px">
          <figcaption style="font-size:13px;color:#555;margin-bottom:8px">Referência PCDaS — chrome institucional</figcaption>
          <div style="overflow:hidden;height:560px;background:#fff">
            <img src="data:image/png;base64,${refB64}" style="width:100%;display:block" alt="PCDaS"/>
          </div>
        </figure>
        <figure style="margin:0;background:#fff;border:1px solid #e6e6e6;padding:8px">
          <figcaption style="font-size:13px;color:#555;margin-bottom:8px">DSN — header do SITE (geral) + painel abaixo</figcaption>
          <div style="overflow:auto;height:560px;background:#f8f8f8">
            <img src="data:image/png;base64,${siteB64}" style="width:100%;display:block" alt="DSN site header"/>
          </div>
        </figure>
      </div>
    </body></html>`);
    await compose.screenshot({ path: sidePath, fullPage: true });
    await compose.close();
    sideOk = true;
  }

  const layersOk = Object.values(metrics.layers).every(Boolean);
  const summary = {
    test: 'TEST-V04',
    dualHeader: metrics.dualHeader,
    layers: metrics.layers,
    layersOk,
    siteHeight: metrics.siteH,
    siteRichEnough: metrics.siteH >= 220 && metrics.navCount >= 5,
    panelHeight: metrics.panelH,
    panelBg: metrics.panelBg,
    brandTitle: metrics.brandTitle,
    panelLinks: metrics.panelLinks,
    breadcrumbAbsent: metrics.breadcrumbAbsent,
    artifacts: {
      site: 'docs/08-visual/assets/v04-site-header-dsn-1280.png',
      panel: 'docs/08-visual/assets/v04-panel-header-dsn-1280.png',
      context: 'docs/08-visual/assets/v04-header-contexto-1280.png',
      full: 'docs/08-visual/assets/v04-pagina-topo-1280.png',
      sideBySide: sideOk ? 'docs/08-visual/assets/v04-header-lado-a-lado.png' : null,
    },
    pass:
      metrics.dualHeader &&
      layersOk &&
      metrics.siteH >= 220 &&
      metrics.navCount >= 5 &&
      metrics.panelH >= 48 &&
      metrics.panelH <= 72 &&
      metrics.breadcrumbAbsent &&
      sideOk,
  };

  fs.writeFileSync(path.join(OUT, 'v04-header-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
