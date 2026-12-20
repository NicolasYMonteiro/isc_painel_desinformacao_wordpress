#!/usr/bin/env python3
"""Recorta dashboards [NM] para a allowlist de painéis por plataforma."""

from __future__ import annotations

import base64
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nm_panel_titles import TITLE  # noqa: E402

ENV_PATH = ROOT / ".env"
KIBANA = "https://isc.metodosdigitais.org"
SPACE = "/s/nm---space-de-testes"

DASH = {
    "youtube": "fce8bb7f-7ee5-40ec-ba2c-85da02390e1e",
    "instagram": "54783f04-9d09-4d12-9ae9-4c445877f991",
    "whatsapp": "d512d611-ca25-4b4c-8fa5-bb3d73c8ea24",
}

# Data views (cópias no space NM)
IP_WHATSAPP = "9ea392c7-b152-402b-af80-b16feb2d822f"
IP_INSTAGRAM = "04ff773d-73d9-4708-aaf3-4b7103718f37"
IP_YOUTUBE = "fbdda339-2744-4e89-9b40-57fbe52055a0"


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def auth_header(user: str, password: str) -> str:
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


class Kbn:
    def __init__(self, auth: str):
        self.auth = auth

    def req(self, method: str, path: str, body: dict | None = None):
        url = f"{KIBANA}{SPACE}{path}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        r = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": self.auth,
                "kbn-xsrf": "true",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(r, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    def get_dash(self, did: str) -> dict:
        return self.req("GET", f"/api/saved_objects/dashboard/{did}")

    def put_dash(self, did: str, attributes: dict, references: list) -> dict:
        return self.req(
            "PUT",
            f"/api/saved_objects/dashboard/{did}",
            {"attributes": attributes, "references": references},
        )


def panel_by_id(panels: list[dict], pid: str) -> dict:
    for p in panels:
        if p.get("panelIndex") == pid:
            return p
    raise KeyError(pid)


def set_title(panel: dict, title: str) -> dict:
    p = json.loads(json.dumps(panel))  # deep copy
    p["title"] = title
    cfg = p.get("embeddableConfig") or {}
    if "attributes" in cfg and isinstance(cfg["attributes"], dict):
        cfg["attributes"]["title"] = title
    p["embeddableConfig"] = cfg
    return p


def regrid(panels: list[dict], height: int = 18) -> list[dict]:
    out = []
    y = 0
    for p in panels:
        p = json.loads(json.dumps(p))
        pid = p["panelIndex"]
        p["gridData"] = {"x": 0, "y": y, "w": 48, "h": height, "i": pid}
        out.append(p)
        y += height
    return out


def filter_refs(refs: list[dict], panel_ids: set[str]) -> list[dict]:
    kept = []
    for r in refs or []:
        name = r.get("name") or ""
        # panelRefName style
        if name.startswith("panel_") and any(pid.replace("-", "") in name.replace("-", "") for pid in panel_ids):
            kept.append(r)
            continue
        # embeddable ref prefix panelIndex:
        for pid in panel_ids:
            if name.startswith(pid + ":") or name == f"panel_{pid}" or name.endswith(pid):
                kept.append(r)
                break
        else:
            # keep tag refs
            if r.get("type") == "tag":
                kept.append(r)
    # also keep exact panelRefName matches from panels
    return kept


def refs_for_panels(old_refs: list[dict], panels: list[dict]) -> list[dict]:
    """Keep references that mention kept panel indexes or panelRefName."""
    panel_ids = {p["panelIndex"] for p in panels}
    ref_names = {p.get("panelRefName") for p in panels if p.get("panelRefName")}
    kept = []
    seen = set()
    for r in old_refs or []:
        name = r.get("name") or ""
        key = (r.get("type"), r.get("id"), name)
        if key in seen:
            continue
        keep = False
        if name in ref_names:
            keep = True
        for pid in panel_ids:
            if name.startswith(pid + ":") or name == pid:
                keep = True
                break
        if r.get("type") == "tag":
            keep = True
        if keep:
            seen.add(key)
            kept.append(r)
    # Collect index-pattern refs embedded in by-value lens panels
    for p in panels:
        cfg = p.get("embeddableConfig") or {}
        attrs = cfg.get("attributes") or {}
        for ref in attrs.get("references") or []:
            key = (ref.get("type"), ref.get("id"), f"{p['panelIndex']}:{ref.get('name')}")
            if key in seen:
                continue
            kept.append(
                {
                    "type": ref["type"],
                    "id": ref["id"],
                    "name": f"{p['panelIndex']}:{ref['name']}",
                }
            )
            seen.add(key)
        # also formBased indexPatternId
        if p.get("type") == "lens" and attrs:
            for layer in (
                (attrs.get("state") or {})
                .get("datasourceStates", {})
                .get("formBased", {})
                .get("layers", {})
                .values()
            ):
                ip = layer.get("indexPatternId")
                if ip:
                    lname = f"{p['panelIndex']}:indexpattern-datasource-layer-{next(iter((attrs.get('state') or {}).get('visualization', {}).get('layers', [{'layerId':'x'}])))['layerId'] if False else 'auto'}"
    return kept


def make_volume_lens(index_id: str, time_field: str, title: str, layer_id: str) -> dict:
    col_time = f"{layer_id}-time"
    col_count = f"{layer_id}-count"
    return {
        "type": "lens",
        "title": title,
        "embeddableConfig": {
            "attributes": {
                "title": title,
                "visualizationType": "lnsXY",
                "type": "lens",
                "references": [
                    {
                        "type": "index-pattern",
                        "id": index_id,
                        "name": f"indexpattern-datasource-layer-{layer_id}",
                    }
                ],
                "state": {
                    "visualization": {
                        "legend": {"isVisible": False, "position": "right"},
                        "valueLabels": "hide",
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
                            "yLeft": True,
                            "yRight": True,
                        },
                        "preferredSeriesType": "area",
                        "layers": [
                            {
                                "layerId": layer_id,
                                "seriesType": "area",
                                "xAccessor": col_time,
                                "accessors": [col_count],
                                "layerType": "data",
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
                                        col_time: {
                                            "label": time_field,
                                            "dataType": "date",
                                            "operationType": "date_histogram",
                                            "sourceField": time_field,
                                            "isBucketed": True,
                                            "scale": "interval",
                                            "params": {
                                                "interval": "auto",
                                                "includeEmptyRows": True,
                                                "dropPartials": False,
                                            },
                                        },
                                        col_count: {
                                            "label": "Count",
                                            "dataType": "number",
                                            "operationType": "count",
                                            "isBucketed": False,
                                            "scale": "ratio",
                                            "sourceField": "___records___",
                                            "params": {"emptyAsNull": True},
                                        },
                                    },
                                    "columnOrder": [col_time, col_count],
                                    "incompleteColumns": {},
                                    "sampling": 1,
                                    "indexPatternId": index_id,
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


def slim_whatsapp(k: Kbn) -> None:
    did = DASH["whatsapp"]
    dash = k.get_dash(did)
    panels = json.loads(dash["attributes"]["panelsJSON"])
    vac = set_title(
        panel_by_id(panels, "acd9b4e1-01e0-4590-9aab-902e394d74fd"),
        TITLE["whatsapp"]["vacinas"],
    )
    vol = make_volume_lens(
        IP_WHATSAPP,
        "timestamp",
        TITLE["whatsapp"]["volume"],
        "nm-wa-vol-layer",
    )
    vol["panelIndex"] = "nm-wa-volume-over-time"
    vol["embeddableConfig"]["attributes"]["title"] = vol["title"]
    kept = regrid([vac, vol], height=20)
    attrs = dict(dash["attributes"])
    attrs["panelsJSON"] = json.dumps(kept)
    attrs["title"] = "[NM] Whatsapp ISC"
    refs = refs_for_panels(dash.get("references") or [], kept)
    # ensure volume IP ref
    refs.append(
        {
            "type": "index-pattern",
            "id": IP_WHATSAPP,
            "name": "nm-wa-volume-over-time:indexpattern-datasource-layer-nm-wa-vol-layer",
        }
    )
    k.put_dash(did, attrs, refs)
    print(f"WhatsApp slim OK ({len(kept)} panels)")


def slim_instagram(k: Kbn) -> None:
    """Mantém Vacinas + Volume + painéis das planilhas (xlsx Vega/markdown)."""
    did = DASH["instagram"]
    dash = k.get_dash(did)
    panels = json.loads(dash["attributes"]["panelsJSON"])

    def find_title(*needles: str) -> dict | None:
        for p in panels:
            t = (p.get("title") or "").lower()
            if all(n.lower() in t for n in needles):
                return p
        return None

    try:
        vac = panel_by_id(panels, "nm-ig-vacinas-citadas")
    except KeyError:
        vac = find_title("Vacinas citadas")
    vol = set_title(
        panel_by_id(panels, "1fbb3c86-87e6-496f-96d7-dc9fc73693ad"),
        TITLE["instagram"]["volume"],
    )
    xlsx_ids = [
        "nm-panel-ig-vac-classificacao",
        "nm-panel-ig-vac-mencoes",
        "nm-panel-ig-vac-mencoes-ano",
        "nm-panel-ig-vac-xlsx-disclaimer",
    ]
    xlsx_panels = []
    for pid in xlsx_ids:
        try:
            xlsx_panels.append(panel_by_id(panels, pid))
        except KeyError:
            pass

    ordered = []
    if vac is not None:
        ordered.append(set_title(vac, TITLE["instagram"]["vacinas"]))
    ordered.append(vol)
    ordered.extend(xlsx_panels)
    kept = regrid(ordered, height=18)
    attrs = dict(dash["attributes"])
    attrs["panelsJSON"] = json.dumps(kept)
    refs = refs_for_panels(dash.get("references") or [], kept)
    k.put_dash(did, attrs, refs)
    print(f"Instagram slim OK ({len(kept)} panels)")


def slim_youtube(k: Kbn) -> None:
    did = DASH["youtube"]
    dash = k.get_dash(did)
    panels = json.loads(dash["attributes"]["panelsJSON"])
    vac = set_title(
        panel_by_id(panels, "02d164f0-7ad0-40e9-8894-37e0360c5aea"),
        TITLE["youtube"]["vacinas"],
    )
    vol = set_title(
        panel_by_id(panels, "aa3a610b-a61b-428c-b4df-d08fae692812"),
        TITLE["youtube"]["volume"],
    )
    links_plat = set_title(
        panel_by_id(panels, "65696d03-752b-4bf5-a862-6281ac05414a"),
        TITLE["youtube"]["links_plat"],
    )
    links_desc = set_title(
        panel_by_id(panels, "477d7ac3-f4e3-460d-8933-4fb0829d403e"),
        TITLE["youtube"]["links_desc"],
    )
    kept = regrid([vac, vol, links_plat, links_desc], height=16)
    attrs = dict(dash["attributes"])
    attrs["panelsJSON"] = json.dumps(kept)
    refs = refs_for_panels(dash.get("references") or [], kept)
    k.put_dash(did, attrs, refs)
    print(f"YouTube slim OK ({len(kept)} panels)")


def main() -> int:
    env = load_env()
    k = Kbn(auth_header(env["user"], env["senha"]))
    slim_whatsapp(k)
    slim_instagram(k)
    slim_youtube(k)
    # verify counts
    for name, did in DASH.items():
        d = k.get_dash(did)
        n = len(json.loads(d["attributes"]["panelsJSON"]))
        titles = [
            p.get("title")
            for p in json.loads(d["attributes"]["panelsJSON"])
        ]
        print(name, n, titles)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
