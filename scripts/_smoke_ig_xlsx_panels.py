#!/usr/bin/env python3
"""Smoke: lista painéis IG NM/public após publish das planilhas."""
from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
env: dict[str, str] = {}
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
auth = "Basic " + base64.b64encode(f"{env['user']}:{env['senha']}".encode()).decode()

TARGETS = [
    ("/s/nm---space-de-testes", "54783f04-9d09-4d12-9ae9-4c445877f991"),
    ("/s/public", "7cf8cbd7-ea66-40de-82a3-459ac7f02eb2"),
]


def main() -> int:
    for space, did in TARGETS:
        req = urllib.request.Request(
            f"https://isc.metodosdigitais.org{space}/api/saved_objects/dashboard/{did}",
            headers={
                "Authorization": auth,
                "kbn-xsrf": "true",
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            dash = json.loads(resp.read().decode())
        panels = json.loads(dash["attributes"]["panelsJSON"])
        print(space, len(panels))
        for p in panels:
            print(" -", p.get("title"))
    print(
        "EMBED",
        "https://isc.metodosdigitais.org/s/public/app/dashboards"
        "?auth_provider_hint=anonymous1#/view/7cf8cbd7-ea66-40de-82a3-459ac7f02eb2"
        "?embed=true&show-time-filter=true",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
