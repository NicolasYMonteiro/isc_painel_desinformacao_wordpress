#!/usr/bin/env python3
"""Validação estática do slide mapas cobertura × desinformação."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
DATA = PLUGIN / "data" / "vac-desinfo.json"
GEO = PLUGIN / "assets" / "geo" / "brazil-states.geojson"
JS = PLUGIN / "assets" / "js" / "dsn-vac-desinfo-maps.js"
CSS = PLUGIN / "assets" / "css" / "vac-desinfo-maps.css"
PARTIAL = PLUGIN / "templates" / "partials" / "panel-slide-vac-desinfo.php"
SHORTCODE = PLUGIN / "includes" / "class-dsn-shortcode.php"

errors: list[str] = []


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    errors.append(msg)
    print(f"ERR {msg}")


def main() -> int:
    for path in (DATA, GEO, JS, CSS, PARTIAL):
        if path.exists():
            ok(f"existe {path.relative_to(ROOT)}")
        else:
            fail(f"faltando {path.relative_to(ROOT)}")

    data = json.loads(DATA.read_text(encoding="utf-8"))
    geo = json.loads(GEO.read_text(encoding="utf-8"))

    defaults = data.get("defaults") or {}
    if defaults.get("vaccine") == "influenza" and defaults.get("period") == "2024":
        ok("defaults Influenza 2024")
    else:
        fail(f"defaults inesperados: {defaults}")

    series_ids = {s["id"] for s in data.get("series", [])}
    for needed in ("influenza", "bcg", "covid"):
        if needed in series_ids:
            ok(f"série {needed}")
        else:
            fail(f"série ausente: {needed}")

    sp = data["states"]["SP"]["coverage"].get("influenza", {}).get("2024")
    if sp is not None and 60 <= float(sp) <= 70:
        ok(f"SP Influenza 2024 = {sp}")
    else:
        fail(f"SP Influenza 2024 inválido: {sp}")

    colors = (data.get("color_scale") or {}).get("colors") or []
    if len(colors) >= 5:
        ok(f"escala de cores compartilhada ({len(colors)} tons)")
    else:
        fail("escala de cores insuficiente")

    msg_ufs = set(data["meta"].get("states_with_messages") or [])
    required_msg_ufs = ("AL", "AP", "AM", "BA", "SP", "RJ", "MG", "DF", "SC", "GO")
    for uf in required_msg_ufs:
        if uf in msg_ufs and data["states"][uf]["misinfo_count"] > 0:
            ok(f"mensagens em {uf}: {data['states'][uf]['misinfo_count']}")
        else:
            fail(f"sem mensagens em {uf}")

    total_msgs = int(data["meta"].get("total_messages") or 0)
    if total_msgs >= 150 and len(msg_ufs) >= 15:
        ok(f"volume mensagens={total_msgs} ufs={len(msg_ufs)}")
    else:
        fail(f"volume insuficiente: msgs={total_msgs} ufs={len(msg_ufs)}")

    # Covid: Excel novo usa nomes (AM/AP não trocados como no snapshot antigo em siglas).
    am2 = data["states"]["AM"]["coverage"].get("covid", {}).get("2_doses")
    ap2 = data["states"]["AP"]["coverage"].get("covid", {}).get("2_doses")
    if am2 is not None and ap2 is not None and 80 <= float(am2) <= 90 and 80 <= float(ap2) <= 90:
        ok(f"Covid 2 doses AM={am2} AP={ap2}")
    else:
        fail(f"Covid 2 doses AM/AP inválidos: AM={am2} AP={ap2}")

    geo_ufs = {f["properties"]["sigla"] for f in geo["features"]}
    data_ufs = set(data["states"].keys())
    if geo_ufs == data_ufs:
        ok(f"GeoJSON alinhado às 27 UFs ({len(geo_ufs)})")
    else:
        fail(f"UF mismatch geo={sorted(geo_ufs ^ data_ufs)}")

    sc = SHORTCODE.read_text(encoding="utf-8")
    if "vac_desinfo_slide" in sc and "vac-desinfo" in sc:
        ok("shortcode registra slide vac-desinfo (5º do carrossel)")
    else:
        fail("shortcode sem vac_desinfo_slide")

    js = JS.read_text(encoding="utf-8")
    for marker in (
        "dsnVacDesinfoRefresh",
        "selectedUf",
        "styleFeature",
        "buildSelectors",
        "buildAggregateCharts",
    ):
        if marker in js:
            ok(f"JS contém {marker}")
        else:
            fail(f"JS sem {marker}")

    css = CSS.read_text(encoding="utf-8")
    if "padding-left: 5%" in css and ":has(.dsn-vacmap)" in css:
        ok("CSS padding 5% no slide 5")
    else:
        fail("CSS sem padding 5% isolado ao slide 5")

    partial = PARTIAL.read_text(encoding="utf-8")
    for canvas_id in (
        "dsn-vacmap-chart-topics",
        "dsn-vacmap-chart-vaccines",
        "dsn-vacmap-chart-classification",
        "dsn-vacmap-chart-stance",
    ):
        if canvas_id in partial:
            ok(f"partial contém {canvas_id}")
        else:
            fail(f"partial sem {canvas_id}")

    agg = data.get("aggregates") or {}
    topics = agg.get("topics") or []
    vaccines = agg.get("vaccines_mentioned") or []
    classification = agg.get("classification") or []
    stance = agg.get("stance") or []
    if len(topics) >= 6:
        ok(f"aggregates.topics={len(topics)}")
    else:
        fail(f"aggregates.topics insuficiente: {len(topics)}")
    if len(vaccines) >= 5:
        ok(f"aggregates.vaccines_mentioned={len(vaccines)}")
    else:
        fail(f"aggregates.vaccines_mentioned insuficiente: {len(vaccines)}")
    if len(classification) >= 4:
        ok(f"aggregates.classification={len(classification)}")
    else:
        fail(f"aggregates.classification vazio/curto: {len(classification)}")
    if len(stance) >= 3:
        ok(f"aggregates.stance={len(stance)}")
    else:
        fail(f"aggregates.stance vazio/curto: {len(stance)}")

    dash = PLUGIN / "includes" / "class-dsn-dashboard.php"
    dash_txt = dash.read_text(encoding="utf-8") if dash.exists() else ""
    if "chartjs" in dash_txt and "chart.js" in dash_txt.lower():
        ok("Chart.js enfileirado no plugin")
    else:
        fail("Chart.js não enfileirado")

    out = ROOT / "data" / "exports" / "vac_desinfo_validation.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ok": not errors,
        "errors": errors,
        "defaults": defaults,
        "total_messages": data["meta"]["total_messages"],
        "states_with_messages": sorted(msg_ufs),
        "sp_influenza_2024": sp,
        "aggregates": {
            "topics": len(topics),
            "vaccines_mentioned": len(vaccines),
            "classification": len(classification),
            "stance": len(stance),
        },
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"→ {out}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
