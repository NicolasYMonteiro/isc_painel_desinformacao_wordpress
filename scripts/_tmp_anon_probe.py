"""READ-ONLY: probe anonymous1 auth provider on ISC vs telegram hosts."""
from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "exports" / "_tmp_telegram_research"
CTX = ssl.create_default_context()


def probe(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "dsn-research/1.0", "Accept": "text/html,application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=45) as resp:
            body = resp.read()
            return {
                "status": resp.status,
                "final_url": resp.geturl(),
                "len": len(body),
                "has_login": b"login" in body[:5000].lower() or b"/login" in body[:8000],
                "snippet": body[:200].decode("utf-8", errors="replace"),
            }
    except urllib.error.HTTPError as e:
        body = e.read()
        return {
            "status": e.code,
            "final_url": None,
            "len": len(body),
            "preview": body[:250].decode("utf-8", errors="replace"),
            "location": e.headers.get("Location"),
        }
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)}


def main() -> None:
    urls = {
        "isc_anon1_home": "https://isc.metodosdigitais.org/s/public/app/home?auth_provider_hint=anonymous1",
        "isc_anon1_dashboards": "https://isc.metodosdigitais.org/s/public/app/dashboards?auth_provider_hint=anonymous1",
        "tg_anon1_default": "https://telegram.metodosdigitais.org/app/dashboards?auth_provider_hint=anonymous1",
        "tg_anon1_public": "https://telegram.metodosdigitais.org/s/public/app/dashboards?auth_provider_hint=anonymous1",
        "tg_anon1_a419": (
            "https://telegram.metodosdigitais.org/app/dashboards"
            "?auth_provider_hint=anonymous1#/view/a4194760-dde7-11f1-a10e-e3664a919b6a&embed=true"
        ),
        "tg_anon1_a419_embed_path": (
            "https://telegram.metodosdigitais.org/app/dashboards"
            "?auth_provider_hint=anonymous1&embed=true#/view/a4194760-dde7-11f1-a10e-e3664a919b6a"
        ),
    }
    result = {k: probe(v) for k, v in urls.items()}
    (OUT / "anon1_probe.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
