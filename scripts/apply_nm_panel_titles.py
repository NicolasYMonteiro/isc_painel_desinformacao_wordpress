#!/usr/bin/env python3
"""Aplica títulos enriquecidos (o quê / onde / quando / quem) nos dashs do carrossel.

Atualiza spaces nm---space-de-testes e public no ISC (YT/IG/WA) e o dash Telegram
no host dedicado. Backup NDJSON antes de cada escrita.
"""

from __future__ import annotations

import base64
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from nm_panel_titles import TITLE, apply_title_to_panel, resolve_title

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
BACKUP_DIR = ROOT / "data" / "exports" / "backups"
MAP_PATH = ROOT / "data" / "exports" / "nm_to_public_dashboard_map.json"
OUT_REPORT = ROOT / "data" / "exports" / "nm_panel_titles_apply.json"

ISC = "https://isc.metodosdigitais.org"
TG = "https://telegram.metodosdigitais.org"

NM_PATH = "/s/nm---space-de-testes"
PUBLIC_PATH = "/s/public"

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
TG_DASH = "nm-dash-telegram-vacinas-volume"


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def auth_header(user: str, password: str) -> str:
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


class Kbn:
    def __init__(self, base: str, auth: str, space_path: str = ""):
        self.base = base.rstrip("/")
        self.auth = auth
        self.space_path = space_path

    def req(self, method: str, path: str, body: dict | None = None):
        url = f"{self.base}{self.space_path}{path}"
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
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
        with urllib.request.urlopen(request, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    def get_dash(self, did: str) -> dict:
        return self.req("GET", f"/api/saved_objects/dashboard/{did}")

    def put_dash(self, did: str, attributes: dict, references: list) -> dict:
        return self.req(
            "PUT",
            f"/api/saved_objects/dashboard/{did}",
            {"attributes": attributes, "references": references},
        )


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def backup_dash(label: str, space: str, dash: dict) -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    path = BACKUP_DIR / f"titles_{space}_{label}_{stamp()}.ndjson"
    path.write_text(json.dumps(dash, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def title_from_panel_index(platform: str, pid: str) -> str | None:
    """Resolve by panelIndex first (stable after bad title rewrites)."""
    pid_l = pid.lower()
    if platform == "instagram":
        checks = (
            ("classificacao", "classificacao"),
            ("mencoes-ano", "mencoes_ano"),
            ("mencoes_ano", "mencoes_ano"),
            ("mencoes", "mencoes"),
            ("xlsx-disclaimer", "disclaimer"),
            ("disclaimer", "disclaimer"),
            ("vacinas-citadas", "vacinas"),
            ("vacinas_citadas", "vacinas"),
        )
        for needle, key in checks:
            if needle in pid_l:
                return TITLE["instagram"][key]
        if "volume" in pid_l or "1fbb3c86" in pid_l:
            return TITLE["instagram"]["volume"]
    if platform == "telegram":
        for key in ("vacinas", "volume", "videos"):
            if key in pid_l or f"tg-{key}" in pid_l:
                return TITLE["telegram"][key]
    if platform == "youtube":
        checks = (
            ("term-frequency", "freq"),
            ("frequ", "freq"),
            ("02d164f0", "vacinas"),
            ("aa3a610b", "volume"),
            ("65696d03", "links_plat"),
            ("477d7ac3", "links_desc"),
        )
        for needle, key in checks:
            if needle in pid_l:
                return TITLE["youtube"][key]
    if platform == "whatsapp":
        if "volume" in pid_l or "nm-wa-volume" in pid_l:
            return TITLE["whatsapp"]["volume"]
        if "vacina" in pid_l or "acd9b4e1" in pid_l:
            return TITLE["whatsapp"]["vacinas"]
    return None


def enrich_panels(platform: str, panels: list[dict]) -> list[dict]:
    out = []
    for panel in panels:
        p = json.loads(json.dumps(panel))
        current = (p.get("title") or "").strip()
        attrs = (p.get("embeddableConfig") or {}).get("attributes") or {}
        if not current:
            current = (attrs.get("title") or "").strip()
        pid = str(p.get("panelIndex") or "")
        new_title = title_from_panel_index(platform, pid)
        if new_title is None:
            new_title = resolve_title(platform, current, pid)
        if new_title:
            apply_title_to_panel(p, new_title)
        out.append(p)
    return out


def update_dashboard(k: Kbn, platform: str, did: str, space_label: str) -> dict:
    dash = k.get_dash(did)
    backup = backup_dash(platform, space_label, dash)
    panels = json.loads(dash["attributes"]["panelsJSON"])
    new_panels = enrich_panels(platform, panels)
    attrs = dict(dash["attributes"])
    attrs["panelsJSON"] = json.dumps(new_panels, ensure_ascii=False)
    k.put_dash(did, attrs, dash.get("references") or [])
    titles = [p.get("title") for p in new_panels]
    print(f"[{space_label}] {platform}: {len(titles)} painéis")
    for t in titles:
        print(f"  - {t}")
    return {
        "id": did,
        "backup": str(backup),
        "titles": titles,
    }


def also_update_ig_visualizations(k_nm: Kbn, k_pub: Kbn, id_map: dict) -> dict:
    """Update saved visualization titles for IG xlsx panels (by-ref)."""
    viz_map = (id_map.get("object_id_map_by_type") or {}).get("visualization") or {}
    nm_ids = {
        "nm-viz-ig-vac-classificacao": TITLE["instagram"]["classificacao"],
        "nm-viz-ig-vac-mencoes": TITLE["instagram"]["mencoes"],
        "nm-viz-ig-vac-mencoes-ano": TITLE["instagram"]["mencoes_ano"],
        "nm-viz-ig-vac-xlsx-disclaimer": TITLE["instagram"]["disclaimer"],
    }
    report = {}
    for nm_id, title in nm_ids.items():
        for space_label, client, vid in (
            ("nm", k_nm, nm_id),
            ("public", k_pub, viz_map.get(nm_id, nm_id)),
        ):
            try:
                so = client.req("GET", f"/api/saved_objects/visualization/{vid}")
            except Exception as exc:  # noqa: BLE001
                report[f"{space_label}:{nm_id}"] = f"skip {exc}"
                continue
            attrs = dict(so["attributes"])
            attrs["title"] = title
            if not (attrs.get("description") or "").strip():
                attrs["description"] = title.split(" — ", 1)[-1]
            client.req(
                "PUT",
                f"/api/saved_objects/visualization/{vid}",
                {"attributes": attrs, "references": so.get("references") or []},
            )
            report[f"{space_label}:{vid}"] = title
            print(f"[{space_label}] viz {vid} -> {title}")
    return report


def main() -> int:
    env = load_env()
    user = env.get("user") or env.get("KIBANA_USER") or env.get("ELASTIC_USER")
    senha = env.get("senha") or env.get("KIBANA_PASSWORD") or env.get("ELASTIC_PASSWORD")
    if not user or not senha:
        print("Credenciais ausentes no .env (user/senha)", file=sys.stderr)
        return 1
    auth = auth_header(user, senha)
    id_map = json.loads(MAP_PATH.read_text(encoding="utf-8"))

    k_nm = Kbn(ISC, auth, NM_PATH)
    k_pub = Kbn(ISC, auth, PUBLIC_PATH)
    k_tg = Kbn(TG, auth, "")

    report: dict = {"isc": {}, "telegram": {}, "visualizations": {}}

    for platform in ("youtube", "instagram", "whatsapp"):
        report["isc"][f"nm:{platform}"] = update_dashboard(
            k_nm, platform, NM_DASH[platform], "nm"
        )
        report["isc"][f"public:{platform}"] = update_dashboard(
            k_pub, platform, PUBLIC_DASH[platform], "public"
        )

    report["visualizations"] = also_update_ig_visualizations(k_nm, k_pub, id_map)

    report["telegram"] = update_dashboard(k_tg, "telegram", TG_DASH, "telegram")

    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Relatório: {OUT_REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
