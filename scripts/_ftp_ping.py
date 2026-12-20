#!/usr/bin/env python3
"""Quick FTP connectivity probe for InfinityFree."""
from __future__ import annotations

import socket
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def tcp_probe(host: str, port: int, timeout: float = 10.0) -> None:
    t0 = time.time()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            print(f"TCP OK {host}:{port} in {time.time()-t0:.1f}s")
    except Exception as exc:  # noqa: BLE001
        print(f"TCP FAIL {host}:{port} in {time.time()-t0:.1f}s: {exc}")


def main() -> int:
    env = load_env()
    user = env.get("FTP_USER", "")
    pw = env.get("FTP_PASS") or env.get("FTP_PASSWORD") or ""
    print(f"user={user!r} pass_len={len(pw)}")

    hosts = [
        ("ftpupload.net", 21),
        ("ftpupload.net", 2121),
        ("ftp.infinityfree.com", 21),
    ]
    for host, port in hosts:
        tcp_probe(host, port, timeout=12)

    import ftplib

    for host, port in hosts:
        print(f"FTP try {host}:{port} ...")
        try:
            ftp = ftplib.FTP()
            ftp.connect(host, port, timeout=45)
            ftp.login(user, pw)
            print(f"LOGIN OK {host}:{port} pwd={ftp.pwd()}")
            print("NLST", ftp.nlst()[:20])
            ftp.quit()
            return 0
        except Exception as exc:  # noqa: BLE001
            print(f"FTP FAIL {host}:{port}: {exc}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
