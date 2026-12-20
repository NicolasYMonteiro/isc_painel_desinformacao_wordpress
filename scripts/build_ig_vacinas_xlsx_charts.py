#!/usr/bin/env python3
"""Instagram: gráficos Vega a partir das planilhas de vacinas (classificação + menções).

Lê:
  dados adicionais/vacinas_classificacao_posts.xlsx
  dados adicionais/vacinas_mencoes_engajamento_por_ano.xlsx

Publica visualizations + painéis no dash [NM] Instagram e promove para /s/public.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

spec = importlib.util.spec_from_file_location(
    "nmq", Path(__file__).with_name("nm_chart_quality.py")
)
nmq = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(nmq)

from nm_panel_titles import TITLE as _NM_TITLE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
XLSX_CLASS = ROOT / "dados adicionais" / "vacinas_classificacao_posts.xlsx"
XLSX_MENC = ROOT / "dados adicionais" / "vacinas_mencoes_engajamento_por_ano.xlsx"
OUT_VALUES = ROOT / "data" / "exports" / "ig_vacinas_xlsx_values.json"
OUT_VALIDATION = ROOT / "data" / "exports" / "ig_vacinas_xlsx_validation.json"
BACKUP_DIR = ROOT / "data" / "exports" / "backups"
MAP_PATH = ROOT / "data" / "exports" / "nm_to_public_dashboard_map.json"

KIBANA = "https://isc.metodosdigitais.org"
NM_PATH = "/s/nm---space-de-testes"
PUBLIC_PATH = "/s/public"
NM_DASH = nmq.DASH["instagram"]
PUBLIC_DASH = "7cf8cbd7-ea66-40de-82a3-459ac7f02eb2"

COLOR = "#269126"
# Série temporal multi-vacina: cores contrastantes (não só verdes NM).
LINE_PALETTE = ["#1B7F3A", "#0B6E99", "#C44E52", "#E8A838", "#6B4C9A"]
TOP_N_TEMPORAL = 5

DISCLAIMER_LINES = [
    "Esta é uma triagem por palavras-chave, não verificação de fatos.",
    "Planilhas elaboradas com auxílio de IA.",
]
DISCLAIMER_NOTE = " ".join(DISCLAIMER_LINES)

VIZ = {
    "classificacao": "nm-viz-ig-vac-classificacao",
    "mencoes": "nm-viz-ig-vac-mencoes",
    "mencoes_ano": "nm-viz-ig-vac-mencoes-ano",
    "disclaimer": "nm-viz-ig-vac-xlsx-disclaimer",
}
PANEL = {
    "classificacao": "nm-panel-ig-vac-classificacao",
    "mencoes": "nm-panel-ig-vac-mencoes",
    "mencoes_ano": "nm-panel-ig-vac-mencoes-ano",
    "disclaimer": "nm-panel-ig-vac-xlsx-disclaimer",
}
PANEL_TITLES = {
    "classificacao": _NM_TITLE["instagram"]["classificacao"],
    "mencoes": _NM_TITLE["instagram"]["mencoes"],
    "mencoes_ano": _NM_TITLE["instagram"]["mencoes_ano"],
    "disclaimer": _NM_TITLE["instagram"]["disclaimer"],
}

XLSX_PANEL_IDS = set(PANEL.values())


def schema_key() -> str:
    return "$" + "schema"


class SpaceClient:
    def __init__(self, auth: str, space_path: str):
        self.auth = auth
        self.space_path = space_path

    def kbn(self, method: str, path: str, body: dict | None = None) -> dict:
        url = f"{KIBANA}{self.space_path}{path}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": self.auth,
                "kbn-xsrf": "true",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {e.code} {method} {url}\n{detail[:1500]}") from e


def load_classificacao() -> list[dict]:
    wb = openpyxl.load_workbook(XLSX_CLASS, data_only=True)
    ws = wb["Resumo"]
    rows = list(ws.iter_rows(values_only=True))
    header_i = None
    for i, r in enumerate(rows):
        if r and str(r[0] or "").strip() == "Classificação":
            header_i = i
            break
    if header_i is None:
        raise RuntimeError("Cabeçalho Classificação não encontrado")
    values: list[dict] = []
    for r in rows[header_i + 1 :]:
        label = r[0]
        posts = r[1]
        if label is None or posts is None:
            continue
        label_s = str(label).strip()
        if label_s.lower().startswith("total"):
            continue
        n = int(posts)
        if n <= 0:
            continue
        values.append({"category": label_s, "posts": n, "color": COLOR})
    values.sort(key=lambda v: v["posts"], reverse=True)
    return values


def load_mencoes() -> list[dict]:
    wb = openpyxl.load_workbook(XLSX_MENC, data_only=True)
    ws = wb["Resumo"]
    rows = list(ws.iter_rows(values_only=True))
    header_i = None
    for i, r in enumerate(rows):
        if r and str(r[0] or "").strip() == "Vacina":
            header_i = i
            break
    if header_i is None:
        raise RuntimeError("Cabeçalho Vacina (Resumo) não encontrado")
    values: list[dict] = []
    for r in rows[header_i + 1 :]:
        if r[0] is None or r[1] is None:
            continue
        values.append(
            {
                "vaccine": str(r[0]).strip(),
                "posts": int(r[1]),
                "color": COLOR,
            }
        )
    values.sort(key=lambda v: v["posts"], reverse=True)
    return values


def load_mencoes_por_ano(top_n: int = TOP_N_TEMPORAL) -> tuple[list[dict], list[str]]:
    wb = openpyxl.load_workbook(XLSX_MENC, data_only=True)
    ws = wb["Posts por ano"]
    rows = list(ws.iter_rows(values_only=True))
    header = rows[0]
    year_cols: list[tuple[int, int]] = []
    total_i = None
    for i, h in enumerate(header):
        if i == 0:
            continue
        if str(h).strip().lower() == "total":
            total_i = i
            continue
        try:
            year_cols.append((i, int(h)))
        except (TypeError, ValueError):
            continue
    ranked: list[tuple[str, int]] = []
    for r in rows[1:]:
        if r[0] is None:
            continue
        name = str(r[0]).strip()
        total = int(r[total_i] or 0) if total_i is not None else 0
        ranked.append((name, total))
    ranked.sort(key=lambda x: x[1], reverse=True)
    top = [name for name, _ in ranked[:top_n]]
    color_by = {name: LINE_PALETTE[i % len(LINE_PALETTE)] for i, name in enumerate(top)}
    long_rows: list[dict] = []
    for r in rows[1:]:
        if r[0] is None:
            continue
        name = str(r[0]).strip()
        if name not in color_by:
            continue
        for col_i, year in year_cols:
            posts = int(r[col_i] or 0)
            long_rows.append(
                {
                    "vaccine": name,
                    "year": year,
                    "posts": posts,
                    "color": color_by[name],
                }
            )
    return long_rows, top


def build_bar_spec(
    *,
    values: list[dict],
    cat_field: str,
    cat_title: str,
    metric_field: str = "posts",
    metric_title: str = "Posts",
    description: str,
    label_w: int = 200,
) -> dict:
    n = len(values)
    row_h = 28 if n <= 12 else 24
    return {
        schema_key(): "https://vega.github.io/schema/vega/v5.json",
        "description": description,
        "autosize": {"type": "fit", "contains": "padding"},
        "padding": {"left": 12, "right": 72, "top": 28, "bottom": 52},
        "width": 720,
        "height": max(n * row_h, 120),
        "data": [
            {
                "name": "table",
                "values": values,
                "transform": [
                    {
                        "type": "collect",
                        "sort": {"field": metric_field, "order": "descending"},
                    }
                ],
            }
        ],
        "scales": [
            {
                "name": "yscale",
                "type": "band",
                "domain": {
                    "data": "table",
                    "field": cat_field,
                    "sort": {"field": metric_field, "order": "descending"},
                },
                "range": "height",
                "paddingInner": 0.22,
                "paddingOuter": 0.06,
            },
            {
                "name": "xscale",
                "type": "linear",
                "domain": {"data": "table", "field": metric_field},
                "range": [label_w, {"signal": "width"}],
                "nice": True,
                "zero": True,
            },
        ],
        "axes": [
            {
                "orient": "bottom",
                "scale": "xscale",
                "title": metric_title,
                "titleFontSize": 13,
                "titleColor": "#343741",
                "titlePadding": 10,
                "labelFontSize": 11,
                "labelColor": "#343741",
                "grid": True,
                "gridColor": "#D3DAE6",
                "tickCount": 6,
                "format": ",.0f",
                "domainColor": "#D3DAE6",
                "tickColor": "#D3DAE6",
            },
            {
                "orient": "left",
                "scale": "yscale",
                "title": cat_title,
                "titleFontSize": 13,
                "titleColor": "#343741",
                "titlePadding": 8,
                "labels": False,
                "ticks": False,
                "domain": False,
            },
        ],
        "marks": [
            {
                "type": "text",
                "name": "cat_labels",
                "from": {"data": "table"},
                "encode": {
                    "update": {
                        "y": {"scale": "yscale", "field": cat_field, "band": 0.5},
                        "x": {"value": label_w - 10},
                        "text": {"field": cat_field},
                        "align": {"value": "right"},
                        "baseline": {"value": "middle"},
                        "fontSize": {"value": 12},
                        "fill": {"value": "#343741"},
                        "limit": {"value": label_w - 16},
                    }
                },
            },
            {
                "type": "rect",
                "name": "bars",
                "from": {"data": "table"},
                "encode": {
                    "update": {
                        "y": {"scale": "yscale", "field": cat_field},
                        "height": {"scale": "yscale", "band": 1},
                        "x": {"scale": "xscale", "value": 0},
                        "x2": {"scale": "xscale", "field": metric_field},
                        "fill": {"value": COLOR},
                        "cornerRadiusTopRight": {"value": 2},
                        "cornerRadiusBottomRight": {"value": 2},
                        "tooltip": {
                            "signal": (
                                "{'"
                                + cat_title
                                + "': datum."
                                + cat_field
                                + ", '"
                                + metric_title
                                + "': datum."
                                + metric_field
                                + "}"
                            )
                        },
                    }
                },
            },
            {
                "type": "text",
                "name": "value_labels",
                "from": {"data": "table"},
                "encode": {
                    "update": {
                        "y": {"scale": "yscale", "field": cat_field, "band": 0.5},
                        "x": {
                            "scale": "xscale",
                            "field": metric_field,
                            "offset": 6,
                        },
                        "text": {
                            "signal": f"format(datum.{metric_field}, ',.0f')"
                        },
                        "align": {"value": "left"},
                        "baseline": {"value": "middle"},
                        "fontSize": {"value": 11},
                        "fontWeight": {"value": "bold"},
                        "fill": {"value": "#343741"},
                    }
                },
            },
        ],
        "config": {"kibana": {"hideWarnings": True}},
    }


def build_line_spec(values: list[dict], top: list[str], description: str) -> dict:
    # Legenda com círculos preenchidos (fill) — symbolType "stroke" + fill some as cores.
    return {
        schema_key(): "https://vega.github.io/schema/vega/v5.json",
        "description": description,
        "autosize": {"type": "fit", "contains": "padding"},
        "padding": {"left": 56, "right": 24, "top": 16, "bottom": 88},
        "width": 720,
        "height": 300,
        "data": [
            {"name": "table", "values": values},
            {
                "name": "series",
                "source": "table",
                "transform": [{"type": "aggregate", "groupby": ["vaccine"]}],
            },
        ],
        "scales": [
            {
                "name": "xscale",
                "type": "point",
                "domain": {
                    "data": "table",
                    "field": "year",
                    "sort": True,
                },
                "range": "width",
                "padding": 0.05,
            },
            {
                "name": "yscale",
                "type": "linear",
                "domain": {"data": "table", "field": "posts"},
                "range": "height",
                "nice": True,
                "zero": True,
            },
            {
                "name": "color",
                "type": "ordinal",
                "domain": top,
                "range": LINE_PALETTE[: len(top)],
            },
        ],
        "axes": [
            {
                "orient": "bottom",
                "scale": "xscale",
                "title": "Tempo",
                "titleFontSize": 13,
                "titleColor": "#343741",
                "labelFontSize": 11,
                "labelColor": "#343741",
                "domainColor": "#D3DAE6",
                "tickColor": "#D3DAE6",
            },
            {
                "orient": "left",
                "scale": "yscale",
                "title": "Posts",
                "titleFontSize": 13,
                "titleColor": "#343741",
                "labelFontSize": 11,
                "labelColor": "#343741",
                "grid": True,
                "gridColor": "#D3DAE6",
                "format": ",.0f",
                "domainColor": "#D3DAE6",
                "tickColor": "#D3DAE6",
            },
        ],
        "legends": [
            {
                "fill": "color",
                "stroke": "color",
                "title": "Vacina",
                "orient": "bottom",
                "direction": "horizontal",
                "columns": 3,
                "labelFontSize": 11,
                "titleFontSize": 12,
                "symbolType": "circle",
                "symbolSize": 140,
                "symbolStrokeWidth": 1.5,
                "rowPadding": 4,
                "columnPadding": 12,
            }
        ],
        "marks": [
            {
                "type": "group",
                "from": {
                    "facet": {
                        "name": "series_data",
                        "data": "table",
                        "groupby": "vaccine",
                    }
                },
                "marks": [
                    {
                        "type": "line",
                        "from": {"data": "series_data"},
                        "encode": {
                            "update": {
                                "x": {"scale": "xscale", "field": "year"},
                                "y": {"scale": "yscale", "field": "posts"},
                                "stroke": {"scale": "color", "field": "vaccine"},
                                "strokeWidth": {"value": 2.75},
                                "interpolate": {"value": "monotone"},
                            }
                        },
                    },
                    {
                        "type": "symbol",
                        "from": {"data": "series_data"},
                        "encode": {
                            "update": {
                                "x": {"scale": "xscale", "field": "year"},
                                "y": {"scale": "yscale", "field": "posts"},
                                "size": {"value": 55},
                                "shape": {"value": "circle"},
                                "fill": {"scale": "color", "field": "vaccine"},
                                "stroke": {"value": "#ffffff"},
                                "strokeWidth": {"value": 1},
                                "tooltip": {
                                    "signal": (
                                        "{'Vacina': datum.vaccine, "
                                        "'Ano': datum.year, 'Posts': datum.posts}"
                                    )
                                },
                            }
                        },
                    },
                ],
            }
        ],
        "config": {"kibana": {"hideWarnings": True}},
    }


def vega_attrs(title: str, description: str, vega_spec: dict) -> dict:
    spec_str = json.dumps(vega_spec, ensure_ascii=False)
    return {
        "title": title,
        "description": description,
        "visState": json.dumps(
            {
                "title": title,
                "type": "vega",
                "aggs": [],
                "params": {"spec": spec_str},
            },
            ensure_ascii=False,
        ),
        "uiStateJSON": "{}",
        "kibanaSavedObjectMeta": {
            "searchSourceJSON": json.dumps(
                {"query": {"query": "", "language": "kuery"}, "filter": []}
            )
        },
    }


def markdown_attrs(title: str, markdown: str) -> dict:
    return {
        "title": title,
        "description": DISCLAIMER_NOTE,
        "visState": json.dumps(
            {
                "title": title,
                "type": "markdown",
                "params": {
                    "fontSize": 14,
                    "openLinksInNewTab": False,
                    "markdown": markdown,
                },
                "aggs": [],
            },
            ensure_ascii=False,
        ),
        "uiStateJSON": "{}",
        "kibanaSavedObjectMeta": {
            "searchSourceJSON": json.dumps(
                {"query": {"query": "", "language": "kuery"}, "filter": []}
            )
        },
    }


def put_visualization(client: SpaceClient, viz_id: str, attrs: dict) -> None:
    """Cria ou atualiza visualization. Em 409 no public, tenta PUT."""
    try:
        client.kbn(
            "POST",
            f"/api/saved_objects/visualization/{viz_id}?overwrite=true",
            {"attributes": attrs, "references": []},
        )
    except RuntimeError as e:
        if "409" not in str(e):
            raise
        client.kbn(
            "PUT",
            f"/api/saved_objects/visualization/{viz_id}",
            {"attributes": attrs, "references": []},
        )


def copy_visualizations_nm_to_public(auth: str) -> dict[str, str]:
    """Copia Vegas/markdown IG para /s/public e devolve mapa nm_id -> public_id."""
    client = SpaceClient(auth, NM_PATH)
    body = {
        "objects": [{"type": "visualization", "id": vid} for vid in VIZ.values()],
        "spaces": ["public"],
        "includeReferences": False,
        "createNewCopies": True,
        "overwrite": False,
    }
    result = client.kbn("POST", "/api/spaces/_copy_saved_objects", body)
    space_result = result.get("public") or result
    if space_result.get("errors"):
        # retry with overwrite of previous copies if present in map
        raise RuntimeError(
            "copy_saved_objects errors: "
            + json.dumps(space_result.get("errors"), ensure_ascii=False)[:1500]
        )
    id_map: dict[str, str] = {}
    success_results = space_result.get("successResults") or []
    for item in success_results:
        meta = item.get("meta") or {}
        # Kibana returns destinationId / id differently across versions
        src = item.get("id") or meta.get("id")
        dst = item.get("destinationId") or item.get("meta", {}).get("destinationId")
        if not dst and item.get("type") == "visualization":
            dst = item.get("destinationId")
        if src and dst:
            id_map[src] = dst
    # Fallback parse: some versions nest under successResults differently
    if len(id_map) < len(VIZ):
        # try reading raw keys
        for item in success_results:
            src = item.get("id")
            dst = item.get("destinationId")
            if src in VIZ.values() and dst:
                id_map[src] = dst
    if len(id_map) < len(VIZ):
        raise RuntimeError(
            f"Mapa incompleto após copy: {id_map} raw={json.dumps(success_results)[:1500]}"
        )
    return id_map


def sync_or_copy_to_public(auth: str, payload: dict) -> dict[str, str]:
    """Reusa IDs públicos já mapeados ou copia novos objetos NM → public."""
    id_map_file = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    viz_map = (id_map_file.get("object_id_map_by_type") or {}).get("visualization") or {}
    pub = SpaceClient(auth, PUBLIC_PATH)
    existing: dict[str, str] = {}
    for nm_id in VIZ.values():
        pub_id = viz_map.get(nm_id)
        if not pub_id or pub_id == nm_id:
            continue
        try:
            pub.kbn("GET", f"/api/saved_objects/visualization/{pub_id}")
            existing[nm_id] = pub_id
        except RuntimeError:
            continue
    if len(existing) == len(VIZ):
        # update attributes in place
        # temporarily publish via public client with mapped ids
        for nm_id, pub_id in existing.items():
            # republish by reading NM attrs
            nm = SpaceClient(auth, NM_PATH)
            src = nm.kbn("GET", f"/api/saved_objects/visualization/{nm_id}")
            put_visualization(pub, pub_id, src["attributes"])
        return existing
    # first-time (or partial): copy missing from NM
    missing = [vid for vid in VIZ.values() if vid not in existing]
    if missing and len(existing) == 0:
        return copy_visualizations_nm_to_public(auth)
    # partial: copy all fresh and merge
    copied = copy_visualizations_nm_to_public(auth)
    existing.update(copied)
    return existing


def backup_dash(client: SpaceClient, dash_id: str, tag: str) -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    dash = client.kbn("GET", f"/api/saved_objects/dashboard/{dash_id}")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = BACKUP_DIR / f"ig_dash_{tag}_{stamp}.json"
    path.write_text(json.dumps(dash, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def panel_entry(key: str, *, h: int, y: int, x: int = 0, w: int = 48) -> dict:
    pid = PANEL[key]
    return {
        "type": "visualization",
        "panelIndex": pid,
        "title": PANEL_TITLES[key],
        "gridData": {"x": x, "y": y, "w": w, "h": h, "i": pid},
        "embeddableConfig": {"enhancements": {}, "hidePanelTitles": False},
        "panelRefName": f"panel_{pid}",
    }


def viz_ref(key: str, viz_id: str | None = None) -> dict:
    return {
        "name": f"panel_{PANEL[key]}",
        "type": "visualization",
        "id": viz_id or VIZ[key],
    }


def remap_panel_index_patterns(panels: list[dict], ip_map: dict[str, str]) -> list[dict]:
    out = []
    for p in panels:
        p = nmq.deep_copy(p)
        attrs = (p.get("embeddableConfig") or {}).get("attributes") or {}
        refs = attrs.get("references") or []
        if refs:
            new_refs = []
            for r in refs:
                r = nmq.deep_copy(r)
                if r.get("type") == "index-pattern" and r.get("id") in ip_map:
                    r["id"] = ip_map[r["id"]]
                new_refs.append(r)
            attrs["references"] = new_refs
        for layer in (
            (attrs.get("state") or {})
            .get("datasourceStates", {})
            .get("formBased", {})
            .get("layers", {})
            .values()
        ):
            ip = layer.get("indexPatternId")
            if ip in ip_map:
                layer["indexPatternId"] = ip_map[ip]
        if attrs:
            cfg = p.get("embeddableConfig") or {}
            cfg["attributes"] = attrs
            p["embeddableConfig"] = cfg
        out.append(p)
    return out


def assemble_panels(existing: list[dict]) -> list[dict]:
    """Mantém Vacinas + Volume e acrescenta painéis das planilhas."""
    kept: list[dict] = []
    for p in existing:
        pid = p.get("panelIndex")
        title = p.get("title") or ""
        if pid in XLSX_PANEL_IDS:
            continue
        if pid == "nm-ig-vacinas-citadas" or title == "Vacinas citadas":
            kept.append(nmq.deep_copy(p))
        elif "Volume" in title or pid == "1fbb3c86-87e6-496f-96d7-dc9fc73693ad":
            kept.append(nmq.deep_copy(p))

    if len(kept) < 2:
        raise RuntimeError(
            f"Esperava Vacinas + Volume no dash IG; achados={[p.get('title') for p in kept]}"
        )

    extras = [
        ("classificacao", 18),
        ("mencoes", 28),
        ("mencoes_ano", 20),
        ("disclaimer", 8),
    ]
    y = 0
    out: list[dict] = []
    for p in kept:
        p = nmq.deep_copy(p)
        h = 18
        p["gridData"] = {"x": 0, "y": y, "w": 48, "h": h, "i": p["panelIndex"]}
        out.append(p)
        y += h
    for key, h in extras:
        out.append(panel_entry(key, h=h, y=y))
        y += h
    return out


def update_dashboard(
    client: SpaceClient,
    dash_id: str,
    panels: list[dict],
    *,
    viz_id_by_key: dict[str, str] | None = None,
) -> dict:
    dash = client.kbn("GET", f"/api/saved_objects/dashboard/{dash_id}")
    old_refs = dash.get("references") or []
    drop_names = {f"panel_{pid}" for pid in XLSX_PANEL_IDS}
    known_viz = set(VIZ.values())
    if viz_id_by_key:
        known_viz.update(viz_id_by_key.values())
    refs = [
        r
        for r in old_refs
        if r.get("name") not in drop_names and r.get("id") not in known_viz
    ]
    refs = nmq.refs_keep(refs, panels)
    for key in ("classificacao", "mencoes", "mencoes_ano", "disclaimer"):
        refs = [r for r in refs if r.get("name") != f"panel_{PANEL[key]}"]
        vid = (viz_id_by_key or {}).get(key) or VIZ[key]
        refs.append(viz_ref(key, vid))
    attrs = dict(dash["attributes"])
    attrs["panelsJSON"] = json.dumps(panels)
    return client.kbn(
        "PUT",
        f"/api/saved_objects/dashboard/{dash_id}",
        {"attributes": attrs, "references": refs},
    )


def extract_payload() -> dict:
    classificacao = load_classificacao()
    mencoes = load_mencoes()
    temporal, top = load_mencoes_por_ano()
    total_class = sum(v["posts"] for v in classificacao)
    covid = next((v for v in mencoes if "COVID-19" in v["vaccine"]), None)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "classificacao": str(XLSX_CLASS.relative_to(ROOT)),
            "mencoes": str(XLSX_MENC.relative_to(ROOT)),
        },
        "disclaimer": DISCLAIMER_LINES,
        "classificacao": classificacao,
        "classificacao_total_posts": total_class,
        "mencoes": mencoes,
        "mencoes_covid19_posts": (covid or {}).get("posts"),
        "mencoes_por_ano": temporal,
        "mencoes_por_ano_top": top,
    }
    if total_class != 1924:
        raise AssertionError(f"classificação total esperado 1924, obtido {total_class}")
    if (covid or {}).get("posts") != 945:
        raise AssertionError(
            f"COVID-19 posts esperado 945, obtido {(covid or {}).get('posts')}"
        )
    return payload


def publish_visualizations(client: SpaceClient, payload: dict) -> None:
    desc_base = DISCLAIMER_NOTE
    put_visualization(
        client,
        VIZ["classificacao"],
        vega_attrs(
            "[NM] Classificação dos posts (vacinas)",
            desc_base,
            build_bar_spec(
                values=payload["classificacao"],
                cat_field="category",
                cat_title="Classificação",
                description=f"Classificação IG — {desc_base}",
                label_w=220,
            ),
        ),
    )
    put_visualization(
        client,
        VIZ["mencoes"],
        vega_attrs(
            "[NM] Menções por vacina",
            desc_base,
            build_bar_spec(
                values=payload["mencoes"],
                cat_field="vaccine",
                cat_title="Vacina",
                description=f"Menções por vacina IG — {desc_base}",
                label_w=210,
            ),
        ),
    )
    put_visualization(
        client,
        VIZ["mencoes_ano"],
        vega_attrs(
            "[NM] Menções por vacina ao longo do tempo",
            desc_base,
            build_line_spec(
                payload["mencoes_por_ano"],
                payload["mencoes_por_ano_top"],
                description=f"Série temporal menções IG — {desc_base}",
            ),
        ),
    )
    md = (
        "### Nota metodológica\n\n"
        f"- **{DISCLAIMER_LINES[0]}**\n"
        f"- **{DISCLAIMER_LINES[1]}**\n\n"
        "Fontes: planilhas em `dados adicionais/` "
        "(classificação de posts e menções/engajamento por ano). "
        "Valores embutidos no gráfico (snapshot estático)."
    )
    put_visualization(
        client,
        VIZ["disclaimer"],
        markdown_attrs("[NM] Nota metodológica (planilhas IG)", md),
    )


def validate(
    client_nm: SpaceClient,
    client_pub: SpaceClient,
    payload: dict,
    *,
    public_viz_by_key: dict[str, str],
) -> dict:
    report: dict = {"ok": True, "checks": []}

    def check(name: str, cond: bool, detail: str = "") -> None:
        report["checks"].append({"name": name, "ok": bool(cond), "detail": detail})
        if not cond:
            report["ok"] = False

    spaces = (
        ("nm", client_nm, NM_DASH, {k: VIZ[k] for k in VIZ}),
        ("public", client_pub, PUBLIC_DASH, public_viz_by_key),
    )
    for space_name, client, dash_id, viz_by_key in spaces:
        dash = client.kbn("GET", f"/api/saved_objects/dashboard/{dash_id}")
        panels = json.loads(dash["attributes"]["panelsJSON"])
        titles = [p.get("title") for p in panels]
        pids = {p.get("panelIndex") for p in panels}
        check(
            f"{space_name}_has_xlsx_panels",
            XLSX_PANEL_IDS.issubset(pids),
            f"panels={titles}",
        )
        refs = dash.get("references") or []
        for key, viz_id in viz_by_key.items():
            check(
                f"{space_name}_ref_{key}",
                any(
                    r.get("name") == f"panel_{PANEL[key]}" and r.get("id") == viz_id
                    for r in refs
                ),
                f"want {viz_id}",
            )
            viz = client.kbn("GET", f"/api/saved_objects/visualization/{viz_id}")
            attrs = viz["attributes"]
            desc = attrs.get("description") or ""
            vs = json.loads(attrs["visState"])
            if key == "disclaimer":
                md = (vs.get("params") or {}).get("markdown") or ""
                check(
                    f"{space_name}_disclaimer_text",
                    DISCLAIMER_LINES[0] in md and DISCLAIMER_LINES[1] in md,
                    md[:200],
                )
            else:
                check(
                    f"{space_name}_{key}_disclaimer_desc",
                    DISCLAIMER_LINES[0] in desc and "auxílio de IA" in desc,
                    desc[:200],
                )
                spec = json.loads(vs["params"]["spec"])
                check(
                    f"{space_name}_{key}_no_internal_title",
                    "title" not in spec,
                )
                vals = []
                for ds in spec.get("data") or []:
                    if ds.get("name") == "table":
                        vals = ds.get("values") or []
                check(f"{space_name}_{key}_has_values", len(vals) > 0, f"n={len(vals)}")
                if key == "classificacao":
                    got = sorted(
                        [(v["category"], v["posts"]) for v in vals],
                        key=lambda x: -x[1],
                    )
                    exp = sorted(
                        [(v["category"], v["posts"]) for v in payload["classificacao"]],
                        key=lambda x: -x[1],
                    )
                    check(f"{space_name}_classificacao_match", got == exp, str(got[:3]))
                if key == "mencoes":
                    got = [v["posts"] for v in vals]
                    check(
                        f"{space_name}_mencoes_sorted_desc",
                        got == sorted(got, reverse=True),
                    )
                    check(
                        f"{space_name}_mencoes_covid",
                        any(
                            v.get("vaccine", "").startswith("COVID-19")
                            and v.get("posts") == 945
                            for v in vals
                        ),
                    )

    OUT_VALIDATION.parent.mkdir(parents=True, exist_ok=True)
    OUT_VALIDATION.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def main() -> int:
    env = nmq.load_env()
    auth = nmq.auth_header(env["user"], env["senha"])
    nm = SpaceClient(auth, NM_PATH)
    pub = SpaceClient(auth, PUBLIC_PATH)

    print("E1 parse planilhas…")
    payload = extract_payload()
    OUT_VALUES.parent.mkdir(parents=True, exist_ok=True)
    OUT_VALUES.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        "OK values",
        "class=",
        payload["classificacao_total_posts"],
        "mencoes=",
        len(payload["mencoes"]),
        "top=",
        payload["mencoes_por_ano_top"],
    )

    print("Backup dashboards…")
    b1 = backup_dash(nm, NM_DASH, "nm")
    b2 = backup_dash(pub, PUBLIC_DASH, "public")
    print("backup", b1.name, b2.name)

    print("E2 publish visualizations NM…")
    publish_visualizations(nm, payload)

    print("E3 layout NM…")
    nm_dash = nm.kbn("GET", f"/api/saved_objects/dashboard/{NM_DASH}")
    nm_panels = assemble_panels(json.loads(nm_dash["attributes"]["panelsJSON"]))
    update_dashboard(nm, NM_DASH, nm_panels)
    print("NM panels", [p.get("title") for p in nm_panels])

    print("E5 copy/sync visualizations → public…")
    nm_to_pub = sync_or_copy_to_public(auth, payload)
    # invert helpers: key → public id
    public_viz_by_key = {
        key: nm_to_pub[vid] for key, vid in VIZ.items() if vid in nm_to_pub
    }
    if len(public_viz_by_key) != len(VIZ):
        raise RuntimeError(f"public viz incompleto: {public_viz_by_key}")

    id_map = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    ip_map = (id_map.get("object_id_map_by_type") or {}).get("index-pattern") or {}
    viz_map = (id_map.setdefault("object_id_map_by_type", {})).setdefault(
        "visualization", {}
    )
    viz_map.update(nm_to_pub)
    MAP_PATH.write_text(json.dumps(id_map, ensure_ascii=False, indent=2), encoding="utf-8")

    pub_panels = remap_panel_index_patterns(nm_panels, ip_map)
    update_dashboard(pub, PUBLIC_DASH, pub_panels, viz_id_by_key=public_viz_by_key)
    print("PUBLIC panels", [p.get("title") for p in pub_panels])
    print("PUBLIC viz map", public_viz_by_key)

    print("E6 validate…")
    report = validate(nm, pub, payload, public_viz_by_key=public_viz_by_key)
    print("VALIDATION", "OK" if report["ok"] else "FAIL")
    for c in report["checks"]:
        if not c["ok"]:
            print("  FAIL", c["name"], c.get("detail", "")[:120])
    if not report["ok"]:
        return 1
    print("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
