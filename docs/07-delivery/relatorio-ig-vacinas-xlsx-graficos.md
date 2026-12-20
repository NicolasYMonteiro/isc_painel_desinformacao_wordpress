# Relatório — Gráficos Instagram a partir das planilhas de vacinas

**Data:** 2026-11-15  
**Space NM:** `nm---space-de-testes` · dash `54783f04-9d09-4d12-9ae9-4c445877f991`  
**Space public:** `/s/public` · dash `7cf8cbd7-ea66-40de-82a3-459ac7f02eb2`  
**Script:** [`scripts/build_ig_vacinas_xlsx_charts.py`](../../scripts/build_ig_vacinas_xlsx_charts.py)

## Resumo

Foram adicionados ao dashboard Instagram três gráficos Vega (dados embutidos das planilhas) e um painel markdown de nota metodológica. O carrossel WordPress embute o dash public; o subtítulo do slide Instagram passou a citar a triagem por palavras-chave e o auxílio de IA.

## Atividades

1. **Parse das planilhas** (`dados adicionais/`)
   - `vacinas_classificacao_posts.xlsx` → aba `Resumo` (n=1.924 posts com classificação > 0).
   - `vacinas_mencoes_engajamento_por_ano.xlsx` → abas `Resumo` (25 vacinas) e `Posts por ano` (top 5 temporal).
2. **Artefato de auditoria:** `data/exports/ig_vacinas_xlsx_values.json`.
3. **Visualizations NM** (Vega + markdown):
   - `nm-viz-ig-vac-classificacao` — Classificação dos posts (vacinas)
   - `nm-viz-ig-vac-mencoes` — Menções por vacina
   - `nm-viz-ig-vac-mencoes-ano` — Menções por vacina ao longo do tempo
   - `nm-viz-ig-vac-xlsx-disclaimer` — Nota metodológica
4. **Painéis** no dash IG: `nm-panel-ig-vac-*` (mantidos Vacinas citadas + Volume).
5. **Promote:** cópia das visualizations para `/s/public` (IDs distintos) e atualização do dash public.
6. **WordPress:** subtítulo Instagram em `class-dsn-shortcode.php` com disclaimer.
7. **Allowlist:** `slim_nm_platform_dashboards.py` e `nm_chart_quality.py` preservam os painéis xlsx.

### Mapa NM → public (visualizations)

| NM | Public |
|----|--------|
| `nm-viz-ig-vac-classificacao` | `9acb2b1d-3ac1-4f77-9958-d3546706deea` |
| `nm-viz-ig-vac-mencoes` | `815bc78b-0e9f-4a46-9e48-ffb1ca230f34` |
| `nm-viz-ig-vac-mencoes-ano` | `da12132f-9fc5-4d3d-80db-d7b544ab8962` |
| `nm-viz-ig-vac-xlsx-disclaimer` | `34d02745-4252-44fa-a3d6-51f91792a3e7` |

(Atualizado em `data/exports/nm_to_public_dashboard_map.json`.)

### Textos obrigatórios nas legendas/notas

- *Esta é uma triagem por palavras-chave, não verificação de fatos.*
- *Planilhas elaboradas com auxílio de IA.*

Presentes no markdown do painel e na `description` das visualizations Vega.

## Validação

- Checklist API: `data/exports/ig_vacinas_xlsx_validation.json` → **`ok: true`**.
- Totais: classificação = 1.924; COVID-19 (genérico) = 945 posts.
- Sort desc nas barras; sem `title` interno no Vega; cor `#269126`.
- Dash NM e public com 6 painéis (2 Lens + 3 Vega + 1 markdown).

Reexecução: `py -3 scripts/build_ig_vacinas_xlsx_charts.py`

## Layout final Instagram

1. Vacinas citadas (Lens)
2. Volume de vídeos/mensagens coletados ao longo do tempo (Lens)
3. Classificação dos posts (vacinas) (Vega / planilha)
4. Menções por vacina (Vega / planilha)
5. Menções por vacina ao longo do tempo (Vega / planilha)
6. Nota metodológica (planilhas) (markdown)

## Limitações

1. Dados **estáticos** (snapshot da planilha embutido no Vega); não recontam o índice `instagram_posts` ao vivo.
2. O Resumo de classificação (1.924) **exclui** “Sem sinais claros (revisar)” (827 posts na aba microdados).
3. Taxonomia das planilhas (marcas COVID, VSR, Mpox) **difere** do Lens “Vacinas citadas” (filtros KQL); os gráficos coexistem sem unificação neste passo.
4. Engajamento por médias é enviesado por virais; este entregável usa **Posts** (e série temporal de posts), não médias de likes.
5. Auth Kibana / `.env` necessários para republicar; o space public **não aceita** o mesmo `id` custom do NM (409) — por isso a cópia gera UUIDs.

## Recomendações

1. Revisar visualmente o embed public do Instagram no carrossel (`/por-plataforma/` ou landing).
2. Ao atualizar as planilhas, reexecutar `build_ig_vacinas_xlsx_charts.py` (reusa IDs públicos do mapa quando existirem).
3. Se unificar taxonomias Lens × planilha for desejável, tratar como tarefa separada (não misturar filtros KQL com snapshot xlsx sem critério explícito).
4. Considerar mediana de curtidas como painel futuro de engajamento típico (já disponível no Resumo da planilha de menções).
