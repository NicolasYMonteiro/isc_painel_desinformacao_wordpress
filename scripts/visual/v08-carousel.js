/**
 * V08 — Carrossel institucional: setas 40px + paginação + navegação
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '../../docs/08-visual/assets');
const BASE = process.env.DSN_WP_URL || 'http://localhost:8080';

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    recordVideo: { dir: OUT, size: { width: 1280, height: 720 } },
    viewport: { width: 1280, height: 720 },
  });
  const page = await context.newPage();
  await page.goto(`${BASE}/por-tema/`, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForSelector('.dsn-swiper--institutional', { timeout: 20000 });
  await page.waitForFunction(() => {
    const root = document.querySelector('.dsn-dashboard--institutional');
    return !!(root && root.swiper) || !!document.querySelector('.dsn-swiper--institutional.swiper-initialized');
  }, { timeout: 15000 }).catch(() => null);

  // Swiper may not attach to root — wait for initialized class
  await page.waitForSelector('.dsn-swiper--institutional.swiper-initialized', { timeout: 15000 });

  const metricsBefore = await page.evaluate(() => {
    const prev = document.querySelector('.dsn-carousel-btn.swiper-button-prev');
    const next = document.querySelector('.dsn-carousel-btn.swiper-button-next');
    const bullets = document.querySelectorAll('.dsn-carousel-pagination .swiper-pagination-bullet');
    const csPrev = prev ? getComputedStyle(prev) : null;
    const title = document.querySelector('.swiper-slide-active .dsn-title__heading')?.textContent?.trim();
    return {
      slideCount: document.querySelectorAll('.dsn-slide--institutional').length,
      title,
      prev: prev
        ? {
            w: Math.round(prev.getBoundingClientRect().width),
            h: Math.round(prev.getBoundingClientRect().height),
            bg: csPrev.backgroundColor,
            border: csPrev.borderTopColor,
            radius: csPrev.borderRadius,
          }
        : null,
      bulletCount: bullets.length,
      status: document.querySelector('.dsn-carousel-status')?.textContent?.replace(/\s+/g, ' ').trim(),
    };
  });

  await page.locator('.dsn-swiper--institutional').screenshot({
    path: path.join(OUT, 'v08-carousel-slide1-1280.png'),
  });

  await page.locator('.swiper-button-next.dsn-carousel-btn').click();
  await page.waitForTimeout(500);

  const metricsAfter = await page.evaluate(() => ({
    title: document.querySelector('.swiper-slide-active .dsn-title__heading')?.textContent?.trim(),
    status: document.querySelector('.dsn-carousel-status')?.textContent?.replace(/\s+/g, ' ').trim(),
    activeBullet: !!document.querySelector(
      '.dsn-carousel-pagination .swiper-pagination-bullet-active'
    ),
  }));

  await page.locator('.dsn-swiper--institutional').screenshot({
    path: path.join(OUT, 'v08-carousel-slide2-1280.png'),
  });

  await page.locator('.swiper-button-next.dsn-carousel-btn').hover();
  await page.waitForTimeout(200);
  const hover = await page.evaluate(() => {
    const next = document.querySelector('.swiper-button-next.dsn-carousel-btn');
    const cs = next ? getComputedStyle(next) : null;
    return { bg: cs?.backgroundColor || null, color: cs?.color || null };
  });

  await page.screenshot({
    path: path.join(OUT, 'v08-carousel-contexto-1280.png'),
    fullPage: false,
  });

  await page.close();
  await context.close();
  await browser.close();

  // Rename recorded video to stable name
  const videos = fs.readdirSync(OUT).filter((f) => f.endsWith('.webm'));
  let videoPath = null;
  if (videos.length) {
    // pick newest
    videos.sort((a, b) => fs.statSync(path.join(OUT, b)).mtimeMs - fs.statSync(path.join(OUT, a)).mtimeMs);
    const src = path.join(OUT, videos[0]);
    const dest = path.join(OUT, 'v08-carousel-nav.webm');
    if (fs.existsSync(dest)) fs.unlinkSync(dest);
    fs.renameSync(src, dest);
    videoPath = 'docs/08-visual/assets/v08-carousel-nav.webm';
  }

  const btnOk =
    metricsBefore.prev &&
    metricsBefore.prev.w === 40 &&
    metricsBefore.prev.h === 40 &&
    metricsBefore.prev.bg === 'rgb(255, 255, 255)' &&
    metricsBefore.prev.border === 'rgb(19, 81, 180)';

  const summary = {
    test: 'TEST-V08',
    slideCount: metricsBefore.slideCount,
    titleSlide1: metricsBefore.title,
    titleSlide2: metricsAfter.title,
    navigated: metricsBefore.title !== metricsAfter.title,
    status1: metricsBefore.status,
    status2: metricsAfter.status,
    bulletCount: metricsBefore.bulletCount,
    button: metricsBefore.prev,
    buttonOk: btnOk,
    hover,
    video: videoPath,
    artifacts: {
      slide1: 'docs/08-visual/assets/v08-carousel-slide1-1280.png',
      slide2: 'docs/08-visual/assets/v08-carousel-slide2-1280.png',
      context: 'docs/08-visual/assets/v08-carousel-contexto-1280.png',
      video: videoPath,
    },
    pass:
      metricsBefore.slideCount >= 3 &&
      btnOk &&
      metricsBefore.bulletCount >= 3 &&
      metricsBefore.title !== metricsAfter.title &&
      !!videoPath,
  };

  fs.writeFileSync(path.join(OUT, 'v08-carousel-verify.json'), JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  process.exit(summary.pass ? 0 : 1);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
