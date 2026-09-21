/**
 * V04 — Header institucional: medidas + screenshot + lado a lado vs PCDaS
 * (breadcrumb cancelado — feedback V03)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';
const REF_PNG = path.join(OUT, 'v01-referencia-pcdas-viewport-1920x1080.png');

function parseRgb(css) {
  const m = (css || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
  if (!m) return null;
  return [Number(m[1]), Number(m[2]), Number(m[3])];
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-header', { timeout: 20000 });

  const metrics = await page.evaluate(() => {
    const header = document.querySelector('.dsn-header');
    const brand = document.querySelector('.dsn-header__brand');
    const logo = document.querySelector('.dsn-header__logo-svg');
    const nav = document.querySelector('.dsn-header__nav');
    const cs = getComputedStyle(header);
    const rect = header.getBoundingClientRect();
    return {
      height: Math.round(rect.height),
      bg: cs.backgroundColor,
      hasLogo: !!logo,
      hasBrand: !!brand,
      hasNav: !!nav,
      brandText: (brand?.innerText || '').replace(/\s+/g, ' ').trim(),
      navLinks: Array.from(document.querySelectorAll('.dsn-header__link')).map((a) => ({
        text: a.textContent.trim(),
        active: a.classList.contains('is-active') || a.getAttribute('aria-current') === 'page',
      })),
      breadcrumbAbsent: !document.querySelector('.dsn-breadcrumb'),
      primaryTarget: 'rgb(19, 81, 180)', // #1351B4
    };
  });

  const headerPath = path.join(OUT, 'v04-header-dsn-1280.png');
  await page.locator('.dsn-header').screenshot({ path: headerPath });

  const fullPath = path.join(OUT, 'v04-header-contexto-1280.png');
  await page.screenshot({ path: fullPath, fullPage: false });

  // Lado a lado: crop topo PCDaS + header DSN
  const sidePath = path.join(OUT, 'v04-header-lado-a-lado.png');
  const dsnBuf = fs.readFileSync(headerPath);

  let sideOk = false;
  if (fs.existsSync(REF_PNG)) {
    // Compose via Playwright canvas in a blank page
    const compose = await browser.newPage();
    const refB64 = fs.readFileSync(REF_PNG).toString('base64');
    const dsnB64 = dsnBuf.toString('base64');
    await compose.setViewportSize({ width: 1280, height: 420 });
    await compose.setContent(`<!doctype html><html><body style="margin:0;font-family:system-ui;background:#f8f8f8">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px">
        <figure style="margin:0;background:#fff;border:1px solid #e6e6e6;padding:8px">
          <figcaption style="font-size:13px;color:#555;margin-bottom:8px">Referência PCDaS (topo)</figcaption>
          <div style="overflow:hidden;height:280px;background:#fff">
            <img src="data:image/png;base64,${refB64}" style="width:100%;display:block" alt="PCDaS"/>
          </div>
        </figure>
        <figure style="margin:0;background:#fff;border:1px solid #e6e6e6;padding:8px">
          <figcaption style="font-size:13px;color:#555;margin-bottom:8px">DSN-DASH header V04</figcaption>
          <div style="overflow:hidden;height:280px;display:flex;align-items:flex-start;background:#f8f8f8;padding-top:24px">
            <img src="data:image/png;base64,${dsnB64}" style="width:100%;display:block" alt="DSN header"/>
          </div>
        </figure>
      </div>
    </body></html>`);
    await compose.screenshot({ path: sidePath, fullPage: true });
    await compose.close();
    sideOk = true;
  }

  const rgb = parseRgb(metrics.bg);
  const isPrimary =
    rgb && Math.abs(rgb[0] - 19) <= 2 && Math.abs(rgb[1] - 81) <= 2 && Math.abs(rgb[2] - 180) <= 2;
  const heightOk = metrics.height >= 64 && metrics.height <= 72;

  const summary = {
    test: 'TEST-V04',
    height: metrics.height,
    heightOk,
    bg: metrics.bg,
    isPrimary,
    hasLogo: metrics.hasLogo,
    hasBrand: metrics.hasBrand,
    hasNav: metrics.hasNav,
    brandText: metrics.brandText,
    navLinks: metrics.navLinks,
    breadcrumbAbsent: metrics.breadcrumbAbsent,
    artifacts: {
      header: 'docs/08-visual/assets/v04-header-dsn-1280.png',
      context: 'docs/08-visual/assets/v04-header-contexto-1280.png',
      sideBySide: sideOk ? 'docs/08-visual/assets/v04-header-lado-a-lado.png' : null,
    },
    pass:
      heightOk &&
      isPrimary &&
      metrics.hasLogo &&
      metrics.hasBrand &&
      metrics.hasNav &&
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
