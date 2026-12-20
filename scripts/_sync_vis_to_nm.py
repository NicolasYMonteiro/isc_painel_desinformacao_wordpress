#!/usr/bin/env python3
"""Sincroniza estado [NM][VIS] → dashboards [NM] canônicos (após backup)."""
from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = json.loads((ROOT / "data/exports/nm_vis_work_map_20261112.json").read_text(encoding="utf-8"))
NM = {
    "youtube": "fce8bb7f-7ee5-40ec-ba2c-85da02390e1e",
    "instagram": "54783f04-9d09-4d12-9ae9-4c445877f991",
    "whatsapp": "d512d611-ca25-4b4c-8fa5-bb3d73c8ea24",
}
TITLES = {
    "youtube": "[NM] YouTube ISC",
    "instagram": "[NM] Instagram ISC",
    "whatsapp": "[NM] Whatsapp ISC",
}
SPACE = "/s/nm---space-de-testes"
VEGA_VIS = MAP.get("vega_vis_id")
NM_VEGA = "nm-viz-yt-term-frequency"

env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
auth = "Basic " + base64.b64encode(f"{env['user']}:{env['senha']}".encode()).decode()


def req(method, path, body=None):
    url = f"https://isc.metodosdigitais.org{SPACE}{path}"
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
    with urllib.request.urlopen(r, timeout=180) as resp:
        raw = resp.read().decode()
        return json.loads(raw) if raw else {}


# Sync vega VIS content → nm-viz-yt-term-frequency (padding already fixed, keep in sync)
if VEGA_VIS:
    src = req("GET", f"/api/saved_objects/visualization/{VEGA_VIS}")
    dst = req("GET", f"/api/saved_objects/visualization/{NM_VEGA}")
    attrs = dict(dst["attributes"])
    for key in ("visState", "uiStateJSON", "description"):
        if key in src["attributes"]:
            attrs[key] = src["attributes"][key]
    attrs["title"] = "Frequência de termos YouTube"
    req(
        "PUT",
        f"/api/saved_objects/visualization/{NM_VEGA}",
        {"attributes": attrs, "references": dst.get("references") or []},
    )
    print("vega synced", VEGA_VIS, "->", NM_VEGA)

for label, vis_id in MAP["vis_dashboards"].items():
    src = req("GET", f"/api/saved_objects/dashboard/{vis_id}")
    dst_id = NM[label]
    dst = req("GET", f"/api/saved_objects/dashboard/{dst_id}")
    panels = json.loads(src["attributes"]["panelsJSON"])
    refs = json.loads(json.dumps(src.get("references") or []))
    # Remap visualization refs from VIS vega copy back to nm-viz id
    for r in refs:
        if r.get("type") == "visualization" and r.get("id") == VEGA_VIS:
            r["id"] = NM_VEGA
    for p in panels:
        if p.get("type") == "visualization" and (
            "frequ" in (p.get("title") or "").lower()
            or "termo" in (p.get("title") or "").lower()
        ):
            p["title"] = "Frequência de termos YouTube"
    attrs = dict(dst["attributes"])
    attrs["title"] = TITLES[label]
    attrs["panelsJSON"] = json.dumps(panels)
    attrs["optionsJSON"] = src["attributes"].get("optionsJSON", attrs.get("optionsJSON"))
    tr = MAP["time_ranges"][label]
    attrs["timeRestore"] = True
    attrs["timeFrom"] = tr["from"]
    attrs["timeTo"] = tr["to"]
    req(
        "PUT",
        f"/api/saved_objects/dashboard/{dst_id}",
        {"attributes": attrs, "references": refs},
    )
    print("OK", label, vis_id, "->", dst_id, "panels", len(panels), tr["from"], tr["to"])
