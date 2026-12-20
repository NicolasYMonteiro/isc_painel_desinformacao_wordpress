"""READ-ONLY research: Telegram data on ISC vs telegram.metodosdigitais.org."""
from __future__ import annotations

import base64
import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "exports" / "_tmp_telegram_research"
OUT.mkdir(parents=True, exist_ok=True)

ISC = "https://isc.metodosdigitais.org"
TG = "https://telegram.metodosdigitais.org"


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


CTX = ssl.create_default_context()


def http_get(base: str, path: str, auth: str, timeout: int = 90) -> tuple[int | None, str]:
    url = base.rstrip("/") + path
    headers = {
        "Authorization": auth,
        "kbn-xsrf": "true",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "dsn-research/1.0",
    }
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001
        return None, repr(e)


def save(label: str, body: str) -> None:
    (OUT / f"{label}.json").write_text(body or "", encoding="utf-8")


def summarize_find(body: str) -> list[dict]:
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return [{"error": "not_json", "preview": body[:300]}]
    items = []
    for so in data.get("saved_objects", []):
        attrs = so.get("attributes") or {}
        items.append(
            {
                "type": so.get("type"),
                "id": so.get("id"),
                "title": attrs.get("title") or attrs.get("name"),
                "namespaces": so.get("namespaces"),
            }
        )
    return items


def main() -> None:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER")
    password = env.get("senha") or env.get("KIBANA_PASSWORD")
    if not user or not password:
        raise SystemExit("Credenciais ausentes em .env")
    auth = auth_header(user, password)
    print("AUTH_OK", "user_len=", len(user), "pass_set=", True)

    summary: dict = {"isc": {}, "telegram": {}}

    # ---------- ISC ----------
    isc_paths = [
        ("isc_spaces", "/api/spaces/space"),
        (
            "isc_dv_telegram",
            "/api/saved_objects/_find?type=index-pattern&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "isc_dv_tg",
            "/api/saved_objects/_find?type=index-pattern&search_fields=title&search=*tg*&per_page=100",
        ),
        (
            "isc_data_view_telegram",
            "/api/content_management/favorites/index-pattern",  # may 404; ignore
        ),
        (
            "isc_dash_telegram",
            "/api/saved_objects/_find?type=dashboard&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "isc_vis_telegram",
            "/api/saved_objects/_find?type=visualization&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "isc_lens_telegram",
            "/api/saved_objects/_find?type=lens&search_fields=title&search=*telegram*&per_page=50",
        ),
        (
            "isc_indices_telegram",
            "/api/console/proxy?path="
            + urllib.parse.quote("_cat/indices/*telegram*?v", safe="")
            + "&method=GET",
        ),
        (
            "isc_indices_tg",
            "/api/console/proxy?path="
            + urllib.parse.quote("_cat/indices/*tg*?v", safe="")
            + "&method=GET",
        ),
        (
            "isc_indices_all_sample",
            "/api/console/proxy?path="
            + urllib.parse.quote("_cat/indices?v&h=index,docs.count,store.size&s=index", safe="")
            + "&method=GET",
        ),
        ("isc_dash_a419", "/api/saved_objects/dashboard/a4194760-dde7-11f1-a10e-e3664a919b6a"),
        (
            "isc_public_dv_telegram",
            "/s/public/api/saved_objects/_find?type=index-pattern&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "isc_public_dash_telegram",
            "/s/public/api/saved_objects/_find?type=dashboard&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "isc_nm_dv_telegram",
            "/s/nm/api/saved_objects/_find?type=index-pattern&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "isc_nm_dash_telegram",
            "/s/nm/api/saved_objects/_find?type=dashboard&search_fields=title&search=*telegram*&per_page=100",
        ),
        # broader searches
        (
            "isc_dv_all",
            "/api/saved_objects/_find?type=index-pattern&per_page=100",
        ),
        (
            "isc_public_dv_all",
            "/s/public/api/saved_objects/_find?type=index-pattern&per_page=100",
        ),
        (
            "isc_nm_dv_all",
            "/s/nm/api/saved_objects/_find?type=index-pattern&per_page=100",
        ),
    ]

    for label, path in isc_paths:
        status, body = http_get(ISC, path, auth)
        save(label, body)
        print(label, status, "len", len(body))
        if "saved_objects/_find" in path or label.endswith("_dv_all"):
            summary["isc"][label] = {"status": status, "items": summarize_find(body)}
        elif label == "isc_spaces":
            try:
                spaces = json.loads(body)
                summary["isc"]["spaces"] = [
                    {"id": s.get("id"), "name": s.get("name")} for s in spaces
                ]
            except Exception:  # noqa: BLE001
                summary["isc"]["spaces"] = {"status": status, "preview": body[:200]}
        elif label.startswith("isc_indices"):
            summary["isc"][label] = {"status": status, "text": body[:4000]}
        elif label == "isc_dash_a419":
            summary["isc"][label] = {"status": status, "preview": body[:300]}

    # Anonymous access probe on ISC public
    status, body = http_get(ISC, "/s/public/api/status", "")
    # without auth: rebuild request
    req = urllib.request.Request(
        ISC + "/s/public/app/home",
        headers={"User-Agent": "dsn-research/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
            summary["isc"]["anon_public_home"] = {
                "status": resp.status,
                "final_url": resp.geturl(),
            }
    except urllib.error.HTTPError as e:
        summary["isc"]["anon_public_home"] = {"status": e.code, "preview": e.read()[:200].decode()}
    except Exception as e:  # noqa: BLE001
        summary["isc"]["anon_public_home"] = {"error": repr(e)}

    # ---------- TELEGRAM HOST ----------
    tg_paths = [
        ("tg_status", "/api/status"),
        ("tg_spaces", "/api/spaces/space"),
        (
            "tg_dv_all",
            "/api/saved_objects/_find?type=index-pattern&per_page=100",
        ),
        (
            "tg_dv_telegram",
            "/api/saved_objects/_find?type=index-pattern&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "tg_dash_a419",
            "/api/saved_objects/dashboard/a4194760-dde7-11f1-a10e-e3664a919b6a",
        ),
        (
            "tg_dash_telegram",
            "/api/saved_objects/_find?type=dashboard&search_fields=title&search=*telegram*&per_page=100",
        ),
        (
            "tg_dash_all",
            "/api/saved_objects/_find?type=dashboard&per_page=100",
        ),
        (
            "tg_indices",
            "/api/console/proxy?path="
            + urllib.parse.quote("_cat/indices?v&h=index,docs.count,store.size&s=index", safe="")
            + "&method=GET",
        ),
        (
            "tg_public_spaces_status",
            "/s/public/api/status",
        ),
        (
            "tg_public_dv_all",
            "/s/public/api/saved_objects/_find?type=index-pattern&per_page=50",
        ),
        (
            "tg_public_dash_a419",
            "/s/public/api/saved_objects/dashboard/a4194760-dde7-11f1-a10e-e3664a919b6a",
        ),
    ]

    for label, path in tg_paths:
        status, body = http_get(TG, path, auth)
        save(label, body)
        print(label, status, "len", len(body))
        if "saved_objects/_find" in path:
            summary["telegram"][label] = {"status": status, "items": summarize_find(body)}
        elif label == "tg_spaces":
            try:
                spaces = json.loads(body)
                summary["telegram"]["spaces"] = [
                    {"id": s.get("id"), "name": s.get("name")} for s in spaces
                ]
            except Exception:  # noqa: BLE001
                summary["telegram"]["spaces"] = {"status": status, "preview": body[:300]}
        elif label == "tg_indices":
            summary["telegram"][label] = {"status": status, "text": body[:6000]}
        elif label in ("tg_dash_a419", "tg_public_dash_a419"):
            summary["telegram"][label] = {"status": status}
        elif label in ("tg_status", "tg_public_spaces_status"):
            summary["telegram"][label] = {"status": status, "preview": body[:400]}

    # Anonymous probes on telegram host
    for anon_label, anon_url in [
        ("tg_anon_root", TG + "/"),
        ("tg_anon_public_home", TG + "/s/public/app/home"),
        ("tg_anon_public_dash", TG + "/s/public/app/dashboards#/view/a4194760-dde7-11f1-a10e-e3664a919b6a"),
        ("tg_anon_embed", TG + "/s/public/app/dashboards#/view/a4194760-dde7-11f1-a10e-e3664a919b6a?embed=true"),
        ("tg_anon_login", TG + "/login"),
    ]:
        req = urllib.request.Request(
            anon_url,
            headers={"User-Agent": "dsn-research/1.0"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, context=CTX, timeout=30) as resp:
                summary["telegram"][anon_label] = {
                    "status": resp.status,
                    "final_url": resp.geturl(),
                    "len": len(resp.read()),
                }
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            summary["telegram"][anon_label] = {
                "status": e.code,
                "preview": body[:250],
                "location": e.headers.get("Location"),
            }
        except Exception as e:  # noqa: BLE001
            summary["telegram"][anon_label] = {"error": repr(e)}

    # Parse dashboard panels if present
    dash_path = OUT / "tg_dash_a419.json"
    if dash_path.exists() and dash_path.stat().st_size > 50:
        try:
            dash = json.loads(dash_path.read_text(encoding="utf-8"))
            attrs = dash.get("attributes") or {}
            panels_raw = attrs.get("panelsJSON") or "[]"
            panels = json.loads(panels_raw) if isinstance(panels_raw, str) else panels_raw
            refs = dash.get("references") or []
            panel_summary = []
            for p in panels:
                cfg = p.get("embeddableConfig") or {}
                panel_attrs = cfg.get("attributes") or {}
                panel_summary.append(
                    {
                        "panelIndex": p.get("panelIndex") or (p.get("gridData") or {}).get("i"),
                        "title": p.get("title") or panel_attrs.get("title"),
                        "type": p.get("type"),
                        "visualizationType": panel_attrs.get("visualizationType"),
                        "panelRefName": p.get("panelRefName"),
                        "has_inline_attrs": bool(panel_attrs),
                    }
                )
            summary["telegram"]["dash_a419_meta"] = {
                "title": attrs.get("title"),
                "description": (attrs.get("description") or "")[:500],
                "panel_count": len(panels),
                "panels": panel_summary,
                "references": [
                    {"type": r.get("type"), "id": r.get("id"), "name": r.get("name")} for r in refs
                ],
            }
        except Exception as e:  # noqa: BLE001
            summary["telegram"]["dash_a419_parse_error"] = repr(e)

    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("WROTE", OUT / "summary.json")


if __name__ == "__main__":
    main()
