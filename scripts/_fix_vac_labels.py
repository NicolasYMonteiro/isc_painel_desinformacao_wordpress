#!/usr/bin/env python3
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "nmq", Path(__file__).with_name("nm_chart_quality.py")
)
nmq = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(nmq)


def fill_labels(panel: dict) -> list[str]:
    found = nmq.find_filters_column(panel)
    if not found:
        return []
    _lid, cid, col = found
    for f in col["params"]["filters"]:
        if not (f.get("label") or "").strip():
            q = (f.get("input") or {}).get("query") or ""
            f["label"] = q.strip().strip('"')
    for layer in nmq.lens_layers(panel).values():
        if cid in (layer.get("columns") or {}):
            layer["columns"][cid]["params"]["filters"] = col["params"]["filters"]
    return [f.get("label") for f in col["params"]["filters"]]


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))
    for name, did in nmq.DASH.items():
        dash = nmq.get_dash(c, did)
        panels = json.loads(dash["attributes"]["panelsJSON"])
        changed = False
        for p in panels:
            if p.get("title") == "Vacinas citadas" and nmq.find_filters_column(p):
                labs = fill_labels(p)
                print(name, labs[:12])
                changed = True
        if changed:
            nmq.put_dash(
                c,
                did,
                {**dash["attributes"], "panelsJSON": json.dumps(panels)},
                nmq.refs_keep(dash.get("references") or [], panels),
            )
            print("fixed", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
