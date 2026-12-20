#!/usr/bin/env python3
"""Corrige $schema da viz Vega de frequência YouTube e anexa ao dash [NM]."""

from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
XLSX = ROOT / "frequência termos youtube.xlsx"
KIBANA = "https://isc.metodosdigitais.org"
SPACE = "/s/nm---space-de-testes"
YT = "fce8bb7f-7ee5-40ec-ba2c-85da02390e1e"
VIZ = "nm-viz-yt-term-frequency"


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def req(auth: str, method: str, path: str, body: dict | None = None) -> dict:
    url = f"{KIBANA}{SPACE}{path}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": auth,
            "kbn-xsrf": "true",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def main() -> int:
    env = load_env()
    auth = "Basic " + base64.b64encode(
        f"{env['user']}:{env['senha']}".encode()
    ).decode()

    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    title = str(rows[0][0] or "")
    note = str(rows[1][3] or "")
    values = []
    for r in rows[2:]:
        if r[0] is None or r[1] is None:
            continue
        values.append({"term": str(r[0]).strip(), "video_count": int(r[1])})

    # Evitar interpolação acidental de $schema em shells
    schema_key = "$" + "schema"
    values_sorted = sorted(values, key=lambda v: v["video_count"], reverse=True)
    # autosize none + padding generoso: eixos (rótulos Y) não são cortados no Kibana
    spec = {
        schema_key: "https://vega.github.io/schema/vega-lite/v5.json",
        "autosize": "none",
        "padding": {"left": 200, "right": 56, "top": 48, "bottom": 56},
        "title": {
            "text": "Frequência de termos YouTube (vacinas)",
            "subtitle": "Ocorrências em título/descrição/transcrição — Brasil, 2007–2026",
            "fontSize": 14,
            "color": "#222222",
            "subtitleColor": "#555555",
        },
        "data": {"values": values_sorted},
        "width": 520,
        "height": {"step": 26},
        "layer": [
            {
                "mark": {"type": "bar", "tooltip": True, "color": "#1351B4"},
                "encoding": {
                    "y": {
                        "field": "term",
                        "type": "nominal",
                        "sort": "-x",
                        "title": "Termo",
                        "axis": {
                            "labelLimit": 190,
                            "labelFontSize": 12,
                            "labelColor": "#222222",
                            "titleFontSize": 13,
                            "titleColor": "#222222",
                            "titlePadding": 12,
                            "ticks": True,
                            "domain": True,
                            "labelPadding": 6,
                        },
                    },
                    "x": {
                        "field": "video_count",
                        "type": "quantitative",
                        "title": "Vídeos com ocorrência",
                        "axis": {
                            "labelFontSize": 11,
                            "labelColor": "#222222",
                            "titleFontSize": 13,
                            "titleColor": "#222222",
                            "titlePadding": 10,
                            "grid": True,
                            "ticks": True,
                            "domain": True,
                            "format": ",.0f",
                        },
                    },
                },
            },
            {
                "mark": {
                    "type": "text",
                    "align": "left",
                    "baseline": "middle",
                    "dx": 4,
                    "fontSize": 11,
                    "fontWeight": 600,
                    "color": "#222222",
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
            "axis": {
                "labelColor": "#222222",
                "titleColor": "#222222",
                "domainColor": "#666666",
                "tickColor": "#666666",
                "gridColor": "#E6E6E6",
            },
            "kibana": {"hideWarnings": True},
        },
    }
    spec_str = json.dumps(spec, ensure_ascii=False)
    if '"$schema"' not in spec_str:
        raise SystemExit(f"$schema ausente no JSON: {spec_str[:120]}")

    attrs = {
        "title": "[NM] Frequência de termos YouTube (vacinas)",
        "description": (title + " | " + note)[:500],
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
    req(
        auth,
        "POST",
        f"/api/saved_objects/visualization/{VIZ}?overwrite=true",
        {"attributes": attrs, "references": []},
    )

    saved = req(auth, "GET", f"/api/saved_objects/visualization/{VIZ}")
    vs = json.loads(saved["attributes"]["visState"])
    sp = json.loads(vs["params"]["spec"])
    print("schema:", sp.get(schema_key))
    print("terms:", len(sp.get("data", {}).get("values", [])))

    dash = req(auth, "GET", f"/api/saved_objects/dashboard/{YT}")
    attrs_d = dict(dash["attributes"])
    panels = json.loads(attrs_d.get("panelsJSON") or "[]")
    panels = [
        p for p in panels if p.get("panelIndex") != "nm-panel-yt-term-frequency-vega"
    ]
    max_y = 0
    for p in panels:
        gd = p.get("gridData") or {}
        max_y = max(max_y, int(gd.get("y", 0)) + int(gd.get("h", 0)))
    panels.append(
        {
            "type": "visualization",
            "gridData": {
                "x": 0,
                "y": max_y,
                "w": 48,
                "h": 22,
                "i": "nm-panel-yt-term-frequency-vega",
            },
            "panelIndex": "nm-panel-yt-term-frequency-vega",
            "embeddableConfig": {"enhancements": {}, "hidePanelTitles": False},
            "title": "Frequência de termos YouTube (vacinas)",
            "panelRefName": "panel_nm_yt_term_frequency_vega",
        }
    )
    attrs_d["panelsJSON"] = json.dumps(panels)
    refs = [
        r
        for r in (dash.get("references") or [])
        if r.get("name") != "panel_nm_yt_term_frequency_vega"
    ]
    refs.append(
        {
            "name": "panel_nm_yt_term_frequency_vega",
            "type": "visualization",
            "id": VIZ,
        }
    )
    req(
        auth,
        "PUT",
        f"/api/saved_objects/dashboard/{YT}",
        {"attributes": attrs_d, "references": refs},
    )
    print("dash panels:", [p.get("title") for p in panels])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
