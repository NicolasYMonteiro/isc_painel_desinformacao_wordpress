#!/usr/bin/env python3
"""Copia dashboards [NM] do space nm---space-de-testes para /s/public e grava o mapa de IDs."""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
KIBANA = "https://isc.metodosdigitais.org"
NM_SPACE = "nm---space-de-testes"
NM_PATH = f"/s/{NM_SPACE}"
PUBLIC_SPACE = "public"
PUBLIC_PATH = f"/s/{PUBLIC_SPACE}"
OUT = ROOT / "data" / "exports" / "nm_to_public_dashboard_map.json"

NM_DASH = {
    "youtube": "fce8bb7f-7ee5-40ec-ba2c-85da02390e1e",
    "instagram": "54783f04-9d09-4d12-9ae9-4c445877f991",
    "whatsapp": "d512d611-ca25-4b4c-8fa5-bb3d73c8ea24",
}


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


class Kibana:
    def __init__(self, auth: str):
        self.auth = auth

    def req(self, method: str, path: str, body=None, *, space_path: str = "", timeout: int = 300):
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
            raise RuntimeError(f"HTTP {e.code} {method} {url}\n{detail[:2000]}") from e

    def get_so(self, type_: str, id_: str, *, space_path: str) -> dict:
        return self.req("GET", f"/api/saved_objects/{type_}/{id_}", space_path=space_path)

    def find(self, *, space_path: str, types: list[str], search: str = "", per_page: int = 100) -> list[dict]:
        params = [f"per_page={per_page}", "page=1"]
        for t in types:
            params.append(f"type={t}")
        if search:
            params.append(f"search={urllib.parse.quote(search)}")
            params.append("search_fields=title")
        q = "&".join(params)
        resp = self.req("GET", f"/api/saved_objects/_find?{q}", space_path=space_path)
        return list(resp.get("saved_objects", []))

    def update_so(self, type_: str, id_: str, attributes: dict, *, space_path: str, references=None) -> dict:
        body: dict = {"attributes": attributes}
        if references is not None:
            body["references"] = references
        return self.req("PUT", f"/api/saved_objects/{type_}/{id_}", body, space_path=space_path)


def main() -> int:
    env = load_env(ENV_PATH)
    user = env.get("user") or env.get("KIBANA_USER")
    password = env.get("senha") or env.get("KIBANA_PASSWORD")
    if not user or not password:
        raise SystemExit("Credenciais ausentes em .env")
    auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
    k = Kibana(auth)

    # Confirma origem
    for label, did in NM_DASH.items():
        d = k.get_so("dashboard", did, space_path=NM_PATH)
        print(f"[nm] {label}: {did} title={d['attributes'].get('title')!r}")

    objects = [{"type": "dashboard", "id": did} for did in NM_DASH.values()]
    body = {
        "objects": objects,
        "spaces": [PUBLIC_SPACE],
        "includeReferences": True,
        "createNewCopies": True,
        "overwrite": False,
    }
    print(f"\nCopiando {len(objects)} dashboards {NM_SPACE} -> {PUBLIC_SPACE} ...")
    result = k.req(
        "POST",
        "/api/spaces/_copy_saved_objects",
        body,
        space_path=NM_PATH,
        timeout=300,
    )
    space_result = result.get(PUBLIC_SPACE) or result
    print("success=", space_result.get("success"))
    if space_result.get("errors"):
        print("errors=", json.dumps(space_result.get("errors"), ensure_ascii=False)[:2000])
    successes = space_result.get("successResults") or []
    print(f"successResults={len(successes)}")

    id_map: dict[str, str] = {}
    type_map: dict[str, list[tuple[str, str]]] = {}
    for item in successes:
        typ = item.get("type")
        src = item.get("id")
        dst = item.get("destinationId")
        if not typ or not src or not dst:
            continue
        type_map.setdefault(typ, []).append((src, dst))
        if typ == "dashboard":
            id_map[src] = dst

    # Fallback por título se algum dashboard não veio no mapa
    if len(id_map) < len(NM_DASH):
        print("Fallback: mapeando por título no public...")
        public_dashes = k.find(space_path=PUBLIC_PATH, types=["dashboard"], per_page=200)
        by_title = {d["attributes"].get("title"): d["id"] for d in public_dashes}
        for label, src_id in NM_DASH.items():
            if src_id in id_map:
                continue
            src = k.get_so("dashboard", src_id, space_path=NM_PATH)
            title = src["attributes"].get("title")
            for cand in (title, f"{title} (copy)", f"[NM] {title}"):
                if cand in by_title and by_title[cand] != src_id:
                    id_map[src_id] = by_title[cand]
                    break

    if len(id_map) < len(NM_DASH):
        raise RuntimeError(f"Mapa incompleto: {id_map}")

    # Renomeia cópias públicas para título estável (mantém [NM] + sufixo público)
    public_by_label: dict[str, str] = {}
    for label, src_id in NM_DASH.items():
        dst_id = id_map[src_id]
        src = k.get_so("dashboard", src_id, space_path=NM_PATH)
        title = src["attributes"].get("title") or label
        # Evita "(copy)" no título público; marca origem NM
        base = title.replace(" (copy)", "").strip()
        if not base.startswith("[NM]"):
            base = f"[NM] {base}"
        new_title = base if base.endswith("(público)") else f"{base} (público)"
        dst = k.get_so("dashboard", dst_id, space_path=PUBLIC_PATH)
        attrs = dict(dst["attributes"])
        attrs["title"] = new_title
        k.update_so(
            "dashboard",
            dst_id,
            attrs,
            space_path=PUBLIC_PATH,
            references=dst.get("references"),
        )
        public_by_label[label] = dst_id
        print(f"[public] {label}: {dst_id} -> {new_title!r}")

    payload = {
        "source_space": NM_SPACE,
        "dest_space": PUBLIC_SPACE,
        "nm_dashboards": NM_DASH,
        "public_dashboards": public_by_label,
        "dashboard_id_map": id_map,
        "copied_object_types": {t: len(v) for t, v in type_map.items()},
        "object_id_map_by_type": {t: {s: d for s, d in pairs} for t, pairs in type_map.items()},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSalvo em {OUT}")
    print(json.dumps(public_by_label, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
