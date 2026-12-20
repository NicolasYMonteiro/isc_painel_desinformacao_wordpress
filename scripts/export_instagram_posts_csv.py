#!/usr/bin/env python3
"""Exporta a base completa do índice instagram_posts (painel Instagram ISC) para CSV."""

from __future__ import annotations

import base64
import csv
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
OUT_PATH = ROOT / "data" / "exports" / "instagram_posts_isc.csv"
KIBANA = "https://isc.metodosdigitais.org"
INDEX = "instagram_posts"
TIME_FIELD = "date"
# Recorte solicitado: 30/08/2011 ate 03/06/2026 (fim do dia em America/Sao_Paulo ~ UTC-3)
TIME_FROM = "2011-08-30T00:00:00.000Z"
TIME_TO = "2026-06-03T23:59:59.999Z"
PAGE_SIZE = 1000


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def basic_auth(user: str, password: str) -> str:
    raw = f"{user}:{password}".encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("ascii")


def kibana_es(method: str, es_path: str, body: dict | None, auth: str) -> dict:
    q = urllib.parse.urlencode({"path": es_path, "method": method})
    url = f"{KIBANA}/api/console/proxy?{q}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": auth,
            "kbn-xsrf": "true",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {e.code} em {es_path}: {detail[:800]}") from e


def flatten(obj: dict, prefix: str = "") -> dict[str, object]:
    flat: dict[str, object] = {}
    for k, v in obj.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            flat.update(flatten(v, key))
        elif isinstance(v, list):
            flat[key] = json.dumps(v, ensure_ascii=False)
        else:
            flat[key] = v
    return flat


def fmt_bound(agg: dict) -> str:
    if not agg:
        return "?"
    if agg.get("value_as_string") is not None:
        return str(agg["value_as_string"])
    if agg.get("value") is not None:
        return str(agg["value"])
    return "?"


def main() -> int:
    env = load_env(ENV_PATH)
    user = env.get("user")
    password = env.get("senha")
    if not user or not password:
        print("Credenciais user/senha ausentes em .env", file=sys.stderr)
        return 1

    auth = basic_auth(user, password)
    range_filter = {
        "range": {
            "taken_at_iso": {
                "gte": TIME_FROM,
                "lte": TIME_TO,
                "format": "strict_date_optional_time",
            }
        }
    }
    query = {
        "size": PAGE_SIZE,
        "query": {"bool": {"filter": [range_filter]}},
        "sort": [{"taken_at_iso": "asc"}, {"_doc": "asc"}],
    }

    count = kibana_es(
        "POST", f"{INDEX}/_count", {"query": query["query"]}, auth
    ).get("count", 0)
    print(f"Documentos no recorte: {count}")
    print(f"Recorte pedido: {TIME_FROM} -> {TIME_TO}")

    bounds = kibana_es(
        "POST",
        f"{INDEX}/_search",
        {
            "size": 0,
            "query": query["query"],
            "aggs": {
                "min_taken_at": {"min": {"field": "taken_at_iso"}},
                "max_taken_at": {"max": {"field": "taken_at_iso"}},
            },
        },
        auth,
    ).get("aggregations", {})
    print(
        "Intervalo efetivo (taken_at_iso): "
        f"{fmt_bound(bounds.get('min_taken_at', {}))} -> {fmt_bound(bounds.get('max_taken_at', {}))}"
    )

    mapping = kibana_es("GET", f"{INDEX}/_mapping", None, auth)
    props = mapping.get(INDEX, {}).get("mappings", {}).get("properties", {})
    print(f"Campos no mapping: {len(props)}")

    rows: list[dict[str, object]] = []
    search_after = None
    while True:
        body = dict(query)
        if search_after is not None:
            body["search_after"] = search_after
        resp = kibana_es("POST", f"{INDEX}/_search", body, auth)
        hits = resp.get("hits", {}).get("hits", [])
        if not hits:
            break
        for hit in hits:
            row = {"_id": hit.get("_id"), "_index": hit.get("_index")}
            src = hit.get("_source") or {}
            row.update(flatten(src))
            rows.append(row)
        search_after = hits[-1].get("sort")
        print(f"Coletados: {len(rows)} / {count}")
        if len(hits) < PAGE_SIZE:
            break

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fieldnames: list[str] = []
    seen = set()
    for row in rows:
        for k in row:
            if k not in seen:
                seen.add(k)
                fieldnames.append(k)

    with OUT_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV escrito: {OUT_PATH} ({len(rows)} linhas, {len(fieldnames)} colunas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
