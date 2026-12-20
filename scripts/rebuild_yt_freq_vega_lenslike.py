#!/usr/bin/env python3
"""Frequência YouTube em Vega com visual próximo ao Lens 'Links para outras plataformas'."""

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

# Paleta próxima ao eui_amsterdam_color_blind (Lens)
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


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))

    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    values = []
    for r in rows[2:]:
        if r[0] is None or r[1] is None:
            continue
        values.append({"term": str(r[0]).strip(), "video_count": int(r[1])})
    values = sorted(values, key=lambda v: v["video_count"], reverse=True)
    for i, v in enumerate(values):
        v["color"] = PALETTE[i % len(PALETTE)]

    schema_key = "$" + "schema"
    # Visual alinhado ao Lens: barra horizontal, Quantidade, Termo, value labels
    spec = {
        schema_key: "https://vega.github.io/schema/vega-lite/v5.json",
        "autosize": "none",
        "padding": {"left": 168, "right": 48, "top": 12, "bottom": 48},
        "data": {"values": values},
        "width": 560,
        "height": {"step": 28},
        "layer": [
            {
                "mark": {"type": "bar", "cornerRadiusEnd": 2, "tooltip": True},
                "encoding": {
                    "y": {
                        "field": "term",
                        "type": "nominal",
                        "sort": "-x",
                        "title": "Termo",
                        "axis": {
                            "labelFontSize": 12,
                            "labelColor": "#343741",
                            "titleFontSize": 12,
                            "titleColor": "#343741",
                            "titlePadding": 10,
                            "labelLimit": 160,
                            "labelPadding": 8,
                            "ticks": False,
                            "domain": False,
                            "grid": False,
                        },
                    },
                    "x": {
                        "field": "video_count",
                        "type": "quantitative",
                        "title": "Quantidade",
                        "axis": {
                            "labelFontSize": 11,
                            "labelColor": "#343741",
                            "titleFontSize": 12,
                            "titleColor": "#343741",
                            "titlePadding": 8,
                            "grid": True,
                            "gridColor": "#D3DAE6",
                            "ticks": True,
                            "domain": True,
                            "domainColor": "#D3DAE6",
                            "format": ",.0f",
                        },
                        "scale": {"nice": True, "zero": True},
                    },
                    "color": {"field": "color", "type": "nominal", "scale": None, "legend": None},
                },
            },
            {
                "mark": {
                    "type": "text",
                    "align": "left",
                    "baseline": "middle",
                    "dx": 6,
                    "fontSize": 11,
                    "fontWeight": 600,
                    "color": "#343741",
                },
                "encoding": {
                    "y": {
                        "field": "term",
                        "type": "nominal",
                        "sort": "-x",
                        "axis": None,
                        "title": None,
                    },
                    "x": {
                        "field": "video_count",
                        "type": "quantitative",
                        "axis": None,
                        "title": None,
                    },
                    "text": {
                        "field": "video_count",
                        "type": "quantitative",
                        "format": ",.0f",
                    },
                },
            },
        ],
        "config": {
            "view": {"stroke": None},
            "background": "#FFFFFF",
            "style": {"cell": {"stroke": None}},
            "kibana": {"hideWarnings": True},
        },
    }
    # color encoding with scale null needs different approach in VL —
    # use scale domain/range instead
    colors = [v["color"] for v in values]
    terms = [v["term"] for v in values]
    spec["layer"][0]["encoding"]["color"] = {
        "field": "term",
        "type": "nominal",
        "scale": {"domain": terms, "range": colors},
        "legend": None,
    }

    spec_str = json.dumps(spec, ensure_ascii=False)
    assert '"$schema"' in spec_str

    attrs = {
        "title": "[NM] Frequência de termos YouTube (vacinas)",
        "description": "Visual inspirado no Lens Links para outras plataformas; valores da planilha.",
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
        not in (PANEL_ID, "nm-panel-yt-term-frequency-lens", "nm-panel-yt-term-frequency")
        and "Frequência de termos" not in (p.get("title") or "")
    ]
    panels.append(
        {
            "type": "visualization",
            "panelIndex": PANEL_ID,
            "title": "Frequência de termos YouTube (vacinas)",
            "gridData": {"x": 0, "y": 0, "w": 48, "h": 28, "i": PANEL_ID},
            "embeddableConfig": {"enhancements": {}, "hidePanelTitles": False},
            "panelRefName": "panel_nm_yt_term_frequency_vega",
        }
    )
    y = 0
    out = []
    for p in panels:
        p = json.loads(json.dumps(p))
        h = 28 if p.get("panelIndex") == PANEL_ID else 16
        p["gridData"] = {"x": 0, "y": y, "w": 48, "h": h, "i": p["panelIndex"]}
        out.append(p)
        y += h

    refs = [
        r
        for r in (dash.get("references") or [])
        if r.get("name") != "panel_nm_yt_term_frequency_vega"
        and not str(r.get("name", "")).startswith("nm-panel-yt-term-frequency")
    ]
    refs = nmq.refs_keep(refs, out)
    refs = [r for r in refs if r.get("id") != "nm-viz-yt-term-frequency"]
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
    print("OK", [p.get("title") for p in out])
    print("top", [(v["term"], v["video_count"]) for v in values[:5]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
