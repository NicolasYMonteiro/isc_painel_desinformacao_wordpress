#!/usr/bin/env python3
"""Inspeciona a viz de frequência YouTube no space NM."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "nmq", Path(__file__).with_name("nm_chart_quality.py")
)
nmq = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(nmq)


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))
    viz = c.kbn("GET", "/api/saved_objects/visualization/nm-viz-yt-term-frequency")
    vs = json.loads(viz["attributes"]["visState"])
    raw = vs["params"]["spec"]
    s = json.loads(raw)
    print("title", viz["attributes"]["title"])
    print("type", vs["type"])
    print("schema_ok", '"$schema"' in raw)
    print("autosize", s.get("autosize"))
    print("padding", s.get("padding"))
    print("width", s.get("width"), "height", s.get("height"))
    print("top_keys", list(s.keys())[:20])
    if "layer" in s:
        enc = s["layer"][0]["encoding"]
        print("vl_y", json.dumps(enc.get("y"), ensure_ascii=False)[:500])
        print("vl_x", json.dumps(enc.get("x"), ensure_ascii=False)[:500])
        vals = s["data"]["values"]
    elif "marks" in s:
        print("vega_axes", json.dumps(s.get("axes"), ensure_ascii=False)[:800])
        print("vega_scales", [x.get("name") for x in s.get("scales", [])])
        vals = s["data"][0]["values"] if isinstance(s.get("data"), list) else s["data"]["values"]
    else:
        vals = []
    print("n", len(vals))
    print("first5", [(v.get("term"), v.get("video_count")) for v in vals[:5]])
    counts = [v["video_count"] for v in vals]
    print("sorted_desc", counts == sorted(counts, reverse=True))
    dash = nmq.get_dash(c, nmq.DASH["youtube"])
    panels = json.loads(dash["attributes"]["panelsJSON"])
    for p in panels:
        title = p.get("title") or ""
        if "Frequ" in title or "term-frequency" in str(p.get("panelIndex")):
            print(
                "panel",
                p.get("panelIndex"),
                p.get("type"),
                p.get("panelRefName"),
                title,
            )
    for r in dash.get("references") or []:
        if "term" in r.get("name", "").lower() or "term" in r.get("id", "").lower():
            print("ref", r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
