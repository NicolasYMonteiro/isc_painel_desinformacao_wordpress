#!/usr/bin/env python3
"""Qualidade dos gráficos [NM]: sort desc, eixos/títulos, Vacinas Instagram."""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
OUT_AUDIT = ROOT / "data" / "exports" / "nm_chart_quality_audit.json"
OUT_COUNTS = ROOT / "data" / "exports" / "nm_vaccine_counts.json"
KIBANA = "https://isc.metodosdigitais.org"
SPACE = "/s/nm---space-de-testes"

DASH = {
    "youtube": "fce8bb7f-7ee5-40ec-ba2c-85da02390e1e",
    "instagram": "54783f04-9d09-4d12-9ae9-4c445877f991",
    "whatsapp": "d512d611-ca25-4b4c-8fa5-bb3d73c8ea24",
}

IP = {
    "whatsapp": "9ea392c7-b152-402b-af80-b16feb2d822f",
    "instagram": "04ff773d-73d9-4708-aaf3-4b7103718f37",
    "youtube": "fbdda339-2744-4e89-9b40-57fbe52055a0",
}

INDEX = {
    "whatsapp": "whatsapp",
    "instagram": "instagram_posts",
    "youtube": "youtube_videos",
}

# Campos de texto por índice para contar filtros de vacina
TEXT_FIELDS = {
    "whatsapp": ["message", "text", "body", "content"],
    "instagram": ["caption_text", "hashtags", "title"],
    "youtube": ["title", "description", "transcript", "captions"],
}


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def auth_header(user: str, password: str) -> str:
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


class Client:
    def __init__(self, auth: str):
        self.auth = auth

    def kbn(self, method: str, path: str, body: dict | None = None) -> dict:
        url = f"{KIBANA}{SPACE}{path}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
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
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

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
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"ES {e.code} {es_path}: {detail[:500]}") from e


def get_dash(c: Client, did: str) -> dict:
    return c.kbn("GET", f"/api/saved_objects/dashboard/{did}")


def put_dash(c: Client, did: str, attributes: dict, references: list) -> dict:
    return c.kbn(
        "PUT",
        f"/api/saved_objects/dashboard/{did}",
        {"attributes": attributes, "references": references},
    )


def deep_copy(obj):
    return json.loads(json.dumps(obj))


def lens_layers(panel: dict) -> dict:
    attrs = (panel.get("embeddableConfig") or {}).get("attributes") or {}
    state = attrs.get("state") or {}
    return (
        state.get("datasourceStates", {})
        .get("formBased", {})
        .get("layers", {})
    )


def find_filters_column(panel: dict) -> tuple[str, str, dict] | None:
    for lid, layer in lens_layers(panel).items():
        for cid, col in (layer.get("columns") or {}).items():
            if col.get("operationType") == "filters":
                return lid, cid, col
    return None


def find_terms_column(panel: dict) -> tuple[str, str, dict] | None:
    for lid, layer in lens_layers(panel).items():
        for cid, col in (layer.get("columns") or {}).items():
            if col.get("operationType") == "terms":
                return lid, cid, col
    return None


def find_metric_column(panel: dict) -> tuple[str, str, dict] | None:
    for lid, layer in lens_layers(panel).items():
        for cid, col in (layer.get("columns") or {}).items():
            if col.get("operationType") in ("count", "sum", "unique_count"):
                return lid, cid, col
    return None


def set_column_label(panel: dict, col_id: str, label: str) -> None:
    for layer in lens_layers(panel).values():
        cols = layer.get("columns") or {}
        if col_id in cols:
            cols[col_id]["label"] = label
            cols[col_id]["customLabel"] = True


def audit_panel(panel: dict) -> dict:
    info = {
        "panelIndex": panel.get("panelIndex"),
        "type": panel.get("type"),
        "title": panel.get("title"),
    }
    if panel.get("type") == "lens":
        f = find_filters_column(panel)
        t = find_terms_column(panel)
        m = find_metric_column(panel)
        info["filters_n"] = len((f[2].get("params") or {}).get("filters") or []) if f else 0
        if t:
            params = t[2].get("params") or {}
            info["terms_order"] = params.get("orderDirection")
            info["terms_orderBy"] = params.get("orderBy")
        if m:
            info["metric_label"] = m[2].get("label")
        if f:
            info["dim_label"] = f[2].get("label")
            info["filter_labels"] = [
                x.get("label") or x.get("input", {}).get("query")
                for x in (f[2].get("params") or {}).get("filters") or []
            ][:5]
        if t:
            info["dim_label"] = t[2].get("label")
    if panel.get("type") == "visualization":
        cfg = panel.get("embeddableConfig") or {}
        saved = cfg.get("savedVis") or {}
        info["vis_type"] = saved.get("type")
        if saved.get("type") == "vega" or (
            isinstance((cfg.get("attributes") or {}).get("title"), str)
        ):
            pass
        # by-ref vega via panel title frequency
        if "Frequência" in (panel.get("title") or ""):
            info["kind"] = "vega_frequency"
    return info


def resolve_text_field(c: Client, index: str, candidates: list[str]) -> str:
    mapping = c.es("GET", f"{index}/_mapping", None)
    props = (
        mapping.get(index, {}).get("mappings", {}).get("properties", {})
        or next(iter(mapping.values())).get("mappings", {}).get("properties", {})
    )
    for f in candidates:
        if f in props:
            return f
    # fallback: first text-like
    for name, meta in props.items():
        if meta.get("type") in ("text", "match_only_text", "wildcard"):
            return name
    return candidates[0]


def count_query(c: Client, index: str, query_str: str, fields: list[str]) -> int:
    # kuery-like simple: use query_string across fields
    body = {
        "query": {
            "query_string": {
                "query": query_str,
                "fields": fields,
                "default_operator": "OR",
            }
        }
    }
    resp = c.es("POST", f"{index}/_count", body)
    if "error" in resp:
        # fallback multi_match on cleaned term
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
        resp = c.es("POST", f"{index}/_count", body)
    return int(resp.get("count") or 0)


def sort_filters_by_count(
    c: Client, filters: list[dict], index: str, fields: list[str], *, drop_zero: bool
) -> tuple[list[dict], list[dict]]:
    scored = []
    for f in filters:
        q = (f.get("input") or {}).get("query") or ""
        label = f.get("label") or q
        n = count_query(c, index, q, fields)
        scored.append({"label": label, "query": q, "count": n, "filter": f})
    scored.sort(key=lambda x: x["count"], reverse=True)
    if drop_zero:
        kept = [s for s in scored if s["count"] > 0]
        if not kept:
            kept = scored  # keep all if everything zero (signal empty)
    else:
        kept = scored
    return [s["filter"] for s in kept], scored


def panel_by_title(panels: list[dict], title: str) -> dict:
    for p in panels:
        if p.get("title") == title:
            return p
    raise KeyError(title)


def apply_vaccine_sort_and_labels(
    c: Client, panel: dict, platform: str, *, drop_zero: bool = False
) -> list[dict]:
    """Reordena filters e padroniza labels. Retorna scored counts."""
    found = find_filters_column(panel)
    if not found:
        raise RuntimeError(f"Sem coluna filters em {panel.get('title')}")
    _lid, cid, col = found
    filters = list((col.get("params") or {}).get("filters") or [])
    fields = TEXT_FIELDS[platform]
    # refine fields that exist
    index = INDEX[platform]
    field = resolve_text_field(c, index, fields)
    use_fields = [field] + [f for f in fields if f != field]
    # for IG use caption_text + hashtags explicitly
    if platform == "instagram":
        use_fields = ["caption_text", "hashtags", "title"]

    new_filters, scored = sort_filters_by_count(
        c, filters, index, use_fields, drop_zero=drop_zero
    )
    for f in new_filters:
        if not (f.get("label") or "").strip():
            q = (f.get("input") or {}).get("query") or ""
            f["label"] = q.strip().strip('"')
    # write back into panel
    layers = lens_layers(panel)
    for layer in layers.values():
        cols = layer.get("columns") or {}
        if cid in cols:
            cols[cid]["params"]["filters"] = new_filters
            cols[cid]["label"] = "Vacina"
            cols[cid]["customLabel"] = True
    metric = find_metric_column(panel)
    if metric:
        set_column_label(panel, metric[1], "Citações")
    panel["title"] = "Vacinas citadas"
    cfg = panel.get("embeddableConfig") or {}
    attrs = cfg.get("attributes") or {}
    attrs["title"] = "Vacinas citadas"
    # legend off for simple bars
    vis = (attrs.get("state") or {}).get("visualization") or {}
    if "legend" in vis:
        vis["legend"]["isVisible"] = False
    cfg["attributes"] = attrs
    panel["embeddableConfig"] = cfg
    return scored


def ensure_terms_sort_desc(panel: dict, dim_label: str, metric_label: str) -> None:
    found = find_terms_column(panel)
    metric = find_metric_column(panel)
    if not found or not metric:
        return
    _lid, tid, tcol = found
    _mlid, mid, _mcol = metric
    params = tcol.setdefault("params", {})
    params["orderBy"] = {"type": "column", "columnId": mid}
    params["orderDirection"] = "desc"
    set_column_label(panel, tid, dim_label)
    set_column_label(panel, mid, metric_label)
    vis = (
        (panel.get("embeddableConfig") or {})
        .get("attributes", {})
        .get("state", {})
        .get("visualization", {})
    )
    if "legend" in vis:
        vis["legend"]["isVisible"] = False


def label_volume_panel(panel: dict) -> None:
    panel["title"] = "Volume de vídeos/mensagens coletados ao longo do tempo"
    cfg = panel.get("embeddableConfig") or {}
    attrs = cfg.get("attributes") or {}
    attrs["title"] = panel["title"]
    metric = find_metric_column(panel)
    if metric:
        set_column_label(panel, metric[1], "Quantidade")
    # date histogram label
    for layer in lens_layers(panel).values():
        for cid, col in (layer.get("columns") or {}).items():
            if col.get("operationType") == "date_histogram":
                col["label"] = "Tempo"
                col["customLabel"] = True
    cfg["attributes"] = attrs
    panel["embeddableConfig"] = cfg


def make_ig_vacinas_panel(filters: list[dict], scored: list[dict]) -> dict:
    layer_id = "nm-ig-vac-layer"
    col_filt = "nm-ig-vac-filt"
    col_count = "nm-ig-vac-count"
    # drop zeros
    kept_filters = []
    for s in scored:
        if s["count"] > 0:
            kept_filters.append(s["filter"])
    if not kept_filters:
        kept_filters = [s["filter"] for s in scored]

    # normalize filter labels
    norm = []
    for f in kept_filters:
        f = deep_copy(f)
        if not f.get("label"):
            f["label"] = (f.get("input") or {}).get("query", "").strip('"')
        norm.append(f)

    title = "Vacinas citadas"
    return {
        "type": "lens",
        "panelIndex": "nm-ig-vacinas-citadas",
        "title": title,
        "gridData": {"x": 0, "y": 0, "w": 48, "h": 20, "i": "nm-ig-vacinas-citadas"},
        "embeddableConfig": {
            "attributes": {
                "title": title,
                "visualizationType": "lnsXY",
                "type": "lens",
                "references": [
                    {
                        "type": "index-pattern",
                        "id": IP["instagram"],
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
                        "preferredSeriesType": "bar_horizontal",
                        "layers": [
                            {
                                "layerId": layer_id,
                                "seriesType": "bar_horizontal",
                                "xAccessor": col_filt,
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
                                        col_filt: {
                                            "label": "Vacina",
                                            "dataType": "string",
                                            "operationType": "filters",
                                            "scale": "ordinal",
                                            "isBucketed": True,
                                            "params": {"filters": norm},
                                            "customLabel": True,
                                        },
                                        col_count: {
                                            "label": "Citações",
                                            "dataType": "number",
                                            "operationType": "count",
                                            "isBucketed": False,
                                            "scale": "ratio",
                                            "sourceField": "___records___",
                                            "params": {"emptyAsNull": True},
                                            "customLabel": True,
                                        },
                                    },
                                    "columnOrder": [col_filt, col_count],
                                    "incompleteColumns": {},
                                    "sampling": 1,
                                    "indexPatternId": IP["instagram"],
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


def fix_vega_frequency(c: Client) -> None:
    """Não sobrescreve a spec rica; só corrige $schema se estiver corrompido."""
    viz = c.kbn("GET", "/api/saved_objects/visualization/nm-viz-yt-term-frequency")
    attrs = dict(viz["attributes"])
    vs = json.loads(attrs["visState"])
    spec = json.loads(vs["params"]["spec"])
    schema_key = "$" + "schema"
    if schema_key not in spec and "" in spec:
        spec[schema_key] = spec.pop("")
        vs["params"]["spec"] = json.dumps(spec, ensure_ascii=False)
        attrs["visState"] = json.dumps(vs, ensure_ascii=False)
        c.kbn(
            "PUT",
            "/api/saved_objects/visualization/nm-viz-yt-term-frequency",
            {"attributes": attrs, "references": []},
        )
        print("Vega frequência: $schema reparado")
    else:
        print("Vega frequência: mantida (eixos/padding via fix_yt_freq_vega.py)")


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
            if pid and name.startswith(str(pid) + ":"):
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


def regrid(panels: list[dict], h: int = 18) -> list[dict]:
    out = []
    y = 0
    for p in panels:
        p = deep_copy(p)
        pid = p["panelIndex"]
        p["gridData"] = {"x": 0, "y": y, "w": 48, "h": h, "i": pid}
        out.append(p)
        y += h
    return out


def main() -> int:
    env = load_env()
    c = Client(auth_header(env["user"], env["senha"]))
    audit: dict = {}
    counts: dict = {}

    # --- E1 audit ---
    for name, did in DASH.items():
        dash = get_dash(c, did)
        panels = json.loads(dash["attributes"]["panelsJSON"])
        audit[name] = [audit_panel(p) for p in panels]
        print(f"AUDIT {name}: {len(panels)} panels")

    OUT_AUDIT.parent.mkdir(parents=True, exist_ok=True)
    OUT_AUDIT.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")

    # --- WhatsApp ---
    wa = get_dash(c, DASH["whatsapp"])
    wa_panels = json.loads(wa["attributes"]["panelsJSON"])
    wa_vac = panel_by_title(wa_panels, "Vacinas citadas")
    # clone taxonomy for IG before mutating order differently per platform
    wa_filters_src = deep_copy(
        find_filters_column(wa_vac)[2]["params"]["filters"]  # type: ignore
    )
    scored_wa = apply_vaccine_sort_and_labels(c, wa_vac, "whatsapp", drop_zero=False)
    counts["whatsapp"] = [
        {"label": s["label"], "count": s["count"]} for s in scored_wa
    ]
    wa_vol = panel_by_title(
        wa_panels, "Volume de vídeos/mensagens coletados ao longo do tempo"
    )
    label_volume_panel(wa_vol)
    wa_kept = regrid([wa_vac, wa_vol], 20)
    put_dash(
        c,
        DASH["whatsapp"],
        {**wa["attributes"], "panelsJSON": json.dumps(wa_kept)},
        refs_keep(wa.get("references") or [], wa_kept),
    )
    print("WA updated", [p["title"] for p in wa_kept])
    print("WA order", [s["label"] for s in scored_wa if s["count"] > 0][:8])

    # --- YouTube ---
    yt = get_dash(c, DASH["youtube"])
    yt_panels = json.loads(yt["attributes"]["panelsJSON"])
    yt_vac = panel_by_title(yt_panels, "Vacinas citadas")
    scored_yt = apply_vaccine_sort_and_labels(c, yt_vac, "youtube", drop_zero=False)
    counts["youtube"] = [
        {"label": s["label"], "count": s["count"]} for s in scored_yt
    ]
    yt_vol = panel_by_title(
        yt_panels, "Volume de vídeos/mensagens coletados ao longo do tempo"
    )
    label_volume_panel(yt_vol)
    yt_links = panel_by_title(yt_panels, "Links para outras plataformas nos vídeos")
    if find_terms_column(yt_links):
        ensure_terms_sort_desc(yt_links, "Plataforma", "Quantidade")
    elif find_filters_column(yt_links):
        found = find_filters_column(yt_links)
        assert found
        _l, cid, col = found
        fields = TEXT_FIELDS["youtube"]
        field = resolve_text_field(c, INDEX["youtube"], fields)
        new_f, scored_links = sort_filters_by_count(
            c,
            list(col["params"]["filters"]),
            INDEX["youtube"],
            [field] + fields,
            drop_zero=False,
        )
        for layer in lens_layers(yt_links).values():
            if cid in (layer.get("columns") or {}):
                layer["columns"][cid]["params"]["filters"] = new_f
                layer["columns"][cid]["label"] = "Plataforma"
                layer["columns"][cid]["customLabel"] = True
        metric = find_metric_column(yt_links)
        if metric:
            set_column_label(yt_links, metric[1], "Quantidade")
        counts["youtube_links"] = [
            {"label": s["label"], "count": s["count"]} for s in scored_links
        ]
    yt_links["title"] = "Links para outras plataformas nos vídeos"

    yt_social = panel_by_title(
        yt_panels, "Links de redes sociais nas descrições ao longo do tempo"
    )
    yt_social["title"] = "Links de redes sociais nas descrições ao longo do tempo"

    yt_freq = panel_by_title(yt_panels, "Frequência de termos YouTube (vacinas)")
    yt_freq["title"] = "Frequência de termos YouTube (vacinas)"
    fix_vega_frequency(c)

    yt_kept = regrid([yt_vac, yt_vol, yt_links, yt_social, yt_freq], 16)
    put_dash(
        c,
        DASH["youtube"],
        {**yt["attributes"], "panelsJSON": json.dumps(yt_kept)},
        refs_keep(yt.get("references") or [], yt_kept),
    )
    print("YT updated", [p["title"] for p in yt_kept])
    print("YT vac order", [s["label"] for s in scored_yt if s["count"] > 0][:8])

    # --- Instagram: Vacinas from WA taxonomy ---
    scored_ig_filters = deep_copy(wa_filters_src)
    # count using temporary panel-less sort
    fields_ig = ["caption_text", "hashtags", "title"]
    _new_f, scored_ig = sort_filters_by_count(
        c, scored_ig_filters, INDEX["instagram"], fields_ig, drop_zero=True
    )
    counts["instagram"] = [
        {"label": s["label"], "count": s["count"]} for s in scored_ig
    ]
    print(
        "IG vaccine counts:",
        [(s["label"], s["count"]) for s in scored_ig if s["count"] > 0][:12],
    )
    if not any(s["count"] > 0 for s in scored_ig):
        print("SIGNAL: Instagram sem ocorrências nas queries de vacina da taxonomia WA")

    ig_vac_panel = make_ig_vacinas_panel(wa_filters_src, scored_ig)

    ig = get_dash(c, DASH["instagram"])
    ig_panels = json.loads(ig["attributes"]["panelsJSON"])
    # keep volume + painéis xlsx (Vega/markdown) already published
    ig_vol = None
    xlsx_keep: list[dict] = []
    xlsx_ids = {
        "nm-panel-ig-vac-classificacao",
        "nm-panel-ig-vac-mencoes",
        "nm-panel-ig-vac-mencoes-ano",
        "nm-panel-ig-vac-xlsx-disclaimer",
    }
    for p in ig_panels:
        title = p.get("title") or ""
        pid = p.get("panelIndex")
        if "Volume" in title:
            ig_vol = p
        elif pid in xlsx_ids:
            xlsx_keep.append(p)
    if ig_vol is None:
        raise RuntimeError("Painel Volume Instagram não encontrado")
    label_volume_panel(ig_vol)
    ig_kept = regrid([ig_vac_panel, ig_vol, *xlsx_keep], 18)
    put_dash(
        c,
        DASH["instagram"],
        {**ig["attributes"], "panelsJSON": json.dumps(ig_kept)},
        refs_keep(ig.get("references") or [], ig_kept),
    )
    print("IG updated", [p["title"] for p in ig_kept])

    OUT_COUNTS.write_text(
        json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # verify filter order desc for WA
    wa2 = get_dash(c, DASH["whatsapp"])
    p = panel_by_title(json.loads(wa2["attributes"]["panelsJSON"]), "Vacinas citadas")
    labels = [
        f.get("label")
        for f in find_filters_column(p)[2]["params"]["filters"]  # type: ignore
    ]
    print("WA final filter order:", labels[:10])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
