#!/usr/bin/env python3
"""Garante eixos categóricos visíveis nos gráficos de barras [NM]."""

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


def fix_horizontal_bar_axes(panel: dict) -> list[str]:
    """Move categoria de splitAccessor -> xAccessor; liga ticks/títulos."""
    notes: list[str] = []
    if panel.get("type") != "lens":
        return notes
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.get("visualization") or {}
    changed = False

    for layer in vis.get("layers") or []:
        st = layer.get("seriesType") or ""
        if "bar" not in st and st != "bar_horizontal":
            continue
        split = layer.get("splitAccessor")
        xacc = layer.get("xAccessor")
        accessors = layer.get("accessors") or []

        # Caso quebrado: categoria no split + sem xAccessor (eixo some se legenda off)
        if split and not xacc:
            layer["xAccessor"] = split
            layer["splitAccessor"] = None
            # remove color mapping tied to split
            layer.pop("colorMapping", None)
            notes.append(f"{panel.get('title')}: splitAccessor -> xAccessor")
            changed = True
        elif split and xacc and split != xacc:
            # categoria duplicada: preferir eixo, limpar split
            layer["splitAccessor"] = None
            layer.pop("colorMapping", None)
            notes.append(f"{panel.get('title')}: removeu splitAccessor extra")
            changed = True

        if st == "bar_horizontal" or st.endswith("horizontal"):
            # garantir metric nos accessors
            if not accessors and layer.get("yAccessors"):
                layer["accessors"] = list(layer["yAccessors"])
                changed = True

    # Visibilidade de eixos
    vis.setdefault(
        "tickLabelsVisibilitySettings",
        {"x": True, "yLeft": True, "yRight": True},
    )
    vis["tickLabelsVisibilitySettings"]["x"] = True
    vis["tickLabelsVisibilitySettings"]["yLeft"] = True
    vis.setdefault(
        "axisTitlesVisibilitySettings",
        {"x": True, "yLeft": True, "yRight": True},
    )
    vis["axisTitlesVisibilitySettings"]["x"] = True
    vis["axisTitlesVisibilitySettings"]["yLeft"] = True

    # Barras simples: legenda off (categoria no eixo)
    for layer in vis.get("layers") or []:
        if layer.get("seriesType") in ("bar_horizontal", "bar") and not layer.get(
            "splitAccessor"
        ):
            vis.setdefault("legend", {})
            vis["legend"]["isVisible"] = False
            changed = True
            break

    # Labels de valor ok; não esconder eixo
    if changed or True:
        # always persist visibility settings
        changed = True

    if changed:
        state["visualization"] = vis
        attrs["state"] = state
        panel.setdefault("embeddableConfig", {})["attributes"] = attrs
    return notes


def ensure_filter_labels(panel: dict) -> None:
    found = nmq.find_filters_column(panel)
    if not found:
        return
    _lid, cid, col = found
    for f in col["params"]["filters"]:
        if not (f.get("label") or "").strip():
            q = (f.get("input") or {}).get("query") or ""
            f["label"] = q.strip().strip('"')
    for layer in nmq.lens_layers(panel).values():
        if cid in (layer.get("columns") or {}):
            layer["columns"][cid]["params"]["filters"] = col["params"]["filters"]
            layer["columns"][cid]["label"] = layer["columns"][cid].get("label") or "Categoria"
            layer["columns"][cid]["customLabel"] = True


def main() -> int:
    env = nmq.load_env()
    c = nmq.Client(nmq.auth_header(env["user"], env["senha"]))

    for name, did in nmq.DASH.items():
        dash = nmq.get_dash(c, did)
        panels = json.loads(dash["attributes"]["panelsJSON"])
        all_notes: list[str] = []
        for p in panels:
            notes = fix_horizontal_bar_axes(p)
            ensure_filter_labels(p)
            all_notes.extend(notes)
            # dump layer config after
            if p.get("type") == "lens":
                vis = (
                    (p.get("embeddableConfig") or {})
                    .get("attributes", {})
                    .get("state", {})
                    .get("visualization", {})
                )
                for layer in vis.get("layers") or []:
                    if "bar" in (layer.get("seriesType") or ""):
                        print(
                            name,
                            p.get("title"),
                            "=>",
                            {
                                "seriesType": layer.get("seriesType"),
                                "xAccessor": layer.get("xAccessor"),
                                "splitAccessor": layer.get("splitAccessor"),
                                "accessors": layer.get("accessors"),
                                "legend": vis.get("legend"),
                            },
                        )
        nmq.put_dash(
            c,
            did,
            {**dash["attributes"], "panelsJSON": json.dumps(panels)},
            nmq.refs_keep(dash.get("references") or [], panels),
        )
        print("saved", name, all_notes or ["visibility only"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
