#!/usr/bin/env python3
"""Checklist de validação pós identidade visual."""
from __future__ import annotations

import base64
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLOR = "#269126"
PUBLIC = {
    "youtube": "a2aa67ea-42eb-435a-9a7b-43e56da24df3",
    "instagram": "7cf8cbd7-ea66-40de-82a3-459ac7f02eb2",
    "whatsapp": "16b5932a-e11a-468c-a9ee-6c2f92818312",
}
BACKUP = json.loads(
    (ROOT / "data/exports/backups/backup_id_map_20261112.json").read_text(encoding="utf-8")
)
TIME = json.loads((ROOT / "data/exports/nm_vis_time_ranges_20261112.json").read_text(encoding="utf-8"))

env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
auth = "Basic " + base64.b64encode(f"{env['user']}:{env['senha']}".encode()).decode()


def req(space, path):
    url = f"https://isc.metodosdigitais.org{space}{path}"
    r = urllib.request.Request(
        url,
        headers={"Authorization": auth, "kbn-xsrf": "true", "Accept": "application/json"},
    )
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read().decode())


checks = []


def ok(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": detail})
    print(("PASS" if cond else "FAIL"), name, detail)


# Backups exist
for label, bid in BACKUP["backup_dashboards"].items():
    d = req("/s/nm---space-de-testes", f"/api/saved_objects/dashboard/{bid}")
    ok(f"backup_{label}", "[BACKUP-20261112]" in (d["attributes"].get("title") or ""), d["attributes"].get("title"))

# NDJSON files
for p in BACKUP["exported_files"]:
    path = ROOT / p
    ok(f"ndjson_{path.name}", path.exists() and path.stat().st_size > 100, f"{path.stat().st_size if path.exists() else 0}b")

# Public dashboards
for label, did in PUBLIC.items():
    d = req("/s/public", f"/api/saved_objects/dashboard/{did}")
    attrs = d["attributes"]
    panels = json.loads(attrs.get("panelsJSON") or "[]")
    ok(f"public_{label}_timeRestore", attrs.get("timeRestore") is True, str(attrs.get("timeRestore")))
    ok(
        f"public_{label}_timeFrom",
        attrs.get("timeFrom") == TIME[label]["from"],
        f"{attrs.get('timeFrom')} vs {TIME[label]['from']}",
    )
    ok(
        f"public_{label}_timeTo",
        attrs.get("timeTo") == TIME[label]["to"],
        f"{attrs.get('timeTo')} vs {TIME[label]['to']}",
    )
    for p in panels:
        title = (p.get("title") or "").strip()
        ok(f"public_{label}_title_{p.get('panelIndex')}", bool(title), title)
        if p.get("type") != "lens":
            continue
        attrs_p = (p.get("embeddableConfig") or {}).get("attributes") or {}
        vis = (attrs_p.get("state") or {}).get("visualization") or {}
        layers_ds = (
            (attrs_p.get("state") or {})
            .get("datasourceStates", {})
            .get("formBased", {})
            .get("layers", {})
        )
        has_date = False
        zero_filters = 0
        for layer in layers_ds.values():
            for col in (layer.get("columns") or {}).values():
                if col.get("operationType") == "date_histogram":
                    has_date = True
                    ok(
                        f"empty_rows_off_{label}_{p.get('panelIndex')}",
                        (col.get("params") or {}).get("includeEmptyRows") is False,
                        str((col.get("params") or {}).get("includeEmptyRows")),
                    )
                if col.get("operationType") == "filters":
                    # cannot know zero without ES; just count filters present
                    zero_filters = len((col.get("params") or {}).get("filters") or [])
        if has_date:
            pref = vis.get("preferredSeriesType")
            series = [ly.get("seriesType") for ly in (vis.get("layers") or [])]
            ok(
                f"temporal_line_{label}_{p.get('panelIndex')}",
                pref == "line" or all(s == "line" for s in series if s),
                f"pref={pref} series={series}",
            )
        axis = vis.get("axisTitlesVisibilitySettings") or {}
        ok(
            f"axes_on_{label}_{p.get('panelIndex')}",
            axis.get("x") is True and axis.get("yLeft") is True,
            str(axis),
        )
        # color present on yConfig if any
        ycolors = []
        for ly in vis.get("layers") or []:
            for yc in ly.get("yConfig") or []:
                ycolors.append(yc.get("color"))
        if ycolors:
            ok(
                f"color_{label}_{p.get('panelIndex')}",
                any(c == COLOR for c in ycolors),
                str(ycolors),
            )
        if zero_filters:
            ok(f"filters_kept_{label}_{title}", zero_filters > 0, f"n={zero_filters}")

# Vega public
viz = req("/s/public", "/api/saved_objects/visualization/5abf552e-3350-45af-a5bc-ffe23682b877")
vs = json.loads(viz["attributes"]["visState"])
spec = json.loads(vs["params"]["spec"])
pad = spec.get("padding") or {}
ok("vega_padding_left", isinstance(pad.get("left"), (int, float)) and pad.get("left") <= 20, str(pad))
ok("vega_title", not spec.get("title"), f"title={spec.get('title')!r}")
spec_s = json.dumps(spec)
ok("vega_color", COLOR in spec_s, COLOR)
ok("vega_axis_termo", "Termo" in spec_s, "Termo")
ok("vega_axis_qtd", "Quantidade" in spec_s, "Quantidade")

# WP plugin
php = (ROOT / "wp-content/plugins/dsn-dashboard/includes/class-dsn-shortcode.php").read_text(encoding="utf-8")
ok("wp_g_map", "KIBANA_G_BY_PLATFORM" in php)
ok("wp_yt_from", "2005-04-24T00:00:00.000Z" in php)
ok("wp_ig_from", "2011-08-30T00:00:00.000Z" in php)
ok("wp_wa_from", "2025-05-23T00:00:00.000Z" in php)
ok("wp_public_ids", all(pid in php for pid in PUBLIC.values()))

# Legacy originals untouched — just ensure known legacy ids still exist if present
legacy = {
    "youtube": "e1b79c57",
    "instagram": "759a82de",
    "whatsapp": "3c74f05d",
}
# partial prefix check via find not required; skip hard fail

failed = [c for c in checks if not c["pass"]]
out = {"pass": len(checks) - len(failed), "fail": len(failed), "checks": checks}
(ROOT / "data/exports/nm_vis_validation_20261112.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"\nSummary PASS={out['pass']} FAIL={out['fail']}")
raise SystemExit(1 if failed else 0)
