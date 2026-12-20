#!/usr/bin/env python3
"""Valida dash Telegram [NM] + embed anônimo + Vega treemap + carrossel WP."""

from __future__ import annotations

import base64
import http.cookiejar
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from nm_panel_titles import TITLE as _NM_TITLE  # noqa: E402

DASH_ID = "nm-dash-telegram-vacinas-volume"
VIZ_ID = "nm-viz-tg-videos-treemap"
HOST = "https://telegram.metodosdigitais.org"
EXPECTED = [
    _NM_TITLE["telegram"]["vacinas"],
    _NM_TITLE["telegram"]["volume"],
    _NM_TITLE["telegram"]["videos"],
]
ENV_PATH = ROOT / ".env"


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def auth_header() -> str:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER") or ""
    pw = env.get("senha") or env.get("KIBANA_PASSWORD") or ""
    return "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()


def main() -> int:
    errors: list[str] = []

    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    spa = opener.open(
        f"{HOST}/app/dashboards?auth_provider_hint=anonymous1",
        timeout=60,
    )
    print("SPA", spa.status, "cookies", [c.name for c in cj])

    req = urllib.request.Request(
        f"{HOST}/api/saved_objects/dashboard/{DASH_ID}",
        headers={"kbn-xsrf": "true", "Accept": "application/json"},
    )
    resp = opener.open(req, timeout=60)
    body = json.loads(resp.read().decode("utf-8"))
    panels = json.loads(body["attributes"]["panelsJSON"])
    titles = [p.get("title") for p in panels]
    print("anon GET", resp.status, titles)
    if titles != EXPECTED:
        errors.append(f"titles mismatch: {titles}")

    filters = json.loads(
        body["attributes"]["kibanaSavedObjectMeta"]["searchSourceJSON"]
    ).get("filter") or []
    if any("__api_id__" in json.dumps(f) for f in filters):
        errors.append("dashboard still has __api_id__ filter chip")

    # Vega visualization
    vreq = urllib.request.Request(
        f"{HOST}/api/saved_objects/visualization/{VIZ_ID}",
        headers={
            "Authorization": auth_header(),
            "kbn-xsrf": "true",
            "Accept": "application/json",
        },
    )
    viz = json.loads(urllib.request.urlopen(vreq, timeout=60).read().decode())
    vs = json.loads(viz["attributes"]["visState"])
    if vs.get("type") != "vega":
        errors.append(f"videos viz type={vs.get('type')} expected vega")
    raw_spec = vs.get("params", {}).get("spec")
    spec = json.loads(raw_spec) if isinstance(raw_spec, str) else (raw_spec or {})
    url = (spec.get("data") or [{}])[0].get("url") or {}
    if url.get("%context%") and "query" in (url.get("body") or {}):
        errors.append("vega body.query incompatible with %context%")
    blob = json.dumps(spec)
    if "datum.data.label" in blob or '"field": "data.label"' in blob:
        errors.append("vega still uses fragile nest path data.label")
    if "stratify" not in blob:
        errors.append("vega missing stratify")
    if any(d.get("name") == "root" for d in (spec.get("data") or [])):
        errors.append('vega dataset name "root" is reserved by Kibana')
    if "lines" not in {d.get("name") for d in (spec.get("data") or [])}:
        errors.append("vega missing multiline lines dataset")
    if "fold" not in blob or "clipped" not in blob:
        errors.append("vega missing wrap/ellipsis transforms (fold/clipped)")

    vid_panel = next((p for p in panels if p.get("title") == EXPECTED[2]), None)
    if not vid_panel or vid_panel.get("type") != "visualization":
        errors.append("videos panel is not visualization ref")
    refs = body.get("references") or []
    if not any(r.get("id") == VIZ_ID for r in refs):
        errors.append("dashboard missing ref to videos vega viz")

    src = (ROOT / "wp-content/plugins/dsn-dashboard/includes/class-dsn-shortcode.php").read_text(
        encoding="utf-8"
    )
    if "nm-dash-telegram-vacinas-volume" not in src or "telegram_embed" not in src:
        errors.append("wordpress shortcode missing telegram embed")
    wa = src.find("'platform' => 'whatsapp'")
    tg = src.find("'platform' => 'telegram'")
    vac = src.find("$slides[] = self::vac_desinfo_slide();")
    if not (0 < wa < tg < vac):
        errors.append(f"slide order wrong wa={wa} tg={tg} vac={vac}")

    # embed URL must put embed=true after hash
    if "telegram_embed" in src:
        # crude: telegram_embed method should have embed=true after #/view
        start = src.find("function telegram_embed")
        chunk = src[start : start + 600]
        if "?embed=true" not in chunk or "embed=true#/view" in chunk:
            # OK if pattern is #/view/...'?embed=true
            if "#/view/" not in chunk or "embed=true" not in chunk:
                errors.append("telegram_embed URL pattern looks wrong")

    intro = (
        ROOT / "wp-content/plugins/dsn-dashboard/templates/partials/panel-intro.php"
    ).read_text(encoding="utf-8")
    if "cinco visões" not in intro or "Telegram" not in intro:
        errors.append("panel-intro incomplete")

    out = {
        "ok": len(errors) == 0,
        "errors": errors,
        "dashboard_id": DASH_ID,
        "titles": titles,
        "vega_id": VIZ_ID,
        "embed_url": (
            f"{HOST}/app/dashboards?auth_provider_hint=anonymous1"
            f"#/view/{DASH_ID}?embed=true&show-time-filter=true"
            "&_g=(refreshInterval:(pause:!t,value:0),time:(from:'2020-01-01T00:00:00.000Z',to:now))"
        ),
    }
    path = ROOT / "data/exports/nm_telegram_dashboard_validation.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if errors:
        print("FAIL")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
