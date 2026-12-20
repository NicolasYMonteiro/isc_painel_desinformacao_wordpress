# Relatório — Títulos e subtítulos dos gráficos do carrossel

**Data:** 2026-11-26  
**Escopo:** carrossel Por Plataforma (YouTube, Instagram, WhatsApp, Telegram, mapas)  
**Abordagem:** opção A — contexto o quê/onde/quando/quem no título do painel Kibana (uma linha)

## Resumo

Todos os gráficos do carrossel passaram a exibir título enriquecido no formato `{O quê} — {contexto}, {plataforma}, {período}`. Os subtítulos WordPress dos slides foram alinhados às janelas `_g`. Nos mapas Leaflet, cada painel ganhou subtítulo HTML.

## Atividades

1. **WordPress** ([`class-dsn-shortcode.php`](../../wp-content/plugins/dsn-dashboard/includes/class-dsn-shortcode.php)):
   - YouTube: subtítulo corrigido (antes citava 11–12/2025; agora abr/2005–mai/2026).
   - Instagram / WhatsApp / Telegram / mapas: subtítulos com o quê, Brasil, período e fonte.
2. **Catálogo canônico** [`scripts/nm_panel_titles.py`](../../scripts/nm_panel_titles.py) + aplicador [`scripts/apply_nm_panel_titles.py`](../../scripts/apply_nm_panel_titles.py).
3. **Kibana ISC** (spaces `nm---space-de-testes` e `public`): títulos YT, IG e WA atualizados; visualizations IG xlsx sincronizadas.
4. **Kibana Telegram** (`telegram.metodosdigitais.org`): 3 painéis atualizados.
5. **Mapas** ([`panel-slide-vac-desinfo.php`](../../wp-content/plugins/dsn-dashboard/templates/partials/panel-slide-vac-desinfo.php) + [`vac-desinfo-maps.css`](../../wp-content/plugins/dsn-dashboard/assets/css/vac-desinfo-maps.css)): subtítulos sob os 4 blocos.
6. **Scripts de build** alinhados ao catálogo: `slim_nm_platform_dashboards.py`, `build_ig_vacinas_xlsx_charts.py`, `build_nm_telegram_dashboard.py`, `nm_vis_identity.py` (`ensure_panel_title` com plataforma).
7. **Documentação:** regra 2 em [`padrao-qualidade-graficos-nm.md`](../08-visual/padrao-qualidade-graficos-nm.md).
8. **Validação:** `_validate_nm_telegram.py` OK; relatório de apply em `data/exports/nm_panel_titles_apply.json`.

## Catálogo final (produção)

### YouTube (public `a2aa67ea-…`)

- Frequência de termos YouTube — menções em metadados, YouTube, abr/2005–mai/2026
- Vacinas citadas — menções em vídeos, YouTube, abr/2005–mai/2026
- Volume de vídeos ao longo do tempo — coleta YouTube, abr/2005–mai/2026
- Links para outras plataformas — descrições de vídeos, YouTube, abr/2005–mai/2026
- Links de redes sociais ao longo do tempo — descrições, YouTube, abr/2005–mai/2026

### Instagram (public `7cf8cbd7-…`)

- Vacinas citadas — menções em posts, Instagram, ago/2011–set/2026
- Volume de posts ao longo do tempo — coleta Instagram, ago/2011–set/2026
- Classificação dos posts — planilha vacinas, Instagram (snapshot)
- Menções por vacina — planilha, Instagram (snapshot)
- Menções por vacina ao longo do tempo — planilha, Instagram (snapshot)
- Nota metodológica — planilhas Instagram (triagem por palavras-chave)

### WhatsApp (public `16b5932a-…`)

- Vacinas citadas — menções em mensagens, WhatsApp, mai/2025–out/2026
- Volume de mensagens ao longo do tempo — coleta WhatsApp, mai/2025–out/2026

### Telegram (`nm-dash-telegram-vacinas-volume`)

- Vacinas citadas — menções em mensagens, Telegram, jan/2020–atual
- Volume de mensagens ao longo do tempo — coleta Telegram, jan/2020–atual
- Vídeos mais partilhados — top IDs YouTube em chats, Telegram, jan/2020–atual

### Mapas (HTML)

| Painel | Subtítulo |
|--------|-----------|
| Cobertura vacinal (%) por estado | Cobertura por UF · vacina/período do filtro · Brasil |
| Índice de desinformação por estado | Índice por UF · mensagens WhatsApp · recorte parcial |
| Mensagens de desinformação coletadas | Amostra por UF · AL, AP, AM, BA · documento em preenchimento |
| Indicadores | KPIs do estado selecionado · cobertura × desinformação |

## Validação

| Checagem | Resultado |
|----------|-----------|
| API ISC NM + public (títulos por painel) | OK (`nm_panel_titles_apply.json`) |
| API Telegram anônima + `_validate_nm_telegram.py` | OK |
| Match unitário `resolve_title` (IG) | OK |
| Subtítulos WP alinhados a `KIBANA_G_BY_PLATFORM` | OK |

## Limitações

- Título Kibana é **uma linha**; textos longos podem sofrer ellipsis no header do painel.
- O período no título reflete a janela **default** do `_g`; se o usuário alterar o time picker no embed, o título não atualiza.
- Painéis IG xlsx são snapshot de planilha (`(snapshot)` no título), não a janela do índice ES.
- Telegram permanece em host separado do ISC.

## Recomendações

1. Se a ellipsis atrapalhar a leitura em viewports estreitos, considerar embeds por painel com subtítulo WordPress (opção B do planejamento).
2. Reexecutar `py -3 scripts/apply_nm_panel_titles.py` após rebuilds slim/VIS para não regressar títulos curtos.
3. Manter o catálogo em `nm_panel_titles.py` como única fonte de verdade ao criar novos painéis do carrossel.
