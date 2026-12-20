#!/usr/bin/env python3
import base64
import io
import tarfile
from pathlib import Path

OUT = Path(__file__).with_name("_fetch_payload.b64")
SCRIPT = r'''#!/usr/bin/env python3
import re
import urllib.request

urls = [
    "https://isc-painel-dsn.infinityfreeapp.com/",
    "https://isc-painel-dsn.infinityfreeapp.com/?nocache=1",
]
for url in urls:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode("utf-8", "replace")
        headers = dict(r.headers)
    print("URL", url)
    print("LEN", len(body))
    print("CT", headers.get("Content-Type"))
    print("CC", headers.get("Cache-Control"))
    print("X-Cache", headers.get("X-Cache") or headers.get("cf-cache-status") or headers.get("X-W3TC") )
    print("VER", re.search(r"ver=([\d.]+)", body).group(1) if re.search(r"ver=([\d.]+)", body) else None)
    print("BUILD", re.search(r"dsn-build:([^\s<\"]+)", body).group(1) if re.search(r"dsn-build:([^\s<\"]+)", body) else None)
    print("V5", "Visão 1 de 5" in body)
    print("V4", "Visão 1 de 4" in body)
    print("CINCO", "cinco vis" in body.lower())
    print("QUATRO", "quatro vis" in body.lower())
    print("TG_DASH", "nm-dash-telegram-vacinas-volume" in body)
    print("AES", "slowAES" in body or "/aes.js" in body)
    print("---")
'''


def main() -> None:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        data = SCRIPT.encode()
        info = tarfile.TarInfo(name="fetch_prod.py")
        info.size = len(data)
        info.mode = 0o755
        tar.addfile(info, io.BytesIO(data))
    OUT.write_text(base64.b64encode(buf.getvalue()).decode("ascii"), encoding="ascii")
    print("ok", OUT.stat().st_size)


if __name__ == "__main__":
    main()
