# Relatório — Identidade visual dos 3 dashboards Kibana (NM → public) + WordPress

**Data:** 2026-11-12  
**Spaces:** `nm---space-de-testes`, `public`  
**Cor padrão:** `#269126`  
**Validação:** `data/exports/nm_vis_validation_20261112.json` — **62 PASS / 0 FAIL**

## Atividades

### 0. Auditoria
Inventário fresco em [`data/exports/nm_vis_audit_20261112.json`](../../data/exports/nm_vis_audit_20261112.json).

| Plataforma | Painéis (NM/public) | Frequência termos |
|------------|---------------------|-------------------|
| YouTube | 5 | Sim (Vega) |
| Instagram | 2 | Não |
| WhatsApp | 2 | Não |

### 1. Backup
- NDJSON em `data/exports/backups/` (NM + public + Vega).
- Cópias no space NM:
  - YouTube `ac8bf288-7a45-4e81-a5fa-335820cb5343`
  - Instagram `c7fa0bcf-9f78-40df-8ceb-747288d38f9a`
  - WhatsApp `264b402b-25ba-4dc7-853a-0e9d10f60c0c`
  - Vega `e6fbbe91-39d4-4b01-948e-c16ca7bfcd9d`
- Mapa: [`data/exports/backups/backup_id_map_20261112.json`](../../data/exports/backups/backup_id_map_20261112.json).

### 2. Cópias de trabalho `[NM][VIS]` + time range
| Plataforma | ID VIS | Campo data | from → to |
|------------|--------|------------|-----------|
| YouTube | `ad43c88b-4c88-4aca-88dc-28bfc8482c58` | `upload_date` | 2005-04-24 → 2026-05-03 |
| Instagram | `aee09750-d8c7-458d-8822-21373fa2a774` | `taken_at_iso` | 2011-08-30 → 2026-09-11 |
| WhatsApp | `4dea803b-7968-4c91-9cc8-75e5f59d2b7b` | `timestamp` | 2025-05-23 → 2026-10-31 |

`timeRestore=true` gravado nos dashs VIS, NM canônicos e public.

### 3–4. Identidade visual + nulos + temporais
- Cor `#269126` nas séries Lens (`yConfig`).
- Títulos explícitos; eixos X/Y visíveis com labels (`Vacina`/`Termo`/`Plataforma`/`Tempo` × `Citações`/`Quantidade`).
- Filtros com contagem 0 removidos (WA 15, YT 14, IG 16 vacinas com valor > 0).
- Temporais convertidos para **linha**; `includeEmptyRows=false`.
- Vega YT: cor única `#269126`; eixos Termo/Quantidade; margem esquerda reduzida (`padding.left=8`, `xscale` de 220→158).

### 5. Promoção public (IDs estáveis)
Atualização **in-place** (sem troca de ID no WordPress):

| Plataforma | ID public |
|------------|-----------|
| YouTube | `a2aa67ea-42eb-435a-9a7b-43e56da24df3` |
| Instagram | `7cf8cbd7-ea66-40de-82a3-459ac7f02eb2` |
| WhatsApp | `16b5932a-e11a-468c-a9ee-6c2f92818312` |
| Vega | `5abf552e-3350-45af-a5bc-ffe23682b877` |

Originais legados **não** alterados. Dashboards NM canônicos sincronizados a partir das cópias VIS (após backup).

### 6. WordPress
[`class-dsn-shortcode.php`](../../wp-content/plugins/dsn-dashboard/includes/class-dsn-shortcode.php): `KIBANA_G_BY_PLATFORM` com `_g` min→max por slide.  
[`class-dsn-mosaic.php`](../../wp-content/plugins/dsn-dashboard/components/class-dsn-mosaic.php): união aproximada para mosaico legado.

### 7. Validação
Script [`scripts/_validate_vis_identity.py`](../../scripts/_validate_vis_identity.py): backups, timeRestore, títulos, eixos, cor, linha temporal, Vega, constantes WP — **62/62 PASS**.

### 8. Documentação
- Padrão atualizado: [`docs/08-visual/padrao-qualidade-graficos-nm.md`](../08-visual/padrao-qualidade-graficos-nm.md).
- Pipeline: [`scripts/nm_vis_identity.py`](../../scripts/nm_vis_identity.py).

## Limitações

1. Min/max de tempo são **absolutos** recalculáveis; após novos loads, reexecutar `py -3 scripts/nm_vis_identity.py time` (e atualizar WP/`timeRestore`).
2. Gaps no **meio** da série temporal ainda podem aparecer; a regra aplicada evita estender o eixo além de min/max e remove categorias zeradas.
3. Contagens de filtros Lens usam `query_string`/`multi_match` no ES e podem diferir levemente do KQL do Lens no Kibana.
4. Painel YouTube “Links de redes sociais nas descrições…” permanece como visualization `metrics` (não Lens); não recebeu `yConfig` Lens — título foi normalizado.
5. WhatsApp com janela completa exibe 15 vacinas > 0 (não apenas 6); em janelas curtas o número cai — o drop-zero depende da janela ativa no time picker.

## Recomendações

1. Revisar visualmente no Kibana autenticado os 3 dashs public e o Vega de frequência.
2. Publicar o plugin WordPress atualizado (InfinityFree / ambiente de produção) para o `_g` por plataforma valer nos iframes.
3. Após novos loads de dados: `nm_vis_identity.py time` + atualizar `KIBANA_G_BY_PLATFORM` e `timeFrom`/`timeTo`.
4. Para rollback: importar NDJSON de `data/exports/backups/` ou abrir os dashs `[BACKUP-20261112]` no space NM.

## URLs de verificação

- YouTube: `https://isc.metodosdigitais.org/s/public/app/dashboards#/view/a2aa67ea-42eb-435a-9a7b-43e56da24df3`
- Instagram: `https://isc.metodosdigitais.org/s/public/app/dashboards#/view/7cf8cbd7-ea66-40de-82a3-459ac7f02eb2`
- WhatsApp: `https://isc.metodosdigitais.org/s/public/app/dashboards#/view/16b5932a-e11a-468c-a9ee-6c2f92818312`
