#!/usr/bin/env python3
"""
Operações no Kibana space nm---space-de-testes:
- inventário / cópia de dashboards públicos
- remoção de valores da legenda (TSVB vacinas WPP)
- índice + gráfico de frequência de termos YouTube
"""

from __future__ import annotations

import base64
import json
import sys
import uuid
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
XLSX_PATH = ROOT / "frequência termos youtube.xlsx"
OUT_REPORT = ROOT / "docs" / "07-delivery" / "relatorio-nm-space-testes.md"
KIBANA = "https://isc.metodosdigitais.org"
SPACE = "nm---space-de-testes"
SPACE_PATH = f"/s/{SPACE}"
PUBLIC_PATH = "/s/public"
INDEX_YT = "youtube_term_frequency_nm"
DATA_VIEW_ID = "nm-youtube-term-frequency"
DATA_VIEW_TITLE = "youtube_term_frequency_nm"

DASH_SRC = {
    "youtube": "e1b79c57-0a0e-4b0c-891e-c1a9778cabcb",
    "instagram": "759a82de-bab5-4fae-b0d8-e350112b1787",
    "whatsapp": "3c74f05d-9932-4e8c-80e6-d417c6125c34",
}

# Painel TSVB do print (legenda com zeros)
WPP_VACCINE_PANEL = "c5c0ba64-70da-4a4d-8484-87d294df41ef"

STATE_PATH = ROOT / "data" / "exports" / "nm_space_state.json"


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def auth_header(user: str, password: str) -> str:
    raw = f"{user}:{password}".encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("ascii")


class Kibana:
    def __init__(self, auth: str):
        self.auth = auth

    def _req(
        self,
        method: str,
        path: str,
        body: dict | list | None = None,
        *,
        space_path: str = "",
        timeout: int = 180,
    ):
        url = f"{KIBANA}{space_path}{path}"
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
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {e.code} {method} {url}\n{detail[:1500]}") from e

    def es(self, method: str, es_path: str, body: dict | None = None) -> dict:
        q = urllib.parse.urlencode({"path": es_path, "method": method})
        return self._req("POST", f"/api/console/proxy?{q}", body)

    def get_so(self, type_: str, id_: str, *, space_path: str) -> dict:
        return self._req("GET", f"/api/saved_objects/{type_}/{id_}", space_path=space_path)

    def find(
        self, *, space_path: str, types: list[str], search: str = "", per_page: int = 100
    ) -> list[dict]:
        params: list[tuple[str, str]] = [("per_page", str(per_page)), ("page", "1")]
        for t in types:
            params.append(("type", t))
        if search:
            params.append(("search", search))
            params.append(("search_fields", "title"))
        q = urllib.parse.urlencode(params)
        resp = self._req("GET", f"/api/saved_objects/_find?{q}", space_path=space_path)
        return list(resp.get("saved_objects", []))

    def create_so(
        self, type_: str, id_: str, attributes: dict, references: list | None = None, *, space_path: str
    ) -> dict:
        body = {"attributes": attributes, "references": references or []}
        return self._req(
            "POST",
            f"/api/saved_objects/{type_}/{id_}?overwrite=true",
            body,
            space_path=space_path,
        )

    def update_so(
        self, type_: str, id_: str, attributes: dict, references: list | None = None, *, space_path: str
    ) -> dict:
        body: dict = {"attributes": attributes}
        if references is not None:
            body["references"] = references
        return self._req(
            "PUT", f"/api/saved_objects/{type_}/{id_}", body, space_path=space_path
        )


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {}


def cmd_inventory(k: Kibana) -> int:
    print("Spaces:")
    for s in k._req("GET", "/api/spaces/space"):
        print(f"  - {s.get('id')}: {s.get('name')}")

    for label, did in DASH_SRC.items():
        try:
            d = k.get_so("dashboard", did, space_path=PUBLIC_PATH)
            print(f"[public] {label}: {d['attributes'].get('title')!r}")
        except Exception as e:
            print(f"[public] {label}: ERR {e}")

    print("\nNM space objects:")
    objs = k.find(
        space_path=SPACE_PATH,
        types=["dashboard", "visualization", "lens", "index-pattern", "search"],
    )
    print(f"count={len(objs)}")
    for o in objs:
        print(f"  {o['type']} {o['id']} {o.get('attributes', {}).get('title')!r}")
    return 0


def copy_dashboards(k: Kibana) -> dict[str, str]:
    """Copia dashboards do public para nm space com createNewCopies."""
    objects = [{"type": "dashboard", "id": did} for did in DASH_SRC.values()]
    body = {
        "objects": objects,
        "spaces": [SPACE],
        "includeReferences": True,
        "createNewCopies": True,
        "overwrite": False,
    }
    print("Copiando dashboards public ->", SPACE)
    result = k._req(
        "POST",
        "/api/spaces/_copy_saved_objects",
        body,
        space_path=PUBLIC_PATH,
        timeout=300,
    )
    # result shape: { "<spaceId>": { "success": bool, "successResults": [...], "errors": [...] } }
    space_result = result.get(SPACE) or result
    print(json.dumps(space_result, ensure_ascii=False)[:2000])

    id_map: dict[str, str] = {}
    successes = space_result.get("successResults") or []
    for item in successes:
        # destinationId / meta / type
        typ = item.get("type")
        src = item.get("id") or item.get("meta", {}).get("id")
        dst = item.get("destinationId") or item.get("meta", {}).get("destinationId")
        if typ == "dashboard" and src and dst:
            id_map[src] = dst
        # sometimes nested differently
        if typ == "dashboard" and not dst and item.get("destinationId"):
            id_map[item["id"]] = item["destinationId"]

    # Fallback: localizar por título [prefix] no space destino
    if len(id_map) < len(DASH_SRC):
        print("Mapeando cópias por título no space destino...")
        dashboards = k.find(space_path=SPACE_PATH, types=["dashboard"], per_page=100)
        # Cópias recentes costumam manter o mesmo título
        by_title = {d["attributes"].get("title"): d["id"] for d in dashboards}
        for label, src_id in DASH_SRC.items():
            if src_id in id_map:
                continue
            src = k.get_so("dashboard", src_id, space_path=PUBLIC_PATH)
            title = src["attributes"].get("title")
            # createNewCopies may append " (copy)" or keep title
            for cand in (title, f"{title} (copy)", f"[NM] {title}"):
                if cand in by_title and by_title[cand] != src_id:
                    id_map[src_id] = by_title[cand]
                    break
            # fuzzy: title contained
            if src_id not in id_map:
                for t, did in by_title.items():
                    if title and title in (t or "") and did != src_id:
                        id_map[src_id] = did
                        break

    print("ID map dashboards:", id_map)
    return id_map


def rename_copies(k: Kibana, id_map: dict[str, str]) -> None:
    for src_id, dst_id in id_map.items():
        src = k.get_so("dashboard", src_id, space_path=PUBLIC_PATH)
        title = src["attributes"].get("title") or "Dashboard"
        new_title = title if title.startswith("[NM]") else f"[NM] {title}"
        dst = k.get_so("dashboard", dst_id, space_path=SPACE_PATH)
        attrs = dict(dst["attributes"])
        attrs["title"] = new_title
        k.update_so("dashboard", dst_id, attrs, space_path=SPACE_PATH)
        print(f"Renomeado {dst_id} -> {new_title!r}")


def hide_tsvb_legend_values(panel: dict) -> bool:
    """Desliga valores numéricos da legenda no painel TSVB inline."""
    cfg = panel.get("embeddableConfig") or {}
    saved = cfg.get("savedVis") or {}
    params = saved.get("params") or {}
    if saved.get("type") != "metrics" and params.get("type") != "timeseries":
        return False
    # Flags usadas em versões Kibana 8.x TSVB
    params["show_legend"] = 1
    params["show_legend_value"] = 0
    params["legend_value"] = "hidden"
    # alguns builds usam boolean
    params["hide_legend_value"] = True
    series = params.get("series") or []
    for s in series:
        if isinstance(s, dict):
            s["hide_last_value"] = True
            s["show_legend_value"] = 0
    saved["params"] = params
    cfg["savedVis"] = saved
    panel["embeddableConfig"] = cfg
    # título do painel alinhado ao print (opcional, não obrigatório)
    if not panel.get("title"):
        panel["title"] = "Whatsapp: Vacinas citadas / Volume de vídeos/mensagens coletados ao longo do tempo"
    return True


def patch_whatsapp_legend(k: Kibana, whatsapp_dst_id: str) -> None:
    dash = k.get_so("dashboard", whatsapp_dst_id, space_path=SPACE_PATH)
    attrs = dict(dash["attributes"])
    panels = json.loads(attrs.get("panelsJSON") or "[]")
    patched = False
    for p in panels:
        if p.get("panelIndex") == WPP_VACCINE_PANEL or (
            "Hepative B" in json.dumps(p, ensure_ascii=False)
            and (p.get("embeddableConfig") or {}).get("savedVis", {}).get("type") == "metrics"
        ):
            if hide_tsvb_legend_values(p):
                patched = True
                print(f"Legenda TSVB ajustada no panel {p.get('panelIndex')}")
    if not patched:
        raise RuntimeError("Painel TSVB de vacinas não encontrado na cópia WhatsApp")
    attrs["panelsJSON"] = json.dumps(panels)
    # manter references
    k.update_so(
        "dashboard",
        whatsapp_dst_id,
        attrs,
        references=dash.get("references"),
        space_path=SPACE_PATH,
    )


def ensure_yt_index(k: Kibana) -> int:
    # não sobrescrever se existir: só cria se não houver
    try:
        existing = k.es("GET", f"{INDEX_YT}/_count", {"query": {"match_all": {}}})
        count = existing.get("count", 0)
        print(f"Índice {INDEX_YT} já existe com {count} docs")
        if count >= 19:
            return count
    except RuntimeError as e:
        if "404" not in str(e) and "index_not_found" not in str(e):
            # tenta criar mesmo assim
            print("count falhou:", str(e)[:200])

    mapping = {
        "mappings": {
            "properties": {
                "term": {"type": "keyword"},
                "video_count": {"type": "integer"},
                "source": {"type": "keyword"},
                "title": {"type": "text"},
                "note": {"type": "text"},
            }
        }
    }
    try:
        k.es("PUT", INDEX_YT, mapping)
        print(f"Índice criado: {INDEX_YT}")
    except RuntimeError as e:
        if "resource_already_exists" not in str(e):
            # se já existe, ok
            if "already_exists" not in str(e).lower() and "400" not in str(e):
                raise
            print(f"Índice já existia: {INDEX_YT}")

    # ler xlsx
    import openpyxl

    wb = openpyxl.load_workbook(XLSX_PATH, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    title = rows[0][0] if rows else ""
    note = rows[1][3] if len(rows) > 1 else ""
    docs = []
    for r in rows[2:]:
        term, count = r[0], r[1]
        if not term or count is None:
            continue
        docs.append(
            {
                "term": str(term).strip(),
                "video_count": int(count),
                "source": "frequencia_termos_youtube.xlsx",
                "title": str(title or ""),
                "note": str(note or ""),
            }
        )

    # recreate docs: delete by query then bulk
    try:
        k.es("POST", f"{INDEX_YT}/_delete_by_query", {"query": {"match_all": {}}})
    except RuntimeError:
        pass

    ndjson_lines = []
    for i, doc in enumerate(docs):
        ndjson_lines.append(json.dumps({"index": {"_index": INDEX_YT, "_id": f"term-{i+1}"}}))
        ndjson_lines.append(json.dumps(doc, ensure_ascii=False))
    bulk_body = "\n".join(ndjson_lines) + "\n"

    # bulk via console proxy needs raw body — use _bulk with list workaround through Kibana API
    # Prefer elasticsearch bulk via proxy with newline JSON as string is awkward;
    # index one-by-one for reliability (19 docs).
    for i, doc in enumerate(docs):
        k.es("PUT", f"{INDEX_YT}/_doc/term-{i+1}", doc)
    count = k.es("POST", f"{INDEX_YT}/_refresh", None)
    final = k.es("GET", f"{INDEX_YT}/_count", {"query": {"match_all": {}}}).get("count", 0)
    print(f"Ingeridos {final} documentos em {INDEX_YT}")
    return final


def ensure_yt_data_view(k: Kibana) -> str:
    body = {
        "data_view": {
            "id": DATA_VIEW_ID,
            "title": DATA_VIEW_TITLE,
            "name": "[NM] YouTube term frequency",
            "timeFieldName": None,
        }
    }
    try:
        resp = k._req(
            "POST",
            "/api/data_views/data_view",
            body,
            space_path=SPACE_PATH,
        )
        print("Data view criada:", DATA_VIEW_ID)
        return resp.get("data_view", {}).get("id", DATA_VIEW_ID)
    except RuntimeError as e:
        if "409" in str(e) or "already" in str(e).lower() or "exists" in str(e).lower():
            print("Data view já existe:", DATA_VIEW_ID)
            return DATA_VIEW_ID
        # fallback saved object index-pattern
        k.create_so(
            "index-pattern",
            DATA_VIEW_ID,
            {"title": DATA_VIEW_TITLE, "timeFieldName": ""},
            space_path=SPACE_PATH,
        )
        print("index-pattern criado:", DATA_VIEW_ID)
        return DATA_VIEW_ID


def make_frequency_lens(data_view_id: str) -> dict:
    layer_id = "nm-yt-freq-layer"
    col_term = "nm-yt-col-term"
    col_count = "nm-yt-col-count"
    return {
        "title": "[NM] Frequência de termos YouTube (vacinas)",
        "description": "Frequência de ocorrência de termos relacionados à desinformação em saúde sobre vacinas nos vídeos do YouTube, Brasil, 2007–2026.",
        "visualizationType": "lnsXY",
        "state": {
            "visualization": {
                "legend": {"isVisible": False, "position": "right"},
                "valueLabels": "show",
                "fittingFunction": "Linear",
                "axisTitlesVisibilitySettings": {"x": True, "yLeft": True, "yRight": True},
                "tickLabelsVisibilitySettings": {"x": True, "yLeft": True, "yRight": True},
                "labelsOrientation": {"x": 0, "yLeft": 0, "yRight": 0},
                "gridlinesVisibilitySettings": {"x": True, "yLeft": True, "yRight": True},
                "preferredSeriesType": "bar_horizontal",
                "layers": [
                    {
                        "layerId": layer_id,
                        "seriesType": "bar_horizontal",
                        "accessors": [col_count],
                        "yAccessors": [col_count],
                        "xAccessor": col_term,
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
                                col_term: {
                                    "label": "Termo",
                                    "dataType": "string",
                                    "operationType": "terms",
                                    "scale": "ordinal",
                                    "sourceField": "term",
                                    "isBucketed": True,
                                    "params": {
                                        "size": 25,
                                        "orderBy": {"type": "column", "columnId": col_count},
                                        "orderDirection": "desc",
                                        "otherBucket": False,
                                        "missingBucket": False,
                                    },
                                },
                                col_count: {
                                    "label": "Vídeos com ocorrência",
                                    "dataType": "number",
                                    "operationType": "sum",
                                    "sourceField": "video_count",
                                    "isBucketed": False,
                                    "scale": "ratio",
                                    "params": {"emptyAsNull": True},
                                },
                            },
                            "columnOrder": [col_term, col_count],
                            "incompleteColumns": {},
                            "sampling": 1,
                            "indexPatternId": data_view_id,
                        }
                    }
                },
                "indexpattern": {"layers": {}},
                "textBased": {"layers": {}},
            },
            "internalReferences": [],
            "adHocDataViews": {},
        },
        "references": [
            {
                "type": "index-pattern",
                "id": data_view_id,
                "name": f"indexpattern-datasource-layer-{layer_id}",
            }
        ],
    }


def create_frequency_viz(k: Kibana, data_view_id: str) -> str:
    lens_id = "nm-lens-yt-term-frequency"
    lens = make_frequency_lens(data_view_id)
    # Lens saved object attributes
    attrs = {
        "title": lens["title"],
        "description": lens["description"],
        "visualizationType": lens["visualizationType"],
        "state": lens["state"],
    }
    k.create_so(
        "lens",
        lens_id,
        attrs,
        references=lens["references"],
        space_path=SPACE_PATH,
    )
    print("Lens criada:", lens_id)
    return lens_id


def attach_lens_to_youtube(k: Kibana, youtube_dash_id: str, lens_id: str, data_view_id: str) -> None:
    dash = k.get_so("dashboard", youtube_dash_id, space_path=SPACE_PATH)
    attrs = dict(dash["attributes"])
    panels = json.loads(attrs.get("panelsJSON") or "[]")
    # remover painel antigo se reexecutar
    panels = [p for p in panels if p.get("panelIndex") != "nm-panel-yt-term-frequency"]
    # posicionar abaixo
    max_y = 0
    for p in panels:
        gd = p.get("gridData") or {}
        max_y = max(max_y, int(gd.get("y", 0)) + int(gd.get("h", 0)))
    panel = {
        "type": "lens",
        "gridData": {"x": 0, "y": max_y, "w": 48, "h": 20, "i": "nm-panel-yt-term-frequency"},
        "panelIndex": "nm-panel-yt-term-frequency",
        "embeddableConfig": {
            "enhancements": {},
            "hidePanelTitles": False,
        },
        "title": "[NM] Frequência de termos YouTube (vacinas)",
        "panelRefName": "panel_nm_yt_term_frequency",
    }
    panels.append(panel)
    attrs["panelsJSON"] = json.dumps(panels)

    refs = list(dash.get("references") or [])
    refs = [r for r in refs if r.get("name") != "panel_nm_yt_term_frequency"]
    refs.append({"name": "panel_nm_yt_term_frequency", "type": "lens", "id": lens_id})
    k.update_so(
        "dashboard",
        youtube_dash_id,
        attrs,
        references=refs,
        space_path=SPACE_PATH,
    )
    print(f"Lens anexada ao dashboard YouTube {youtube_dash_id}")


def cmd_apply(k: Kibana) -> int:
    state = load_state()

    # 1) índice + data view (pode rodar antes/em paralelo às cópias)
    count = ensure_yt_index(k)
    dv_id = ensure_yt_data_view(k)

    # 2) copiar dashboards se ainda não mapeados
    id_map = state.get("dashboard_id_map") or {}
    if len(id_map) < 3:
        id_map = copy_dashboards(k)
        if len(id_map) < 3:
            # tentativa adicional: find copies by comparing titles
            raise RuntimeError(f"Falha ao mapear cópias de dashboards: {id_map}")
        rename_copies(k, id_map)
        state["dashboard_id_map"] = id_map
        save_state(state)
    else:
        print("Usando id_map em cache:", id_map)

    # resolver IDs destino por plataforma
    dst = {
        "youtube": id_map[DASH_SRC["youtube"]],
        "instagram": id_map[DASH_SRC["instagram"]],
        "whatsapp": id_map[DASH_SRC["whatsapp"]],
    }
    state["dashboards_nm"] = dst
    save_state(state)

    # 3) patch legenda whatsapp
    patch_whatsapp_legend(k, dst["whatsapp"])

    # 4) viz frequência + attach youtube
    lens_id = create_frequency_viz(k, dv_id)
    attach_lens_to_youtube(k, dst["youtube"], lens_id, dv_id)
    state["lens_yt_frequency"] = lens_id
    state["data_view_id"] = dv_id
    state["index"] = INDEX_YT
    state["index_count"] = count
    save_state(state)

    print("\n=== IDs finais (space NM) ===")
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


def cmd_verify(k: Kibana) -> int:
    state = load_state()
    dst = state.get("dashboards_nm") or {}
    ok = True
    for plat, did in dst.items():
        try:
            d = k.get_so("dashboard", did, space_path=SPACE_PATH)
            title = d["attributes"].get("title")
            print(f"OK {plat}: {did} {title!r}")
            if plat == "whatsapp":
                panels = json.loads(d["attributes"].get("panelsJSON") or "[]")
                found = False
                for p in panels:
                    s = json.dumps(p)
                    if WPP_VACCINE_PANEL in s or "Hepative B" in s:
                        params = (
                            (p.get("embeddableConfig") or {})
                            .get("savedVis", {})
                            .get("params", {})
                        )
                        print(
                            "  legend flags:",
                            {
                                "show_legend_value": params.get("show_legend_value"),
                                "legend_value": params.get("legend_value"),
                                "hide_legend_value": params.get("hide_legend_value"),
                            },
                        )
                        found = True
                if not found:
                    print("  WARN: painel vacinas não encontrado")
                    ok = False
            if plat == "youtube":
                panels = json.loads(d["attributes"].get("panelsJSON") or "[]")
                if not any(p.get("panelIndex") == "nm-panel-yt-term-frequency" for p in panels):
                    print("  WARN: painel frequência YouTube ausente")
                    ok = False
        except Exception as e:
            print(f"FAIL {plat}: {e}")
            ok = False
    count = k.es("GET", f"{INDEX_YT}/_count", {"query": {"match_all": {}}}).get("count")
    print(f"Índice {INDEX_YT} count={count}")
    if count != 19:
        ok = False
    # originais intactos
    for label, did in DASH_SRC.items():
        d = k.get_so("dashboard", did, space_path=PUBLIC_PATH)
        title = d["attributes"].get("title") or ""
        if title.startswith("[NM]"):
            print(f"FAIL original alterado: {label} {title}")
            ok = False
        else:
            print(f"OK original {label}: {title!r}")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    env = load_env(ENV_PATH)
    user, password = env.get("user"), env.get("senha")
    if not user or not password:
        print("Credenciais ausentes em .env", file=sys.stderr)
        return 1
    k = Kibana(auth_header(user, password))
    cmd = argv[1] if len(argv) > 1 else "inventory"
    if cmd == "inventory":
        return cmd_inventory(k)
    if cmd == "apply":
        return cmd_apply(k)
    if cmd == "verify":
        return cmd_verify(k)
    print("Uso: kibana_nm_space_ops.py [inventory|apply|verify]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
