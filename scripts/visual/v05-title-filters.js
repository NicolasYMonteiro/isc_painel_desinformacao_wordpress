/**
 * V05 — Título + subtítulo + filtros (labels amigáveis)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';
const REF_PNG = path.join(OUT, 'v01-referencia-pcdas-viewport-1920x1080.png');
const FRIENDLY = ['Tema', 'Plataforma', 'Ano', 'Estado'];
const JARGON = [/doc_count/i, /YoY/i, /latency/i, /reach_estimate/i];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-title__heading', { timeout: 20000 });

  const metrics = await page.evaluate((friendly) => {
    const h1 = document.querySelector('.dsn-title__heading');
    const sub = document.querySelector('.dsn-title__sub');
    const labels = Array.from(document.querySelectorAll('.dsn-filters__label-text')).map((n) =>
      n.textContent.trim()
    );
    const select = document.querySelector('.dsn-filters__select');
    const btn = document.querySelector('.dsn-filters__submit');
    const csH1 = h1 ? getComputedStyle(h1) : null;
    const csSub = sub ? getComputedStyle(sub) : null;
    const csSelect = select ? getComputedStyle(select) : null;
    const csBtn = btn ? getComputedStyle(btn) : null;
    const visibleText = [
      h1?.textContent || '',
      sub?.textContent || '',
      ...labels,
      ...Array.from(document.querySelectorAll('.dsn-filters option')).map((o) => o.textContent),
    ].join(' | ');
    return {
      h1Text: h1?.textContent?.trim() || '',
      h1Size: csH1?.fontSize || null,
      h1Weight: csH1?.fontWeight || null,
      h1Color: csH1?.color || null,
      subSize: csSub?.fontSize || null,
      subColor: csSub?.color || null,
      labels,
      hasAllFriendly: friendly.every((l) => labels.includes(l)),
      selectH: select ? Math.round(select.getBoundingClientRect().height) : 0,
      selectBorder: csSelect?.borderTopColor || null,
      selectRadius: csSelect?.borderRadius || null,
      btnH: btn ? Math.round(btn.getBoundingClientRect().height) : 0,
      btnBg: csBtn?.backgroundColor || null,
      visibleText,
    };
  }, FRIENDLY);

  const block = page.locator('.dsn-title, .dsn-filters');
  const cropPath = path.join(OUT, 'v05-titulo-filtros-1280.png');
  // screenshot both sections via bounding box union
  const titleBox = await page.locator('.dsn-title').boundingBox();
  const filtersBox = await page.locator('.dsn-filters').boundingBox();
  if (titleBox && filtersBox) {
    const x = Math.min(titleBox.x, filtersBox.x);
    const y = Math.min(titleBox.y, filtersBox.y);
    const w = Math.max(titleBox.x + titleBox.width, filtersBox.x + filtersBox.width) - x;
    const h = Math.max(titleBox.y + titleBox.height, filtersBox.y + filtersBox.height) - y;
    await page.screenshot({
      path: cropPath,
      clip: { x, y, width: w, height: h },
    });
  }

  const contextPath = path.join(OUT, 'v05-titulo-filtros-contexto-1280.png');
  await page.screenshot({ path: contextPath, fullPage: false });

  const sidePath = path.join(OUT, 'v05-titulo-filtros-lado-a-lado.png');
  let sideOk = false;
  if (fs.existsSync(REF_PNG) && fs.existsSync(cropPath)) {
    const compose = await browser.newPage();
    const refB64 = fs.readFileSync(REF_PNG).toString('base64');
    const dsnB64 = fs.readFileSync(cropPath).toString('base64');
    await compose.setViewportSize({ width: 1400, height: 640 });
    await compose.setContent(`<!doctype html><html><body style="margin:0;font-family:system-ui;background:#f8f8f8">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px">
        <figure style="margin:0;background:#fff;border:1px solid #e6e6e6;padding:8px">
          <figcaption style="font-size:13px;color:#555;margin-bottom:8px">Referência PCDaS — título / ações</figcaption>
          <div style="overflow:hidden;height:480px">
            <img src="data:image/png;base64,${refB64}" style="width:100%;margin-top:-220px;display:block" alt="PCDaS"/>
          </div>
        </figure>
        <figure style="margin:0;background:#fff;border:1px solid #e6e6e6;padding:8px">
          <figcaption style="font-size:13px;color:#555;margin-bottom:8px">DSN V05 — título + filtros</figcaption>
          <div style="overflow:auto;height:480px;background:#fff;padding:12px">
            <img src="data:image/png;base64,${dsnB64}" style="width:100%;display:block" alt="DSN"/>
          </div>
        </figure>
      </div>
    </body></html>`);
    await compose.screenshot({ path: sidePath, fullPage: true });
    await compose.close();
    sideOk = true;
  }

  const jargonHits = JARGON.filter((re) => re.test(metrics.visibleText)).map((re) => re.source);
  const h1Ok = metrics.h1Size === '32px' && Number(metrics.h1Weight) >= 700;
  const subOk = metrics.subSize === '16px';
  const selectOk = metrics.selectH === 40 && metrics.selectRadius === '4px';
  const btnOk = metrics.btnH === 40;

  const summary = {
    test: 'TEST-V05',
    h1: { text: metrics.h1Text, size: metrics.h1Size, weight: metrics.h1Weight, color: metrics.h1Color, ok: h1Ok },
    sub: { size: metrics.subSize, color: metrics.subColor, ok: subOk },
    labels: metrics.labels,
    labelsOk: metrics.hasAllFriendly,
    select: { h: metrics.selectH, border: metrics.selectBorder, radius: metrics.selectRadius, ok: selectOk },
    button: { h: metrics.btnH, bg: metrics.btnBg, ok: btnOk },
    jargonHits,
    artifacts: {
      crop: 'docs/08-visual/assets/v05-titulo-filtros-1280.png',
      context: 'docs/08-visual/assets/v05-titulo-filtros-contexto-1280.png',
      sideBySide: sideOk ? 'docs/08-visual/assets/v05-titulo-filtros-lado-a-lado.png' : null,
    },
    pass: h1Ok && subOk && metrics.hasAllFriendly && selectOk && btnOk && jargonHits.length === 0 && sideOk,
  };

  fs.writeFileSync(path.join(OUT, 'v05-titulo-filtros-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
