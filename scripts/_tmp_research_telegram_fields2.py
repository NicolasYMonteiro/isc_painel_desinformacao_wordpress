"""READ-ONLY: vaccine panels + field inventory + ISC index confirmation."""
from __future__ import annotations

import base64
import json
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "exports" / "_tmp_telegram_research"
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


def main() -> None:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER")
    password = env.get("senha") or env.get("KIBANA_PASSWORD")
    auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()

    result: dict = {}

    td = json.loads((OUT / "tg_dash_telegram_isc.json").read_text(encoding="utf-8"))
    panels = json.loads(td["attributes"]["panelsJSON"])
    vac_panels = []
    for p in panels:
        title = (
            p.get("title")
            or ((p.get("embeddableConfig") or {}).get("attributes") or {}).get("title")
            or ""
        )
        if any(
            k in title.lower()
            for k in ("vacin", "menções", "mencoes", "mensagens no tempo", "volume")
        ) or "Menções" in title:
            cfg = p.get("embeddableConfig") or {}
            attrs = cfg.get("attributes") or {}
            state = attrs.get("state") or {}
            ds = ((state.get("datasourceStates") or {}).get("indexpattern") or {}).get("layers") or {}
            cols = []
            for _lid, layer in ds.items():
                for _cid, col in (layer.get("columns") or {}).items():
                    cols.append(
                        {
                            "op": col.get("operationType"),
                            "label": col.get("label"),
                            "field": col.get("sourceField"),
                            "filters": (col.get("params") or {}).get("filters"),
                        }
                    )
            vac_panels.append(
                {
                    "title": title,
                    "type": p.get("type"),
                    "viz": attrs.get("visualizationType"),
                    "panelIndex": p.get("panelIndex"),
                    "query": state.get("query"),
                    "columns": cols,
                }
            )
    result["telegram_isc_vaccine_like_panels"] = vac_panels

    chat = json.loads((OUT / "tg_dv_chat.json").read_text(encoding="utf-8"))
    fields = json.loads(chat["attributes"].get("fields") or "[]")
    result["chat_data_view"] = {
        "id": "2cdcc340-9033-11ec-8708-5bb416e68006",
        "title": chat["attributes"].get("title"),
        "timeFieldName": chat["attributes"].get("timeFieldName"),
        "fields": [{"name": f.get("name"), "type": f.get("type")} for f in fields],
    }

    tg = json.loads((OUT / "tg_dv_telegram_chats.json").read_text(encoding="utf-8"))
    tfields = json.loads((tg.get("attributes") or {}).get("fields") or "[]")
    result["telegram_chats_data_view"] = {
        "id": "ddc1d430-69fb-11ef-8aba-970b9d41e431",
        "title": (tg.get("attributes") or {}).get("title"),
        "timeFieldName": (tg.get("attributes") or {}).get("timeFieldName"),
        "field_count": len(tfields),
        "fields": [{"name": f.get("name"), "type": f.get("type")} for f in tfields],
    }

    # ISC indices present
    payload = json.dumps(
        {
            "params": {
                "index": "youtube_videos,instagram_posts,whatsapp,telegram*,chat*,*",
                "body": {
                    "size": 0,
                    "aggs": {"idxs": {"terms": {"field": "_index", "size": 30}}},
                },
            }
        }
    ).encode()
    req = urllib.request.Request(
        "https://isc.metodosdigitais.org/internal/search/es",
        data=payload,
        headers={
            "Authorization": auth,
            "kbn-xsrf": "true",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, context=CTX, timeout=60) as resp:
        body = json.loads(resp.read().decode())
    result["isc_index_buckets"] = (
        body.get("rawResponse", {}).get("aggregations", {}).get("idxs", {}).get("buckets")
    )

    # TG index confirmation already known; also sample mapping-ish via search aggs on field existence
    payload2 = json.dumps(
        {
            "params": {
                "index": "chat_index",
                "body": {
                    "size": 0,
                    "query": {"exists": {"field": "youtube_id"}},
                    "aggs": {
                        "sample_dates": {"max": {"field": "strict_date"}},
                        "min_dates": {"min": {"field": "strict_date"}},
                    },
                },
            }
        }
    ).encode()
    req2 = urllib.request.Request(
        "https://telegram.metodosdigitais.org/internal/search/es",
        data=payload2,
        headers={
            "Authorization": auth,
            "kbn-xsrf": "true",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req2, context=CTX, timeout=60) as resp:
        body2 = json.loads(resp.read().decode())
    result["tg_chat_index_youtube_exists"] = {
        "total": body2.get("rawResponse", {}).get("hits", {}).get("total"),
        "aggs": body2.get("rawResponse", {}).get("aggregations"),
    }

    # Vacinação dash panels titles
    vac_dash = json.loads((OUT / "tg_dash_vacinacao.json").read_text(encoding="utf-8"))
    vpanels = json.loads((vac_dash.get("attributes") or {}).get("panelsJSON") or "[]")
    result["vacinacao_dash"] = {
        "id": "9540d040-f2d6-11ee-ab43-0fca6eb00c8d",
        "title": (vac_dash.get("attributes") or {}).get("title"),
        "panels": [
            {
                "panelIndex": p.get("panelIndex"),
                "title": p.get("title")
                or ((p.get("embeddableConfig") or {}).get("attributes") or {}).get("title"),
                "type": p.get("type"),
            }
            for p in vpanels
        ],
    }

    (OUT / "fields2_report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("WROTE fields2_report.json")
    print("ISC buckets:", result["isc_index_buckets"])
    print("chat fields:", [f["name"] for f in result["chat_data_view"]["fields"]])
    print("vac-like panels:", len(vac_panels))
    for vp in vac_panels:
        print("-", vp["title"], vp.get("viz"), "cols", len(vp.get("columns") or []))


if __name__ == "__main__":
    main()
