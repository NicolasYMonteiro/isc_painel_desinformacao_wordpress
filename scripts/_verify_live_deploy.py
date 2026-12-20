#!/usr/bin/env python3
"""Smoke check pós-deploy InfinityFree."""
from __future__ import annotations

import re
import ssl
import urllib.request

CTX = ssl.create_default_context()
HEADERS = {
    "User-Agent": "Mozilla/5.0 DSN-deploy-check",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
}
URLS = [
    "https://isc-painel-dsn.infinityfreeapp.com/",
    "https://isc-painel-dsn.infinityfreeapp.com/?nocache=1",
    "https://isc-painel-dsn.infinityfreeapp.com/por-plataforma/",
]


def fetch(url: str) -> tuple[str, str, int]:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, context=CTX, timeout=90) as resp:
        body = resp.read().decode("utf-8", "replace")
        return resp.geturl(), body, int(resp.status)


def check_assets() -> bool:
    ok = True
    checks = [
        (
            "https://isc-painel-dsn.infinityfreeapp.com/wp-content/plugins/dsn-dashboard/assets/css/vac-desinfo-maps.css?ver=0.5.2",
            ("padding-left: 5%", "charts-legend"),
        ),
        (
            "https://isc-painel-dsn.infinityfreeapp.com/wp-content/plugins/dsn-dashboard/assets/js/dsn-vac-desinfo-maps.js?ver=0.5.2",
            ("buildAggregateCharts", "display: false"),
        ),
        (
            "https://isc-painel-dsn.infinityfreeapp.com/wp-content/plugins/dsn-dashboard/data/vac-desinfo.json",
            ('"aggregates"', '"topics"'),
        ),
        (
            "https://isc-painel-dsn.infinityfreeapp.com/wp-content/plugins/dsn-dashboard/dsn-dashboard.php",
            ("0.5.2",),
        ),
    ]
    for url, needles in checks:
        try:
            _final, body, status = fetch(url)
        except Exception as exc:  # noqa: BLE001
            print(f"ASSET FAIL {url}: {exc}")
            ok = False
            continue
        print(f"ASSET {url.split('/')[-1][:48]} status={status} bytes={len(body)}")
        for needle in needles:
            hit = needle in body
            print(f"  contains {needle!r}: {hit}")
            if not hit:
                ok = False
    return ok


def main() -> int:
    ok = True
    for url in URLS:
        try:
            final, body, status = fetch(url)
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {url}: {exc}")
            ok = False
            continue
        print(f"URL {url}")
        print(f" FINAL {final} status={status}")
        m = re.search(r"dsn-build[:\"=\s]+([0-9.]+)", body)
        build = m.group(1) if m else "NOT_FOUND"
        print(f" build {build}")
        if build != "0.5.2":
            ok = False
        for asset in (
            "vac-desinfo-maps.css",
            "vac-desinfo-maps.js",
            "vac-desinfo.json",
            "chart.js",
            "chart.umd",
        ):
            print(f"  {asset}={'YES' if asset in body else 'no'}")
        vers = re.findall(r"vac-desinfo-maps\.(?:css|js)\?ver=([0-9.]+)", body)
        print(f" asset_ver {vers[:4]}")
        print(f" charts-block={'YES' if 'dsn-vacmap__charts-block' in body else 'no'}")
        print("---")
    print("=== static assets ===")
    if not check_assets():
        ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
