# Relatório — Carrossel Telegram no painel DSN-DASH

**Data:** 2026-11-25  
**Host Kibana:** `https://telegram.metodosdigitais.org` (space default)  
**Dashboard:** `nm-dash-telegram-vacinas-volume` — `[NM] Telegram — vacinas e volume`  
**Script:** [`scripts/build_nm_telegram_dashboard.py`](../../scripts/build_nm_telegram_dashboard.py)  
**Validação:** [`scripts/_validate_nm_telegram.py`](../../scripts/_validate_nm_telegram.py)

## Resumo

Foi criado um dashboard slim no Kibana do Telegram (dados em `chat_index`) com três gráficos no padrão NM, inserido como **4ª visão** do carrossel da landing (entre WhatsApp e os mapas), e atualizada a nota metodológica do painel para cinco visões.

A opção de replicar os dados no cluster ISC foi descartada: não há índices Telegram em `isc.metodosdigitais.org`.

## Atividades

1. **Inventário** do dash de referência `a4194760-dde7-11f1-a10e-e3664a919b6a` e do dash Telegram ISC `c81a3180-fc6d-11f0-807e-bf9b82510ab3`.
2. **Criação do dash slim** com painéis:
   - `nm-tg-vacinas-citadas` — Vacinas citadas (barras horizontais; taxonomia em `all_text`; ordenação desc por contagem; sem “Pneuma 10”).
   - `nm-tg-volume-over-time` — Volume de vídeos/mensagens coletados ao longo do tempo (linha em `strict_date`; série única de count).
   - `nm-tg-videos-mais-partilhados` — Vídeos mais partilhados (Lens original do a419, treemap/pie).
3. **Padrão visual NM:** cor `#269126`, eixos nomeados, `includeEmptyRows: false` no temporal, time picker `2020-01-01` → `now`.
4. **WordPress** ([`class-dsn-shortcode.php`](../../wp-content/plugins/dsn-dashboard/includes/class-dsn-shortcode.php)):
   - `KIBANA_G_BY_PLATFORM['telegram']`
   - `telegram_kibana_base()` / `telegram_embed()` (anônimo, sem `/s/public`)
   - Definição do slide Telegram após WhatsApp e antes dos mapas
5. **Nota do painel** ([`panel-intro.php`](../../wp-content/plugins/dsn-dashboard/templates/partials/panel-intro.php)): cinco visões; origem ISC vs host Telegram.
6. **Validação:** GET anônimo do dashboard OK; ordem do carrossel YT → IG → WA → Telegram → mapas.

### Embed público

```text
https://telegram.metodosdigitais.org/app/dashboards?auth_provider_hint=anonymous1#/view/nm-dash-telegram-vacinas-volume?embed=true&show-time-filter=true&_g=(refreshInterval:(pause:!t,value:0),time:(from:'2020-01-01T00:00:00.000Z',to:now))
```

### Artefatos

| Arquivo | Uso |
|---------|-----|
| `data/exports/nm_telegram_dashboard_map.json` | IDs, titles, embed URL |
| `data/exports/nm_telegram_dashboard_validation.json` | Checklist pós-criação |
| `data/exports/backups/tg_a419_*.json` / `tg_isc_*.json` | Backup das fontes |

## Ordem do carrossel (produção)

1. YouTube (ISC `/s/public`)
2. Instagram (ISC `/s/public`)
3. WhatsApp (ISC `/s/public`)
4. **Telegram** (`telegram.metodosdigitais.org`)
5. Mapas cobertura × desinformação (Leaflet local)

## Limitações

- Dados e dashboard ficam em **host Kibana separado** do ISC (~84M docs em `chat_index`).
- Stack Telegram em **Kibana 7.17** — não copiar saved objects cegamente para o ISC.
- Taxonomia de vacinas usa `all_text` (diferente dos campos YT/IG/WA); o visual NM está unificado.
- Contagens de vacinas no sort usam `query_string` aproximado (não o parser KQL completo do Lens).
- Embed Telegram exige `embed=true` **depois** do `#/view/...` (igual ISC); na query pré-hash o chrome do Kibana permanece visível.

## Recomendações

1. Se unificar hosts for prioridade: reindex/CCR de `chat_index` para o ISC + space `public`, e então apontar o slide para o fluxo NM → public como as demais plataformas.
2. Avaliar breakdown por título/URL do vídeo em vez de só `youtube_id` para legibilidade no carrossel.
3. Override opcional via `DSN_KIBANA_TELEGRAM_URL` se o host mudar.

## Critérios de conclusão

| Critério | Status |
|----------|--------|
| Dashboard slim com 3 gráficos NM | OK |
| Carrossel com Telegram entre WA e mapas | OK |
| Nota metodológica atualizada | OK |
| Embed anônimo validado | OK |
| Documentação de entrega | OK |
