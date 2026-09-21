# DSN-DASH — Plano de refatoração visual v2 (PCDaS)

| Campo | Valor |
|-------|-------|
| Origem | [`docs/prompts/Refatoração Visual Fiel ao Layout Institucional.md`](../prompts/Refatoração%20Visual%20Fiel%20ao%20Layout%20Institucional.md) |
| Branch | `feature/visual-refactor-v2` |
| Deliverable | DEL-VISUAL-v2 |
| Tasks | TASK-V01 … TASK-V16 |
| Tests | TEST-V01 … TEST-V12 |
| Data | 2026-09-21 |

---

## Objetivo (5 correções do cliente)

1. Tema **sempre claro** (exceto footer `#0C326F`)
2. Largura **80%** desktop / **100%** &lt;1024px
3. Layout **vertical em blocos** (header → breadcrumb → título → filtros → KPIs → gráficos → footer)
4. Gráficos **legíveis** (título, eixos, valores)
5. Textos **amigáveis**

---

## Cadeia de fases (gates obrigatórios)

| Fase | TASK | Título | Status | Artefatos principais | TEST |
|------|------|--------|--------|----------------------|------|
| V01 | TASK-V01 | Auditoria referência + diagnóstico | **Done** | `00-auditoria-referencia.md`, `02-diff-*.md`, `assets/v01-*` | TEST-V01 |
| V02 | TASK-V02 | Design tokens claros + `.dsn-container` | **Done** | `design-tokens.css`, `01-design-tokens.md`, `assets/v02-*` | TEST-V02 |
| V03 | TASK-V03 | Esqueleto layout vertical em blocos | **Done** | `templates/page-dashboard.php`, `dashboard.css`, `assets/v03-*` | TEST-V03 |
| V04 | TASK-V04 | Header SITE rico + header PAINEL | **Done** | `.dsn-site-*` + `.dsn-panel-header`; `v04-*` | TEST-V04 |
| V05 | TASK-V05 | Título + subtítulo + filtros | **Done** | labels amigáveis; `assets/v05-*` | TEST-V05 |
| V06 | TASK-V06 | Cards KPI claros | **Done** | grid ≥3; `assets/v06-*` | TEST-V06 |
| V07 | TASK-V07 | Wrapper de gráficos (casca) | **Done** | `.dsn-chart-card`; 5 cards; `v07-*` | TEST-V07 |
| V08 | TASK-V08 | Carrossel institucional | **Done** | setas primary; `v08-*` + webm | TEST-V08 |
| V09 | TASK-V09 | Footer institucional | **Done** | full-bleed primary; `v09-*` | TEST-V09 |
| V10 | TASK-V10 | Kibana tema claro | **Done** | `kibana-theme.md`, Vega claro, query `theme:light`; `v10-*` | TEST-V10 |
| V11 | TASK-V11 | Gráficos R (títulos/eixos/valores) | **Done** | `theme_dsn.R`; Shiny ggplot2; `v11-*` | TEST-V11 |
| V12 | TASK-V12 | Homogeneização ES ↔ R | **Done** | `06-homogeneidade-es-r.md`, `07-teste-cego-es-r.md`, `v12-*` | TEST-V12 |
| V13 | TASK-V13 | Mosaico dos slides no layout vertical | **Done** | Grid 12 + Kibana embed; `v13-*` | TEST-V13 |
| V14 | TASK-V14 | Largura responsiva 80/100 | Pending | screenshots multi-viewport | TEST-V14 |
| V15 | TASK-V15 | Auditoria tema claro + glossário | Pending | `05-glossario-amigavel.md` | TEST-V15 |
| V16 | TASK-V16 | Validação final | Pending | `04-relatorio-final.md`, axe | TEST-V16 |

**Regra:** após cada fase → PARAR → relatório → aguardar `ok, avance`. Commits `[TASK-Vnn]`.

---

## Diagrama de dependências

```mermaid
flowchart TD
  V01[V01 Auditoria] --> V02[V02 Tokens]
  V02 --> V03[V03 Esqueleto]
  V03 --> V04[V04 Header]
  V03 --> V05[V05 Título+Filtros]
  V03 --> V06[V06 KPIs]
  V03 --> V07[V07 Chart wrapper]
  V03 --> V08[V08 Carrossel]
  V03 --> V09[V09 Footer]
  V04 --> V13
  V05 --> V13
  V06 --> V13
  V07 --> V10[V10 Kibana claro]
  V07 --> V11[V11 R claro]
  V10 --> V12[V12 Homogeneização]
  V11 --> V12
  V08 --> V13[V13 Mosaico slides]
  V09 --> V13
  V12 --> V13
  V13 --> V14[V14 Largura]
  V14 --> V15[V15 Auditoria textos]
  V15 --> V16[V16 Validação final]
```

---

## Riscos transversais

| Risco | Mitigação |
|-------|-----------|
| Conflito “zero scroll” vs página institucional com header/footer | V03–V09: chrome DSN próprio; medir 100vh no bloco de gráficos (V13); não usar fullscreen dark |
| Kibana ignora tema host | V10: Vega claro + query embed + doc |
| Shiny/ggplot cinza/escuro | V11: `theme_dsn.R` obrigatório |
| Duplo header (WP tema + `.dsn-header`) | Preferir `.dsn-header`/`.dsn-footer` do plugin; reconciliar com pedido de chrome WP em V04/V09 |

---

## Critérios globais (fechamento V16)

Ver checklist no prompt e em `04-relatorio-final.md` (a criar na V16).

## Próximo passo operacional

**V13 Done.** Após `ok, avance` → **V14** (largura responsiva 80/100).
