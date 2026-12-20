#!/usr/bin/env python3
"""Identidade visual dos dashboards [NM] → public.

Etapas: audit → backup → VIS copies → visual fixes → promote public.
Spaces: apenas nm---space-de-testes e public.
Não altera originais legados.
"""

from __future__ import annotations

import base64
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from nm_panel_titles import apply_title_to_panel, resolve_title  # noqa: E402

ENV_PATH = ROOT / ".env"
KIBANA = "https://isc.metodosdigitais.org"
NM_SPACE = "nm---space-de-testes"
NM_PATH = f"/s/{NM_SPACE}"
PUBLIC_SPACE = "public"
PUBLIC_PATH = f"/s/{PUBLIC_SPACE}"
COLOR = "#269126"
PALETTE_MULTI = ["#269126", "#005C00", "#4DA34D", "#8FCB86"]
TODAY = date.today().strftime("%Y%m%d")
BACKUP_DIR = ROOT / "data" / "exports" / "backups"
AUDIT_OUT = ROOT / "data" / "exports" / f"nm_vis_audit_{TODAY}.json"
BACKUP_MAP_OUT = BACKUP_DIR / f"backup_id_map_{TODAY}.json"
VIS_MAP_OUT = ROOT / "data" / "exports" / f"nm_vis_work_map_{TODAY}.json"
TIME_OUT = ROOT / "data" / "exports" / f"nm_vis_time_ranges_{TODAY}.json"
PROMOTE_OUT = ROOT / "data" / "exports" / f"nm_vis_promote_{TODAY}.json"

NM_DASH = {
    "youtube": "fce8bb7f-7ee5-40ec-ba2c-85da02390e1e",
    "instagram": "54783f04-9d09-4d12-9ae9-4c445877f991",
    "whatsapp": "d512d611-ca25-4b4c-8fa5-bb3d73c8ea24",
}
PUBLIC_DASH = {
    "youtube": "a2aa67ea-42eb-435a-9a7b-43e56da24df3",
    "instagram": "7cf8cbd7-ea66-40de-82a3-459ac7f02eb2",
    "whatsapp": "16b5932a-e11a-468c-a9ee-6c2f92818312",
}
NM_VEGA = "nm-viz-yt-term-frequency"
PUBLIC_VEGA = "5abf552e-3350-45af-a5bc-ffe23682b877"

INDEX = {
    "whatsapp": "whatsapp",
    "instagram": "instagram_posts",
    "youtube": "youtube_videos",
}
DATE_CANDIDATES = {
    "whatsapp": ["timestamp", "@timestamp", "date", "datetime", "created_at", "message_date"],
    "instagram": ["taken_at_iso", "date", "@timestamp", "taken_at", "timestamp", "created_at"],
    "youtube": ["upload_date", "timestamp", "@timestamp", "published_at", "date"],
}
TEXT_FIELDS = {
    "whatsapp": ["message", "text", "body", "content"],
    "instagram": ["caption_text", "hashtags", "title"],
    "youtube": ["title", "description", "transcript", "captions"],
}


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def deep_copy(obj):
    return json.loads(json.dumps(obj))


class Kibana:
    def __init__(self, auth: str):
        self.auth = auth

    def req(
        self,
        method: str,
        path: str,
        body=None,
        *,
        space_path: str = "",
        timeout: int = 300,
        raw: bool = False,
    ):
        url = f"{KIBANA}{space_path}{path}"
        data = None if body is None else (
            body if isinstance(body, (bytes, bytearray)) else json.dumps(body).encode("utf-8")
        )
        headers = {
            "Authorization": self.auth,
            "kbn-xsrf": "true",
            "Accept": "application/json",
        }
        if body is not None and not isinstance(body, (bytes, bytearray)):
            headers["Content-Type"] = "application/json"
        elif isinstance(body, (bytes, bytearray)):
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                payload = resp.read()
                if raw:
                    return payload
                text = payload.decode("utf-8")
                return json.loads(text) if text else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {e.code} {method} {url}\n{detail[:2500]}") from e

    def get_so(self, type_: str, id_: str, *, space_path: str) -> dict:
        return self.req("GET", f"/api/saved_objects/{type_}/{id_}", space_path=space_path)

    def put_so(self, type_: str, id_: str, attributes: dict, *, space_path: str, references=None) -> dict:
        body: dict = {"attributes": attributes}
        if references is not None:
            body["references"] = references
        return self.req("PUT", f"/api/saved_objects/{type_}/{id_}", body, space_path=space_path)

    def find(self, *, space_path: str, types: list[str], search: str = "", per_page: int = 100) -> list[dict]:
        params = [f"per_page={per_page}", "page=1"]
        for t in types:
            params.append(f"type={t}")
        if search:
            params.append(f"search={urllib.parse.quote(search)}")
            params.append("search_fields=title")
        return list(
            self.req("GET", f"/api/saved_objects/_find?{'&'.join(params)}", space_path=space_path).get(
                "saved_objects", []
            )
        )

    def es(self, method: str, es_path: str, body: dict | None = None) -> dict:
        q = urllib.parse.urlencode({"path": es_path, "method": method})
        url = f"{KIBANA}/api/console/proxy?{q}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            method="POST",
            headers={
                "Authorization": self.auth,
                "kbn-xsrf": "true",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}


def panels_of(dash: dict) -> list[dict]:
    return json.loads(dash["attributes"].get("panelsJSON") or "[]")


def lens_layers(panel: dict) -> dict:
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    return state.get("datasourceStates", {}).get("formBased", {}).get("layers", {})


def lens_vis(panel: dict) -> dict:
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    return (attrs.get("state") or {}).get("visualization") or {}


def find_col(panel: dict, op: str):
    for lid, layer in lens_layers(panel).items():
        for cid, col in (layer.get("columns") or {}).items():
            if col.get("operationType") == op:
                return lid, cid, col
    return None


def find_metric(panel: dict):
    for lid, layer in lens_layers(panel).items():
        for cid, col in (layer.get("columns") or {}).items():
            if col.get("operationType") in ("count", "sum", "unique_count"):
                return lid, cid, col
    return None


def set_col_label(panel: dict, col_id: str, label: str) -> None:
    for layer in lens_layers(panel).values():
        cols = layer.get("columns") or {}
        if col_id in cols:
            cols[col_id]["label"] = label
            cols[col_id]["customLabel"] = True


def set_panel_title(panel: dict, title: str) -> None:
    panel["title"] = title
    cfg = panel.get("embeddableConfig") or {}
    attrs = cfg.get("attributes") or {}
    if attrs:
        attrs["title"] = title
        cfg["attributes"] = attrs
        panel["embeddableConfig"] = cfg


def audit_panel(panel: dict) -> dict:
    info = {
        "panelIndex": panel.get("panelIndex"),
        "type": panel.get("type"),
        "title": panel.get("title") or "",
        "panelRefName": panel.get("panelRefName"),
    }
    if panel.get("type") == "lens":
        vis = lens_vis(panel)
        layers = vis.get("layers") or []
        info["preferredSeriesType"] = vis.get("preferredSeriesType")
        info["seriesTypes"] = [ly.get("seriesType") for ly in layers]
        info["axisTitles"] = vis.get("axisTitlesVisibilitySettings")
        info["has_date_histogram"] = bool(find_col(panel, "date_histogram"))
        info["has_filters"] = bool(find_col(panel, "filters"))
        info["filters_n"] = 0
        f = find_col(panel, "filters")
        if f:
            info["filters_n"] = len((f[2].get("params") or {}).get("filters") or [])
            info["filter_labels"] = [
                x.get("label") for x in (f[2].get("params") or {}).get("filters") or []
            ]
        m = find_metric(panel)
        if m:
            info["metric_label"] = m[2].get("label")
        for op in ("terms", "filters", "date_histogram"):
            c = find_col(panel, op)
            if c:
                info[f"{op}_label"] = c[2].get("label")
    if panel.get("type") == "visualization":
        cfg = panel.get("embeddableConfig") or {}
        saved = cfg.get("savedVis") or {}
        info["vis_type"] = saved.get("type")
        title = (panel.get("title") or "").lower()
        if "frequ" in title or "termo" in title:
            info["kind"] = "vega_frequency_candidate"
    return info


def stage_audit(k: Kibana) -> dict:
    result = {"generated_at": datetime.now(timezone.utc).isoformat(), "spaces": {}}
    for space_label, space_path, dashes in (
        ("nm", NM_PATH, NM_DASH),
        ("public", PUBLIC_PATH, PUBLIC_DASH),
    ):
        space_info = {}
        for label, did in dashes.items():
            dash = k.get_so("dashboard", did, space_path=space_path)
            panels = panels_of(dash)
            space_info[label] = {
                "id": did,
                "title": dash["attributes"].get("title"),
                "timeRestore": dash["attributes"].get("timeRestore"),
                "timeFrom": dash["attributes"].get("timeFrom"),
                "timeTo": dash["attributes"].get("timeTo"),
                "panel_count": len(panels),
                "panels": [audit_panel(p) for p in panels],
                "has_yt_freq": any(
                    "frequ" in (p.get("title") or "").lower()
                    or "termo" in (p.get("title") or "").lower()
                    or p.get("panelIndex") == "nm-panel-yt-term-frequency-vega"
                    for p in panels
                ),
            }
            print(
                f"[audit:{space_label}] {label}: panels={len(panels)} "
                f"title={dash['attributes'].get('title')!r} yt_freq={space_info[label]['has_yt_freq']}"
            )
        result["spaces"][space_label] = space_info
    # Vega presence
    for space_path, viz_id, tag in ((NM_PATH, NM_VEGA, "nm"), (PUBLIC_PATH, PUBLIC_VEGA, "public")):
        try:
            viz = k.get_so("visualization", viz_id, space_path=space_path)
            result.setdefault("vega", {})[tag] = {
                "id": viz_id,
                "title": viz["attributes"].get("title"),
                "ok": True,
            }
            print(f"[audit:vega] {tag} {viz_id} ok")
        except Exception as e:  # noqa: BLE001
            result.setdefault("vega", {})[tag] = {"id": viz_id, "ok": False, "error": str(e)[:300]}
            print(f"[audit:vega] {tag} FAIL {e}")
    AUDIT_OUT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Audit salvo em {AUDIT_OUT}")
    return result


def export_dashboard(k: Kibana, space_path: str, dash_id: str, out_path: Path) -> None:
    body = {
        "objects": [{"type": "dashboard", "id": dash_id}],
        "includeReferencesDeep": True,
    }
    raw = k.req(
        "POST",
        "/api/saved_objects/_export",
        body,
        space_path=space_path,
        raw=True,
        timeout=300,
    )
    out_path.write_bytes(raw)
    print(f"  export {dash_id} -> {out_path} ({len(raw)} bytes)")


def import_ndjson_create_copies(k: Kibana, space_path: str, ndjson_path: Path) -> dict:
    """Import NDJSON as new copies via multipart (createNewCopies=true)."""
    boundary = "----DSNBoundary7MA4YWxkTrZu0gW"
    file_bytes = ndjson_path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{ndjson_path.name}"\r\n'
        f"Content-Type: application/ndjson\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    url = f"{KIBANA}{space_path}/api/saved_objects/_import?createNewCopies=true"
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": k.auth,
            "kbn-xsrf": "true",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def clone_dashboard_in_space(
    k: Kibana,
    *,
    space_path: str,
    src_id: str,
    new_title: str,
) -> str:
    """Clone a dashboard by GET + POST with new id; keep by-value panels; remap refs carefully."""
    src = k.get_so("dashboard", src_id, space_path=space_path)
    attrs = dict(src["attributes"])
    attrs["title"] = new_title
    # POST without id lets Kibana assign a new one
    body = {
        "attributes": attrs,
        "references": src.get("references") or [],
    }
    created = k.req(
        "POST",
        "/api/saved_objects/dashboard",
        body,
        space_path=space_path,
        timeout=180,
    )
    return created["id"]


def clone_visualization_in_space(
    k: Kibana,
    *,
    space_path: str,
    src_id: str,
    new_title: str,
) -> str:
    src = k.get_so("visualization", src_id, space_path=space_path)
    attrs = dict(src["attributes"])
    attrs["title"] = new_title
    created = k.req(
        "POST",
        "/api/saved_objects/visualization",
        {"attributes": attrs, "references": src.get("references") or []},
        space_path=space_path,
        timeout=180,
    )
    return created["id"]


def stage_backup(k: Kibana) -> dict:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = TODAY
    exported = []
    for label, did in NM_DASH.items():
        path = BACKUP_DIR / f"nm_{label}_{stamp}.ndjson"
        if not path.exists() or path.stat().st_size < 100:
            export_dashboard(k, NM_PATH, did, path)
        else:
            print(f"  reuse export {path.name}")
        exported.append(str(path.relative_to(ROOT)))
    for label, did in PUBLIC_DASH.items():
        path = BACKUP_DIR / f"public_{label}_{stamp}.ndjson"
        if not path.exists() or path.stat().st_size < 100:
            export_dashboard(k, PUBLIC_PATH, did, path)
        else:
            print(f"  reuse export {path.name}")
        exported.append(str(path.relative_to(ROOT)))

    # Also export Vega
    vega_export = BACKUP_DIR / f"nm_vega_{stamp}.ndjson"
    raw = k.req(
        "POST",
        "/api/saved_objects/_export",
        {"objects": [{"type": "visualization", "id": NM_VEGA}], "includeReferencesDeep": True},
        space_path=NM_PATH,
        raw=True,
    )
    vega_export.write_bytes(raw)
    exported.append(str(vega_export.relative_to(ROOT)))

    print("Criando cópias [BACKUP] no space NM via POST (novos IDs)...")
    backup_dash_ids = {}
    for label, src_id in NM_DASH.items():
        src = k.get_so("dashboard", src_id, space_path=NM_PATH)
        base = (src["attributes"].get("title") or label).replace(" (copy)", "").strip()
        new_title = f"[BACKUP-{stamp}] {base}"
        dst = clone_dashboard_in_space(
            k, space_path=NM_PATH, src_id=src_id, new_title=new_title
        )
        backup_dash_ids[label] = dst
        print(f"[backup] {label}: {dst} -> {new_title!r}")

    vega_dst = clone_visualization_in_space(
        k,
        space_path=NM_PATH,
        src_id=NM_VEGA,
        new_title=f"[BACKUP-{stamp}] Frequência de termos YouTube",
    )
    print(f"[backup] vega: {vega_dst}")

    payload = {
        "stamp": stamp,
        "exported_files": exported,
        "backup_dashboards": backup_dash_ids,
        "vega_backup_id": vega_dst,
        "method": "ndjson_export + POST clone",
    }
    BACKUP_MAP_OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Backup map em {BACKUP_MAP_OUT}")
    return payload


def resolve_date_field(k: Kibana, index: str, candidates: list[str]) -> str:
    mapping = k.es("GET", f"{index}/_mapping", None)
    props = (
        mapping.get(index, {}).get("mappings", {}).get("properties", {})
        or next(iter(mapping.values())).get("mappings", {}).get("properties", {})
    )

    def walk(prefix: str, node: dict) -> list[str]:
        found = []
        for name, meta in node.items():
            full = f"{prefix}.{name}" if prefix else name
            if meta.get("type") in ("date", "date_nanos"):
                found.append(full)
            nested = meta.get("properties")
            if nested:
                found.extend(walk(full, nested))
        return found

    dates = walk("", props)
    for c in candidates:
        if c in dates or c in props:
            return c
    if "@timestamp" in dates:
        return "@timestamp"
    if dates:
        return dates[0]
    return candidates[0]


def index_time_range(k: Kibana, platform: str) -> dict:
    index = INDEX[platform]
    field = resolve_date_field(k, index, DATE_CANDIDATES[platform])
    # Ignore epoch-0 / sentinel outliers when present
    body = {
        "size": 0,
        "query": {"range": {field: {"gt": "1971-01-01"}}},
        "aggs": {
            "min_d": {"min": {"field": field}},
            "max_d": {"max": {"field": field}},
        },
    }
    resp = k.es("POST", f"{index}/_search", body)
    aggs = resp.get("aggregations") or {}
    min_v = (aggs.get("min_d") or {}).get("value")
    max_v = (aggs.get("max_d") or {}).get("value")
    min_s = (aggs.get("min_d") or {}).get("value_as_string")
    max_s = (aggs.get("max_d") or {}).get("value_as_string")

    def looks_iso(s: str) -> bool:
        return len(s) >= 10 and s[4] == "-" and s[7] == "-"

    def to_iso(ms_or_str, fallback_ms):
        if isinstance(ms_or_str, str) and looks_iso(ms_or_str):
            s = ms_or_str.replace(" ", "T")
            if "T" not in s:
                s = s[:10] + "T00:00:00.000Z"
            elif not s.endswith("Z") and "+" not in s[10:]:
                s = s + ("Z" if len(s) <= 19 else "")
                if not s.endswith("Z"):
                    s = s.rstrip("Z") + "Z"
            return s
        if fallback_ms is None:
            return None
        # ES date aggs return epoch millis
        ms = float(fallback_ms)
        if ms < 1e11:  # seconds
            ms *= 1000.0
        return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%S.000Z"
        )

    time_from = to_iso(min_s, min_v)
    time_to = to_iso(max_s, max_v)
    if time_from and len(time_from) >= 10:
        time_from = time_from[:10] + "T00:00:00.000Z"
    if time_to and len(time_to) >= 10:
        time_to = time_to[:10] + "T23:59:59.999Z"
    out = {
        "index": index,
        "field": field,
        "from": time_from,
        "to": time_to,
        "min_raw": min_v,
        "max_raw": max_v,
    }
    print(f"[time] {platform}: {field} {time_from} -> {time_to}")
    return out


def stage_time_ranges(k: Kibana) -> dict:
    ranges = {p: index_time_range(k, p) for p in NM_DASH}
    TIME_OUT.parent.mkdir(parents=True, exist_ok=True)
    TIME_OUT.write_text(json.dumps(ranges, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Time ranges em {TIME_OUT}")
    return ranges


def stage_vis_copies(k: Kibana, time_ranges: dict) -> dict:
    print("Criando cópias [NM][VIS] no space NM via POST...")
    vis_dash = {}
    for label, src_id in NM_DASH.items():
        src = k.get_so("dashboard", src_id, space_path=NM_PATH)
        base = (src["attributes"].get("title") or label).replace(" (copy)", "").strip()
        base = base.replace("[NM] ", "").strip()
        new_title = f"[NM][VIS] {base}"
        dst = clone_dashboard_in_space(
            k, space_path=NM_PATH, src_id=src_id, new_title=new_title
        )
        dst_obj = k.get_so("dashboard", dst, space_path=NM_PATH)
        attrs = dict(dst_obj["attributes"])
        tr = time_ranges[label]
        attrs["title"] = new_title
        attrs["timeRestore"] = True
        attrs["timeFrom"] = tr["from"]
        attrs["timeTo"] = tr["to"]
        k.put_so(
            "dashboard",
            dst,
            attrs,
            space_path=NM_PATH,
            references=dst_obj.get("references"),
        )
        vis_dash[label] = dst
        print(f"[vis] {label}: {dst} -> {new_title!r} time={tr['from']}..{tr['to']}")

    vega_dst = clone_visualization_in_space(
        k,
        space_path=NM_PATH,
        src_id=NM_VEGA,
        new_title="[NM][VIS] Frequência de termos YouTube",
    )
    # Point YouTube VIS dashboard frequency panel to the new Vega copy if by-ref
    yt = k.get_so("dashboard", vis_dash["youtube"], space_path=NM_PATH)
    panels = panels_of(yt)
    refs = deep_copy(yt.get("references") or [])
    changed_ref = False
    for p in panels:
        title = (p.get("title") or "").lower()
        if p.get("type") == "visualization" and (
            "frequ" in title
            or "termo" in title
            or p.get("panelIndex") == "nm-panel-yt-term-frequency-vega"
        ):
            pref = p.get("panelRefName")
            set_panel_title(p, "Frequência de termos YouTube")
            if pref:
                for r in refs:
                    if r.get("name") == pref and r.get("type") == "visualization":
                        r["id"] = vega_dst
                        changed_ref = True
    if changed_ref:
        attrs = dict(yt["attributes"])
        attrs["panelsJSON"] = json.dumps(panels)
        tr = time_ranges["youtube"]
        attrs["timeRestore"] = True
        attrs["timeFrom"] = tr["from"]
        attrs["timeTo"] = tr["to"]
        k.put_so("dashboard", vis_dash["youtube"], attrs, space_path=NM_PATH, references=refs)
        print(f"[vis] youtube panel -> vega {vega_dst}")
    print(f"[vis] vega: {vega_dst}")

    payload = {
        "vis_dashboards": vis_dash,
        "vega_vis_id": vega_dst,
        "time_ranges": time_ranges,
    }
    VIS_MAP_OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"VIS map em {VIS_MAP_OUT}")
    return payload


def count_query(k: Kibana, index: str, query_str: str, fields: list[str]) -> int:
    body = {
        "query": {
            "query_string": {
                "query": query_str,
                "fields": fields,
                "default_operator": "OR",
            }
        }
    }
    resp = k.es("POST", f"{index}/_count", body)
    if "error" in resp:
        term = query_str.strip().strip('"')
        body = {
            "query": {
                "multi_match": {
                    "query": term,
                    "fields": fields,
                    "type": "best_fields",
                }
            }
        }
        resp = k.es("POST", f"{index}/_count", body)
    return int(resp.get("count") or 0)


def sort_filters_drop_zero(k: Kibana, filters: list[dict], index: str, fields: list[str]) -> tuple[list[dict], list[dict]]:
    scored = []
    for f in filters:
        q = (f.get("input") or {}).get("query") or ""
        label = f.get("label") or q
        n = count_query(k, index, q, fields)
        scored.append({"label": label, "query": q, "count": n, "filter": f})
    scored.sort(key=lambda x: x["count"], reverse=True)
    kept = [s for s in scored if s["count"] > 0]
    if not kept:
        kept = scored
    return [deep_copy(s["filter"]) for s in kept], scored


def apply_axis_titles(panel: dict) -> None:
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.setdefault("visualization", {})
    vis["axisTitlesVisibilitySettings"] = {"x": True, "yLeft": True, "yRight": True}
    vis["tickLabelsVisibilitySettings"] = {"x": True, "yLeft": True, "yRight": True}
    state["visualization"] = vis
    attrs["state"] = state
    cfg = panel.get("embeddableConfig") or {}
    cfg["attributes"] = attrs
    panel["embeddableConfig"] = cfg


def apply_primary_color(panel: dict) -> None:
    """Force primary series color #269126 on Lens XY."""
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.get("visualization") or {}
    for layer in vis.get("layers") or []:
        ycfg = layer.get("yConfig") or []
        accessors = layer.get("accessors") or []
        if accessors and not ycfg:
            layer["yConfig"] = [{"forAccessor": accessors[0], "color": COLOR}]
        else:
            for yc in ycfg:
                yc["color"] = COLOR
        # color mapping assignment for category colors → green family
        cm = layer.get("colorMapping")
        if isinstance(cm, dict):
            assignments = cm.get("assignments") or []
            for i, a in enumerate(assignments):
                if isinstance(a, dict) and "color" in a:
                    a["color"] = {
                        "type": "absolute",
                        "color": PALETTE_MULTI[i % len(PALETTE_MULTI)],
                    }
            if "specialAssignments" in cm:
                for a in cm.get("specialAssignments") or []:
                    if isinstance(a, dict):
                        a["color"] = {"type": "absolute", "color": COLOR}
    # palette hint
    if "palette" not in vis:
        vis["palette"] = {"name": "custom", "params": {"name": "custom", "stops": []}}
    state["visualization"] = vis
    attrs["state"] = state
    cfg = panel.get("embeddableConfig") or {}
    cfg["attributes"] = attrs
    panel["embeddableConfig"] = cfg


def force_temporal_line(panel: dict) -> bool:
    """Convert temporal XY to line; drop empty date rows."""
    if not find_col(panel, "date_histogram"):
        return False
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    vis = state.get("visualization") or {}
    changed = False
    if vis.get("preferredSeriesType") in ("bar", "bar_stacked", "bar_horizontal", "column", "area", "area_stacked"):
        vis["preferredSeriesType"] = "line"
        changed = True
    elif vis.get("preferredSeriesType") != "line":
        # if missing or other, set line for temporal
        if vis.get("preferredSeriesType") != "line":
            vis["preferredSeriesType"] = "line"
            changed = True
    for layer in vis.get("layers") or []:
        st = layer.get("seriesType") or ""
        if st and st != "line" and "line" not in st:
            layer["seriesType"] = "line"
            changed = True
        elif not st:
            layer["seriesType"] = "line"
            changed = True
    # date histogram: no empty rows
    for layer in lens_layers(panel).values():
        for col in (layer.get("columns") or {}).values():
            if col.get("operationType") == "date_histogram":
                params = col.setdefault("params", {})
                if params.get("includeEmptyRows") is not False:
                    params["includeEmptyRows"] = False
                    changed = True
                col["label"] = "Tempo"
                col["customLabel"] = True
    metric = find_metric(panel)
    if metric:
        label = metric[2].get("label") or ""
        if label in ("Count", "count", ""):
            set_col_label(panel, metric[1], "Quantidade")
            changed = True
    apply_axis_titles(panel)
    apply_primary_color(panel)
    state["visualization"] = vis
    attrs["state"] = state
    cfg = panel.get("embeddableConfig") or {}
    cfg["attributes"] = attrs
    panel["embeddableConfig"] = cfg
    return changed


def fix_bar_category_axes(panel: dict) -> None:
    vis = lens_vis(panel)
    for layer in vis.get("layers") or []:
        st = layer.get("seriesType") or ""
        if "bar" not in st:
            continue
        split = layer.get("splitAccessor")
        xacc = layer.get("xAccessor")
        if split and not xacc:
            layer["xAccessor"] = split
            layer["splitAccessor"] = None
            layer.pop("colorMapping", None)
        elif split and xacc and split != xacc:
            layer["splitAccessor"] = None
            layer.pop("colorMapping", None)
        if not layer.get("splitAccessor"):
            vis.setdefault("legend", {})
            vis["legend"]["isVisible"] = False
    apply_axis_titles(panel)
    apply_primary_color(panel)
    # ensure metric/dim labels
    f = find_col(panel, "filters")
    t = find_col(panel, "terms")
    m = find_metric(panel)
    title = (panel.get("title") or "").lower()
    if f:
        dim = "Vacina" if "vacina" in title else ("Termo" if "termo" in title else "Categoria")
        if "link" in title or "plataforma" in title:
            dim = "Plataforma"
        if "hashtag" in title:
            dim = "Hashtag"
        set_col_label(panel, f[1], dim)
    if t:
        dim = "Categoria"
        if "vacina" in title:
            dim = "Vacina"
        if "link" in title or "plataforma" in title:
            dim = "Plataforma"
        if "hashtag" in title:
            dim = "Hashtag"
        if "canal" in title or "usuário" in title or "usuario" in title:
            dim = "Canal" if "canal" in title else "Usuário"
        set_col_label(panel, t[1], dim)
        params = t[2].setdefault("params", {})
        if m:
            params["orderBy"] = {"type": "column", "columnId": m[1]}
            params["orderDirection"] = "desc"
    if m:
        lab = "Citações" if "vacina" in title else "Quantidade"
        set_col_label(panel, m[1], lab)


def drop_zero_filters_on_panel(k: Kibana, panel: dict, platform: str) -> list[dict]:
    found = find_col(panel, "filters")
    if not found:
        return []
    _lid, cid, col = found
    filters = list((col.get("params") or {}).get("filters") or [])
    fields = TEXT_FIELDS[platform]
    if platform == "instagram":
        fields = ["caption_text", "hashtags", "title"]
    new_f, scored = sort_filters_drop_zero(k, filters, INDEX[platform], fields)
    for layer in lens_layers(panel).values():
        if cid in (layer.get("columns") or {}):
            layer["columns"][cid]["params"]["filters"] = new_f
    return scored


def fix_vega_vis(k: Kibana, viz_id: str, *, space_path: str) -> dict:
    viz = k.get_so("visualization", viz_id, space_path=space_path)
    attrs = dict(viz["attributes"])
    vs = json.loads(attrs["visState"])
    spec = json.loads(vs["params"]["spec"])
    schema_key = "$" + "schema"
    if schema_key not in spec and "" in spec:
        spec[schema_key] = spec.pop("")
    # tighter left padding while keeping Y labels
    # was 168-200; 100 cobre rótulos de Termo sem faixa branca excessiva
    spec["padding"] = {"left": 100, "right": 48, "top": 28, "bottom": 48}
    if spec.get("autosize") == "none":
        # fit reduces unused margin when embedded
        spec["autosize"] = {"type": "fit", "contains": "padding"}
    # Título só no painel Kibana — evita título duplicado dentro do gráfico
    spec.pop("title", None)
    # color + axis titles in layers
    for layer in spec.get("layer") or []:
        mark = layer.get("mark")
        if isinstance(mark, dict) and mark.get("type") == "bar":
            mark["color"] = COLOR
        enc = layer.get("encoding") or {}
        if "y" in enc and isinstance(enc["y"], dict) and enc["y"].get("field") == "term":
            enc["y"]["title"] = "Termo"
            axis = enc["y"].setdefault("axis", {})
            if isinstance(axis, dict):
                axis["labelLimit"] = 110
                axis["title"] = "Termo"
        if "x" in enc and isinstance(enc["x"], dict) and enc["x"].get("field") == "video_count":
            enc["x"]["title"] = "Quantidade"
            axis = enc["x"].setdefault("axis", {})
            if isinstance(axis, dict):
                axis["title"] = "Quantidade"
        # single-mark encoding path
    if "mark" in spec:
        mark = spec["mark"]
        if isinstance(mark, dict) and mark.get("type") == "bar":
            mark["color"] = COLOR
        elif mark == "bar":
            spec["mark"] = {"type": "bar", "color": COLOR}
        enc = spec.get("encoding") or {}
        if "y" in enc and isinstance(enc["y"], dict):
            enc["y"]["title"] = "Termo"
        if "x" in enc and isinstance(enc["x"], dict):
            enc["x"]["title"] = "Quantidade"
    vs["params"]["spec"] = json.dumps(spec, ensure_ascii=False)
    attrs["visState"] = json.dumps(vs, ensure_ascii=False)
    attrs["title"] = "Frequência de termos YouTube"
    k.put_so("visualization", viz_id, attrs, space_path=space_path, references=viz.get("references") or [])
    return {"id": viz_id, "padding_left": (spec.get("padding") or {}).get("left"), "color": COLOR}


def ensure_panel_title(panel: dict, platform: str | None = None) -> None:
    title = (panel.get("title") or "").strip()
    if not title:
        # try attributes title
        attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
        title = (attrs.get("title") or "").strip()
    if not title:
        title = "Gráfico"
    pid = str(panel.get("panelIndex") or "")
    if platform:
        enriched = resolve_title(platform, title, pid)
        if enriched:
            apply_title_to_panel(panel, enriched)
            return
    # Fallback legado (sem plataforma): manter o quê curto
    low = title.lower()
    if " — " in title:
        set_panel_title(panel, title)
        return
    if "vacina" in low and "menç" not in low and "menc" not in low and "classifica" not in low:
        title = "Vacinas citadas"
    elif "volume" in low or ("ao longo do tempo" in low and "link" not in low and "menç" not in low and "menc" not in low):
        title = "Volume de vídeos/mensagens coletados ao longo do tempo"
    elif "frequ" in low or "termo" in low:
        title = "Frequência de termos YouTube"
    set_panel_title(panel, title)


def refs_keep(old_refs: list, panels: list[dict]) -> list:
    pids = {p.get("panelIndex") for p in panels}
    refnames = {p.get("panelRefName") for p in panels if p.get("panelRefName")}
    kept = []
    seen = set()
    for r in old_refs or []:
        name = r.get("name") or ""
        key = (r.get("type"), r.get("id"), name)
        if key in seen:
            continue
        ok = name in refnames or r.get("type") == "tag"
        for pid in pids:
            if pid and (name.startswith(str(pid) + ":") or name == f"panel_{pid}"):
                ok = True
        if ok:
            seen.add(key)
            kept.append(r)
    for p in panels:
        attrs = (p.get("embeddableConfig") or {}).get("attributes") or {}
        for ref in attrs.get("references") or []:
            name = f"{p['panelIndex']}:{ref['name']}"
            key = (ref["type"], ref["id"], name)
            if key in seen:
                continue
            kept.append({"type": ref["type"], "id": ref["id"], "name": name})
            seen.add(key)
    return kept


def stage_visual_fixes(k: Kibana, vis_map: dict) -> dict:
    notes: dict[str, list[str]] = {}
    counts_out: dict = {}
    vega_vis_id = vis_map.get("vega_vis_id") or NM_VEGA

    # Fix VIS copy of Vega first (and also source NM vega used by original; we edit VIS copy)
    try:
        notes.setdefault("vega", []).append(str(fix_vega_vis(k, vega_vis_id, space_path=NM_PATH)))
        # Also update canonical NM vega so public promote of by-ref panels stays consistent
        notes["vega"].append(str(fix_vega_vis(k, NM_VEGA, space_path=NM_PATH)))
    except Exception as e:  # noqa: BLE001
        notes.setdefault("vega", []).append(f"ERROR {e}")

    for label, did in vis_map["vis_dashboards"].items():
        dash = k.get_so("dashboard", did, space_path=NM_PATH)
        panels = panels_of(dash)
        platform_notes = []
        for p in panels:
            if p.get("type") != "lens":
                # by-ref visualization (vega)
                ensure_panel_title(p, platform=label)
                if "frequ" in (p.get("title") or "").lower() or "termo" in (p.get("title") or "").lower():
                    enriched = resolve_title("youtube", p.get("title") or "", str(p.get("panelIndex") or ""))
                    set_panel_title(p, enriched or "Frequência de termos YouTube")
                continue
            ensure_panel_title(p, platform=label)
            if find_col(p, "date_histogram"):
                force_temporal_line(p)
                platform_notes.append(f"temporal->line: {p.get('title')}")
            else:
                fix_bar_category_axes(p)
            # drop zero filters for stratified charts
            if find_col(p, "filters"):
                scored = drop_zero_filters_on_panel(k, p, label)
                counts_out.setdefault(label, {})[p.get("title") or p.get("panelIndex")] = [
                    {"label": s["label"], "count": s["count"]} for s in scored if s["count"] > 0
                ]
                platform_notes.append(
                    f"drop_zero_filters: {p.get('title')} kept={sum(1 for s in scored if s['count']>0)}"
                )
            apply_axis_titles(p)
            apply_primary_color(p)
            # hidePanelTitles false so titles show
            cfg = p.get("embeddableConfig") or {}
            cfg["hidePanelTitles"] = False
            p["embeddableConfig"] = cfg

        attrs = dict(dash["attributes"])
        attrs["panelsJSON"] = json.dumps(panels)
        # ensure time restore remains
        tr = vis_map["time_ranges"][label]
        attrs["timeRestore"] = True
        attrs["timeFrom"] = tr["from"]
        attrs["timeTo"] = tr["to"]
        k.put_so(
            "dashboard",
            did,
            attrs,
            space_path=NM_PATH,
            references=refs_keep(dash.get("references") or [], panels),
        )
        notes[label] = platform_notes
        print(f"[fix] {label}: {len(panels)} panels | " + "; ".join(platform_notes[:6]))

    out = {"notes": notes, "counts": counts_out, "vega_vis_id": vega_vis_id}
    (ROOT / "data" / "exports" / f"nm_vis_fix_notes_{TODAY}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out


def remap_panel_index_patterns(panels: list[dict], ip_map: dict[str, str]) -> list[dict]:
    """Remap NM index-pattern ids to public ids inside by-value lens panels."""
    out = []
    for p in panels:
        p = deep_copy(p)
        attrs = (p.get("embeddableConfig") or {}).get("attributes") or {}
        refs = attrs.get("references") or []
        new_refs = []
        for r in refs:
            r = deep_copy(r)
            if r.get("type") == "index-pattern" and r.get("id") in ip_map:
                r["id"] = ip_map[r["id"]]
            new_refs.append(r)
        if new_refs:
            attrs["references"] = new_refs
        for layer in (
            (attrs.get("state") or {})
            .get("datasourceStates", {})
            .get("formBased", {})
            .get("layers", {})
            .values()
        ):
            ip = layer.get("indexPatternId")
            if ip in ip_map:
                layer["indexPatternId"] = ip_map[ip]
        if attrs:
            cfg = p.get("embeddableConfig") or {}
            cfg["attributes"] = attrs
            p["embeddableConfig"] = cfg
        # by-ref visualization id remap handled by caller refs
        out.append(p)
    return out


def stage_promote(k: Kibana, vis_map: dict) -> dict:
    # Load previous public id map for index-patterns
    map_path = ROOT / "data" / "exports" / "nm_to_public_dashboard_map.json"
    id_map_file = json.loads(map_path.read_text(encoding="utf-8"))
    ip_map = (id_map_file.get("object_id_map_by_type") or {}).get("index-pattern") or {}
    viz_map = (id_map_file.get("object_id_map_by_type") or {}).get("visualization") or {}
    # VIS vega may be a new copy — promote its content into PUBLIC_VEGA
    vega_src = vis_map.get("vega_vis_id") or NM_VEGA
    promoted = {}

    # Promote Vega content
    try:
        src_viz = k.get_so("visualization", vega_src, space_path=NM_PATH)
        pub_viz = k.get_so("visualization", PUBLIC_VEGA, space_path=PUBLIC_PATH)
        pub_attrs = dict(pub_viz["attributes"])
        # copy visState/title from VIS
        for key in ("title", "visState", "uiStateJSON", "description"):
            if key in src_viz["attributes"]:
                pub_attrs[key] = src_viz["attributes"][key]
        k.put_so(
            "visualization",
            PUBLIC_VEGA,
            pub_attrs,
            space_path=PUBLIC_PATH,
            references=pub_viz.get("references") or [],
        )
        promoted["vega"] = PUBLIC_VEGA
        print(f"[promote] vega {vega_src} -> {PUBLIC_VEGA}")
    except Exception as e:  # noqa: BLE001
        promoted["vega_error"] = str(e)[:500]
        print(f"[promote] vega ERROR {e}")

    for label, vis_id in vis_map["vis_dashboards"].items():
        pub_id = PUBLIC_DASH[label]
        src = k.get_so("dashboard", vis_id, space_path=NM_PATH)
        dst = k.get_so("dashboard", pub_id, space_path=PUBLIC_PATH)
        panels = panels_of(src)
        panels = remap_panel_index_patterns(panels, ip_map)
        # remap by-ref visualization panel ids NM -> public
        for p in panels:
            # panel references are in dashboard.references; panel itself may be by-value
            pass
        attrs = dict(dst["attributes"])
        # Keep public title convention
        base = src["attributes"].get("title") or label
        base = base.replace("[NM][VIS] ", "[NM] ").replace(" (copy)", "").strip()
        if not base.endswith("(público)"):
            if not base.startswith("[NM]"):
                base = f"[NM] {base}"
            base = f"{base} (público)"
        attrs["title"] = base
        attrs["panelsJSON"] = json.dumps(panels)
        attrs["optionsJSON"] = src["attributes"].get("optionsJSON", attrs.get("optionsJSON"))
        tr = vis_map["time_ranges"][label]
        attrs["timeRestore"] = True
        attrs["timeFrom"] = tr["from"]
        attrs["timeTo"] = tr["to"]
        # rebuild references: start from src refs remapped
        new_refs = []
        for r in src.get("references") or []:
            r = deep_copy(r)
            if r.get("type") == "index-pattern" and r.get("id") in ip_map:
                r["id"] = ip_map[r["id"]]
            if r.get("type") == "visualization":
                # map NM vega / vis copies to public vega
                if r.get("id") in (NM_VEGA, vega_src) or r.get("id") in viz_map:
                    r["id"] = viz_map.get(r["id"], PUBLIC_VEGA)
                    if r["id"] not in (PUBLIC_VEGA,) and r.get("id") == vega_src:
                        r["id"] = PUBLIC_VEGA
                    # force public vega for frequency
                    if "yt-term" in str(r.get("name", "")) or r.get("id") == NM_VEGA:
                        r["id"] = PUBLIC_VEGA
                else:
                    # any visualization ref for frequency → public vega
                    r["id"] = PUBLIC_VEGA if r.get("id") != PUBLIC_VEGA else r["id"]
            if r.get("type") == "tag":
                # drop NM-only tags if unmapped; keep if mapped
                tag_map = (id_map_file.get("object_id_map_by_type") or {}).get("tag") or {}
                if r.get("id") in tag_map:
                    r["id"] = tag_map[r["id"]]
                else:
                    continue
            new_refs.append(r)
        # ensure lens embedded refs also reflected
        new_refs = refs_keep(new_refs, panels)
        # force visualization refs to PUBLIC_VEGA when panel looks like frequency
        for p in panels:
            if p.get("type") == "visualization" and (
                "frequ" in (p.get("title") or "").lower()
                or "termo" in (p.get("title") or "").lower()
                or p.get("panelIndex") == "nm-panel-yt-term-frequency-vega"
            ):
                pref = p.get("panelRefName")
                if pref:
                    # ensure ref exists
                    found = False
                    for r in new_refs:
                        if r.get("name") == pref:
                            r["id"] = PUBLIC_VEGA
                            r["type"] = "visualization"
                            found = True
                    if not found:
                        new_refs.append(
                            {"name": pref, "type": "visualization", "id": PUBLIC_VEGA}
                        )

        k.put_so("dashboard", pub_id, attrs, space_path=PUBLIC_PATH, references=new_refs)
        promoted[label] = {"vis": vis_id, "public": pub_id, "title": attrs["title"], "panels": len(panels)}
        print(f"[promote] {label}: {vis_id} -> {pub_id} panels={len(panels)}")

    PROMOTE_OUT.write_text(json.dumps(promoted, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Promote report em {PROMOTE_OUT}")
    return promoted


def rison_time(time_from: str, time_to: str, *, refresh: int = 60000) -> str:
    # Kibana rison global state
    return (
        f"(refreshInterval:(pause:!t,value:{refresh}),"
        f"time:(from:'{time_from}',to:'{time_to}'))"
    )


def main(argv: list[str]) -> int:
    stages = argv[1:] or ["all"]
    if "all" in stages:
        stages = ["audit", "backup", "time", "vis", "fix", "promote"]

    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER")
    password = env.get("senha") or env.get("KIBANA_PASSWORD")
    if not user or not password:
        raise SystemExit("Credenciais ausentes em .env")
    auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
    k = Kibana(auth)

    audit = None
    backup = None
    time_ranges = None
    vis_map = None
    fixes = None
    promoted = None

    if "audit" in stages:
        audit = stage_audit(k)
    if "backup" in stages:
        backup = stage_backup(k)
    if "time" in stages:
        time_ranges = stage_time_ranges(k)
    elif VIS_MAP_OUT.exists():
        time_ranges = json.loads(VIS_MAP_OUT.read_text(encoding="utf-8")).get("time_ranges")
    if "vis" in stages:
        if time_ranges is None:
            time_ranges = stage_time_ranges(k)
        vis_map = stage_vis_copies(k, time_ranges)
    elif VIS_MAP_OUT.exists():
        vis_map = json.loads(VIS_MAP_OUT.read_text(encoding="utf-8"))
    if "fix" in stages:
        if vis_map is None:
            raise SystemExit("VIS map ausente; rode stage vis antes")
        fixes = stage_visual_fixes(k, vis_map)
    if "promote" in stages:
        if vis_map is None:
            raise SystemExit("VIS map ausente; rode stage vis antes")
        promoted = stage_promote(k, vis_map)

    # emit WP snippet helper
    if time_ranges is None and TIME_OUT.exists():
        time_ranges = json.loads(TIME_OUT.read_text(encoding="utf-8"))
    if time_ranges:
        wp = {p: rison_time(v["from"], v["to"]) for p, v in time_ranges.items()}
        (ROOT / "data" / "exports" / f"nm_vis_wp_g_{TODAY}.json").write_text(
            json.dumps({"rison": wp, "ranges": time_ranges}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print("WP _g rison gerado.")

    summary = {
        "audit": str(AUDIT_OUT) if audit else None,
        "backup": str(BACKUP_MAP_OUT) if backup else None,
        "vis": str(VIS_MAP_OUT) if vis_map else None,
        "promote": str(PROMOTE_OUT) if promoted else None,
        "time": time_ranges,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
