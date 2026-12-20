# Relatório — Dashboards slim por plataforma + home carrossel NM

**Data:** 2026-03-10  
**Space:** `nm---space-de-testes`  
**Validação local:** `http://localhost:8080/`

## Atividades

### Dashboards `[NM]` recortados

| Plataforma | ID | Painéis finais |
|------------|----|----------------|
| YouTube | `fce8bb7f-7ee5-40ec-ba2c-85da02390e1e` | Vacinas citadas; Volume… ao longo do tempo; Links para outras plataformas; Links de redes sociais nas descrições |
| Instagram | `54783f04-9d09-4d12-9ae9-4c445877f991` | Hashtags; Volume… ao longo do tempo |
| WhatsApp | `d512d611-ca25-4b4c-8fa5-bb3d73c8ea24` | Vacinas citadas; Volume… ao longo do tempo |

- Removidos markdowns, métricas extras, tops, Discover e o Vega de frequência YouTube do layout do dash.
- WhatsApp: criado Lens novo de **Volume** (série temporal no índice `whatsapp`); **Vacinas citadas** reutiliza o Lens de barras existente.
- Instagram: **Hashtags** = painel “Top 10 Hashtags mais usadas” renomeado (substituto temporário de Vacinas citadas).
- Originais em `/s/public` intactos (YouTube 28 / Instagram 14 / WhatsApp 24 painéis).

### Home WordPress

- [landing.php](../../wp-content/plugins/dsn-dashboard/templates/landing.php): slot `#painel` usa `page=plataforma`.
- `http://localhost:8080/`, `/inicio/` e `/por-plataforma/` servem o carrossel NM (iframes via `localhost:5602`).

### Scripts

- Inventário: `data/exports/nm_panels_inventory.json`
- Recorte: `scripts/slim_nm_platform_dashboards.py`

## Validação

- API: títulos e contagens de painéis `[NM]` conferem com a allowlist.
- Originais públicos sem prefixo `[NM]`.
- HTML local: IDs NM + `localhost:5602` + títulos das plataformas presentes.

## Limitações

1. Embed NM depende do proxy `node scripts/kibana-embed-proxy.mjs` + credenciais `.env` (space sem anonymous).
2. Instagram ainda não tem “Vacinas citadas”; Hashtags é substituto temporário.
3. Volume WhatsApp é série simples de contagem; não é o antigo TSVB/Lens multi-vacina no tempo.
4. Produção (InfinityFree) **não** foi atualizada neste passo.

## Recomendações

1. Revisar visualmente os 3 dashs no Kibana autenticado e o carrossel em `http://localhost:8080/`.
2. Quando aprovado: publicar plugin no InfinityFree e decidir se os dashs sobem para `/s/public` (ou liberar anonymous no space NM).
3. Reintroduzir frequência de termos YouTube só se voltar à allowlist do produto.
