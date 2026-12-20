#!/usr/bin/env python3
"""Quick check of production landing markers."""
from __future__ import annotations

import re
import urllib.request

URL = "https://isc-painel-dsn.infinityfreeapp.com/"


def main() -> None:
    req = urllib.request.Request(URL, headers={"Cache-Control": "no-cache", "Pragma": "no-cache"})
    with urllib.request.urlopen(req, timeout=45) as r:
        body = r.read().decode("utf-8", "replace")
        status = r.status
    ver = re.search(r"ver=([\d.]+)", body)
    build = re.search(r"dsn-build:([^\s<]+)", body)
    print("status", status)
    print("ver", ver.group(1) if ver else "n/a")
    print("build", build.group(1) if build else "n/a")
    print("v5", "Visão 1 de 5" in body)
    print("v4", "Visão 1 de 4" in body)
    print("telegram", "telegram" in body.lower())
    print("cinco", "cinco vis" in body.lower())
    print("quatro", "quatro vis" in body.lower())


if __name__ == "__main__":
    main()
