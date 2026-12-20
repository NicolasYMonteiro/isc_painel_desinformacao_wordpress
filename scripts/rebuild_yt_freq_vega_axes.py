#!/usr/bin/env python3
"""Frequência YouTube em Vega PURO com eixos/rótulos explícitos (não depende de VL layer)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import openpyxl

spec = importlib.util.spec_from_file_location(
    "nmq", Path(__file__).with_name("nm_chart_quality.py")
)
nmq = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(nmq)

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "frequência termos youtube.xlsx"
VIZ = "nm-viz-yt-term-frequency"
PANEL_ID = "nm-panel-yt-term-frequency-vega"
LABEL_W = 220

PALETTE = [
    "#54B399",
    "#6092C0",
    "#D36086",
    "#9170B8",
    "#CA8FAF",
    "#D6BF57",
    "#B9A888",
    "#DA8B45",
    "#AA6556",
    "#E7664C",
    "#BC4200",
    "#45DAB2",
    "#8D60C0",
    "#C0D360",
    "#A9A1FF",
    "#68BC00",
    "#00A69B",
    "#F1D300",
    "#E7664C",
]


def load_values() -> list[dict]:
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    values: list[dict] = []
    for r in rows[2:]:
        if r[0] is None or r[1] is None:
            continue
        values.append({"term": str(r[0]).strip(), "video_count": int(r[1])})
    values = sorted(values, key=lambda v: v["video_count"], reverse=True)
    for i, v in enumerate(values):
        v["color"] = PALETTE[i % len(PALETTE)]
    return values


def build_spec(values: list[dict]) -> dict:
    schema_key = "$" + "schema"
    n = len(values)
    row_h = 30
    # Vega puro: rótulos como marks (não só axis) + eixo X + sort no collect
    return {
        schema_key: "https://vega.github.io/schema/vega/v5.json",
        "description": "Frequência termos YT — eixos explícitos estilo Lens Links",
        "autosize": {"type": "fit", "contains": "padding"},
        "padding": {"left": 12, "right": 72, "top": 28, "bottom": 52},
        "width": 720,
        "height": n * row_h,
        "data": [
            {
                "name": "table",
                "values": values,
                "transform": [
                    {
                        "type": "collect",
                        "sort": {"field": "video_count", "order": "descending"},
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
                    "field": "term",
                    "sort": {"field": "video_count", "order": "descending"},
                },
                "range": "height",
                "paddingInner": 0.22,
                "paddingOuter": 0.06,
            },
            {
                "name": "xscale",
                "type": "linear",
                "domain": {"data": "table", "field": "video_count"},
                "range": [LABEL_W, {"signal": "width"}],
                "nice": True,
                "zero": True,
            },
        ],
        "axes": [
            {
                "orient": "bottom",
                "scale": "xscale",
                "title": "Quantidade",
                "titleFontSize": 13,
                "titleColor": "#343741",
                "titlePadding": 10,
                "labelFontSize": 11,
                "labelColor": "#343741",
                "grid": True,
                "gridColor": "#D3DAE6",
                "gridOpacity": 1,
                "tickCount": 6,
                "format": ",.0f",
                "domainColor": "#D3DAE6",
                "tickColor": "#D3DAE6",
                "zindex": 0,
            },
            {
                "orient": "top",
                "scale": "xscale",
                "labels": False,
                "ticks": False,
                "domain": False,
                "title": "Termo  ·  Quantidade de vídeos com ocorrência",
                "titleFontSize": 12,
                "titleColor": "#343741",
                "titlePadding": 6,
                "grid": False,
            },
        ],
        "marks": [
            {
                "type": "text",
                "name": "term_labels",
                "from": {"data": "table"},
                "encode": {
                    "update": {
                        "y": {"scale": "yscale", "field": "term", "band": 0.5},
                        "x": {"value": LABEL_W - 10},
                        "text": {"field": "term"},
                        "align": {"value": "right"},
                        "baseline": {"value": "middle"},
                        "fontSize": {"value": 12},
                        "fill": {"value": "#343741"},
                        "limit": {"value": LABEL_W - 16},
                    }
                },
            },
            {
                "type": "rect",
                "name": "bars",
                "from": {"data": "table"},
                "encode": {
                    "update": {
                        "y": {"scale": "yscale", "field": "term"},
                        "height": {"scale": "yscale", "band": 1},
                        "x": {"scale": "xscale", "value": 0},
                        "x2": {"scale": "xscale", "field": "video_count"},
                        "fill": {"field": "color"},
                        "cornerRadiusTopRight": {"value": 2},
                        "cornerRadiusBottomRight": {"value": 2},
                        "tooltip": {
                            "signal": "{'Termo': datum.term, 'Quantidade': datum.video_count}"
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
                        "y": {"scale": "yscale", "field": "term", "band": 0.5},
                        "x": {
                            "scale": "xscale",
                            "field": "video_count",
                            "offset": 6,
                        },
                        "text": {"signal": "format(datum.video_count, ',.0f')"},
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


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))
    values = load_values()
    assert values, "planilha vazia"
    assert values[0]["video_count"] >= values[-1]["video_count"]

    vega_spec = build_spec(values)
    spec_str = json.dumps(vega_spec, ensure_ascii=False)
    assert '"$schema"' in spec_str
    assert "vega/v5.json" in spec_str
    assert "term_labels" in spec_str
    assert "Quantidade" in spec_str

    attrs = {
        "title": "[NM] Frequência de termos YouTube (vacinas)",
        "description": "Vega puro com rótulos de termo + eixo Quantidade; valores da planilha.",
        "visState": json.dumps(
            {
                "title": "[NM] Frequência de termos YouTube (vacinas)",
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
    c.kbn(
        "POST",
        f"/api/saved_objects/visualization/{VIZ}?overwrite=true",
        {"attributes": attrs, "references": []},
    )

    dash = nmq.get_dash(c, nmq.DASH["youtube"])
    panels = json.loads(dash["attributes"]["panelsJSON"])
    panels = [
        p
        for p in panels
        if p.get("panelIndex")
        not in (
            PANEL_ID,
            "nm-panel-yt-term-frequency-lens",
            "nm-panel-yt-term-frequency",
        )
        and "Frequência de termos" not in (p.get("title") or "")
    ]
    panels.insert(
        0,
        {
            "type": "visualization",
            "panelIndex": PANEL_ID,
            "title": "Frequência de termos YouTube (vacinas)",
            "gridData": {"x": 0, "y": 0, "w": 48, "h": 32, "i": PANEL_ID},
            "embeddableConfig": {"enhancements": {}, "hidePanelTitles": False},
            "panelRefName": "panel_nm_yt_term_frequency_vega",
        },
    )
    y = 0
    out = []
    for p in panels:
        p = json.loads(json.dumps(p))
        h = 32 if p.get("panelIndex") == PANEL_ID else 16
        p["gridData"] = {"x": 0, "y": y, "w": 48, "h": h, "i": p["panelIndex"]}
        out.append(p)
        y += h

    refs = [
        r
        for r in (dash.get("references") or [])
        if r.get("name") != "panel_nm_yt_term_frequency_vega"
        and not str(r.get("name", "")).startswith("nm-panel-yt-term-frequency")
        and r.get("id") != VIZ
    ]
    refs = nmq.refs_keep(refs, out)
    refs = [r for r in refs if r.get("id") != VIZ]
    refs.append(
        {
            "name": "panel_nm_yt_term_frequency_vega",
            "type": "visualization",
            "id": VIZ,
        }
    )
    nmq.put_dash(
        c,
        nmq.DASH["youtube"],
        {**dash["attributes"], "panelsJSON": json.dumps(out)},
        refs,
    )
    print("OK_REBUILT", len(values), "terms")
    print("TOP", [(v["term"], v["video_count"]) for v in values[:3]])
    print("PANELS", [p.get("title") for p in out])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
