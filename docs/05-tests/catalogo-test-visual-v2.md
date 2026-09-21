# DSN-DASH — Catálogo TEST-V01 … TEST-V16 (visual v2)

| Campo | Valor |
|-------|-------|
| Origem | Prompt de refatoração visual institucional |
| Backlog | [`docs/04-tasks/backlog-visual-v2.md`](../04-tasks/backlog-visual-v2.md) |
| Plano | [`docs/08-visual/03-plano-refatoracao-visual.md`](../08-visual/03-plano-refatoracao-visual.md) |

Cada TEST é o critério de aceite do gate da TASK correspondente. Evidência em `docs/08-visual/assets/vNN-*`.

| TEST | TASK | Critério de aceite | Evidência esperada |
|------|------|--------------------|--------------------|
| TEST-V01 | V01 | 5 causas raiz + artefatos auditoria | `00-auditoria-referencia.md`, `02-diff-*`, `v01-*` |
| TEST-V02 | V02 | `--dsn-theme: light`; container 80%@≥1024 / 100%@&lt;1024 | `design-tokens.css`, `v02-tokens-verify.json` |
| TEST-V03 | V03 | DOM com 7 seções na ordem; zero CSS escuro/inline no esqueleto | `page-dashboard.php`, `dashboard.css`, `v03-*` |
| TEST-V04 | V04 | Header 64–72px `#1351B4`; breadcrumb `#F8F8F8` / texto soft | screenshot lado a lado PCDaS |
| TEST-V05 | V05 | H1 32px / sub 16px; filtros linha; labels amigáveis | screenshot + checklist labels |
| TEST-V06 | V06 | KPI cards claros; ≥3 col desktop | screenshots 1280/1920/375 |
| TEST-V07 | V07 | `.dsn-chart-card` + barra azul; **4–5** gráficos/bloco | screenshot placeholders |
| TEST-V08 | V08 | Setas 40px círculo primary; Swiper ok | screenshot + navegação |
| TEST-V09 | V09 | Footer `--dsn-primary-dark`; texto claro | screenshot footer |
| TEST-V10 | V10 | Iframe Kibana fundo `#FFFFFF` | **pass** — `v10-kibana-theme-verify.json` + `kibana-theme.md` |
| TEST-V11 | V11 | 3 gráficos R com labs + valores; sem theme_gray | **pass** — `v11-r-charts-verify.json` |
| TEST-V12 | V12 | ES ≈ R para leigo (teste cego) | **pass técnico** (`07-teste-cego-es-r.md` + collage; humano a facilitar) |
| TEST-V13 | V13 | ≥3 KPI + barra + linha por slide; 100vh sem scroll 1280/1920 | **pass** (`v13-mosaic-verify.json` + 3 slides) |
| TEST-V14 | V14 | 80%/100% + max-width 1600; zero scroll-x | multi-viewport |
| TEST-V15 | V15 | Varredura L&lt;30% (exceto footer); glossário | `05-glossario-amigavel.md` |
| TEST-V16 | V16 | axe sem críticos; checklist 5 pontos ✅ | `04-relatorio-final.md` |

## Como rodar (mínimo)

1. Stack Docker WP em `http://localhost:8080`
2. Captura Playwright/Chrome nas páginas `/por-tema/` e `/por-plataforma/`
3. Anexar PNG + JSON de medidas em `docs/08-visual/assets/`
4. Atualizar status da TASK no backlog e `docs/rastreabilidade.csv`
