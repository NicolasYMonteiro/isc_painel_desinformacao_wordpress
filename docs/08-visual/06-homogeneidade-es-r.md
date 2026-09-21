# Homogeneização ES ↔ R (TASK-V12)

Tokens compartilhados entre Kibana Vega (`setup_kibana.py`) e ggplot2 (`theme_dsn.R`).

| Token | Hex | Vega | R (`theme_dsn`) | Host CSS |
|-------|-----|------|-----------------|----------|
| Fundo | `#FFFFFF` | `VEGA_BG` | `DSN_BG` | `--dsn-bg` |
| Texto | `#333333` | `VEGA_FG` | `DSN_INK` | `--dsn-text` |
| Texto suave | `#555555` | `VEGA_FG_SOFT` | `DSN_INK_SOFT` | `--dsn-text-soft` |
| Primary / série | `#1351B4` | `VEGA_ACCENT` | `DSN_PRIMARY` | `--dsn-primary` |
| Eixo | `#CCCCCC` | `VEGA_AXIS` | `DSN_AXIS` | `--dsn-chart-axis` |
| Grid | `#F0F0F0` | `VEGA_GRID` | `DSN_GRID` | `--dsn-chart-grid` |
| Accent | `#FFCD07` | — | `DSN_ACCENT` | `--dsn-accent` |
| Success | `#168821` | — | `DSN_SUCCESS` | `--dsn-success` |
| Warning | `#FF8C00` | — | `DSN_WARNING` | `--dsn-warning` |

## Casca visual unificada

1. **Fundo iframe:** `#FFFFFF` (Kibana embed light + Shiny `body`/`plot.background`).
2. **Título:** barra azul 4px à esquerda + texto 18px/700 (`.dsn-chart-card__title` no host; `.dsn-shiny-card__title` no Shiny; painel Kibana com título nativo sobre plot claro).
3. **Eixos:** labels `#555`, títulos bold `#333`, grid `#F0F0F0`.
4. **Série única:** barra/linha `#1351B4`.
5. **Tipografia:** Rawline / Raleway / Open Sans / system (fallback sans no ggplot container).

## Critério de aceite

- Checklist de tokens acima: todos iguais.
- Screenshot comparativo barras + linhas (R vs Kibana).
- Registro de teste cego (protocolo + resultado).

## Artefatos (TEST-V12)

| Item | Path |
|------|------|
| Tokens | este doc |
| Card R | `assets/v12-r-bars-card.png` |
| Crop Kibana | `assets/v12-kibana-bars-crop.png` |
| Collage cego | `assets/v12-blind-collage-1280.png` |
| Registro | `07-teste-cego-es-r.md` |
| Verify | `assets/v12-homogeneity-verify.json` |

**Status técnico:** PASS (`node scripts/visual/v12-homogeneity.js`). Veredito humano do teste cego: preencher em `07-teste-cego-es-r.md`.
