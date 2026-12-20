# Relatório — Dash mapas cobertura vacinal × desinformação

**Data:** 2026-11-29  
**Entrega:** 5º slide do carrossel `/por-plataforma/`  
**Plugin:** `dsn-dashboard`  
**Script de dados:** [`scripts/build_vac_desinfo_dashboard_data.py`](../../scripts/build_vac_desinfo_dashboard_data.py)  
**Validação:** [`scripts/_validate_vac_desinfo_dashboard.py`](../../scripts/_validate_vac_desinfo_dashboard.py)

## Resumo

Atualização dos dados do slide interativo (HTML + Leaflet) de cobertura vacinal × desinformação por UF, com **padding lateral de 5%** exclusivo do slide 5 e **três painéis Chart.js** (assuntos, vacinas mencionadas, classificação/posicionamento). Runtime: **230 mensagens** em **19 UFs**; agregados nacionais no JSON.

## Comparação de fontes (veredito)

**Pode substituir.** As fontes antigas do slide 5 não tinham informação essencial por UF ausente no pacote novo.

| Dimensão | Situação |
|----------|----------|
| Cobertura BCG…Influenza por UF (2020–2025) | Valores idênticos entre Excel antigo e novo |
| Covid 2/3/4 doses | Novo Excel corrige rótulos (AM↔AP e outras UFs desalinhadas no snapshot antigo em siglas) |
| HPV | Continua só nacional por sexo — painel omite (sem série UF) |
| Mensagens por estado | MD novo amplia de 4 UFs para 19 com texto |
| `Grafico_Desinformacao_Vacinal.xlsx` | Alimenta gráficos de assuntos e vacinas mencionadas no slide 5 |

**Fora do escopo do slide 5:** planilhas IG/YouTube em `dados adicionais/` (não fazem parte deste carrossel).

**Lacunas no pacote novo:** AC, MA, MT, PA, RO, RR sem bloco de mensagens; SE/TO com células de afirmação vazias; HPV sem UF.

## Atividades (atualização 2026-11-29)

1. **Fontes**
   - Substituído [`dados adicionais/Coberturas_Vacinais.xlsx`](../../dados%20adicionais/Coberturas_Vacinais.xlsx) pelo Excel novo.
   - Substituído [`dados adicionais/Resultados_desinformação_vacinação.md`](../../dados%20adicionais/Resultados_desinformação_vacinação.md) pelo MD novo.
   - Copiado [`dados adicionais/Grafico_Desinformacao_Vacinal.xlsx`](../../dados%20adicionais/Grafico_Desinformacao_Vacinal.xlsx).
2. **Parser**
   - Excel: lê só colunas da tabela UF (para na 1ª célula vazia do header); ignora regiões/`Brasil`.
   - Markdown: regex `Estado de|do|da` + `Distrito Federal`.
   - Agregados: assuntos/vacinas do Excel gráfico; classificação/posicionamento da Tabela 1 do MD → `aggregates` no JSON.
3. **Runtime / UI**
   - Regenerados `vac-desinfo.json` e `data/exports/vac_desinfo_by_uf.json`.
   - Padding `5%` lateral via `.dsn-slide--institutional:has(.dsn-vacmap)`.
   - Quatro cards Chart.js em grade 2×2 **abaixo** de mensagens/indicadores (contexto mapa intacto); legenda compartilhada; altura uniforme; rótulos encurtados.
   - Copy atualizada em `vac_desinfo_slide()`, `panel-slide-vac-desinfo.php` e `panel-intro.php`.
4. **QA**
   - Validação estática ampliada (UFs, Covid AM/AP, aggregates, Chart.js, padding).
   - Smoke: `data/exports/vac_desinfo_smoke.html` (mapas + gráficos).

## Critérios de conclusão

| Critério | Status |
|----------|--------|
| Dados do carrossel 5 atualizados | Atendido (230 msgs / 19 UFs) |
| Parser compatível com Excel dual-table e títulos do/da/DF | Atendido |
| Padding lateral 5% só no slide 5 | Atendido |
| Gráficos: assuntos, vacinas, classificação/posicionamento | Atendido (Chart.js) |
| Validação/teste | Atendido (estático + smoke HTML) |
| Documentação | Este relatório |

## Sugestões futuras (não nesta entrega)

1. Barras horizontais — região (% e volume de desinfo).
2. Scatter UF — cobertura 2025 × índice de desinformação.
3. Heatmap / small multiples — cobertura por UF × ano.
4. KPI nacional — 400/628 (63,7%) desinfo.
5. Barras regionais de cobertura.

## Limitações e recomendações

1. **UFs sem mensagens:** AC, MA, MT, PA, RO, RR; SE/TO sem afirmações preenchidas — o índice de desinformação permanece zero nesses estados.
2. **Reprocessar** após novos MD/Excel: `py -3 scripts/build_vac_desinfo_dashboard_data.py`.
3. **HPV** continua fora do seletor (sem série por UF).
4. **Covid** no seletor usa períodos de dose (2/3/4), não ano.
5. **Smoke no carrossel WP** depende do Docker (`localhost:8080/por-plataforma/` → 5ª visão).
6. **GeoJSON** (~340 KB) e Chart.js via CDN; se o host bloquear assets externos, espelhar localmente.

## Como validar localmente

```bash
py -3 scripts/build_vac_desinfo_dashboard_data.py
py -3 scripts/_validate_vac_desinfo_dashboard.py
# Com Docker: abrir http://localhost:8080/por-plataforma/ e avançar até a 5ª visão
# Sem Docker: py -3 -m http.server 8765  →  data/exports/vac_desinfo_smoke.html
```
