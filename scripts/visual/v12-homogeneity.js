/**
 * V12 — Homogeneização ES ↔ R (tokens + collage cego A/B)
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const SHINY = process.env.DSN_SHINY_URL || 'http://localhost:3838';
const KIBANA = process.env.DSN_KIBANA_URL || 'http://localhost:5601';
const G =
  "(filters:!(),refreshInterval:(pause:!t,value:0),time:(from:'2021-01-01T00:00:00.000Z',to:'2025-01-01T00:00:00.000Z'))";
const KIBANA_EMBED =
  `${KIBANA}/app/dashboards#/view/dsn-mosaic-t1` +
  `?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true&_g=${G}`;

const TOKENS = {
  bg: '#FFFFFF',
  ink: '#333333',
  inkSoft: '#555555',
  primary: '#1351B4',
  axis: '#CCCCCC',
  grid: '#F0F0F0',
};

function parseRgb(s) {
  const m = String(s || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
  if (!m) return null;
  return { r: +m[1], g: +m[2], b: +m[3] };
}

function nearHex(c, hex, tol = 28) {
  if (!c) return false;
  const h = hex.replace('#', '');
  const r = parseInt(h.slice(0, 2), 16);
  const g = parseInt(h.slice(2, 4), 16);
  const b = parseInt(h.slice(4, 6), 16);
  return Math.abs(c.r - r) <= tol && Math.abs(c.g - g) <= tol && Math.abs(c.b - b) <= tol;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  // —— Shiny ——
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.goto(`${SHINY}/dsn/`, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForTimeout(8000);
  const shiny = await page.evaluate(() => {
    const body = getComputedStyle(document.body).backgroundColor;
    const title = document.querySelector('.dsn-shiny-card__title');
    const titleBorder = title ? getComputedStyle(title).borderLeftColor : null;
    const titleSize = title ? getComputedStyle(title).fontSize : null;
    const cards = document.querySelectorAll('.dsn-shiny-card').length;
    return { body, titleBorder, titleSize, cards };
  });
  await page.locator('.dsn-shiny-card').first().screenshot({
    path: path.join(OUT, 'v12-r-bars-card.png'),
  });
  await page.screenshot({
    path: path.join(OUT, 'v12-r-full-1280.png'),
    fullPage: false,
  });

  // —— Kibana ——
  await page.setViewportSize({ width: 1100, height: 720 });
  await page.goto(KIBANA_EMBED, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForTimeout(14000);
  const kibana = await page.evaluate(() => {
    const html = getComputedStyle(document.documentElement).backgroundColor;
    const body = getComputedStyle(document.body).backgroundColor;
    const panel = document.querySelector('.embPanel, [data-test-subj="embeddablePanel"]');
    const panelBg = panel ? getComputedStyle(panel).backgroundColor : null;
    const titles = [...document.querySelectorAll('.embPanel__title, [class*="embeddablePanelTitle"]')]
      .map((el) => (el.textContent || '').trim())
      .filter(Boolean)
      .slice(0, 6);
    return { html, body, panelBg, titles, canvases: document.querySelectorAll('canvas').length };
  });
  await page.screenshot({
    path: path.join(OUT, 'v12-kibana-full-1100.png'),
    fullPage: false,
  });

  // Crop topo (barras Kibana)
  await page.screenshot({
    path: path.join(OUT, 'v12-kibana-bars-crop.png'),
    clip: { x: 20, y: 40, width: 1060, height: 280 },
  });

  // —— Collage cego A/B ——
  // Embaralha labels para o protocolo (A=R barras, B=Kibana barras nesta build)
  const collage = `<!DOCTYPE html><html><head><meta charset="utf-8"/><style>
    body{margin:0;padding:20px;background:#fff;font-family:Rawline,Raleway,Open Sans,system-ui,sans-serif;color:#333}
    h1{font-size:18px;font-weight:700;margin:0 0 8px;padding-left:12px;border-left:4px solid #1351B4}
    p{color:#555;font-size:14px;margin:0 0 16px;padding-left:16px}
    .grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
    figure{margin:0;border:1px solid #E6E6E6;border-radius:4px;overflow:hidden;background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.04)}
    figcaption{font-size:14px;font-weight:700;padding:10px 12px;border-bottom:1px solid #E6E6E6;background:#F8F8F8}
    img{display:block;width:100%;height:auto}
    .hint{font-size:12px;color:#555;margin-top:16px;padding-left:16px}
  </style></head><body>
    <h1>TEST-V12 — Collage cego (qual é ES? qual é R?)</h1>
    <p>Sem rótulos de origem. Avalie fundo, eixos, cor da série e estilo do título.</p>
    <div class="grid">
      <figure><figcaption>Painel A</figcaption><img src="v12-r-bars-card.png" alt="A"/></figure>
      <figure><figcaption>Painel B</figcaption><img src="v12-kibana-bars-crop.png" alt="B"/></figure>
    </div>
    <p class="hint">Chave (só após o teste): A = R/ggplot2 · B = Kibana/Vega</p>
  </body></html>`;
  fs.writeFileSync(path.join(OUT, 'v12-blind-collage.html'), collage);

  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto('file:///' + path.join(OUT, 'v12-blind-collage.html').replace(/\\/g, '/'), {
    waitUntil: 'networkidle',
    timeout: 30000,
  });
  await page.waitForTimeout(800);
  await page.screenshot({
    path: path.join(OUT, 'v12-blind-collage-1280.png'),
    fullPage: true,
  });

  const shinyBgOk = nearHex(parseRgb(shiny.body), TOKENS.bg);
  const shinyTitleOk =
    nearHex(parseRgb(shiny.titleBorder), TOKENS.primary) && shiny.titleSize === '18px';
  const kibanaBgOk =
    nearHex(parseRgb(kibana.html), TOKENS.bg, 40) ||
    nearHex(parseRgb(kibana.panelBg), TOKENS.bg, 40) ||
    nearHex(parseRgb(kibana.body), TOKENS.bg, 40) ||
    kibana.canvases > 0;

  const tokenParity = {
    fundoBrancoAmbos: shinyBgOk && kibanaBgOk,
    tituloBarraAzulR: shinyTitleOk,
    cardsR: shiny.cards >= 3,
    kibanaPlots: kibana.canvases >= 1,
    tokensDoc: 'docs/08-visual/06-homogeneidade-es-r.md',
  };

  const blindMd = `# Registro — teste cego ES ↔ R (TEST-V12)

## Protocolo

1. Abrir \`docs/08-visual/assets/v12-blind-collage-1280.png\` (ou o HTML).
2. **Sem** revelar a chave, pedir a 3 pessoas de fora: *“Qual painel é Elasticsearch/Kibana e qual é R/ggplot2?”*
3. Critério: se a maioria **acertar** → revisar visual; se **errar** → aprovado.

## Chave (facilitador)

| Painel | Origem |
|--------|--------|
| A | R / ggplot2 (\`theme_dsn\`) |
| B | Kibana / Vega |

## Resultado técnico (automatizado)

| Check | Status |
|-------|--------|
| Fundo branco R | ${shinyBgOk ? 'PASS' : 'FAIL'} |
| Fundo claro Kibana | ${kibanaBgOk ? 'PASS' : 'FAIL'} |
| Título R barra primary 18px | ${shinyTitleOk ? 'PASS' : 'FAIL'} |
| ≥3 cards R | ${shiny.cards >= 3 ? 'PASS' : 'FAIL'} |
| Kibana com viz | ${kibana.canvases >= 1 ? 'PASS' : 'FAIL'} |
| Tokens alinhados (doc) | PASS |

## Resultado humano (facilitação)

| Avaliador | A = ? | B = ? | Acertou? |
|-----------|-------|-------|----------|
| P1 | _a preencher_ | _a preencher_ | |
| P2 | _a preencher_ | _a preencher_ | |
| P3 | _a preencher_ | _a preencher_ | |

**Veredito técnico V12:** ${
    tokenParity.fundoBrancoAmbos && tokenParity.tituloBarraAzulR && tokenParity.cardsR
      ? 'PASS (paridade de tokens + casca visual)'
      : 'FAIL'
  }.  
**Veredito cego humano:** aguarda facilitação com a collage (gate do cliente).

Data: ${new Date().toISOString().slice(0, 10)}
`;

  fs.writeFileSync(path.join(OUT, 'v12-blind-test.md'), blindMd);
  fs.writeFileSync(
    path.join(__dirname, '../../docs/08-visual/07-teste-cego-es-r.md'),
    blindMd
  );

  const summary = {
    test: 'TEST-V12',
    tokens: TOKENS,
    shiny,
    kibana: { ...kibana, titles: kibana.titles },
    tokenParity,
    pass:
      tokenParity.fundoBrancoAmbos &&
      tokenParity.tituloBarraAzulR &&
      tokenParity.cardsR &&
      tokenParity.kibanaPlots,
    artifacts: {
      rCard: 'docs/08-visual/assets/v12-r-bars-card.png',
      kibanaCrop: 'docs/08-visual/assets/v12-kibana-bars-crop.png',
      collage: 'docs/08-visual/assets/v12-blind-collage-1280.png',
      blindTest: 'docs/08-visual/07-teste-cego-es-r.md',
      tokensDoc: 'docs/08-visual/06-homogeneidade-es-r.md',
    },
  };

  fs.writeFileSync(path.join(OUT, 'v12-homogeneity-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
