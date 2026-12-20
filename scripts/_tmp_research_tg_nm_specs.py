"""READ-ONLY: NM Telegram dashboard specs from telegram.metodosdigitais.org."""
from __future__ import annotations

import base64
import http.cookiejar
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "exports" / "_tmp_telegram_research"
OUT.mkdir(parents=True, exist_ok=True)
TG = "https://telegram.metodosdigitais.org"
CTX = ssl.create_default_context()

DASH_ISC = "c81a3180-fc6d-11f0-807e-bf9b82510ab3"
DASH_A419 = "a4194760-dde7-11f1-a10e-e3664a919b6a"
PANEL_VIDEOS = "7efdbd0c-3220-4964-a862-1962cfb24ca5"
PANEL_VOLUME = "21d852b2-18f1-44c9-b154-591b23ab4d3e"
DV_CHAT = "2cdcc340-9033-11ec-8708-5bb416e68006"

VACCINE_FILTER_BROAD = (
    'all_text: (((campanha* OR reforço* OR reforco* OR proteg* OR proteç* OR dose) AND '
    '(dengue OR "DTP" OR "Febre" OR Pólio* OR Mening* OR "Pentavalente" OR "Rotavírus" OR '
    'Hepatit* OR "Varicela" OR "Tríplice viral"  OR "DTPA" OR "HPV" OR BCG OR "Antirrábica" OR '
    'gripe* OR tétano OR antitetanica*) AND NOT gripen*) OR  (vacin* OR picada* OR picadinha* OR '
    'imuni* OR inje* OR "v@cin@" OR v4c1n4* OR Vassassina* OR Vaxina* OR vachina* OR vax* OR '
    "💉 OR bivalente OR monovalente OR pneumococo OR pneumococica OR \"tetra viral\" OR tetraviral OR "
    "coronavac OR sinovac)) AND NOT (pecuária or boi or vaca or agro or vet or pet or cachorro or "
    "gato or ave or fazenda or animais or dog or cachorrinha or cachorrinho or cachorra or cat or "
    "petshop or boiada or animal or cachorros or gatos or vacas or bois or veterinária or roça or "
    "suíno or cães or porco or leitões or bovino or “peixe-pedra”)"
)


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


def http_json(method: str, path: str, auth: str, body: dict | None = None, timeout: int = 120):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        TG.rstrip("/") + path,
        data=data,
        headers={
            "Authorization": auth,
            "kbn-xsrf": "true",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "dsn-research/1.0",
        },
        method=method,
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", errors="replace") or "null")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw)
        except Exception:  # noqa: BLE001
            parsed = {"raw": raw[:500]}
        return e.code, parsed


def panel_summary(p: dict) -> dict:
    cfg = p.get("embeddableConfig") or {}
    attrs = cfg.get("attributes") or {}
    title = p.get("title") or attrs.get("title")
    return {
        "panelIndex": p.get("panelIndex") or (p.get("gridData") or {}).get("i"),
        "title": title,
        "type": p.get("type"),
        "visualizationType": attrs.get("visualizationType"),
        "id": p.get("id"),
        "grid": p.get("gridData"),
    }


def extract_lens(p: dict) -> dict:
    cfg = p.get("embeddableConfig") or {}
    attrs = cfg.get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.get("visualization") or {}
    ds = ((state.get("datasourceStates") or {}).get("indexpattern") or {}).get("layers") or {}
    columns = []
    for lid, layer in ds.items():
        for cid, col in (layer.get("columns") or {}).items():
            columns.append(
                {
                    "layerId": lid,
                    "columnId": cid,
                    "operationType": col.get("operationType"),
                    "label": col.get("label"),
                    "sourceField": col.get("sourceField"),
                    "params": {
                        k: (col.get("params") or {}).get(k)
                        for k in (
                            "size",
                            "interval",
                            "orderBy",
                            "orderDirection",
                            "filters",
                            "emptyAsNull",
                        )
                        if (col.get("params") or {}).get(k) is not None
                    },
                }
            )
    layers_vis = vis.get("layers") or []
    return {
        "title": p.get("title") or attrs.get("title"),
        "visualizationType": attrs.get("visualizationType"),
        "preferredSeriesType": vis.get("preferredSeriesType"),
        "legend": vis.get("legend"),
        "query": state.get("query"),
        "filters": state.get("filters"),
        "columns": columns,
        "vis_layers": layers_vis,
        "references_inline": attrs.get("references"),
    }


def find_panel(panels: list, panel_id: str) -> dict | None:
    for p in panels:
        pid = p.get("panelIndex") or (p.get("gridData") or {}).get("i")
        if pid == panel_id:
            return p
    return None


def vaccine_filters_from_panels(panels: list) -> list[dict]:
    """Collect unique filter taxonomies labeled Vacinas / vaccine proportion panels."""
    found = []
    for p in panels:
        lens = extract_lens(p)
        title = (lens.get("title") or "") or ""
        if "vacin" not in title.lower() and "menções" not in title.lower() and "mencoes" not in title.lower():
            continue
        for col in lens.get("columns") or []:
            if col.get("operationType") == "filters" and col.get("params", {}).get("filters"):
                found.append(
                    {
                        "panelIndex": p.get("panelIndex"),
                        "panelTitle": title,
                        "viz": lens.get("visualizationType"),
                        "columnLabel": col.get("label"),
                        "filters": col["params"]["filters"],
                    }
                )
    return found


def anon_embed_probe(dash_id: str) -> dict:
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=CTX),
    )
    patterns = {
        "hint_before_hash_embed": (
            f"{TG}/app/dashboards?auth_provider_hint=anonymous1&embed=true"
            f"#/view/{dash_id}"
        ),
        "hint_before_hash_g": (
            f"{TG}/app/dashboards?auth_provider_hint=anonymous1"
            f"#/view/{dash_id}?embed=true&_g=(filters:!(),refreshInterval:(pause:!t,value:0),"
            f"time:(from:now-5y,to:now))"
        ),
        "s_public_hint": (
            f"{TG}/s/public/app/dashboards?auth_provider_hint=anonymous1&embed=true"
            f"#/view/{dash_id}"
        ),
    }
    out = {}
    for name, url in patterns.items():
        # fresh jar per pattern for spa load
        jar2 = http.cookiejar.CookieJar()
        opener2 = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(jar2),
            urllib.request.HTTPSHandler(context=CTX),
        )
        req = urllib.request.Request(url.split("#")[0], headers={"User-Agent": "dsn-research/1.0"})
        try:
            with opener2.open(req, timeout=45) as resp:
                spa = {
                    "status": resp.status,
                    "final": resp.geturl(),
                    "cookies": sorted({c.name for c in jar2}),
                }
        except Exception as e:  # noqa: BLE001
            spa = {"error": repr(e)}
            out[name] = {"url": url, "spa": spa}
            continue

        api_req = urllib.request.Request(
            f"{TG}/api/saved_objects/dashboard/{dash_id}",
            headers={
                "User-Agent": "dsn-research/1.0",
                "kbn-xsrf": "true",
                "Accept": "application/json",
            },
        )
        try:
            with opener2.open(api_req, timeout=45) as resp2:
                body = resp2.read()
                api = {"status": resp2.status, "len": len(body), "ok": True}
        except urllib.error.HTTPError as e:
            api = {"status": e.code, "ok": False, "preview": e.read()[:200].decode(errors="replace")}
        except Exception as e:  # noqa: BLE001
            api = {"error": repr(e), "ok": False}
        out[name] = {"url": url, "spa": spa, "api_after_spa": api}
    return out


def main() -> None:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER")
    password = env.get("senha") or env.get("KIBANA_PASSWORD")
    assert user and password
    auth = auth_header(user, password)

    # --- Telegram ISC dash ---
    st, isc_dash = http_json("GET", f"/api/saved_objects/dashboard/{DASH_ISC}", auth)
    assert st == 200, (st, isc_dash)
    (OUT / "tg_dash_telegram_isc.json").write_text(
        json.dumps(isc_dash, ensure_ascii=False), encoding="utf-8"
    )
    isc_panels = json.loads(isc_dash["attributes"]["panelsJSON"])
    isc_list = [panel_summary(p) for p in isc_panels]
    vac_tax = vaccine_filters_from_panels(isc_panels)

    # Pick richest taxonomy (most filters)
    richest = max(vac_tax, key=lambda x: len(x.get("filters") or []), default=None)

    # --- a419 panels ---
    st, a419 = http_json("GET", f"/api/saved_objects/dashboard/{DASH_A419}", auth)
    assert st == 200
    a419_panels = json.loads(a419["attributes"]["panelsJSON"])
    videos = find_panel(a419_panels, PANEL_VIDEOS)
    volume = find_panel(a419_panels, PANEL_VOLUME)
    videos_lens = extract_lens(videos) if videos else None
    volume_lens = extract_lens(volume) if volume else None

    # Also check if Telegram ISC has a better Vacinas horizontal bar to copy
    vac_bar_candidates = []
    for p in isc_panels:
        lens = extract_lens(p)
        title = lens.get("title") or ""
        if lens.get("visualizationType") == "lnsXY" and any(
            c.get("operationType") == "filters" for c in (lens.get("columns") or [])
        ):
            if "vacin" in title.lower() or "proporção" in title.lower() or "proporcao" in title.lower():
                vac_bar_candidates.append(
                    {
                        "panelIndex": p.get("panelIndex"),
                        "title": title,
                        "preferredSeriesType": lens.get("preferredSeriesType"),
                        "vis_layers": lens.get("vis_layers"),
                        "columns": [
                            {
                                "op": c["operationType"],
                                "label": c["label"],
                                "field": c["sourceField"],
                                "n_filters": len((c.get("params") or {}).get("filters") or []),
                            }
                            for c in lens.get("columns") or []
                        ],
                    }
                )

    # --- ES min/max strict_date with vaccine + youtube_id ---
    es_body = {
        "params": {
            "index": "chat_index",
            "body": {
                "size": 0,
                "track_total_hits": True,
                "query": {
                    "bool": {
                        "must": [
                            {"query_string": {"query": VACCINE_FILTER_BROAD, "default_field": "all_text"}},
                            {"exists": {"field": "youtube_id"}},
                        ]
                    }
                },
                "aggs": {
                    "min_date": {"min": {"field": "strict_date"}},
                    "max_date": {"max": {"field": "strict_date"}},
                },
            },
        }
    }
    st_es, es_resp = http_json("POST", "/internal/search/es", auth, es_body, timeout=180)
    # Also without youtube_id (for Vacinas citadas which may count all messages)
    es_body2 = {
        "params": {
            "index": "chat_index",
            "body": {
                "size": 0,
                "track_total_hits": True,
                "query": {
                    "bool": {
                        "must": [
                            {"query_string": {"query": VACCINE_FILTER_BROAD, "default_field": "all_text"}},
                        ]
                    }
                },
                "aggs": {
                    "min_date": {"min": {"field": "strict_date"}},
                    "max_date": {"max": {"field": "strict_date"}},
                },
            },
        }
    }
    st_es2, es_resp2 = http_json("POST", "/internal/search/es", auth, es_body2, timeout=180)

    # Dashboard time from a419 / isc attributes
    def time_from_dash(dash: dict) -> dict:
        attrs = dash.get("attributes") or {}
        return {
            "timeRestore": attrs.get("timeRestore"),
            "timeFrom": attrs.get("timeFrom"),
            "timeTo": attrs.get("timeTo"),
            "kibanaSavedObjectMeta": attrs.get("kibanaSavedObjectMeta"),
        }

    anon = anon_embed_probe(DASH_A419)

    report = {
        "telegram_isc": {
            "id": DASH_ISC,
            "title": isc_dash["attributes"].get("title"),
            "panel_count": len(isc_list),
            "panels": isc_list,
            "vaccine_taxonomies": vac_tax,
            "richest_vaccine_taxonomy": richest,
            "vac_bar_candidates": vac_bar_candidates,
            "time": time_from_dash(isc_dash),
        },
        "a419_videos": {
            "panelIndex": PANEL_VIDEOS,
            "lens": videos_lens,
        },
        "a419_volume": {
            "panelIndex": PANEL_VOLUME,
            "lens": volume_lens,
        },
        "a419_time": time_from_dash(a419),
        "es_date_range": {
            "with_youtube": {"status": st_es, "raw": es_resp},
            "vaccine_only": {"status": st_es2, "raw": es_resp2},
        },
        "data_view": {"id": DV_CHAT, "title": "chat*", "index": "chat_index"},
        "anonymous_embed": anon,
        "nm_proposal": None,  # filled below after parsing ES
    }

    def parse_es(raw):
        if not isinstance(raw, dict):
            return None
        rr = raw.get("rawResponse") or raw
        hits = (rr.get("hits") or {}).get("total")
        if isinstance(hits, dict):
            hits = hits.get("value")
        aggs = rr.get("aggregations") or {}
        return {
            "total": hits,
            "min": (aggs.get("min_date") or {}).get("value_as_string") or (aggs.get("min_date") or {}).get("value"),
            "max": (aggs.get("max_date") or {}).get("value_as_string") or (aggs.get("max_date") or {}).get("value"),
        }

    yr = parse_es(es_resp if st_es == 200 else None)
    yr2 = parse_es(es_resp2 if st_es2 == 200 else None)
    report["es_date_range_parsed"] = {"with_youtube": yr, "vaccine_only": yr2}

    # Concrete NM proposal
    tax_filters = (richest or {}).get("filters") or []
    report["nm_proposal"] = {
        "host": TG,
        "space": "default (no /s/public)",
        "data_view_id": DV_CHAT,
        "data_view_title": "chat*",
        "index": "chat_index",
        "time_field": "strict_date",
        "suggested_time": {
            "from": (yr or yr2 or {}).get("min"),
            "to": (yr or yr2 or {}).get("max"),
            "note": "min/max from ES on strict_date with a419 vaccine query_string (+ youtube_id for volume/videos)",
        },
        "panels_stacked": [
            {
                "order": 1,
                "nm_title": "Vacinas citadas",
                "viz": "lnsXY bar_horizontal",
                "source": "ADAPT from Telegram ISC panel(s) with filters op 'Vacinas'",
                "source_panel": (richest or {}).get("panelIndex"),
                "source_dash": DASH_ISC,
                "metric": "count Records",
                "breakdown": "filters on all_text (taxonomy)",
                "taxonomy_filter_count": len(tax_filters),
                "notes": "Do NOT use a419 broad query as breakdown; use per-vaccine filters like WA/YT/IG NM. Align labels to NM taxonomy if different.",
            },
            {
                "order": 2,
                "nm_title": "Volume de vídeos/mensagens coletados ao longo do tempo",
                "viz": "lnsXY line/area or bar (match NM Volume on other platforms)",
                "source": "COPY/ADAPT a419 panel 21d852b2",
                "source_panel": PANEL_VOLUME,
                "source_dash": DASH_A419,
                "date_field": "strict_date",
                "series": "count Records (+ optional unique_count youtube_id.keyword)",
                "filters": "vaccine broad query on all_text + exists youtube_id",
            },
            {
                "order": 3,
                "nm_title": "Vídeos mais partilhados",
                "viz": "prefer lnsXY bar_horizontal (NM) over current lnsPie",
                "source": "ADAPT a419 panel 7efdbd0c (change pie→bar_h if following NM)",
                "source_panel": PANEL_VIDEOS,
                "source_dash": DASH_A419,
                "breakdown_field_current": "all_text.keyword",
                "breakdown_field_recommended": "youtube_id.keyword (cleaner IDs) or keep all_text.keyword for titles",
                "size": 10,
                "metric": "count Records",
                "filters": "same as volume",
            },
        ],
        "anonymous_embed_url_template": (
            f"{TG}/app/dashboards?auth_provider_hint=anonymous1&embed=true"
            f"#/view/{{DASHBOARD_ID}}&_g=(filters:!(),refreshInterval:(pause:!t,value:0),"
            f"time:(from:'{{FROM}}',to:'{{TO}}'))"
        ),
        "anonymous_embed_verified": anon.get("hint_before_hash_embed", {}).get("api_after_spa", {}).get("ok"),
    }

    # Slim taxonomy export for implementers
    report["vaccine_taxonomy_kql"] = [
        {
            "label": f.get("label"),
            "query": (f.get("input") or {}).get("query"),
            "language": (f.get("input") or {}).get("language"),
        }
        for f in tax_filters
    ]

    (OUT / "nm_telegram_specs.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("WROTE nm_telegram_specs.json")
    print("ISC panels:", len(isc_list))
    print("Taxonomy filters:", len(tax_filters))
    if richest:
        print("Richest from:", richest.get("panelTitle"), richest.get("panelIndex"))
    print("ES youtube:", yr)
    print("ES vaccine:", yr2)
    print("Anon embed ok:", report["nm_proposal"]["anonymous_embed_verified"])
    for p in isc_list:
        print(f"  [{p['type']}/{p.get('visualizationType')}] {p['panelIndex']}: {p['title']}")


if __name__ == "__main__":
    main()
