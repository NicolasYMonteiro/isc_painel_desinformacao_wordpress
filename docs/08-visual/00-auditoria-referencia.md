# V01 — Auditoria da referência PCDaS + diagnóstico do DSN-DASH atual

| Campo | Valor |
|-------|-------|
| Fase | **V01** |
| Branch | `feature/visual-refactor-v2` |
| Data | 2026-09-21 |
| Referência | [PCDaS SINASC — Análise visual](https://pcdas.icict.fiocruz.br/conjunto-de-dados/sistema-de-informacao-sobre-nascidos-vivos/analise-visual/) |
| Status gate | **AGUARDANDO APROVAÇÃO** |

---

## 1. Screenshots capturados

| Artefato | Caminho |
|----------|---------|
| Referência full-page 1920×1080 | [`assets/v01-referencia-pcdas-1920x1080.png`](./assets/v01-referencia-pcdas-1920x1080.png) |
| Referência viewport | [`assets/v01-referencia-pcdas-viewport-1920x1080.png`](./assets/v01-referencia-pcdas-viewport-1920x1080.png) |
| Atual Por Tema 1920 / 1280 / 375 | `assets/v01-atual-por-tema-*.png` |
| Atual Por Plataforma 1920 / 1280 / 375 | `assets/v01-atual-por-plataforma-*.png` |
| CSS computado referência | [`assets/v01-referencia-css.json`](./assets/v01-referencia-css.json) |
| Diagnóstico atual | [`assets/v01-atual-por-tema.json`](./assets/v01-atual-por-tema.json) |
| Tema iframe Kibana | [`assets/v01-kibana-iframe-theme.json`](./assets/v01-kibana-iframe-theme.json) |

Script: `scripts/visual/v01-audit.js`.

---

## 2. Referência PCDaS — o que o CSS/DOM mostram

### Blocos (ordem visual observada)

1. **Barra gov.br** + **header institucional** (logo Fiocruz/ICICT + nav PCDaS)  
2. **Breadcrumb** (`Sistema de Informações… / Análise visual`) em faixa clara  
3. **H1** grande (~48px, cor `rgb(29, 37, 68)`, fonte Montserrat)  
4. Metadados / ações (tutorial, download)  
5. **Área de análise** (filtro Kibana “+ Add filter” + cards/gráficos claros)  
6. **Footer** escuro institucional (`rgb(29, 37, 68)`, L≈0.02) — única faixa escura grande

### Container / largura

| Seletor | Largura | % viewport (1920) |
|---------|---------|-------------------|
| `.container-fluid.wrap` | 1280px max | **~67%** |
| `article.card-horizontal` | ~1030px | **~54%** (conteúdo interno) |

→ Referência **não** usa 100vw de conteúdo; conteúdo centralizado com gutters. Alvo pedido (80%) é compatível com o espírito da referência (conteúdo estreito + margens).

### Paleta observada (referência)

| Uso | Cor aproximada |
|-----|----------------|
| Fundo página / cards | branco `#FFFFFF` |
| Breadcrumb / faixas leves | off-white / cinza muito claro |
| Texto principal | `#1D2544` (`rgb(29,37,68)`) |
| Header/nav escuro | `#000826` / navy |
| Footer | `#1D2544` |
| Accent / CTAs | rosa `#EF3356` (próprio da marca PCDaS; DSN usará azul `#1351B4`) |

### Gráficos na referência

- Fundo **claro**
- Títulos de painel visíveis (“Total de nascidos por ano”, etc.)
- Eixos com escala numérica
- Grid discreto

---

## 3. DSN-DASH atual — diagnóstico

### Tokens atuais (tema **escuro por design**)

```css
/* wp-content/plugins/dsn-dashboard/assets/css/dsn-dashboard.css:2-8 */
--dsn-color-bg: #0f172a;      /* L ≈ 0.009 */
--dsn-color-surface: #1e293b; /* L ≈ 0.022 */
--dsn-color-accent: #38bdf8;
--dsn-color-text: #e2e8f0;
```

Varredura automática (`darkHits`): **dezenas** de nós com L < 0.3 (`.dsn-dashboard`, `.dsn-kpi`, `.embed-wrapper`, iframe).

### Header / footer WordPress

| Elemento | Estado atual | Causa |
|----------|--------------|-------|
| Header tema TT5 | `display: none` | `dsn-dashboard.css` L32–42 + `body.dsn-no-scroll` |
| Footer tema TT5 | `display: none` | idem |
| Classes | `dsn-no-scroll` / `dsn-html-lock` | `class-dsn-dashboard.php` |

→ Contraria o pedido do cliente: **header e rodapé devem permanecer fixos** em Por Tema / Por Plataforma.

### Largura

| Viewport | Observação |
|----------|------------|
| CSS `.dsn-dashboard` | `position: fixed; inset: 0; width: 100%` — **fullscreen**, não 80% |
| Medição audit 1920 | painel medido ~645px (~34%) em um instante (possível contenção do tema WP / timing) |
| 375 mobile | ocupa a faixa útil, mas **sem** layout institucional; KPIs 2×2 |

→ **Não** implementa `width: 80%` desktop / `100%` &lt;1024.

### Ordem DOM atual (Por Tema)

```
dsn-shell-header (nav Por Tema | Por Plataforma + badge)
  → Swiper
    → título mosaico + pergunta
    → dsn-kpi-row (4 cards)
    → 1 iframe Kibana multi-painel
```

Ausentes: breadcrumb, filtros horizontais, footer institucional, grid de ≥2 colunas de gráficos fora do iframe.

### Kibana (iframe)

| Item | Valor |
|------|-------|
| `kibana.yml` | sem theme light / CSS override |
| Vega `VEGA_BG` | `#1e293b` (escuro) — `scripts/seed/setup_kibana.py` |
| Eixo Y barras | `"axis": {"title": None}` em vários specs |
| Rótulos | “Eventos”, “Eventos / mes”, títulos técnicos |
| Runtime iframe | body claro Kibana + 3 canvas; painéis com títulos técnicos |

### Shiny / R

```r
# docker/shiny/app/app.R:25,35
body { background:#0f172a; color:#e2e8f0; ... }
par(bg = "#1e293b", fg = "#e2e8f0", ...)
```

Não usa `ggplot2` / `theme_minimal()` — base R `barplot` com fundo escuro.

### Textos (amostra KPI)

| Atual | Problema |
|-------|----------|
| Engajamento soma 2024 | jargão |
| Temas com volume | genérico |
| Lider YouTube | typo + pouco amigável |
| vs 2023 | seco; preferir “variação em relação ao ano anterior” |

---

## 4. Tabela — 5 problemas do cliente → causa raiz

| # | Problema do cliente | Causa raiz | Arquivo / linha |
|---|---------------------|------------|-----------------|
| **1** | Componentes escuros mesmo com “tema claro” | Tokens e shell **são** dark (`#0f172a` / `#1e293b`); Vega e Shiny espelham a mesma paleta | `dsn-dashboard.css` L2–8, L55–69; `setup_kibana.py` `VEGA_BG`; `app.R` L25–35 |
| **2** | Largura errada desktop/mobile | Shell `position:fixed; width:100%` (fullscreen BUG-001); sem `.dsn-container { width:80% }` | `dsn-dashboard.css` L55–69 |
| **3** | Layout não vertical institucional | Carrossel mosaico fullscreen; header/footer WP **ocultos**; sem breadcrumb/filtros | `dsn-dashboard.css` L32–42; `class-dsn-shortcode.php`; `class-dsn-dashboard.php` |
| **4** | Gráficos feios / ilegíveis | Vega com fundo escuro; eixo Y sem título; densidade alta em multi-painel; labels técnicos; Shiny dark | `setup_kibana.py` (specs); `app.R` |
| **5** | Textos técnicos/genéricos | Labels KPI/JSON e títulos Kibana (“Engajamento soma”, “vs 2023”, “Volume por tema”) | `data/kpis-*.json`; `compute_kpis_*.py`; titles em `setup_kibana.py` |

**Extra (registrado pelo cliente):** header/footer da sample-page não aparecem em Por Tema / Por Plataforma → causado pela mitigação BUG-001 (`display:none` no chrome do tema).

---

## 5. Comparação rápida com os 5 pontos (estado V01)

| Ponto | Referência | Atual | Status |
|-------|------------|-------|--------|
| Tema claro estrito | ✅ | ❌ darkHits massivos | ❌ |
| Largura 80% / 100% | ~67% wrap (próximo) | 100% fixed / inconsistente | ❌ |
| Blocos verticais institucionais | ✅ | ❌ mosaico + chrome oculto | ❌ |
| Gráficos legíveis | ✅ | ❌ eixos/títulos/contraste | ❌ |
| Textos amigáveis | ✅ | ❌ jargão residual | ❌ |

---

## 6. Riscos / bloqueios

1. **Conflito RNF-002 vs header/footer:** sem scroll + chrome WP visível exige redesenho do viewport (não só trocar cor).  
2. **Kibana** não herda CSS do host — precisa Vega claro + (se possível) saved objects / chrome embed.  
3. **Swiper fullscreen** vs layout PCDaS com scroll de página institucional — decisão de produto na V02/V03.  
4. Referência usa accent rosa Fiocruz; DSN deve usar azul `#1351B4` (paleta obrigatória do brief).

---

## Gate V01

**Status: AGUARDANDO APROVAÇÃO**

Próxima fase sugerida: **V02** (design tokens claros + `design-tokens.css` + diff de tokens).

Responda **"ok, avance"** para iniciar V02. Não avançarei sem isso.
