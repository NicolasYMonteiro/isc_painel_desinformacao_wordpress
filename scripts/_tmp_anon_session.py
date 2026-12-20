"""READ-ONLY: see if anonymous1 yields usable API session on telegram/ISC."""
from __future__ import annotations

import http.cookiejar
import json
import ssl
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "exports" / "_tmp_telegram_research"
CTX = ssl.create_default_context()


def session_probe(base: str, path_with_hint: str, api_path: str) -> dict:
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPSHandler(context=CTX),
    )
    # 1) load SPA with anonymous hint
    req = urllib.request.Request(
        base + path_with_hint,
        headers={"User-Agent": "dsn-research/1.0"},
    )
    with opener.open(req, timeout=45) as resp:
        html = resp.read()
        spa = {"status": resp.status, "final": resp.geturl(), "len": len(html), "cookies": len(jar)}

    # 2) try API with cookies
    req2 = urllib.request.Request(
        base + api_path,
        headers={
            "User-Agent": "dsn-research/1.0",
            "kbn-xsrf": "true",
            "Accept": "application/json",
        },
    )
    try:
        with opener.open(req2, timeout=45) as resp2:
            body = resp2.read().decode("utf-8", errors="replace")
            api = {"status": resp2.status, "final": resp2.geturl(), "len": len(body), "preview": body[:250]}
    except Exception as e:  # noqa: BLE001
        if hasattr(e, "code"):
            body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else ""
            api = {"status": e.code, "preview": body[:250], "cookies": len(jar)}
        else:
            api = {"error": repr(e)}

    # cookie names only
    cookie_names = sorted({c.name for c in jar})
    return {"spa": spa, "api": api, "cookie_names": cookie_names}


def main() -> None:
    result = {
        "tg": session_probe(
            "https://telegram.metodosdigitais.org",
            "/app/dashboards?auth_provider_hint=anonymous1",
            "/api/saved_objects/dashboard/a4194760-dde7-11f1-a10e-e3664a919b6a",
        ),
        "isc": session_probe(
            "https://isc.metodosdigitais.org",
            "/s/public/app/dashboards?auth_provider_hint=anonymous1",
            "/s/public/api/saved_objects/_find?type=dashboard&per_page=3",
        ),
    }
    (OUT / "anon_session_probe.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
