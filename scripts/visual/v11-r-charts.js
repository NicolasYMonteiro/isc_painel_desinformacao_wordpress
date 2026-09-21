/**
 * V11 — 3 gráficos R claros + Kibana (TEST-V11)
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

function parseRgb(s) {
  const m = String(s || '').match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
  if (!m) return null;
  return { r: +m[1], g: +m[2], b: +m[3] };
}

function isNearWhite(c, tol = 30) {
  return c && c.r >= 255 - tol && c.g >= 255 - tol && c.b >= 255 - tol;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewportSize({ width: 1400, height: 900 });

  await page.goto(`${SHINY}/dsn/`, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForSelector('#plot_platform img, #plot_platform.shiny-plot-output', {
    timeout: 60000,
  });
  await page.waitForTimeout(8000);

  const shinyMetrics = await page.evaluate(() => {
    const body = getComputedStyle(document.body).backgroundColor;
    const plots = ['plot_platform', 'plot_yearly', 'plot_theme'].map((id) => {
      const el = document.getElementById(id);
      const img = el?.querySelector('img');
      return {
        id,
        hasPlot: !!(el && (img || el.querySelector('canvas') || el.offsetHeight > 50)),
        imgSrc: img?.getAttribute('src')?.slice(0, 40) || null,
      };
    });
    const text = (document.body.innerText || '').replace(/\s+/g, ' ').slice(0, 400);
    return { body, plots, text, plotCount: plots.filter((p) => p.hasPlot).length };
  });

  await page.screenshot({
    path: path.join(OUT, 'v11-r-charts-1280.png'),
    fullPage: false,
  });

  // Kibana para o comparativo
  await page.setViewportSize({ width: 900, height: 700 });
  await page.goto(KIBANA_EMBED, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForTimeout(12000);
  await page.screenshot({
    path: path.join(OUT, 'v11-kibana-ref-900.png'),
    fullPage: false,
  });

  // Colagem HTML: 3 R + 1 Kibana
  const collage = `<!DOCTYPE html><html><head><meta charset="utf-8"/><style>
    body{margin:0;padding:16px;background:#fff;font-family:system-ui,sans-serif;color:#333}
    h1{font-size:18px;margin:0 0 12px;border-left:4px solid #1351B4;padding-left:10px}
    .grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
    figure{margin:0;border:1px solid #E6E6E6;border-radius:4px;overflow:hidden;background:#fff}
    figcaption{font-size:12px;font-weight:700;padding:8px 10px;background:#F8F8F8;border-bottom:1px solid #E6E6E6}
    img{display:block;width:100%;height:auto}
  </style></head><body>
    <h1>TEST-V11 — 3 gráficos R (ggplot2/theme_dsn) + Kibana</h1>
    <div class="grid">
      <figure><figcaption>R — três painéis (plataforma · série · tema)</figcaption>
        <img src="v11-r-charts-1280.png"/></figure>
      <figure><figcaption>Kibana — mosaico T1 (tema claro)</figcaption>
        <img src="v11-kibana-ref-900.png"/></figure>
    </div>
  </body></html>`;
  const collagePath = path.join(OUT, 'v11-collage.html');
  fs.writeFileSync(collagePath, collage);

  await page.setViewportSize({ width: 1400, height: 900 });
  await page.goto('file:///' + collagePath.replace(/\\/g, '/'), {
    waitUntil: 'networkidle',
    timeout: 30000,
  });
  await page.waitForTimeout(1000);
  await page.screenshot({
    path: path.join(OUT, 'v11-r-and-kibana-1280.png'),
    fullPage: true,
  });

  const bodyWhite = isNearWhite(parseRgb(shinyMetrics.body));
  const noGrayTheme =
    !/theme_gray|1e293b|0f172a/i.test(shinyMetrics.text) && bodyWhite;
  const hasLabs =
    /Menções|Plataforma|Tema|Mês|plataforma|tema/i.test(shinyMetrics.text);

  const summary = {
    test: 'TEST-V11',
    plotCount: shinyMetrics.plotCount,
    plotCountOk: shinyMetrics.plotCount >= 3,
    body: shinyMetrics.body,
    bodyWhite,
    noGrayTheme,
    hasLabs,
    plots: shinyMetrics.plots,
    textSample: shinyMetrics.text,
    pass:
      shinyMetrics.plotCount >= 3 && bodyWhite && noGrayTheme && hasLabs,
    artifacts: {
      rCharts: 'docs/08-visual/assets/v11-r-charts-1280.png',
      kibana: 'docs/08-visual/assets/v11-kibana-ref-900.png',
      collage: 'docs/08-visual/assets/v11-r-and-kibana-1280.png',
      theme: 'scripts/visual/theme_dsn.R',
    },
  };

  fs.writeFileSync(path.join(OUT, 'v11-r-charts-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  await browser.close();
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
