# Padrão de qualidade — gráficos do carrossel NM

Escopo: dashboards `[NM]` no space `nm---space-de-testes` e cópias em `/s/public` usadas no carrossel Por Plataforma.

## Regras

1. **Ordenação (barras / categorias)**  
   Categorias do **maior para o menor** valor da métrica (count/sum).  
   - Lens `terms`: `orderDirection: desc` + `orderBy` na coluna da métrica.  
   - Lens `filters`: lista de filtros ordenada pela contagem ES atual (desc); **omitir zeros** (sem linha vazia).  
   - Vega: `sort` por métrica desc (barra horizontal).

1b. **Eixo categórico obrigatório**  
   Em barras horizontais com uma dimensão, a categoria vai em `xAccessor` (não em `splitAccessor`).  
   Usar `splitAccessor` + legenda oculta **esconde os nomes** das categorias — proibido no carrossel.

2. **Título do gráfico**  
   Uma linha no formato `{O quê} — {unidade/contexto}, {plataforma}, {período}` (catálogo em `scripts/nm_panel_titles.py`).  
   Ex.: `Vacinas citadas — menções em vídeos, YouTube, abr/2005–mai/2026`.  
   O período reflete a janela default do `_g` / `timeRestore` (não muda com o time picker do embed).  
   Sem `title` interno no Vega (evita duplicata com o título do painel).

3. **Eixos**  
   - Dimensão: `Vacina` / `Termo` / `Plataforma` / `Tempo`.  
   - Métrica: `Citações` / `Quantidade` / `Vídeos` / `Mensagens` — nunca eixo mudo.  
   - `axisTitlesVisibilitySettings`: `x` e `yLeft` sempre `true`.  
   Séries temporais: ordem cronológica (não inverter o tempo).

4. **Cor / identidade**  
   Série principal: **`#269126`**.  
   Multi-série (se necessário): `#269126`, `#005C00`, `#4DA34D`, `#8FCB86`.  
   Não usar azul legado (`#1351B4`) em séries.

5. **Temporais**  
   - Preferir **`line`** (`preferredSeriesType` / `seriesType`), não coluna/barra.  
   - `date_histogram.includeEmptyRows: false`.  
   - Time picker do dash: `timeRestore` com **min→max** absoluto do índice (não `now-15m` nem janela fixa arbitrária).

6. **Legenda**  
   Sem coluna de quantitativos em multi-série temporal. Em barras simples, legenda oculta se redundante com o eixo.

7. **Consistência de vacinas**  
   WA / YT / IG usam a **mesma taxonomia** de filtros para “Vacinas citadas”.

8. **Vega (Frequência de termos YouTube)**  
   - Cor única `#269126` (sem arco-íris por termo).  
   - Eixos: `Termo` (Y) e `Quantidade` (X).  
   - Evitar margem esquerda excessiva (`padding.left` baixo; `xscale.range` sem faixa morta ~220px).  
   - `$schema` Vega válido; `autosize.fit` com padding explícito.  
   - Título só no painel Kibana; **não** definir `title` interno no spec Vega (evita título duplicado).

8b. **Vega / planilhas Instagram (classificação e menções)**  
   - Script: `scripts/build_ig_vacinas_xlsx_charts.py` (Excel em `dados adicionais/` → `data.values` no Vega).  
   - Barras: eixos `Classificação`/`Vacina` × `Posts`; temporais em **linha** multi-série com cores contrastantes (não só verdes) e legenda com símbolos preenchidos.  
   - **Disclaimer obrigatório** (painel markdown + `description` das visualizations):  
     *Esta é uma triagem por palavras-chave, não verificação de fatos.*  
     *Planilhas elaboradas com auxílio de IA.*  
   - IDs NM estáveis (`nm-viz-ig-vac-*`); cópias em `/s/public` usam UUIDs (mapa em `nm_to_public_dashboard_map.json`).

9. **Spaces e cópias**  
   Alterar **somente** `nm---space-de-testes` e `public`.  
   Sempre backup (NDJSON + cópia `[BACKUP-YYYYMMDD]`) antes de editar.  
   Nunca alterar dashboards legados que não sejam cópias nossas.

## Scripts

| Script | Uso |
|--------|-----|
| `scripts/nm_vis_identity.py` | Pipeline audit → backup → VIS → fix → promote |
| `scripts/_fix_vega_identity.py` | Cor/margem/eixos do Vega YT |
| `scripts/_validate_vis_identity.py` | Checklist API pós-mudança |
| `scripts/nm_chart_quality.py` | Ordenação/labels (legado, complementar) |
| `scripts/build_ig_vacinas_xlsx_charts.py` | Planilhas IG → Vega/markdown + promote public |
