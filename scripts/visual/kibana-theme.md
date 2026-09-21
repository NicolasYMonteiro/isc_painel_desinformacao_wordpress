# Kibana — tema claro (TASK-V10 / RNF-005)

Força o Kibana 8.x a renderizar **sempre claro** no host institucional e nos embeds.

## 1. `docker/kibana/kibana.yml`

```yaml
uiSettings.overrides:
  "theme:darkMode": false
```

Reiniciar o container `dsn-kibana` após alterar o yml.

## 2. Query string dos iframes

Todos os `embed_path` (PHP + seed) usam:

```
?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true&_g=...
```

Fontes:

- `DSN_Mosaic::embed_path()` — `class-dsn-mosaic.php`
- `DSN_Shortcode::kibana_embed_path()` — `class-dsn-shortcode.php`
- `embed_path()` — `scripts/seed/setup_kibana.py`

## 3. Vega (saved objects)

`scripts/seed/setup_kibana.py` define tokens alinhados ao host:

| Token | Valor | Uso |
|-------|-------|-----|
| `VEGA_BG` | `#FFFFFF` | fundo do gráfico |
| `VEGA_FG` | `#333333` | eixos / título |
| `VEGA_FG_SOFT` | `#555555` | legenda |
| `VEGA_ACCENT` | `#1351B4` | série (primary DSGov) |
| `VEGA_AXIS` | `#CCCCCC` | domínio / ticks |
| `VEGA_GRID` | `#F0F0F0` | grid |

Após mudar tokens: `py -3 scripts/seed/setup_kibana.py` (reescreve visualizations).

## 6. Tamanho no painel

Causa do “carimbo” no canto: plot menor que o painel, **ou** plot+padding maior
que a área útil (Kibana escala ↓ e sobra margem).

Solução atual (embed 1280):
- `hidePanelTitles: false` (títulos dos painéis visíveis)
- `useMargins: false`
- painéis mosaico `h:20` (~400px; ~40px de chrome do título)
- plot half `550×300` / full `1170×300` (cabe na área útil sob o título)
