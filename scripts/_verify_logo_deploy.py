#!/usr/bin/env python3
"""Smoke check: versão 0.5.5, hero novo, redirect ?i=1."""
from __future__ import annotations

import ftplib
import re
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP("ftpupload.net", timeout=120)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)
    for rel in [
        "dsn-dashboard.php",
        "assets/img/landing/hero-syringe.png",
        "includes/class-dsn-landing.php",
    ]:
        sz = ftp.size(f"/htdocs/wp-content/plugins/dsn-dashboard/{rel}")
        print(f"ftp {rel} size={sz}")
    buf = bytearray()
    ftp.retrbinary(
        "RETR /htdocs/wp-content/plugins/dsn-dashboard/dsn-dashboard.php",
        buf.extend,
    )
    text = buf.decode("utf-8", "replace")
    print("ftp has 0.5.5:", "0.5.5" in text)
    print("ftp has canonical_strip:", "canonical_strip_junk_query" in open(
        ROOT / "wp-content/plugins/dsn-dashboard/includes/class-dsn-landing.php",
        encoding="utf-8",
    ).read())
    landing_buf = bytearray()
    ftp.retrbinary(
        "RETR /htdocs/wp-content/plugins/dsn-dashboard/includes/class-dsn-landing.php",
        landing_buf.extend,
    )
    print("ftp landing has strip:", "canonical_strip_junk_query" in landing_buf.decode("utf-8", "replace"))
    ftp.quit()

    ctx = ssl.create_default_context()
    headers = {
        "User-Agent": "Mozilla/5.0 DSN-check",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    }
    ok = True
    for u in [
        "https://isc-painel-dsn.infinityfreeapp.com/?i=1",
        "https://isc-painel-dsn.infinityfreeapp.com/",
    ]:
        req = urllib.request.Request(u, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=90) as resp:
            body = resp.read().decode("utf-8", "replace")
            final = resp.geturl()
            vers = re.findall(r"ver=([0-9.]+)", body)
            heroes = re.findall(r"hero-syringe[^\"']*", body)
            print(f"URL {u}")
            print(f" FINAL {final} status={resp.status}")
            print(f" vers={vers[:6]} hero={heroes[:2]} has055={'0.5.5' in body}")
            if "0.5.5" not in body:
                ok = False
            if u.endswith("?i=1") and ("?i=1" in final or "&i=1" in final):
                print(" WARN: ?i=1 ainda na URL final (redirect pode estar em cache PHP)")
                ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
