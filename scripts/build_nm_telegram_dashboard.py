#!/usr/bin/env python3
"""Cria o dashboard [NM] Telegram slim no host telegram.metodosdigitais.org.

Painéis (empilhados):
  1. Vacinas citadas
  2. Volume de vídeos/mensagens coletados ao longo do tempo
  3. Vídeos mais partilhados

Fonte: dashboards a4194760… (Volume/Vídeos) e c81a3180… (taxonomia vacinas).
"""

from __future__ import annotations

import base64
import copy
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from nm_panel_titles import TITLE as _NM_TITLE  # noqa: E402

ENV_PATH = ROOT / ".env"
BACKUP_DIR = ROOT / "data" / "exports" / "backups"
OUT_MAP = ROOT / "data" / "exports" / "nm_telegram_dashboard_map.json"
OUT_VALIDATION = ROOT / "data" / "exports" / "nm_telegram_dashboard_validation.json"

KIBANA = "https://telegram.metodosdigitais.org"
COLOR = "#269126"

INDEX_PATTERN_ID = "2cdcc340-9033-11ec-8708-5bb416e68006"  # chat*

SRC_A419 = "a4194760-dde7-11f1-a10e-e3664a919b6a"
SRC_TG_ISC = "c81a3180-fc6d-11f0-807e-bf9b82510ab3"

SRC_VOLUME = "21d852b2-18f1-44c9-b154-591b23ab4d3e"
SRC_VIDEOS = "7efdbd0c-3220-4964-a862-1962cfb24ca5"
SRC_VACINAS = "e56e9451-5505-4c8f-b15f-c023ffb20db7"

DASH_ID = "nm-dash-telegram-vacinas-volume"
VIZ_VIDEOS = "nm-viz-tg-videos-treemap"
PANEL = {
    "vacinas": "nm-tg-vacinas-citadas",
    "volume": "nm-tg-volume-over-time",
    "videos": "nm-tg-videos-mais-partilhados",
}

# Paleta próxima ao treemap Lens padrão (blocos coloridos + identidade NM no 1º).
TREEMAP_COLORS = [
    "#269126",
    "#6092C0",
    "#D36086",
    "#9170B8",
    "#CA8EAE",
    "#D6BF57",
    "#E7664C",
    "#B9A888",
]

TITLE_DASH = "[NM] Telegram — vacinas e volume"
TITLE_VAC = _NM_TITLE["telegram"]["vacinas"]
TITLE_VOL = _NM_TITLE["telegram"]["volume"]
TITLE_VID = _NM_TITLE["telegram"]["videos"]

TIME_FROM = "2020-01-01T00:00:00.000Z"
TIME_TO = "now"

DROP_VAC_LABELS = {"Pneuma 10"}  # duplicata tipográfica de Pneumo 10


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def auth_header(user: str, password: str) -> str:
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


class TgKibana:
    def __init__(self, auth: str):
        self.auth = auth

    def req(self, method: str, path: str, body: dict | None = None, timeout: int = 180):
        url = f"{KIBANA}{path}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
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
            with urllib.request.urlopen(request, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {e.code} {method} {url}\n{detail[:2000]}") from e

    def get_dash(self, did: str) -> dict:
        return self.req("GET", f"/api/saved_objects/dashboard/{did}")

    def put_dash(self, did: str, attributes: dict, references: list) -> dict:
        return self.req(
            "PUT",
            f"/api/saved_objects/dashboard/{did}?overwrite=true",
            {"attributes": attributes, "references": references},
        )

    def create_dash(self, did: str, attributes: dict, references: list) -> dict:
        # Kibana 7: POST with id in body; fallback PUT overwrite
        try:
            return self.req(
                "POST",
                f"/api/saved_objects/dashboard/{did}",
                {"attributes": attributes, "references": references},
            )
        except RuntimeError as exc:
            if "409" in str(exc) or "already exists" in str(exc).lower():
                return self.put_dash(did, attributes, references)
            # Some versions want PUT with overwrite only
            return self.put_dash(did, attributes, references)

    def put_visualization(
        self, viz_id: str, attributes: dict, references: list | None = None
    ) -> dict:
        payload: dict = {"attributes": attributes}
        if references is not None:
            payload["references"] = references
        try:
            return self.req(
                "POST",
                f"/api/saved_objects/visualization/{viz_id}",
                payload,
            )
        except RuntimeError as exc:
            if "409" in str(exc) or "already exists" in str(exc).lower():
                return self.req(
                    "PUT",
                    f"/api/saved_objects/visualization/{viz_id}?overwrite=true",
                    payload,
                )
            return self.req(
                "PUT",
                f"/api/saved_objects/visualization/{viz_id}?overwrite=true",
                payload,
            )

    def internal_es(self, body: dict) -> dict:
        return self.req("POST", "/internal/search/es", body)


def schema_key() -> str:
    return "$" + "schema"


def panel_by_id(panels: list[dict], pid: str) -> dict:
    for p in panels:
        if p.get("panelIndex") == pid:
            return p
    raise KeyError(pid)


def deep(obj):
    return copy.deepcopy(obj)


def set_panel_title(panel: dict, title: str) -> None:
    panel["title"] = title
    cfg = panel.setdefault("embeddableConfig", {})
    attrs = cfg.setdefault("attributes", {})
    attrs["title"] = title


def apply_primary_color(panel: dict) -> None:
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.get("visualization") or {}
    for layer in vis.get("layers") or []:
        accessors = layer.get("accessors") or []
        if not accessors:
            continue
        ycfg = layer.get("yConfig") or []
        if not ycfg:
            layer["yConfig"] = [{"forAccessor": accessors[0], "color": COLOR}]
        else:
            for yc in ycfg:
                yc["color"] = COLOR
    state["visualization"] = vis
    attrs["state"] = state
    cfg = panel.setdefault("embeddableConfig", {})
    cfg["attributes"] = attrs


def axis_titles_on(panel: dict) -> None:
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.setdefault("visualization", {})
    vis["axisTitlesVisibilitySettings"] = {"x": True, "yLeft": True, "yRight": True}
    legend = vis.setdefault("legend", {})
    # barras simples: legenda oculta
    if (vis.get("preferredSeriesType") or "").startswith("bar"):
        legend["isVisible"] = False
    state["visualization"] = vis
    attrs["state"] = state
    panel.setdefault("embeddableConfig", {})["attributes"] = attrs


def set_col_label(panel: dict, col_id: str, label: str) -> None:
    layers = (
        (panel.get("embeddableConfig") or {})
        .get("attributes", {})
        .get("state", {})
        .get("datasourceStates", {})
        .get("indexpattern", {})
        .get("layers", {})
    )
    for layer in layers.values():
        cols = layer.get("columns") or {}
        if col_id in cols:
            cols[col_id]["label"] = label
            cols[col_id]["customLabel"] = True


def ip_refs_for_panel(panel_id: str, layer_id: str, *, with_filter: bool) -> list[dict]:
    refs = [
        {
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
            "name": f"{panel_id}:indexpattern-datasource-current-indexpattern",
        },
        {
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
            "name": f"{panel_id}:indexpattern-datasource-layer-{layer_id}",
        },
    ]
    if with_filter:
        refs.append(
            {
                "name": f"{panel_id}:filter-index-pattern-0",
                "type": "index-pattern",
                "id": INDEX_PATTERN_ID,
            }
        )
    return refs


def build_vacinas(src: dict) -> tuple[dict, list[dict]]:
    panel = deep(src)
    panel["panelIndex"] = PANEL["vacinas"]
    panel["version"] = src.get("version", "7.17.3")
    panel["type"] = "lens"
    panel["gridData"] = {"x": 0, "y": 0, "w": 48, "h": 20, "i": PANEL["vacinas"]}
    set_panel_title(panel, TITLE_VAC)

    layer_id = "49b3479d-f485-44e4-b3c8-411130262c43"
    filt_id = "93dddd51-1169-4f8a-84b0-f529e2771c29"
    metric_id = "1a3204c8-81a9-46b9-a6bb-8f5994e7a767"

    layers = panel["embeddableConfig"]["attributes"]["state"]["datasourceStates"]["indexpattern"][
        "layers"
    ]
    cols = layers[layer_id]["columns"]
    filters = list((cols[filt_id].get("params") or {}).get("filters") or [])
    filters = [f for f in filters if (f.get("label") or "").strip() not in DROP_VAC_LABELS]
    cols[filt_id]["params"]["filters"] = filters
    cols[filt_id]["label"] = "Vacina"
    cols[filt_id]["customLabel"] = True
    cols[metric_id]["label"] = "Citações"
    cols[metric_id]["customLabel"] = True

    vis = panel["embeddableConfig"]["attributes"]["state"]["visualization"]
    vis["preferredSeriesType"] = "bar_horizontal"
    vis["valueLabels"] = "hide"
    for layer in vis.get("layers") or []:
        layer["seriesType"] = "bar_horizontal"
        layer["xAccessor"] = filt_id
        layer["accessors"] = [metric_id]
        layer.pop("splitAccessor", None)

    apply_primary_color(panel)
    axis_titles_on(panel)

    # attrs refs (by-value)
    panel["embeddableConfig"]["attributes"]["references"] = [
        {
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
            "name": "indexpattern-datasource-current-indexpattern",
        },
        {
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
            "name": f"indexpattern-datasource-layer-{layer_id}",
        },
    ]
    dash_refs = ip_refs_for_panel(PANEL["vacinas"], layer_id, with_filter=False)
    return panel, dash_refs


def build_volume(src: dict) -> tuple[dict, list[dict]]:
    panel = deep(src)
    panel["panelIndex"] = PANEL["volume"]
    panel["version"] = src.get("version", "7.17.3")
    panel["type"] = "lens"
    panel["gridData"] = {"x": 0, "y": 20, "w": 48, "h": 18, "i": PANEL["volume"]}
    set_panel_title(panel, TITLE_VOL)

    layer_id = "0b075347-7136-4991-9c85-d87256c39ac1"
    date_id = "e33c1f3e-d202-48e3-a284-13066ce349e1"
    count_id = "2ea07abc-e05d-47ab-bf8c-953bb48f6c31"
    uniq_id = "ec385d79-f06c-4c73-8b86-6867953329fc"

    layers = panel["embeddableConfig"]["attributes"]["state"]["datasourceStates"]["indexpattern"][
        "layers"
    ]
    cols = layers[layer_id]["columns"]
    # manter só count (padrão NM Volume)
    cols.pop(uniq_id, None)
    cols[date_id]["label"] = "Tempo"
    cols[date_id]["customLabel"] = True
    params = cols[date_id].setdefault("params", {})
    params["includeEmptyRows"] = False
    cols[count_id]["label"] = "Quantidade"
    cols[count_id]["customLabel"] = True
    # columnOrder
    if "columnOrder" in layers[layer_id]:
        layers[layer_id]["columnOrder"] = [date_id, count_id]

    vis = panel["embeddableConfig"]["attributes"]["state"]["visualization"]
    vis["preferredSeriesType"] = "line"
    vis["xTitle"] = ""
    for layer in vis.get("layers") or []:
        layer["seriesType"] = "line"
        layer["xAccessor"] = date_id
        layer["accessors"] = [count_id]
    legend = vis.setdefault("legend", {})
    legend["isVisible"] = False

    apply_primary_color(panel)
    axis_titles_on(panel)

    panel["embeddableConfig"]["attributes"]["references"] = [
        {
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
            "name": "indexpattern-datasource-current-indexpattern",
        },
        {
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
            "name": f"indexpattern-datasource-layer-{layer_id}",
        },
        {
            "name": "filter-index-pattern-0",
            "type": "index-pattern",
            "id": INDEX_PATTERN_ID,
        },
    ]
    dash_refs = ip_refs_for_panel(PANEL["volume"], layer_id, with_filter=True)
    return panel, dash_refs


def videos_treemap_vega_spec() -> dict:
    """Treemap Vega com wrap multilinha + reticências no limite vertical.

    - Largura do bloco → quebra em linhas (aprox. por caracteres).
    - Altura do bloco → no máx. N linhas; se sobrar texto, '…' no fim.
    - Dataset "root" é reservado no Kibana; usamos tm_root + stratify.
    """
    line_fields = [f"line{i}" for i in range(8)]
    line_formulas = [
        {
            "type": "formula",
            "as": f"line{i}",
            "expr": (
                f"datum.ml > {i} "
                f"? slice(datum.clipped, {i}*datum.cpl, ({i}+1)*datum.cpl) "
                f": ''"
            ),
        }
        for i in range(8)
    ]
    return {
        schema_key(): "https://vega.github.io/schema/vega/v5.json",
        "description": TITLE_VID,
        "autosize": {"type": "fit", "contains": "padding"},
        "padding": 4,
        "data": [
            {
                "name": "raw",
                "url": {
                    "%context%": True,
                    "%timefield%": "strict_date",
                    "index": "chat_index",
                    "body": {
                        "size": 0,
                        "aggs": {
                            "videos": {
                                "terms": {
                                    "field": "all_text.keyword",
                                    "size": 8,
                                    "order": {"_count": "desc"},
                                }
                            }
                        },
                    },
                },
                "format": {"property": "aggregations.videos.buckets"},
                "transform": [
                    {"type": "formula", "as": "id", "expr": "datum.key"},
                    {"type": "formula", "as": "parent", "expr": "'__root__'"},
                    {"type": "formula", "as": "label", "expr": "datum.key"},
                    {"type": "formula", "as": "size", "expr": "datum.doc_count"},
                    {
                        "type": "joinaggregate",
                        "fields": ["size"],
                        "ops": ["sum"],
                        "as": ["total"],
                    },
                    {
                        "type": "formula",
                        "as": "pct",
                        "expr": "datum.total > 0 ? datum.size / datum.total : 0",
                    },
                ],
            },
            {
                "name": "tm_root",
                "values": [
                    {
                        "id": "__root__",
                        "parent": None,
                        "label": "",
                        "size": 0,
                        "pct": 0,
                    }
                ],
            },
            {
                "name": "tree",
                "source": ["tm_root", "raw"],
                "transform": [
                    {"type": "stratify", "key": "id", "parentKey": "parent"},
                    {
                        "type": "treemap",
                        "field": "size",
                        "sort": {"field": "size", "order": "descending"},
                        "round": True,
                        "method": "squarify",
                        "paddingInner": 3,
                        "size": [{"signal": "width"}, {"signal": "height"}],
                    },
                ],
            },
            {
                "name": "leaves",
                "source": "tree",
                "transform": [
                    {
                        "type": "filter",
                        "expr": "datum.id !== '__root__' && !datum.children",
                    },
                    {
                        "type": "formula",
                        "as": "w",
                        "expr": "datum.x1 - datum.x0",
                    },
                    {
                        "type": "formula",
                        "as": "h",
                        "expr": "datum.y1 - datum.y0",
                    },
                    {
                        "type": "formula",
                        "as": "fs",
                        "expr": "datum.h >= 48 ? 12 : (datum.h >= 28 ? 11 : 10)",
                    },
                    {
                        "type": "formula",
                        "as": "lh",
                        "expr": "datum.fs + 2",
                    },
                    # chars/linha ≈ largura útil / largura média do glifo
                    {
                        "type": "formula",
                        "as": "cpl",
                        "expr": "max(floor((datum.w - 12) / (datum.fs * 0.58)), 4)",
                    },
                    {
                        "type": "formula",
                        "as": "ml",
                        "expr": "max(floor((datum.h - 10) / datum.lh), 1)",
                    },
                    {
                        "type": "formula",
                        "as": "full",
                        "expr": "datum.label + '  ' + format(datum.pct, '.1%')",
                    },
                    {
                        "type": "formula",
                        "as": "cap",
                        "expr": "datum.ml * datum.cpl",
                    },
                    # Estoura altura → corta e acrescenta reticências
                    {
                        "type": "formula",
                        "as": "clipped",
                        "expr": (
                            "length(datum.full) > datum.cap "
                            "? slice(datum.full, 0, max(datum.cap - 1, 0)) + '…' "
                            ": datum.full"
                        ),
                    },
                    *line_formulas,
                ],
            },
            {
                "name": "lines",
                "source": "leaves",
                "transform": [
                    {
                        "type": "fold",
                        "fields": line_fields,
                        "as": ["lineKey", "lineText"],
                    },
                    {
                        "type": "filter",
                        "expr": "datum.w >= 28 && datum.h >= 16 && length(datum.lineText) > 0",
                    },
                    {
                        "type": "formula",
                        "as": "lineIndex",
                        "expr": (
                            "indexof(['line0','line1','line2','line3',"
                            "'line4','line5','line6','line7'], datum.lineKey)"
                        ),
                    },
                ],
            },
        ],
        "scales": [
            {
                "name": "color",
                "type": "ordinal",
                "domain": {"data": "raw", "field": "label"},
                "range": TREEMAP_COLORS,
            }
        ],
        "marks": [
            {
                "type": "rect",
                "from": {"data": "leaves"},
                "encode": {
                    "update": {
                        "x": {"field": "x0"},
                        "y": {"field": "y0"},
                        "x2": {"field": "x1"},
                        "y2": {"field": "y1"},
                        "fill": {"scale": "color", "field": "label"},
                        "stroke": {"value": "#ffffff"},
                        "strokeWidth": {"value": 1.5},
                        "tooltip": {
                            "signal": (
                                "{'Vídeo': datum.label, "
                                "'Quantidade': datum.size, "
                                "'%': format(datum.pct, '.1%')}"
                            )
                        },
                    }
                },
            },
            {
                "type": "text",
                "from": {"data": "lines"},
                "encode": {
                    "update": {
                        "x": {"signal": "datum.x0 + 6"},
                        "y": {
                            "signal": "datum.y0 + 6 + datum.lineIndex * datum.lh"
                        },
                        "align": {"value": "left"},
                        "baseline": {"value": "top"},
                        "fontSize": {"field": "fs"},
                        "fontWeight": {"value": 500},
                        "fill": {"value": "#1a1a1a"},
                        "text": {"field": "lineText"},
                    }
                },
            },
        ],
        "config": {"kibana": {"hideWarnings": True}},
    }


def validate_videos_vega_spec(spec: dict) -> list[str]:
    """Checagens estáticas antes de publicar (falha cedo)."""
    errors: list[str] = []
    raw = next((d for d in spec.get("data") or [] if d.get("name") == "raw"), None)
    if not raw:
        return ["missing data.raw"]
    url = raw.get("url") or {}
    if url.get("%context%") and "query" in (url.get("body") or {}):
        errors.append("%context% cannot be used with body.query")
    if not url.get("%timefield%"):
        errors.append("missing %timefield%")
    blob = json.dumps(spec)
    if "datum.data.label" in blob or '"data.label"' in blob or "field\": \"data.label\"" in blob:
        errors.append("fragile nest path data.label — use stratify leaf fields")
    if "stratify" not in blob:
        errors.append("expected stratify layout for treemap leaves")
    if any(d.get("name") == "root" for d in (spec.get("data") or [])):
        errors.append('dataset name "root" is reserved by Kibana Vega')
    names = {d.get("name") for d in (spec.get("data") or [])}
    if "lines" not in names:
        errors.append("missing lines dataset for multiline wrap")
    if "fold" not in blob:
        errors.append("expected fold transform for multiline text")
    leaves = next((d for d in spec.get("data") or [] if d.get("name") == "leaves"), None)
    if leaves:
        formulas = {
            t.get("as")
            for t in (leaves.get("transform") or [])
            if t.get("type") == "formula"
        }
        for needed in ("cpl", "ml", "clipped", "line0"):
            if needed not in formulas:
                errors.append(f"leaves missing {needed} formula")
    return errors


def validate_videos_es_buckets(kbn: TgKibana) -> dict:
    """Confirma que a agg terms devolve buckets (mesma lógica do Vega).

    strict_date no chat_index é epoch_second — não usar ISO no range aqui.
    """
    body = {
        "params": {
            "index": "chat_index",
            "body": {
                "size": 0,
                "query": {
                    "bool": {
                        "filter": [
                            {"exists": {"field": "youtube_id"}},
                            {
                                "range": {
                                    "strict_date": {
                                        "gte": 1577836800,  # 2020-01-01 UTC
                                        "format": "epoch_second",
                                    }
                                }
                            },
                        ]
                    }
                },
                "aggs": {
                    "videos": {
                        "terms": {
                            "field": "all_text.keyword",
                            "size": 8,
                            "order": {"_count": "desc"},
                        }
                    }
                },
            },
        }
    }
    resp = kbn.internal_es(body)
    raw = resp.get("rawResponse") or resp
    buckets = (
        ((raw.get("aggregations") or {}).get("videos") or {}).get("buckets") or []
    )
    return {
        "bucket_count": len(buckets),
        "top_keys_preview": [str(b.get("key", ""))[:60] for b in buckets[:3]],
        "ok": len(buckets) > 0,
    }


def videos_vega_attrs() -> dict:
    spec = videos_treemap_vega_spec()
    # Filtro exists:youtube_id no searchSource (compatível com %context% do Vega).
    exists_yt = {
        "meta": {
            "alias": None,
            "negate": False,
            "disabled": False,
            "type": "exists",
            "key": "youtube_id",
            "index": INDEX_PATTERN_ID,
        },
        "exists": {"field": "youtube_id"},
        "$state": {"store": "appState"},
    }
    return {
        "title": TITLE_VID,
        "description": (
            "Treemap dos vídeos/mensagens mais partilhados; "
            "rótulos dentro do bloco com reticências quando não cabem."
        ),
        "visState": json.dumps(
            {
                "title": TITLE_VID,
                "type": "vega",
                "aggs": [],
                "params": {"spec": json.dumps(spec, ensure_ascii=False)},
            },
            ensure_ascii=False,
        ),
        "uiStateJSON": "{}",
        "kibanaSavedObjectMeta": {
            "searchSourceJSON": json.dumps(
                {
                    "query": {"query": "", "language": "kuery"},
                    "filter": [exists_yt],
                    "indexRefName": "kibanaSavedObjectMeta.searchSourceJSON.index",
                }
            )
        },
    }


def build_videos_panel() -> tuple[dict, list[dict]]:
    """Painel por referência à visualization Vega (treemap + ellipsis)."""
    panel = {
        "version": "7.17.3",
        "type": "visualization",
        "gridData": {"x": 0, "y": 38, "w": 48, "h": 22, "i": PANEL["videos"]},
        "panelIndex": PANEL["videos"],
        "embeddableConfig": {},
        "title": TITLE_VID,
        "panelRefName": f"panel_{PANEL['videos']}",
    }
    refs = [
        {
            "name": f"panel_{PANEL['videos']}",
            "type": "visualization",
            "id": VIZ_VIDEOS,
        }
    ]
    return panel, refs


def sort_vacinas_by_count(kbn: TgKibana, panel: dict) -> list[dict]:
    """Reordena filtros de vacina por contagem ES (desc); omite zeros."""
    layer_id = "49b3479d-f485-44e4-b3c8-411130262c43"
    filt_id = "93dddd51-1169-4f8a-84b0-f529e2771c29"
    cols = panel["embeddableConfig"]["attributes"]["state"]["datasourceStates"]["indexpattern"][
        "layers"
    ][layer_id]["columns"]
    filters = list((cols[filt_id].get("params") or {}).get("filters") or [])
    scored: list[dict] = []
    for f in filters:
        label = (f.get("label") or "").strip()
        q = ((f.get("input") or {}).get("query") or "").strip()
        lang = ((f.get("input") or {}).get("language") or "kuery").strip()
        # Contagem aproximada via query string no índice
        try:
            body = {
                "params": {
                    "index": "chat_index",
                    "body": {
                        "size": 0,
                        "track_total_hits": True,
                        "query": {
                            "bool": {
                                "must": [
                                    {
                                        "query_string": {
                                            "query": q,
                                            "default_field": "all_text",
                                            "analyze_wildcard": True,
                                        }
                                    }
                                ]
                            }
                        },
                    },
                }
            }
            # Kuery/lucene do Lens nem sempre mapeia 1:1 em query_string;
            # fallback: simple match no label
            if lang == "kuery" and ":" in q:
                # tenta query_string com a expressão após o campo
                pass
            resp = kbn.internal_es(body)
            total = (
                ((resp.get("rawResponse") or resp).get("hits") or {}).get("total")
            )
            if isinstance(total, dict):
                count = int(total.get("value") or 0)
            else:
                count = int(total or 0)
        except Exception as exc:  # noqa: BLE001
            print(f"  warn count {label}: {exc}")
            count = -1
        scored.append({"label": label, "count": count, "filter": f, "lang": lang, "q": q})

    # Se muitas falharam, manter ordem original sem drop
    if sum(1 for s in scored if s["count"] < 0) > len(scored) // 2:
        print("  sort skipped (counts unavailable)")
        return scored

    scored.sort(key=lambda s: s["count"], reverse=True)
    kept = [s["filter"] for s in scored if s["count"] > 0]
    if not kept:
        kept = [s["filter"] for s in scored]
    cols[filt_id]["params"]["filters"] = kept
    for s in scored:
        print(f"  vac {s['label']}: {s['count']}")
    return scored


def build_dashboard_attributes(
    panels: list[dict], search_source: dict
) -> dict:
    return {
        "title": TITLE_DASH,
        "hits": 0,
        "description": "Dashboard slim [NM] Telegram: Vacinas citadas, Volume e Vídeos mais partilhados.",
        "panelsJSON": json.dumps(panels, ensure_ascii=False),
        "optionsJSON": json.dumps(
            {"useMargins": True, "syncColors": False, "hidePanelTitles": False}
        ),
        "version": 1,
        "timeRestore": True,
        "timeTo": TIME_TO,
        "timeFrom": TIME_FROM,
        "refreshInterval": {"pause": True, "value": 0},
        "kibanaSavedObjectMeta": {
            "searchSourceJSON": json.dumps(search_source, ensure_ascii=False)
        },
    }


def main() -> int:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER") or ""
    password = env.get("senha") or env.get("KIBANA_PASSWORD") or ""
    if not user or not password:
        raise SystemExit("Credenciais ausentes no .env (user/senha)")

    kbn = TgKibana(auth_header(user, password))
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    print("Fetching source dashboards…")
    a419 = kbn.get_dash(SRC_A419)
    tg_isc = kbn.get_dash(SRC_TG_ISC)

    # backup fontes
    (BACKUP_DIR / f"tg_a419_{stamp}.json").write_text(
        json.dumps(a419, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (BACKUP_DIR / f"tg_isc_{stamp}.json").write_text(
        json.dumps(tg_isc, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    a419_panels = json.loads(a419["attributes"]["panelsJSON"])
    isc_panels = json.loads(tg_isc["attributes"]["panelsJSON"])

    vac_src = panel_by_id(isc_panels, SRC_VACINAS)
    vol_src = panel_by_id(a419_panels, SRC_VOLUME)

    vac_panel, vac_refs = build_vacinas(vac_src)
    print("Sorting Vacinas citadas by count…")
    vac_scores = sort_vacinas_by_count(kbn, vac_panel)
    vol_panel, vol_refs = build_volume(vol_src)

    print("Validating Vega treemap…")
    vega_spec = videos_treemap_vega_spec()
    spec_errs = validate_videos_vega_spec(vega_spec)
    if spec_errs:
        raise SystemExit("Vega spec validation failed:\n- " + "\n- ".join(spec_errs))
    es_check = validate_videos_es_buckets(kbn)
    print("ES buckets:", json.dumps(es_check, ensure_ascii=False))
    if not es_check.get("ok"):
        raise SystemExit("Vega ES agg returned 0 buckets — aborting publish")

    print(f"Publishing Vega treemap visualization {VIZ_VIDEOS}…")
    viz_attrs = videos_vega_attrs()
    kbn.put_visualization(
        VIZ_VIDEOS,
        viz_attrs,
        references=[
            {
                "name": "kibanaSavedObjectMeta.searchSourceJSON.index",
                "type": "index-pattern",
                "id": INDEX_PATTERN_ID,
            }
        ],
    )
    # pós-publish: confere spec salva
    saved_viz = kbn.req("GET", f"/api/saved_objects/visualization/{VIZ_VIDEOS}")
    saved_vs = json.loads(saved_viz["attributes"]["visState"])
    raw_spec = saved_vs.get("params", {}).get("spec")
    saved_spec_obj = json.loads(raw_spec) if isinstance(raw_spec, str) else (raw_spec or {})
    post_errs = validate_videos_vega_spec(saved_spec_obj)
    if post_errs:
        raise SystemExit("Saved Vega failed validation:\n- " + "\n- ".join(post_errs))
    print("Vega post-publish validation OK")

    vid_panel, vid_refs = build_videos_panel()

    panels = [vac_panel, vol_panel, vid_panel]

    # searchSource: query ampla do a419 (contexto vacinas).
    # Sem o chip NOT __api_id__.keyword:25385779 (filtro interno do a419 — fora do carrossel).
    a419_ss = json.loads(a419["attributes"]["kibanaSavedObjectMeta"]["searchSourceJSON"])
    search_source = {
        "query": a419_ss.get("query")
        or {"query": "", "language": "kuery"},
        "filter": [],
    }

    references = vac_refs + vol_refs + vid_refs
    attributes = build_dashboard_attributes(panels, search_source)

    # backup se já existir
    try:
        existing = kbn.get_dash(DASH_ID)
        (BACKUP_DIR / f"nm_telegram_dash_{stamp}.json").write_text(
            json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Backup existing {DASH_ID}")
    except RuntimeError as exc:
        if "404" not in str(exc):
            print(f"warn get existing: {exc}")

    print(f"Writing dashboard {DASH_ID}…")
    result = kbn.create_dash(DASH_ID, attributes, references)
    saved_id = result.get("id") or DASH_ID

    embed = (
        f"{KIBANA}/app/dashboards?auth_provider_hint=anonymous1"
        f"#/view/{saved_id}"
        f"?embed=true&show-time-filter=true"
        f"&_g=(refreshInterval:(pause:!t,value:0),time:(from:'{TIME_FROM}',to:{TIME_TO}))"
    )

    mapping = {
        "dashboard_id": saved_id,
        "host": KIBANA,
        "title": TITLE_DASH,
        "panels": PANEL,
        "titles": {
            "vacinas": TITLE_VAC,
            "volume": TITLE_VOL,
            "videos": TITLE_VID,
        },
        "index_pattern_id": INDEX_PATTERN_ID,
        "time": {"from": TIME_FROM, "to": TIME_TO},
        "embed_url": embed,
        "sources": {
            "a419": SRC_A419,
            "telegram_isc": SRC_TG_ISC,
            "volume_panel": SRC_VOLUME,
            "videos_panel": SRC_VIDEOS,
            "videos_viz": VIZ_VIDEOS,
            "videos_renderer": "vega_treemap_ellipsis",
            "vacinas_panel": SRC_VACINAS,
        },
        "created_at": stamp,
    }
    OUT_MAP.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")

    # validação GET
    verify = kbn.get_dash(saved_id)
    v_panels = json.loads(verify["attributes"]["panelsJSON"])
    titles = [p.get("title") for p in v_panels]
    validation = {
        "dashboard_id": saved_id,
        "panel_count": len(v_panels),
        "titles": titles,
        "expected_titles": [TITLE_VAC, TITLE_VOL, TITLE_VID],
        "titles_ok": titles == [TITLE_VAC, TITLE_VOL, TITLE_VID],
        "timeFrom": verify["attributes"].get("timeFrom"),
        "timeTo": verify["attributes"].get("timeTo"),
        "vaccine_scores": [
            {"label": s["label"], "count": s["count"]} for s in vac_scores
        ],
        "embed_url": embed,
        "ok": titles == [TITLE_VAC, TITLE_VOL, TITLE_VID] and len(v_panels) == 3,
    }
    OUT_VALIDATION.write_text(
        json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(validation, ensure_ascii=False, indent=2))
    print("OK" if validation["ok"] else "FAIL")
    return 0 if validation["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
