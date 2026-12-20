#!/usr/bin/env python3
"""Uniformiza Vega frequência YT: cor #269126, eixos, margem esquerda."""
from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLOR = "#269126"
# Somente frequência YT. Vegas IG (classificação/menções) são publicados por
# scripts/build_ig_vacinas_xlsx_charts.py com cor/eixos já no padrão NM.
TARGETS = [
    ("/s/nm---space-de-testes", "nm-viz-yt-term-frequency"),
    ("/s/nm---space-de-testes", "7c6b2f0c-a115-4581-8996-da81a7854023"),
    ("/s/public", "5abf552e-3350-45af-a5bc-ffe23682b877"),
]

env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
auth = "Basic " + base64.b64encode(f"{env['user']}:{env['senha']}".encode()).decode()


def req(method, path, body=None):
    url = f"https://isc.metodosdigitais.org{path}"
    data = None if body is None else json.dumps(body).encode()
    r = urllib.request.Request(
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
    with urllib.request.urlopen(r, timeout=120) as resp:
        raw = resp.read().decode()
        return json.loads(raw) if raw else {}


def fix_spec(spec: dict) -> dict:
    schema = "$" + "schema"
    if schema not in spec and "" in spec:
        spec[schema] = spec.pop("")

    # Margem: padding baixo; labels Y compactas (antes xscale@220 + padding 100)
    spec["padding"] = {"left": 8, "right": 40, "top": 36, "bottom": 48}
    spec["autosize"] = {"type": "fit", "contains": "padding"}
    label_x = 150
    plot_x0 = 158

    # data colors → identidade
    for ds in spec.get("data") or []:
        if ds.get("name") == "table":
            for row in ds.get("values") or []:
                if isinstance(row, dict):
                    row["color"] = COLOR

    for sc in spec.get("scales") or []:
        if sc.get("name") == "xscale":
            # range was [220, width] — encolhe faixa vazia à esquerda
            sc["range"] = [plot_x0, {"signal": "width"}]

    # eixos: X Quantidade; manter título de Termo no eixo esquerdo se possível
    axes = []
    for ax in spec.get("axes") or []:
        if ax.get("orient") == "bottom" and ax.get("scale") == "xscale":
            ax["title"] = "Quantidade"
            axes.append(ax)
        elif ax.get("orient") == "top":
            # remove top decorative title axis clutter
            continue
        else:
            axes.append(ax)
    # left axis title for Termo (band scale) — labels já vêm do mark text
    axes.append(
        {
            "orient": "left",
            "scale": "yscale",
            "title": "Termo",
            "titleFontSize": 13,
            "titleColor": "#343741",
            "titlePadding": 8,
            "labels": False,
            "ticks": False,
            "domain": False,
        }
    )
    spec["axes"] = axes

    for mark in spec.get("marks") or []:
        enc = mark.get("encode") or {}
        upd = enc.get("update") or {}
        if mark.get("type") == "text" and mark.get("name") == "term_labels":
            upd["x"] = {"value": label_x}
            upd["limit"] = {"value": 148}
            enc["update"] = upd
            mark["encode"] = enc
        if mark.get("type") == "rect":
            # force fill identity green
            if "fill" in upd:
                upd["fill"] = {"value": COLOR}
            else:
                upd["fill"] = {"value": COLOR}
            # x position uses xscale — ok
            enc["update"] = upd
            mark["encode"] = enc
            # enter/hover
            for state in ("enter", "hover", "exit"):
                if state in enc and isinstance(enc[state], dict) and "fill" in enc[state]:
                    enc[state]["fill"] = {"value": COLOR}

    # Título só no painel Kibana — evita título duplicado dentro do gráfico
    spec.pop("title", None)
    return spec


for space, vid in TARGETS:
    viz = req("GET", f"{space}/api/saved_objects/visualization/{vid}")
    attrs = dict(viz["attributes"])
    vs = json.loads(attrs["visState"])
    spec = fix_spec(json.loads(vs["params"]["spec"]))
    vs["params"]["spec"] = json.dumps(spec, ensure_ascii=False)
    attrs["visState"] = json.dumps(vs, ensure_ascii=False)
    attrs["title"] = "Frequência de termos YouTube"
    req(
        "PUT",
        f"{space}/api/saved_objects/visualization/{vid}",
        {"attributes": attrs, "references": viz.get("references") or []},
    )
    has = COLOR in vs["params"]["spec"]
    x0 = None
    for sc in spec.get("scales") or []:
        if sc.get("name") == "xscale":
            x0 = (sc.get("range") or [None])[0]
    print("OK", space, vid, "color", has, "pad", spec["padding"], "x0", x0)
