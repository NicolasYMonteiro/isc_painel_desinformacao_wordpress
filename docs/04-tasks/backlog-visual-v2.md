# DSN-DASH — Backlog visual v2 (TASK-V01 … TASK-V16)

| Campo | Valor |
|-------|-------|
| Prompt | [`docs/prompts/Refatoração Visual Fiel ao Layout Institucional.md`](../prompts/Refatoração%20Visual%20Fiel%20ao%20Layout%20Institucional.md) |
| Plano | [`docs/08-visual/03-plano-refatoracao-visual.md`](../08-visual/03-plano-refatoracao-visual.md) |
| Branch | `feature/visual-refactor-v2` |
| DoD padrão | (1) código/templates/CSS, (2) screenshot `docs/08-visual/assets/vNN-*`, (3) commit `[TASK-Vnn]`, (4) gate aprovado |

---

## Catálogo

### TASK-V01 — Auditoria referência + diagnóstico
- **Status:** Done
- **Depends-on:** —
- **DoD:** screenshots PCDaS + atual; `00-auditoria-referencia.md`; `02-diff-atual-vs-referencia.md`
- **TEST-V01:** artefatos V01 presentes; 5 causas raiz documentadas

### TASK-V02 — Design tokens claros + container 80/100
- **Status:** Done
- **Depends-on:** V01
- **DoD:** `design-tokens.css` (`--dsn-theme: light`); `.dsn-container`; `01-design-tokens.md`
- **TEST-V02:** verify JSON 80%@1280 / 100%@375

### TASK-V03 — Esqueleto layout vertical em blocos
- **Status:** Done
- **Depends-on:** V02
- **DoD:** `templates/page-dashboard.php` com header → breadcrumb → title → filters → kpis → charts → footer dentro de `.dsn-container`; `dashboard.css` só faixas tokenizadas; zero CSS escuro / zero inline; screenshot esqueleto
- **TEST-V03:** DOM com as 7 seções; container 80%@1280 / 100%@375; darkHits só header/footer/botão primary

### TASK-V04 — Header institucional do SITE + header do PAINEL
- **Status:** Done (revisão pós-feedback)
- **Depends-on:** V03
- **DoD:**
  - **Site (geral):** camadas gov + org + faixa + brand hero + nav (inspirado PCDaS), full-bleed
  - **Painel:** barra `.dsn-panel-header` primary com eixos Por Tema / Por Plataforma (dentro do container 80%)
  - Sem breadcrumb; screenshot lado a lado
- **TEST-V04:** dual header; ≥5 links site; painel 48–72px — **pass** (`v04-header-verify.json`)
- **Nota:** feedback gate — a barra azul simples NÃO é o header do projeto; é só o chrome do painel.

### TASK-V05 — Título + subtítulo + filtros
- **Status:** Done
- **Depends-on:** V03
- **DoD:** H1 32px/#333; sub 16px/#555; filtros linha (Tema/Plataforma/Ano/Estado); select 40px borda #CCC radius 4px; botão primary sólido
- **TEST-V05:** **pass** (`v05-titulo-filtros-verify.json`)

### TASK-V06 — Cards KPI claros
- **Status:** Done
- **Depends-on:** V03
- **DoD:** cards brancos, borda border, valor primary 40px, Δ success/danger; grid ≥3 col desktop; labels amigáveis
- **TEST-V06:** **pass** (`v06-kpis-verify.json` — 1280/1920/375)

### TASK-V07 — Wrapper de gráficos
- **Status:** Done
- **Depends-on:** V03
- **DoD:** `.dsn-chart-card` + título c/ barra azul; **4–5 gráficos** por bloco; placeholder `#F8F8F8`; grid centralizado ~3 col / 1 mobile
- **TEST-V07:** **pass** (`v07-chart-cards-verify.json`)

### TASK-V08 — Carrossel institucional
- **Status:** Done
- **Depends-on:** V03
- **DoD:** setas 40px círculo primary; hover invertido; indicadores discretos; Swiper com ≥3 visões; vídeo curto de navegação
- **TEST-V08:** **pass** (`v08-carousel-verify.json` + `v08-carousel-nav.webm`)

### TASK-V09 — Footer institucional
- **Status:** Done
- **Depends-on:** V03
- **DoD:** full-bleed `--dsn-primary` (mesmo azul do panel header); colunas marca/links/créditos; barra inferior
- **TEST-V09:** **pass** (`v09-footer-verify.json`)

### TASK-V10 — Kibana tema claro ⚠️
- **Status:** Done
- **Depends-on:** V07
- **DoD:** Vega/bg branco; query embed light; `scripts/visual/kibana-theme.md`; iframe fundo `#FFFFFF`
- **TEST-V10:** **pass** (`v10-kibana-theme-verify.json` + screenshots)

### TASK-V11 — Gráficos R claros ⚠️
- **Status:** Done
- **Depends-on:** V07
- **DoD:** `scripts/visual/theme_dsn.R`; labs + valores; sem theme_gray/dark
- **TEST-V11:** **pass** (`v11-r-charts-verify.json` + collage R+Kibana)

### TASK-V12 — Homogeneização ES ↔ R
- **Status:** Done
- **Depends-on:** V10, V11
- **DoD:** tokens ES↔R; casca título barra azul; collage cego; labels eixo compactos R
- **TEST-V12:** **pass técnico** (`v12-homogeneity-verify.json` + `07-teste-cego-es-r.md`; humano a facilitar)

### TASK-V13 — Mosaico slides no layout vertical
- **Status:** Done
- **Depends-on:** V04–V09, V12
- **DoD:** por slide ≥3 KPI + barra + linha (iframe Kibana); Grid 12; 100vh no bloco slide 1280/1920
- **TEST-V13:** **pass** (`v13-mosaic-verify.json` + `v13-slide-{1,2,3}-1280.png`)

### TASK-V14 — Largura responsiva
- **Status:** Pending
- **Depends-on:** V13
- **DoD:** 80%/100% + max-width 1600; viewports 375…1920; zero scroll-x
- **TEST-V14:** screenshots multi-viewport

### TASK-V15 — Auditoria tema claro + textos
- **Status:** Pending
- **Depends-on:** V14
- **DoD:** varredura L&lt;30%; glossário amigável; gráficos com título/eixos/valores
- **TEST-V15:** `05-glossario-amigavel.md` + relatório bugs

### TASK-V16 — Validação final
- **Status:** Pending
- **Depends-on:** V15
- **DoD:** axe; grep hard-code; `04-relatorio-final.md`; rastreabilidade; checklist 5 pontos
- **TEST-V16:** suite visual + a11y

---

## Mapa TEST-V01 … TEST-V12 (resumo)

| TEST | Cobre |
|------|-------|
| TEST-V01 | Artefatos auditoria |
| TEST-V02 | Tokens + container % |
| TEST-V03 | Esqueleto 7 blocos |
| TEST-V04 | Header/breadcrumb |
| TEST-V05–V07 | Título/filtros/KPI/chart-card |
| TEST-V08–V09 | Carrossel/footer |
| TEST-V10–V12 | Kibana/R/homogeneidade |
| (V13–V16 usam TEST-V03 estendido + TEST-V10/11 + axe em V16) | |

---

## Commits

Padrão: `[TASK-Vnn] mensagem curta focada no porquê.`
