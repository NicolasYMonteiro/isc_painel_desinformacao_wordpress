# V01 — Diff componente a componente (atual × referência PCDaS)

| Campo | Valor |
|-------|-------|
| Fase | V01 |
| Fontes | `assets/v01-referencia-css.json`, `assets/v01-atual-por-tema.json`, screenshots |

---

## Matriz de componentes

| Componente | Referência PCDaS | DSN-DASH atual | Gap | Severidade |
|------------|------------------|----------------|-----|------------|
| **Fundo página** | Branco / off-white | `#0f172a` (L≈0.009) | Tema invertido | Crítica |
| **Header institucional** | Visível (gov + logos + nav) | `display:none` no tema WP | Removido para anti-scroll | Crítica |
| **Breadcrumb** | Faixa clara + path | Inexistente | Ausente | Alta |
| **Título H1** | ~48px, `#1D2544`, claro | ~1.15rem branco no mosaico | Escala + cor + hierarquia | Alta |
| **Filtros** | “+ Add filter” / controles no dashboard | Só nav Tema/Plataforma | Sem linha de filtros | Alta |
| **KPIs** | Cards claros com borda suave | Cards `#1e293b`, texto claro | Dark + jargão | Crítica |
| **Gráficos** | Fundo branco, eixos, títulos | Vega `#1e293b`; Y sem título; multi-painel denso | Legibilidade | Crítica |
| **Iframe Kibana** | Embed claro no fluxo da página | Embed em shell dark fullscreen | Isolamento + tema | Crítica |
| **Shiny** | N/A na ref. | `body`/`par` dark | Dark embutido | Alta |
| **Footer** | Faixa navy full-width | Oculto (`display:none`) | Removido | Crítica |
| **Largura conteúdo** | Wrap ~1280px (~67% em 1920) | `width:100%` fixed fullscreen | ≠ 80%/100% rule | Crítica |
| **Navegação** | Links de página | Swiper 4 slides + setas | Modelo diferente | Alta |
| **Fonte** | Montserrat | Segoe UI / system | Trocar p/ Rawline stack | Média |
| **Accent** | Rosa Fiocruz | Sky `#38bdf8` | Usar `#1351B4` / `#FFCD07` | Alta |
| **Scroll** | Página rola | `overflow:hidden` + body fixed | Conflito c/ chrome WP | Alta |

---

## Diff de tokens (proposto × atual)

| Token brief (alvo) | Valor alvo | Token atual DSN | Valor atual |
|--------------------|------------|-----------------|-------------|
| primary | `#1351B4` | `--dsn-color-accent` | `#38bdf8` |
| primary-dark | `#0C326F` | — | (footer WP oculto) |
| accent | `#FFCD07` | — | inexistente |
| bg | `#FFFFFF` | `--dsn-color-bg` | `#0f172a` |
| bg-alt | `#F8F8F8` | — | inexistente |
| border | `#E6E6E6` | `#334155` (hard) | escuro |
| text | `#333333` | `--dsn-color-text` | `#e2e8f0` |
| text-soft | `#555555` | opacity 0.85 no label | — |
| success / warning / danger | `#168821` / `#FF8C00` / `#E52207` | kpi-up/down green/red claros | parcial |
| font | Rawline, Raleway, Open Sans | Segoe UI | diferente |

---

## Diff de layout (estrutura)

```
REFERÊNCIA                          ATUAL
─────────────────────────           ─────────────────────────
[gov bar]                           (oculto)
[header institucional]              (oculto)
[breadcrumb #F8F8F8]                —
[H1 + subtítulo]                    título mosaico (dentro do slide)
[filtros]                           nav 2 links + badge
[KPIs em linha]                     KPIs dark 4-col
[gráficos ≥2 col]                   1 iframe multi-painel
[footer navy]                       (oculto)
                                    + Swiper fullscreen dark
```

---

## Diff de gráficos

| Critério | Referência | Atual Kibana Vega | Atual Shiny |
|----------|------------|-------------------|-------------|
| Fundo | branco | `#1e293b` | `#1e293b` / `#0f172a` |
| Título do gráfico | sim | parcial (painel Kibana) | `h3` |
| Eixo X rotulado | sim | parcial (“Eventos”, “Ano”) | `xlab` |
| Eixo Y rotulado | sim | **title: None** em barras | nomes categorias |
| Valores visíveis | tipicamente sim | tooltip; sem `geom_text` | sem rótulos em barra |
| Grid | discreto claro | default Vega | default barplot |

---

## Diff de copy (exemplos)

| Atual | Amigável (sugestão V posteriores) |
|-------|-----------------------------------|
| Eventos 2024 | Menções em 2024 |
| Engajamento soma 2024 | Alcance estimado (soma) em 2024 |
| Temas com volume | Temas com atividade |
| Lider YouTube | Plataforma com maior participação: YouTube |
| vs 2023 | Variação em relação a 2023 |
| Volume por tema | Quantidade de menções por tema |
| Evolucao total mensal | Evolução mensal das menções |

---

## Conclusão do diff

O gap **não** é cosmético pontual: o produto atual otimizou um **shell dark fullscreen + carrossel** (pós BUG-001), enquanto a referência e o brief exigem **página institucional clara em blocos** com header/footer permanentes e container 80%.

Próximo passo (após aprovação): **V02** — `design-tokens.css` claro + mapeamento de substituição token a token.
