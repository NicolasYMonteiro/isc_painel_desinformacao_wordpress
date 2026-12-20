"""Print actionable subset of nm_telegram_specs.json."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "exports" / "_tmp_telegram_research"
rep = json.loads((OUT / "nm_telegram_specs.json").read_text(encoding="utf-8"))


def epoch_to_iso(v):
    if v is None:
        return None
    try:
        n = float(v)
        if n > 1e12:  # ms
            n /= 1000
        return datetime.fromtimestamp(n, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    except Exception:
        return v


print("=== TAXONOMY ===")
for t in rep.get("vaccine_taxonomy_kql") or []:
    print(f"- {t['label']}: [{t['language']}] {t['query']}")

print("\n=== VIDEOS LENS ===")
vl = rep["a419_videos"]["lens"]
print("title", vl.get("title"), "viz", vl.get("visualizationType"), "preferred", vl.get("preferredSeriesType"))
print("query", json.dumps(vl.get("query"), ensure_ascii=False)[:200])
print("filters count", len(vl.get("filters") or []))
for f in vl.get("filters") or []:
    print(" filter", json.dumps(f, ensure_ascii=False)[:300])
print("columns:")
for c in vl.get("columns") or []:
    print(" ", c)
print("vis_layers", json.dumps(vl.get("vis_layers"), ensure_ascii=False)[:800])

print("\n=== VOLUME LENS ===")
vo = rep["a419_volume"]["lens"]
print("title", vo.get("title"), "viz", vo.get("visualizationType"), "preferred", vo.get("preferredSeriesType"))
print("query", json.dumps(vo.get("query"), ensure_ascii=False)[:200])
print("filters count", len(vo.get("filters") or []))
for f in vo.get("filters") or []:
    meta = f.get("meta") or {}
    print(" filter", meta.get("type"), meta.get("key"), json.dumps(f.get("query"), ensure_ascii=False)[:200])
print("columns:")
for c in vo.get("columns") or []:
    print(" ", c)
print("vis_layers", json.dumps(vo.get("vis_layers"), ensure_ascii=False)[:800])

print("\n=== ES RANGES ===")
for k, v in (rep.get("es_date_range_parsed") or {}).items():
    print(k, "total", v.get("total"), "min", epoch_to_iso(v.get("min")), "max", epoch_to_iso(v.get("max")))

print("\n=== ANON ===")
for name, info in (rep.get("anonymous_embed") or {}).items():
    api = info.get("api_after_spa") or {}
    print(name, "api_ok", api.get("ok"), "status", api.get("status"), "url", info.get("url")[:120])

print("\n=== VAC BAR CANDIDATES ===")
for c in rep["telegram_isc"].get("vac_bar_candidates") or []:
    print(c)

print("\n=== DASH TIMES ===")
print("a419", rep.get("a419_time"))
print("isc", rep["telegram_isc"].get("time"))
