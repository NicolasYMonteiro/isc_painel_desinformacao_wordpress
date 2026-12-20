"""
Cria Data View e dashboards Vega (Kibana 8) embedáveis.
IDs: dsn-by-theme, dsn-theme-engagement, dsn-by-platform, dsn-by-platform-year

Usa Vega em vez de visualizations aggs legadas — estas quebram no 8.15
(TypeError reading 'mode') e deixam o iframe em loading eterno.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

KIBANA = "http://localhost:5601"
H = {"Content-Type": "application/json", "kbn-xsrf": "true"}

# Tokens alinhados ao host claro (--dsn-*) — V10 / RNF-005
VEGA_BG = "#FFFFFF"
VEGA_FG = "#333333"
VEGA_FG_SOFT = "#555555"
VEGA_ACCENT = "#269126"
VEGA_LINE = "#005C00"
VEGA_HEAT_LOW = "#E7F6E4"
VEGA_HEAT_HIGH = "#005C00"
VEGA_AXIS = "#CCCCCC"
VEGA_GRID = "#F0F0F0"

# Janela alinhada ao seed 2021–2024 (Rison para _g na URL de embed)
EMBED_G = (
    "(filters:!(),refreshInterval:(pause:!t,value:0),"
    "time:(from:'2021-01-01T00:00:00.000Z',to:'2025-01-01T00:00:00.000Z'))"
)


def _vega_config() -> dict:
    return {
        "view": {"stroke": None},
        "background": VEGA_BG,
        "axis": {
            "labelFontSize": 11,
            "titleFontSize": 12,
            "labelColor": VEGA_FG,
            "titleColor": VEGA_FG,
            "domainColor": VEGA_AXIS,
            "tickColor": VEGA_AXIS,
            "gridColor": VEGA_GRID,
            "grid": True,
        },
        "title": {"color": VEGA_FG, "fontSize": 13},
        "legend": {"labelColor": VEGA_FG_SOFT, "titleColor": VEGA_FG},
        "text": {"color": VEGA_FG, "fontSize": 11},
        # Kibana: evita banner amarelo quando width/height são ignorados pelo fit
        "kibana": {"hideWarnings": True},
    }


def _plot_frame(
    width: int | None = None,
    height: int | None = None,
    *,
    left: int = 68,
    bottom: int = 36,
    right: int = 16,
    top: int = 6,
    min_width: int = 0,
    min_height: int = 0,
) -> dict:
    """
    Frame Vega que acompanha o painel do Kibana (autosize fit / container).

    width, height, min_width e min_height ficam na assinatura para os
    chamadores; o tamanho efetivo é o do painel, para a série ocupar o card.
    """
    padding = {"left": left, "right": right, "top": top, "bottom": bottom}
    # O painel do Kibana é maior que o plot fixo; container faz a série ocupar o card.
    return {
        "autosize": {"type": "fit", "contains": "padding", "resize": True},
        "width": "container",
        "height": "container",
        "padding": padding,
    }


def _spec_param(spec: str | dict) -> str:
    """Kibana 8.15 espera params.spec como string JSON (objeto quebra o render)."""
    return spec if isinstance(spec, str) else json.dumps(spec)


def _field_axis_title(field: str) -> str:
    return {
        "theme": "Tema",
        "platform": "Plataforma",
        "year": "Ano",
        "uf": "UF",
        "region": "Região",
    }.get(field, field)


def api(method: str, path: str, body: dict | None = None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(f"{KIBANA}{path}", data=data, headers=H, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} -> {e.code}: {err[:600]}") from e


def wait():
    for i in range(120):
        try:
            urllib.request.urlopen(f"{KIBANA}/api/status", timeout=5)
            print(f"Kibana up (attempt {i+1})")
            return
        except Exception:
            time.sleep(3)
    raise SystemExit("Kibana timeout")


def ensure_data_view():
    try:
        api(
            "POST",
            "/api/data_views/data_view",
            {
                "data_view": {
                    "id": "desinfo_events",
                    "title": "desinfo_events",
                    "name": "Desinfo Events",
                    "timeFieldName": "timestamp",
                },
                "override": True,
            },
        )
        print("OK data view desinfo_events")
    except RuntimeError as e:
        if "409" in str(e) or "exists" in str(e).lower() or "already" in str(e).lower():
            print("data view exists")
        else:
            try:
                api("DELETE", "/api/data_views/data_view/desinfo_events")
            except Exception:
                pass
            api(
                "POST",
                "/api/data_views/data_view",
                {
                    "data_view": {
                        "id": "desinfo_events",
                        "title": "desinfo_events",
                        "name": "Desinfo Events",
                        "timeFieldName": "timestamp",
                    }
                },
            )
            print("OK data view recreated")


def ensure_index_pattern_so():
    body = {
        "attributes": {
            "title": "desinfo_events",
            "timeFieldName": "timestamp",
        },
    }
    api("POST", "/api/saved_objects/index-pattern/desinfo_events?overwrite=true", body)
    print("OK index-pattern SO")


def _time_filters(*extra):
    filters = [
        {
            "range": {
                "timestamp": {
                    "gte": "2021-01-01T00:00:00.000Z",
                    "lte": "2025-01-01T00:00:00.000Z",
                }
            }
        }
    ]
    filters.extend(extra)
    return {"bool": {"filter": filters}}


def vega_terms_spec(
    field: str,
    title: str,
    metric: str = "count",
    theme_filter: str | None = None,
    platform_filter: str | None = None,
    width: int = 720,
    height: int = 360,
    size: int = 15,
) -> str:
    """Vega-Lite horizontal bar against ES terms agg."""
    if metric == "sum":
        aggs = {
            "cats": {
                "terms": {"field": field, "size": size, "order": {"eng": "desc"}},
                "aggs": {"eng": {"sum": {"field": "engagement_count"}}},
            }
        }
        x_field = "eng.value"
        x_title = "Engajamento (soma)"
    else:
        aggs = {"cats": {"terms": {"field": field, "size": size}}}
        x_field = "doc_count"
        x_title = "Menções"

    body: dict = {"size": 0, "aggs": aggs}
    use_context = theme_filter is None and platform_filter is None
    extras = []
    if theme_filter:
        extras.append({"term": {"theme": theme_filter}})
    if platform_filter:
        extras.append({"term": {"platform": platform_filter}})
    if extras:
        body["query"] = _time_filters(*extras)

    url: dict = {"index": "desinfo_events", "body": body}
    if use_context:
        url["%context%"] = True
        url["%timefield%"] = "timestamp"

    y_enc = {
        "field": "key",
        "type": "nominal",
        # Ordem do terms agg (doc_count desc); null evita warning de sort em layer
        "sort": None,
        "axis": {"title": _field_axis_title(field), "labelLimit": 140},
    }
    x_enc = {
        "field": x_field,
        "type": "quantitative",
        "axis": {"title": x_title, "format": ",.0f", "grid": True},
        "scale": {"nice": True},
    }
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "url": url,
            "format": {"property": "aggregations.cats.buckets"},
        },
        **_plot_frame(width, height, left=100, bottom=36, right=40),
        "encoding": {"y": y_enc, "x": x_enc},
        "layer": [
            {
                "mark": {"type": "bar", "tooltip": True, "cornerRadiusEnd": 2},
                "encoding": {"color": {"value": VEGA_ACCENT}},
            },
            {
                "mark": {
                    "type": "text",
                    "align": "left",
                    "baseline": "middle",
                    "dx": 4,
                    "color": VEGA_FG,
                    "fontSize": 11,
                    "fontWeight": 700,
                },
                "encoding": {
                    "text": {"field": x_field, "type": "quantitative", "format": ",.0f"},
                },
            },
        ],
        "config": _vega_config(),
    }
    return json.dumps(spec)


def vega_line_monthly_spec(
    title: str,
    theme_filter: str | None = None,
    platform_filter: str | None = None,
    width: int = 900,
    height: int = 200,
) -> str:
    extras = []
    if theme_filter:
        extras.append({"term": {"theme": theme_filter}})
    if platform_filter:
        extras.append({"term": {"platform": platform_filter}})
    body = {
        "size": 0,
        "query": _time_filters(*extras),
        "aggs": {
            "months": {
                "date_histogram": {
                    "field": "timestamp",
                    "calendar_interval": "month",
                    "min_doc_count": 0,
                }
            }
        },
    }
    # Em painéis estreitos, menos rótulos para não sobrepor.
    label_step = 6 if width < 600 else 3
    x_enc = {
        "field": "key_as_string",
        "type": "temporal",
        "axis": {"title": "Mês", "format": "%b/%y", "labelAngle": -35, "grid": True},
    }
    y_enc = {
        "field": "doc_count",
        "type": "quantitative",
        "axis": {"title": "Menções", "format": ",.0f", "grid": True},
        # Folga no topo para os rótulos dos pontos
        "scale": {"nice": True, "zero": True},
    }
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "url": {"index": "desinfo_events", "body": body},
            "format": {"property": "aggregations.months.buckets"},
        },
        "transform": [{"window": [{"op": "row_number", "as": "_i"}]}],
        **_plot_frame(width, height, left=52, bottom=48, right=12, top=22),
        "encoding": {"x": x_enc, "y": y_enc},
        "layer": [
            {
                "mark": {
                    "type": "line",
                    "point": {"filled": True, "size": 45},
                    "tooltip": True,
                    "color": VEGA_LINE,
                },
            },
            {
                "transform": [
                    {
                        "filter": (
                            f"datum.doc_count > 0 && datum._i % {label_step} === 1"
                        )
                    }
                ],
                "mark": {
                    "type": "text",
                    "dy": -10,
                    "fontSize": 9,
                    "fontWeight": 600,
                    "color": VEGA_FG,
                },
                "encoding": {
                    "text": {
                        "field": "doc_count",
                        "type": "quantitative",
                        "format": ",.0f",
                    },
                },
            },
        ],
        "config": _vega_config(),
    }
    return json.dumps(spec)


def vega_heatmap_theme_year_spec(title: str, platform_filter: str, width: int = 280, height: int = 200) -> str:
    body = {
        "size": 0,
        "query": _time_filters({"term": {"platform": platform_filter}}),
        "aggs": {
            "themes": {
                "terms": {"field": "theme", "size": 8},
                "aggs": {"years": {"terms": {"field": "year", "size": 4}}},
            }
        },
    }
    # Flatten nested buckets into rows via Vega transform
    x_enc = {
        "field": "year",
        "type": "ordinal",
        "axis": {"title": "Ano"},
    }
    y_enc = {
        "field": "key",
        "type": "nominal",
        "axis": {"title": "Tema"},
    }
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "url": {"index": "desinfo_events", "body": body},
            "format": {"property": "aggregations.themes.buckets"},
        },
        "transform": [
            {"flatten": ["years.buckets"]},
            {"calculate": "datum['years.buckets'].key", "as": "year"},
            {"calculate": "datum['years.buckets'].doc_count", "as": "count"},
        ],
        **_plot_frame(width, height, left=58, bottom=28, right=24, top=8),
        "encoding": {"x": x_enc, "y": y_enc},
        "layer": [
            {
                "mark": {"type": "rect", "tooltip": True},
                "encoding": {
                    "color": {
                        "field": "count",
                        "type": "quantitative",
                        "scale": {"range": [VEGA_HEAT_LOW, VEGA_HEAT_HIGH]},
                        "legend": {"title": "Menções"},
                    },
                },
            },
            {
                "mark": {
                    "type": "text",
                    "fontSize": 10,
                    "fontWeight": 600,
                },
                "encoding": {
                    "text": {"field": "count", "type": "quantitative", "format": ",.0f"},
                    "color": {
                        "condition": {"test": "datum.count >= 900", "value": "#F5F5F5"},
                        "value": VEGA_FG,
                    },
                },
            },
        ],
        "config": _vega_config(),
    }
    return json.dumps(spec)


def upsert_vega_visualization(
    vid: str,
    title: str,
    field: str | None = None,
    metric: str = "count",
    *,
    theme_filter: str | None = None,
    platform_filter: str | None = None,
    line_monthly: bool = False,
    width: int = 720,
    height: int = 360,
    size: int = 15,
):
    if line_monthly:
        spec = vega_line_monthly_spec(
            title,
            theme_filter=theme_filter,
            platform_filter=platform_filter,
            width=width,
            height=height,
        )
    else:
        assert field is not None
        spec = vega_terms_spec(
            field,
            title,
            metric,
            theme_filter=theme_filter,
            platform_filter=platform_filter,
            width=width,
            height=height,
            size=size,
        )
    vis_state = {
        "title": title,
        "type": "vega",
        "params": {"spec": _spec_param(spec)},
        "aggs": [],
    }
    body = {
        "attributes": {
            "title": title,
            "visState": json.dumps(vis_state),
            "uiStateJSON": "{}",
            "description": "DSN-DASH seed ficticio (Vega)",
            "version": 1,
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": json.dumps(
                    {
                        "query": {"query": "", "language": "kuery"},
                        "filter": [],
                    }
                )
            },
        },
        "references": [],
    }
    status, _ = api("POST", f"/api/saved_objects/visualization/{vid}?overwrite=true", body)
    print("viz", vid, status)


def upsert_dashboard(did: str, title: str, viz_id: str):
    panels = [
        {
            "version": "8.15.0",
            "type": "visualization",
            "gridData": {"x": 0, "y": 0, "w": 48, "h": 20, "i": "1"},
            "panelIndex": "1",
            "embeddableConfig": {},
            "panelRefName": "panel_1",
        }
    ]
    body = {
        "attributes": {
            "title": title,
            "hits": 0,
            "description": "DSN-DASH",
            "panelsJSON": json.dumps(panels),
            "optionsJSON": json.dumps({"useMargins": False, "hidePanelTitles": False}),
            "version": 1,
            "timeRestore": True,
            "timeFrom": "2021-01-01T00:00:00.000Z",
            "timeTo": "2025-01-01T00:00:00.000Z",
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": json.dumps(
                    {"query": {"query": "", "language": "kuery"}, "filter": []}
                )
            },
        },
        "references": [
            {"name": "panel_1", "type": "visualization", "id": viz_id},
        ],
    }
    status, _ = api("POST", f"/api/saved_objects/dashboard/{did}?overwrite=true", body)
    print("dashboard", did, status)



def upsert_multi_panel_dashboard(did: str, title: str, panels_spec: list[dict]):
    """RNF-003: um dashboard com N painéis (1 iframe no host).

    panels_spec: [{viz_id, x, y, w, h}, ...]
    """
    panels = []
    refs = []
    for i, pspec in enumerate(panels_spec, start=1):
        pid = str(i)
        panels.append(
            {
                "version": "8.15.0",
                "type": "visualization",
                "gridData": {
                    "x": pspec["x"],
                    "y": pspec["y"],
                    "w": pspec["w"],
                    "h": pspec["h"],
                    "i": pid,
                },
                "panelIndex": pid,
                "embeddableConfig": {},
                "panelRefName": f"panel_{pid}",
            }
        )
        refs.append(
            {"name": f"panel_{pid}", "type": "visualization", "id": pspec["viz_id"]}
        )
    body = {
        "attributes": {
            "title": title,
            "hits": 0,
            "description": "DSN-DASH mosaico multi-painel",
            "panelsJSON": json.dumps(panels),
            "optionsJSON": json.dumps({"useMargins": False, "hidePanelTitles": False}),
            "version": 1,
            "timeRestore": True,
            "timeFrom": "2021-01-01T00:00:00.000Z",
            "timeTo": "2025-01-01T00:00:00.000Z",
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": json.dumps(
                    {"query": {"query": "", "language": "kuery"}, "filter": []}
                )
            },
        },
        "references": refs,
    }
    status, _ = api("POST", f"/api/saved_objects/dashboard/{did}?overwrite=true", body)
    print("dashboard", did, status, f"({len(panels)} panels)")


def upsert_mosaic_theme_pattern_a(theme: str, title_pt: str, slug: str):
    """Padrão A — linha + barras plataforma + barras UF filtrados ao tema.

    Grid total h≈30 (∼600px). Plots dimensionados à área útil do painel
    (h×20 − ∼40px título) para evitar scroll em .vgaVis__wrapper.
    """
    upsert_vega_visualization(
        f"viz-mosaic-{slug}-line",
        f"{title_pt} — serie mensal",
        line_monthly=True,
        theme_filter=theme,
        width=900,
        height=150,
    )
    upsert_vega_visualization(
        f"viz-mosaic-{slug}-platform",
        f"{title_pt} — por plataforma",
        "platform",
        theme_filter=theme,
        width=400,
        height=170,
        size=4,
    )
    upsert_vega_visualization(
        f"viz-mosaic-{slug}-uf",
        f"{title_pt} — top UF",
        "uf",
        theme_filter=theme,
        width=400,
        height=170,
        size=8,
    )
    upsert_multi_panel_dashboard(
        f"dsn-mosaic-{slug}",
        f"DSN Mosaic {title_pt}",
        [
            {"viz_id": f"viz-mosaic-{slug}-line", "x": 0, "y": 0, "w": 48, "h": 14},
            {"viz_id": f"viz-mosaic-{slug}-platform", "x": 0, "y": 14, "w": 24, "h": 16},
            {"viz_id": f"viz-mosaic-{slug}-uf", "x": 24, "y": 14, "w": 24, "h": 16},
        ],
    )


def vega_donut_platform_spec(title: str, width: int = 320, height: int = 220) -> str:
    body = {
        "size": 0,
        "query": {
            "bool": {
                "filter": [
                    {
                        "range": {
                            "timestamp": {
                                "gte": "2021-01-01T00:00:00.000Z",
                                "lte": "2025-01-01T00:00:00.000Z",
                            }
                        }
                    }
                ]
            }
        },
        "aggs": {"cats": {"terms": {"field": "platform", "size": 4}}},
    }
    frame = _plot_frame(width, height, left=16, bottom=56, right=16, top=12)
    outer_r = 120
    inner_r = 68
    label_r = int((inner_r + outer_r) / 2)

    theta = {
        "field": "doc_count",
        "type": "quantitative",
        "stack": True,
    }
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "url": {"index": "desinfo_events", "body": body},
            "format": {"property": "aggregations.cats.buckets"},
        },
        "transform": [
            {"joinaggregate": [{"op": "sum", "field": "doc_count", "as": "total"}]},
            {
                "calculate": "format(datum.doc_count / datum.total, '.0%')",
                "as": "pct",
            },
            {
                "calculate": "format(datum.doc_count, ',.0f') + ' (' + datum.pct + ')'",
                "as": "value_pct",
            },
        ],
        **frame,
        "encoding": {
            "theta": theta,
            "color": {
                "field": "key",
                "type": "nominal",
                "scale": {"range": ["#005C00", "#269126", "#4DA34D", "#8FCB86"]},
                "legend": {
                    "title": "Plataforma",
                    "orient": "bottom",
                    "direction": "horizontal",
                    "columns": 2,
                    "labelLimit": 120,
                },
            },
        },
        "layer": [
            {
                "mark": {
                    "type": "arc",
                    "tooltip": True,
                    "innerRadius": inner_r,
                    "outerRadius": outer_r,
                    "padAngle": 0.02,
                },
                "encoding": {
                    "tooltip": [
                        {"field": "key", "type": "nominal", "title": "Plataforma"},
                        {
                            "field": "doc_count",
                            "type": "quantitative",
                            "title": "Menções",
                            "format": ",.0f",
                        },
                        {"field": "pct", "type": "nominal", "title": "Share"},
                    ],
                },
            },
            {
                "mark": {
                    "type": "text",
                    "radius": label_r,
                    "fontSize": 12,
                    "fontWeight": 700,
                    "fill": "#FFFFFF",
                },
                "encoding": {
                    "text": {"field": "value_pct", "type": "nominal"},
                },
            },
        ],
        "config": _vega_config(),
    }
    return json.dumps(spec)


def vega_line_global_spec(title: str, width: int = 420, height: int = 200) -> str:
    body = {
        "size": 0,
        "query": {
            "bool": {
                "filter": [
                    {
                        "range": {
                            "timestamp": {
                                "gte": "2021-01-01T00:00:00.000Z",
                                "lte": "2025-01-01T00:00:00.000Z",
                            }
                        }
                    }
                ]
            }
        },
        "aggs": {
            "months": {
                "date_histogram": {
                    "field": "timestamp",
                    "calendar_interval": "month",
                    "min_doc_count": 0,
                }
            }
        },
    }
    label_step = 6 if width < 600 else 3
    x_enc = {
        "field": "key_as_string",
        "type": "temporal",
        "axis": {"title": "Mês", "format": "%b/%y", "labelAngle": -35, "grid": True},
    }
    y_enc = {
        "field": "doc_count",
        "type": "quantitative",
        "axis": {"title": "Menções", "format": ",.0f", "grid": True},
        "scale": {"nice": True, "zero": True},
    }
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "url": {"index": "desinfo_events", "body": body},
            "format": {"property": "aggregations.months.buckets"},
        },
        "transform": [{"window": [{"op": "row_number", "as": "_i"}]}],
        **_plot_frame(width, height, left=52, bottom=48, right=12, top=22),
        "encoding": {"x": x_enc, "y": y_enc},
        "layer": [
            {
                "mark": {
                    "type": "line",
                    "point": {"filled": True, "size": 45},
                    "tooltip": True,
                    "color": VEGA_LINE,
                },
            },
            {
                "transform": [
                    {
                        "filter": (
                            f"datum.doc_count > 0 && datum._i % {label_step} === 1"
                        )
                    }
                ],
                "mark": {
                    "type": "text",
                    "dy": -10,
                    "fontSize": 9,
                    "fontWeight": 600,
                    "color": VEGA_FG,
                },
                "encoding": {
                    "text": {
                        "field": "doc_count",
                        "type": "quantitative",
                        "format": ",.0f",
                    },
                },
            },
        ],
        "config": _vega_config(),
    }
    return json.dumps(spec)


def vega_region_bars_spec(title: str, width: int = 420, height: int = 220) -> str:
    """Barras por macrorregiao via script terms (fallback do mapa)."""
    script = """
String uf = doc.containsKey('uf') && doc['uf'].size()!=0 ? doc['uf'].value : '';
if (['AC','AP','AM','PA','RO','RR','TO'].contains(uf)) return 'N';
if (['AL','BA','CE','MA','PB','PE','PI','RN','SE'].contains(uf)) return 'NE';
if (['DF','GO','MT','MS'].contains(uf)) return 'CO';
if (['ES','MG','RJ','SP'].contains(uf)) return 'SE';
if (['PR','RS','SC'].contains(uf)) return 'S';
return 'OUTRO';
"""
    body = {
        "size": 0,
        "query": {
            "bool": {
                "filter": [
                    {
                        "range": {
                            "timestamp": {
                                "gte": "2021-01-01T00:00:00.000Z",
                                "lte": "2025-01-01T00:00:00.000Z",
                            }
                        }
                    }
                ]
            }
        },
        "aggs": {
            "cats": {
                "terms": {
                    "script": {"source": script, "lang": "painless"},
                    "size": 6,
                }
            }
        },
    }
    y_enc = {
        "field": "key",
        "type": "nominal",
        "sort": None,
        "axis": {"title": "Região"},
    }
    x_enc = {
        "field": "doc_count",
        "type": "quantitative",
        "axis": {"title": "Menções", "format": ",.0f", "grid": True},
        "scale": {"nice": True},
    }
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {
            "url": {"index": "desinfo_events", "body": body},
            "format": {"property": "aggregations.cats.buckets"},
        },
        **_plot_frame(width, height, left=56, bottom=40, right=52),
        "encoding": {"y": y_enc, "x": x_enc},
        "layer": [
            {
                "mark": {"type": "bar", "tooltip": True, "cornerRadiusEnd": 2},
                "encoding": {"color": {"value": VEGA_ACCENT}},
            },
            {
                "mark": {
                    "type": "text",
                    "align": "left",
                    "baseline": "middle",
                    "dx": 4,
                    "color": VEGA_FG,
                    "fontSize": 11,
                    "fontWeight": 700,
                },
                "encoding": {
                    "text": {
                        "field": "doc_count",
                        "type": "quantitative",
                        "format": ",.0f",
                    },
                },
            },
        ],
        "config": _vega_config(),
    }
    return json.dumps(spec)


def upsert_vega_raw(vid: str, title: str, spec_json: str):
    vis_state = {
        "title": title,
        "type": "vega",
        "params": {"spec": _spec_param(spec_json)},
        "aggs": [],
    }
    body = {
        "attributes": {
            "title": title,
            "visState": json.dumps(vis_state),
            "uiStateJSON": "{}",
            "description": "DSN-DASH mosaico",
            "version": 1,
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": json.dumps(
                    {"query": {"query": "", "language": "kuery"}, "filter": []}
                )
            },
        },
        "references": [],
    }
    status, _ = api("POST", f"/api/saved_objects/visualization/{vid}?overwrite=true", body)
    print("viz", vid, status)


def upsert_mosaic_pattern_c():
    """T1 — barras por tema + linha global + donut plataforma."""
    upsert_vega_visualization(
        "viz-mosaic-t1-themes",
        "Volume por tema",
        "theme",
        width=1100,
        height=260,
        size=12,
    )
    upsert_vega_raw(
        "viz-mosaic-t1-line",
        "Evolucao total mensal",
        vega_line_global_spec("Evolucao total mensal", width=500, height=240),
    )
    upsert_vega_raw(
        "viz-mosaic-t1-donut",
        "Share por plataforma",
        vega_donut_platform_spec("Share por plataforma", width=500, height=240),
    )
    upsert_multi_panel_dashboard(
        "dsn-mosaic-t1",
        "DSN Mosaic T1",
        [
            {"viz_id": "viz-mosaic-t1-themes", "x": 0, "y": 0, "w": 48, "h": 18},
            {"viz_id": "viz-mosaic-t1-line", "x": 0, "y": 18, "w": 24, "h": 18},
            {"viz_id": "viz-mosaic-t1-donut", "x": 24, "y": 18, "w": 24, "h": 18},
        ],
    )


def upsert_mosaic_pattern_d():
    """T4 — regioes + top UF + linha nacional."""
    upsert_vega_raw(
        "viz-mosaic-t4-regions",
        "Eventos por macrorregiao",
        vega_region_bars_spec("Eventos por macrorregiao"),
    )
    upsert_vega_visualization(
        "viz-mosaic-t4-uf",
        "Top 10 UF",
        "uf",
        width=420,
        height=220,
        size=10,
    )
    upsert_vega_raw(
        "viz-mosaic-t4-line",
        "Serie mensal nacional",
        vega_line_global_spec("Serie mensal nacional", width=880, height=180),
    )
    upsert_multi_panel_dashboard(
        "dsn-mosaic-t4",
        "DSN Mosaic T4",
        [
            {"viz_id": "viz-mosaic-t4-regions", "x": 0, "y": 0, "w": 24, "h": 12},
            {"viz_id": "viz-mosaic-t4-uf", "x": 24, "y": 0, "w": 24, "h": 12},
            {"viz_id": "viz-mosaic-t4-line", "x": 0, "y": 12, "w": 48, "h": 12},
        ],
    )


def upsert_mosaic_platform_pattern_b(platform: str, title_pt: str, slug: str):
    """Padrão B — linha + heatmap tema×ano + barras temas.

    Grid total h≈34 (∼680px). Plots cabem na área útil — sem scroll interno.
    """
    upsert_vega_visualization(
        f"viz-mosaic-{slug}-line",
        f"{title_pt} — serie mensal",
        line_monthly=True,
        platform_filter=platform,
        width=520,
        height=150,
    )
    upsert_vega_raw(
        f"viz-mosaic-{slug}-heat",
        f"{title_pt} — tema x ano",
        vega_heatmap_theme_year_spec(
            f"{title_pt} — tema x ano",
            platform,
            width=160,
            height=150,
        ),
    )
    upsert_vega_visualization(
        f"viz-mosaic-{slug}-themes",
        f"{title_pt} — top temas",
        "theme",
        platform_filter=platform,
        width=800,
        height=180,
        size=8,
    )
    upsert_multi_panel_dashboard(
        f"dsn-mosaic-{slug}",
        f"DSN Mosaic {title_pt}",
        [
            {"viz_id": f"viz-mosaic-{slug}-line", "x": 0, "y": 0, "w": 32, "h": 16},
            {"viz_id": f"viz-mosaic-{slug}-heat", "x": 32, "y": 0, "w": 16, "h": 16},
            {"viz_id": f"viz-mosaic-{slug}-themes", "x": 0, "y": 16, "w": 48, "h": 18},
        ],
    )


def upsert_mosaic_pattern_c_plataforma():
    """P1 — barras por plataforma + linha + donut (angulo plataforma)."""
    upsert_vega_visualization(
        "viz-mosaic-p1-platforms",
        "Volume por plataforma",
        "platform",
        width=1100,
        height=260,
        size=4,
    )
    upsert_vega_raw(
        "viz-mosaic-p1-line",
        "Evolucao total mensal",
        vega_line_global_spec("Evolucao total mensal", width=500, height=240),
    )
    upsert_vega_raw(
        "viz-mosaic-p1-donut",
        "Share por plataforma",
        vega_donut_platform_spec("Share por plataforma", width=500, height=240),
    )
    upsert_multi_panel_dashboard(
        "dsn-mosaic-p1",
        "DSN Mosaic P1",
        [
            {"viz_id": "viz-mosaic-p1-platforms", "x": 0, "y": 0, "w": 48, "h": 18},
            {"viz_id": "viz-mosaic-p1-line", "x": 0, "y": 18, "w": 24, "h": 18},
            {"viz_id": "viz-mosaic-p1-donut", "x": 24, "y": 18, "w": 24, "h": 18},
        ],
    )


def upsert_mosaic_eleicao_dashboards():
    upsert_mosaic_theme_pattern_a("eleicao", "Eleicao", "eleicao")


def embed_path(did: str) -> str:
    return (
        f"/app/dashboards#/view/{did}"
        f"?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true"
        f"&_g={EMBED_G}"
    )


def main():
    wait()
    ensure_data_view()
    ensure_index_pattern_so()

    upsert_vega_visualization("viz-dsn-by-theme", "DSN By Theme", "theme")
    upsert_vega_visualization(
        "viz-dsn-theme-engagement", "DSN Theme Engagement", "theme", "sum"
    )
    upsert_vega_visualization("viz-dsn-by-platform", "DSN By Platform", "platform")
    upsert_vega_visualization("viz-dsn-by-platform-year", "DSN By Year", "year")

    upsert_dashboard("dsn-by-theme", "DSN By Theme", "viz-dsn-by-theme")
    upsert_dashboard("dsn-theme-engagement", "DSN Theme Engagement", "viz-dsn-theme-engagement")
    upsert_dashboard("dsn-by-platform", "DSN By Platform", "viz-dsn-by-platform")
    upsert_dashboard("dsn-by-platform-year", "DSN By Year", "viz-dsn-by-platform-year")

    upsert_mosaic_theme_pattern_a("eleicao", "Eleicao", "eleicao")
    upsert_mosaic_theme_pattern_a("vacinas", "Vacinas", "vacinas")
    upsert_mosaic_pattern_c()
    upsert_mosaic_pattern_d()

    upsert_mosaic_pattern_c_plataforma()
    upsert_mosaic_platform_pattern_b("WhatsApp", "WhatsApp", "whatsapp")
    upsert_mosaic_platform_pattern_b("YouTube", "YouTube", "youtube")
    upsert_mosaic_platform_pattern_b("Facebook", "Facebook", "facebook")

    print("\nEmbed URLs (mosaico multi-painel):")
    for did in (
        "dsn-mosaic-t1",
        "dsn-mosaic-eleicao",
        "dsn-mosaic-vacinas",
        "dsn-mosaic-t4",
        "dsn-mosaic-p1",
        "dsn-mosaic-whatsapp",
        "dsn-mosaic-youtube",
        "dsn-mosaic-facebook",
    ):
        print(f"http://localhost:5601{embed_path(did)}")


if __name__ == "__main__":
    main()
