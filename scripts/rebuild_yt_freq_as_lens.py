#!/usr/bin/env python3
"""Recria 'Frequência de termos YouTube' como Lens (estilo Links para outras plataformas)."""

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
IP_YT = nmq.IP["youtube"]
PANEL_ID = "nm-panel-yt-term-frequency-lens"


def term_to_kuery(term: str) -> str:
    """Monta KQL amplo em title/description (aproxima a planilha)."""
    t = term.strip()
    # casos compostos da planilha
    special = {
        "Segura / segurança (segura)": '(title:segura or title:segurança or description:segura or description:segurança)',
        "Fake news": '(title:"fake news" or description:"fake news" or title:fakenews or description:fakenews)',
        "Efeito colateral": '(title:"efeito colateral" or description:"efeito colateral" or title:efeitos or description:efeitos)',
    }
    if t in special:
        return special[t]
    # termo simples
    q = t.replace('"', '\\"')
    if " " in q:
        return f'(title:"{q}" or description:"{q}")'
    return f"(title:{q} or description:{q})"


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))

    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    terms: list[tuple[str, int]] = []
    for r in rows[2:]:
        if r[0] is None or r[1] is None:
            continue
        terms.append((str(r[0]).strip(), int(r[1])))

    # Contagens live no índice (para ordenar) + filtros Lens
    scored = []
    for label, sheet_n in terms:
        q = term_to_kuery(label)
        n = nmq.count_query(c, "youtube_videos", q, ["title", "description"])
        scored.append(
            {
                "label": label,
                "query": q,
                "count": n,
                "sheet_count": sheet_n,
                "filter": {
                    "input": {"query": q, "language": "kuery"},
                    "label": label,
                },
            }
        )
        print(f"  {label}: es={n} sheet={sheet_n}")

    scored.sort(key=lambda x: x["count"], reverse=True)
    # manter termos com count>0; se todos zero, usa planilha order
    kept = [s for s in scored if s["count"] > 0] or scored

    layer_id = "nm-yt-freq-layer"
    col_term = "nm-yt-freq-term"
    col_count = "nm-yt-freq-count"
    title = "Frequência de termos YouTube (vacinas)"

    panel = {
        "type": "lens",
        "panelIndex": PANEL_ID,
        "title": title,
        "gridData": {"x": 0, "y": 0, "w": 48, "h": 28, "i": PANEL_ID},
        "embeddableConfig": {
            "attributes": {
                "title": title,
                "description": "Barras horizontais no mesmo padrão visual de Links para outras plataformas.",
                "visualizationType": "lnsXY",
                "type": "lens",
                "references": [
                    {
                        "type": "index-pattern",
                        "id": IP_YT,
                        "name": f"indexpattern-datasource-layer-{layer_id}",
                    }
                ],
                "state": {
                    "visualization": {
                        "legend": {"isVisible": False, "position": "right"},
                        "valueLabels": "show",
                        "fittingFunction": "Linear",
                        "axisTitlesVisibilitySettings": {
                            "x": True,
                            "yLeft": True,
                            "yRight": True,
                        },
                        "tickLabelsVisibilitySettings": {
                            "x": True,
                            "yLeft": True,
                            "yRight": True,
                        },
                        "labelsOrientation": {"x": 0, "yLeft": 0, "yRight": 0},
                        "gridlinesVisibilitySettings": {
                            "x": True,
                            "yLeft": False,
                            "yRight": True,
                        },
                        "preferredSeriesType": "bar_horizontal",
                        "layers": [
                            {
                                "layerId": layer_id,
                                "seriesType": "bar_horizontal",
                                "xAccessor": col_term,
                                "accessors": [col_count],
                                "layerType": "data",
                                "position": "top",
                                "showGridlines": False,
                                "yConfig": [
                                    {"forAccessor": col_count, "axisMode": "auto"}
                                ],
                            }
                        ],
                    },
                    "query": {"query": "", "language": "kuery"},
                    "filters": [],
                    "datasourceStates": {
                        "formBased": {
                            "layers": {
                                layer_id: {
                                    "columns": {
                                        col_term: {
                                            "label": "Termo",
                                            "dataType": "string",
                                            "operationType": "filters",
                                            "scale": "ordinal",
                                            "isBucketed": True,
                                            "params": {
                                                "filters": [s["filter"] for s in kept]
                                            },
                                            "customLabel": True,
                                        },
                                        col_count: {
                                            "label": "Quantidade",
                                            "dataType": "number",
                                            "operationType": "count",
                                            "isBucketed": False,
                                            "scale": "ratio",
                                            "sourceField": "___records___",
                                            "params": {"emptyAsNull": True},
                                            "customLabel": True,
                                        },
                                    },
                                    "columnOrder": [col_term, col_count],
                                    "incompleteColumns": {},
                                    "sampling": 1,
                                    "indexPatternId": IP_YT,
                                }
                            }
                        },
                        "indexpattern": {"layers": {}},
                        "textBased": {"layers": {}},
                    },
                    "internalReferences": [],
                    "adHocDataViews": {},
                },
            },
            "enhancements": {},
            "hidePanelTitles": False,
        },
    }

    dash = nmq.get_dash(c, nmq.DASH["youtube"])
    panels = json.loads(dash["attributes"]["panelsJSON"])
    # remove vega e lens antigo de frequência
    panels = [
        p
        for p in panels
        if p.get("panelIndex")
        not in (
            "nm-panel-yt-term-frequency-vega",
            PANEL_ID,
            "nm-panel-yt-term-frequency",
        )
        and "Frequência de termos" not in (p.get("title") or "")
    ]
    panels.append(panel)
    # regrid
    y = 0
    out = []
    for p in panels:
        p = json.loads(json.dumps(p))
        h = 28 if p.get("panelIndex") == PANEL_ID else 16
        p["gridData"] = {"x": 0, "y": y, "w": 48, "h": h, "i": p["panelIndex"]}
        out.append(p)
        y += h

    refs = nmq.refs_keep(dash.get("references") or [], out)
    # drop old vega viz ref if present
    refs = [
        r
        for r in refs
        if r.get("id") != "nm-viz-yt-term-frequency"
        and r.get("name") != "panel_nm_yt_term_frequency_vega"
    ]

    nmq.put_dash(
        c,
        nmq.DASH["youtube"],
        {**dash["attributes"], "panelsJSON": json.dumps(out)},
        refs,
    )
    print("OK panels:", [p.get("title") for p in out])
    print("order:", [s["label"] for s in kept[:8]])
    Path("data/exports/nm_yt_freq_lens_counts.json").write_text(
        json.dumps(
            [
                {
                    "label": s["label"],
                    "es_count": s["count"],
                    "sheet_count": s["sheet_count"],
                }
                for s in scored
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
