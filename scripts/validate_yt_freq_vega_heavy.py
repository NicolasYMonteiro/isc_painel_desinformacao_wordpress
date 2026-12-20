#!/usr/bin/env python3
"""Validação pesada da viz de frequência YouTube (API). Sai !=0 se falhar."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "nmq", Path(__file__).with_name("nm_chart_quality.py")
)
nmq = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(nmq)

VIZ = "nm-viz-yt-term-frequency"
PANEL_ID = "nm-panel-yt-term-frequency-vega"


def fail(msg: str) -> None:
    print("FAIL:", msg)
    raise SystemExit(1)


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))

    viz = c.kbn("GET", f"/api/saved_objects/visualization/{VIZ}")
    vs = json.loads(viz["attributes"]["visState"])
    raw = vs["params"]["spec"]
    s = json.loads(raw)

    if vs.get("type") != "vega":
        fail(f"type={vs.get('type')}")
    if '"$schema"' not in raw:
        fail("missing $schema in spec string")
    if "vega/v5.json" not in raw:
        fail("expected pure Vega v5 schema (not vega-lite)")
    if "vega-lite" in raw:
        fail("still using vega-lite")

    # data
    data = s.get("data")
    if not isinstance(data, list) or not data:
        fail("vega data must be a list with table")
    values = data[0].get("values") or []
    if len(values) < 5:
        fail(f"too few terms: {len(values)}")
    counts = [int(v["video_count"]) for v in values]
    if counts != sorted(counts, reverse=True):
        fail(f"values not sorted desc: {counts[:5]}...")

    # labels / axes
    mark_names = {m.get("name") for m in s.get("marks", [])}
    if "term_labels" not in mark_names:
        fail(f"missing term_labels mark; have {mark_names}")
    if "bars" not in mark_names:
        fail(f"missing bars mark; have {mark_names}")
    if "value_labels" not in mark_names:
        fail(f"missing value_labels mark; have {mark_names}")

    axes = s.get("axes") or []
    axis_titles = " ".join(str(a.get("title") or "") for a in axes)
    if "Quantidade" not in axis_titles:
        fail(f"Quantidade axis title missing: {axis_titles!r}")

    scales = {sc.get("name"): sc for sc in s.get("scales", [])}
    if "xscale" not in scales or "yscale" not in scales:
        fail(f"missing scales: {list(scales)}")
    ydom = scales["yscale"].get("domain") or {}
    ysort = (ydom.get("sort") or {}) if isinstance(ydom, dict) else {}
    if ysort.get("order") != "descending":
        fail(f"yscale domain sort not descending: {ysort}")

    # dashboard wiring
    dash = nmq.get_dash(c, nmq.DASH["youtube"])
    panels = json.loads(dash["attributes"]["panelsJSON"])
    freq = [p for p in panels if p.get("panelIndex") == PANEL_ID]
    if len(freq) != 1:
        fail(f"expected 1 freq panel, got {len(freq)}")
    p0 = freq[0]
    if p0.get("type") != "visualization":
        fail(f"panel type {p0.get('type')}")
    if p0.get("panelRefName") != "panel_nm_yt_term_frequency_vega":
        fail(f"bad panelRefName {p0.get('panelRefName')}")
    refs = dash.get("references") or []
    hit = [
        r
        for r in refs
        if r.get("name") == "panel_nm_yt_term_frequency_vega" and r.get("id") == VIZ
    ]
    if not hit:
        fail(f"missing dash ref to {VIZ}: {refs}")

    # sanity: top term
    if values[0]["term"] != "Segura / segurança (segura)":
        fail(f"unexpected top term {values[0]}")
    if int(values[0]["video_count"]) != 2912:
        fail(f"unexpected top count {values[0]}")

    print("PASS_API")
    print("terms", len(values))
    print("top3", [(v["term"], v["video_count"]) for v in values[:3]])
    print("marks", sorted(mark_names))
    print("axes", axis_titles)
    print("panel", p0.get("title"), "h=", p0.get("gridData", {}).get("h"))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        print("FAIL: exception", exc)
        raise SystemExit(1) from exc
