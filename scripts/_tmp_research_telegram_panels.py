"""READ-ONLY: extract fields from telegram dashboard a419 panels + index probes."""
from __future__ import annotations

import base64
import json
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "exports" / "_tmp_telegram_research"
ISC = "https://isc.metodosdigitais.org"
TG = "https://telegram.metodosdigitais.org"
CTX = ssl.create_default_context()


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def auth_header(user: str, password: str) -> str:
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


def http(method: str, base: str, path: str, auth: str, body: bytes | None = None, timeout: int = 90):
    url = base.rstrip("/") + path
    headers = {
        "Authorization": auth,
        "kbn-xsrf": "true",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "dsn-research/1.0",
    }
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001
        return None, repr(e)


def walk_fields(obj, found: set[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("fieldName", "field", "sourceField") and isinstance(v, str) and v:
                found.add(v)
            if k == "params" and isinstance(v, dict) and isinstance(v.get("field"), str):
                found.add(v["field"])
            # KQL / query strings
            if k in ("query", "kuery", "language") and isinstance(v, str):
                for m in re.findall(r"\b([a-zA-Z_][\w.]*)\s*:", v):
                    if m not in ("http", "https", "or", "and", "not"):
                        found.add(f"kql:{m}")
            walk_fields(v, found)
    elif isinstance(obj, list):
        for i in obj:
            walk_fields(i, found)


def extract_panel_detail(panel: dict) -> dict:
    cfg = panel.get("embeddableConfig") or {}
    attrs = cfg.get("attributes") or {}
    state = attrs.get("state") or {}
    fields: set[str] = set()
    walk_fields(panel, fields)
    # datasource layers columns
    ds = ((state.get("datasourceStates") or {}).get("indexpattern") or {}).get("layers") or {}
    columns_info = []
    for layer_id, layer in ds.items():
        for col_id, col in (layer.get("columns") or {}).items():
            columns_info.append(
                {
                    "layer": layer_id,
                    "col": col_id,
                    "operation": col.get("operationType"),
                    "label": col.get("label"),
                    "sourceField": col.get("sourceField"),
                    "params": {
                        k: col.get("params", {}).get(k)
                        for k in ("field", "filters", "interval", "size", "orderBy", "orderDirection")
                        if col.get("params") and k in col.get("params", {})
                    },
                }
            )
            if col.get("sourceField"):
                fields.add(col["sourceField"])
    filters = []
    q = state.get("query") or {}
    if q:
        filters.append({"query": q})
    for f in state.get("filters") or []:
        filters.append(f)
    return {
        "panelIndex": panel.get("panelIndex") or (panel.get("gridData") or {}).get("i"),
        "title": panel.get("title") or attrs.get("title"),
        "type": panel.get("type"),
        "visualizationType": attrs.get("visualizationType"),
        "fields": sorted(fields),
        "columns": columns_info,
        "query_filters_sample": filters[:8],
        "savedVisId": panel.get("id") or (cfg.get("savedVis") or {}).get("id"),
    }


def main() -> None:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER")
    password = env.get("senha") or env.get("KIBANA_PASSWORD")
    auth = auth_header(user, password)

    dash = json.loads((OUT / "tg_dash_a419.json").read_text(encoding="utf-8"))
    attrs = dash["attributes"]
    panels = json.loads(attrs["panelsJSON"])

    details = [extract_panel_detail(p) for p in panels]

    # Resolve untitled visualization panels via references / id
    untitled = []
    for p in panels:
        if p.get("type") == "visualization" and not (p.get("title") or (p.get("embeddableConfig") or {}).get("attributes")):
            untitled.append(p.get("panelIndex") or (p.get("gridData") or {}).get("i"))

    # Fetch referenced visualizations if panel has id in references style
    # In Kibana 7 panels may use "id" for saved viz
    viz_fetches = {}
    for p in panels:
        if p.get("type") == "visualization":
            vid = p.get("id")
            if not vid:
                # sometimes in embeddableConfig
                vid = (p.get("embeddableConfig") or {}).get("id")
            if vid:
                st, body = http("GET", TG, f"/api/saved_objects/visualization/{vid}", auth)
                viz_fetches[vid] = {"status": st}
                if st == 200:
                    v = json.loads(body)
                    title = (v.get("attributes") or {}).get("title")
                    fields: set[str] = set()
                    walk_fields(v, fields)
                    viz_fetches[vid]["title"] = title
                    viz_fetches[vid]["fields"] = sorted(fields)
                    (OUT / f"tg_viz_{vid}.json").write_text(body, encoding="utf-8")

    # Also search for vacina-related dashboards/panels titles
    for label, path in [
        (
            "tg_find_vacina_dash",
            "/api/saved_objects/_find?type=dashboard&search_fields=title&search=*vacin*&per_page=50",
        ),
        (
            "tg_find_vacina_vis",
            "/api/saved_objects/_find?type=visualization&search_fields=title&search=*vacin*&per_page=50",
        ),
        (
            "tg_find_vacina_lens",
            "/api/saved_objects/_find?type=lens&search_fields=title&search=*vacin*&per_page=50",
        ),
        (
            "tg_dash_telegram_isc",
            "/api/saved_objects/dashboard/c81a3180-fc6d-11f0-807e-bf9b82510ab3",
        ),
        (
            "tg_dash_vacinacao",
            "/api/saved_objects/dashboard/9540d040-f2d6-11ee-ab43-0fca6eb00c8d",
        ),
        (
            "tg_dv_chat",
            "/api/saved_objects/index-pattern/2cdcc340-9033-11ec-8708-5bb416e68006",
        ),
        (
            "tg_dv_telegram_chats",
            "/api/saved_objects/index-pattern/ddc1d430-69fb-11ef-8aba-970b9d41e431",
        ),
    ]:
        st, body = http("GET", TG, path, auth)
        (OUT / f"{label}.json").write_text(body, encoding="utf-8")
        print(label, st, "len", len(body))

    # Index listing via console proxy variants + internal ES
    index_probes = {}
    for base, label_prefix in [(ISC, "isc"), (TG, "tg")]:
        probes = [
            ("console_cat", "/api/console/proxy?path=_cat%2Findices%3Fv&method=GET"),
            ("console_cat2", "/api/console/proxy?path=%2F_cat%2Findices%3Fv&method=GET"),
            (
                "es_search_telegram",
                "/api/console/proxy?path=telegram_chats*%2F_search%3Fsize%3D0&method=GET",
            ),
            (
                "es_search_chat",
                "/api/console/proxy?path=chat*%2F_search%3Fsize%3D0&method=GET",
            ),
            ("internal_es", "/internal/search/es"),
            (
                "index_patterns_fields_chat",
                "/api/index_patterns/_fields_for_wildcard?pattern=chat*&meta_fields=_source",
            ),
            (
                "index_patterns_fields_tg",
                "/api/index_patterns/_fields_for_wildcard?pattern=telegram_chats*&meta_fields=_source",
            ),
            (
                "data_views_fields",
                "/api/data_views/data_view/2cdcc340-9033-11ec-8708-5bb416e68006",
            ),
        ]
        for name, path in probes:
            # POST empty for internal search
            if name == "internal_es":
                payload = json.dumps(
                    {
                        "params": {
                            "index": "telegram*,chat*",
                            "body": {"size": 0, "aggs": {"idxs": {"terms": {"field": "_index", "size": 50}}}},
                        }
                    }
                ).encode()
                st, body = http("POST", base, path, auth, body=payload)
            else:
                st, body = http("GET", base, path, auth)
            key = f"{label_prefix}_{name}"
            index_probes[key] = {"status": st, "preview": body[:800]}
            (OUT / f"{key}.json").write_text(body, encoding="utf-8")
            print(key, st, "len", len(body))

    # Anonymous access patterns on ISC like WP uses
    anon = {}
    for label, url in [
        ("isc_anon_embed_dash", ISC + "/s/public/app/dashboards"),
        ("isc_anon_api_status", ISC + "/s/public/api/status"),
        ("isc_anon_login_page", ISC + "/login"),
        ("tg_anon_api_status", TG + "/api/status"),
        ("tg_anon_s_public_status", TG + "/s/public/api/status"),
    ]:
        req = urllib.request.Request(url, headers={"User-Agent": "dsn-research/1.0"}, method="GET")
        try:
            with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
                body = resp.read()
                anon[label] = {"status": resp.status, "final_url": resp.geturl(), "len": len(body)}
        except urllib.error.HTTPError as e:
            anon[label] = {"status": e.code, "preview": e.read()[:200].decode(errors="replace")}
        except Exception as e:  # noqa: BLE001
            anon[label] = {"error": repr(e)}

    # Check anonymous access with cookie/sessionless for saved objects on ISC public
    st, body = http("GET", ISC, "/s/public/api/saved_objects/_find?type=dashboard&per_page=5", "")
    # empty auth won't work with our helper (still sends Authorization empty) - do raw
    req = urllib.request.Request(
        ISC + "/s/public/api/saved_objects/_find?type=dashboard&per_page=5",
        headers={"kbn-xsrf": "true", "Accept": "application/json", "User-Agent": "dsn-research/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
            anon["isc_public_find_noauth"] = {"status": resp.status, "len": len(resp.read())}
    except urllib.error.HTTPError as e:
        anon["isc_public_find_noauth"] = {"status": e.code, "preview": e.read()[:300].decode(errors="replace")}
    except Exception as e:  # noqa: BLE001
        anon["isc_public_find_noauth"] = {"error": repr(e)}

    req = urllib.request.Request(
        TG + "/api/saved_objects/_find?type=dashboard&per_page=5",
        headers={"kbn-xsrf": "true", "Accept": "application/json", "User-Agent": "dsn-research/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
            anon["tg_find_noauth"] = {"status": resp.status, "len": len(resp.read())}
    except urllib.error.HTTPError as e:
        anon["tg_find_noauth"] = {"status": e.code, "preview": e.read()[:300].decode(errors="replace")}
    except Exception as e:  # noqa: BLE001
        anon["tg_find_noauth"] = {"error": repr(e)}

    # Parse data view fields from chat*
    chat_dv = json.loads((OUT / "tg_dv_chat.json").read_text(encoding="utf-8"))
    chat_fields_raw = (chat_dv.get("attributes") or {}).get("fields") or "[]"
    chat_fields = json.loads(chat_fields_raw) if isinstance(chat_fields_raw, str) else chat_fields_raw
    interesting = [
        f
        for f in chat_fields
        if any(
            x in (f.get("name") or "").lower()
            for x in (
                "vacin",
                "video",
                "link",
                "youtu",
                "date",
                "time",
                "share",
                "view",
                "chat",
                "group",
                "canal",
                "message",
                "text",
                "media",
                "forward",
                "url",
                "user",
                "bot",
            )
        )
    ]

    # Focus panels of interest
    focus_titles = []
    for d in details:
        t = (d.get("title") or "").lower()
        if any(
            k in t
            for k in (
                "video",
                "vídeo",
                "vacin",
                "volume",
                "tempo",
                "partilh",
                "compartilh",
                "link",
            )
        ):
            focus_titles.append(d)

    # Telegram ISC dash panels titles
    tg_isc_panels = []
    tg_isc_path = OUT / "tg_dash_telegram_isc.json"
    if tg_isc_path.exists() and tg_isc_path.stat().st_size > 100:
        try:
            td = json.loads(tg_isc_path.read_text(encoding="utf-8"))
            tpanels = json.loads((td.get("attributes") or {}).get("panelsJSON") or "[]")
            for p in tpanels:
                cfg = p.get("embeddableConfig") or {}
                a = cfg.get("attributes") or {}
                tg_isc_panels.append(
                    {
                        "panelIndex": p.get("panelIndex"),
                        "title": p.get("title") or a.get("title"),
                        "type": p.get("type"),
                        "visualizationType": a.get("visualizationType"),
                    }
                )
        except Exception as e:  # noqa: BLE001
            tg_isc_panels = [{"error": repr(e)}]

    report = {
        "dash_a419_title": attrs.get("title"),
        "panel_details_focus": focus_titles,
        "all_panel_titles": [
            {"panelIndex": d["panelIndex"], "title": d["title"], "type": d["type"], "viz": d["visualizationType"]}
            for d in details
        ],
        "viz_fetches": viz_fetches,
        "untitled_panel_ids": untitled,
        "chat_data_view": {
            "id": "2cdcc340-9033-11ec-8708-5bb416e68006",
            "title": (chat_dv.get("attributes") or {}).get("title"),
            "timeFieldName": (chat_dv.get("attributes") or {}).get("timeFieldName"),
            "interesting_fields": [
                {"name": f.get("name"), "type": f.get("type"), "esTypes": f.get("esTypes")} for f in interesting
            ],
            "field_count": len(chat_fields),
        },
        "index_probes": index_probes,
        "anon": anon,
        "telegram_isc_dash_panels": tg_isc_panels,
    }

    # vacina find summaries
    for fname in ("tg_find_vacina_dash", "tg_find_vacina_vis", "tg_find_vacina_lens"):
        p = OUT / f"{fname}.json"
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                report[fname] = [
                    {
                        "id": so.get("id"),
                        "title": (so.get("attributes") or {}).get("title"),
                        "type": so.get("type"),
                    }
                    for so in data.get("saved_objects", [])
                ]
            except Exception:  # noqa: BLE001
                pass

    (OUT / "panel_fields_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("WROTE panel_fields_report.json")
    print("FOCUS panels:", len(focus_titles))
    for d in focus_titles:
        print("-", d["title"], "| fields:", d["fields"][:20])


if __name__ == "__main__":
    main()
