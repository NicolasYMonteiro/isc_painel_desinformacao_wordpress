#!/usr/bin/env python3
"""Lista plugins e pastas de cache no InfinityFree (sem imprimir senha)."""
from __future__ import annotations

import ftplib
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


def nlst(ftp: ftplib.FTP, path: str) -> list[str]:
    try:
        ftp.cwd(path)
        return sorted(ftp.nlst())
    except ftplib.error_perm as exc:
        print(path, "ERR", exc)
        return []


def main() -> None:
    env = load_env(ROOT / ".env")
    user = env.get("FTP_USER")
    pw = env.get("FTP_PASS")
    ftp = ftplib.FTP("ftpupload.net", timeout=120)
    ftp.login(user, pw)
    ftp.set_pasv(True)
    print("plugins:", nlst(ftp, "/htdocs/wp-content/plugins"))
    print("cache dirs:", nlst(ftp, "/htdocs/wp-content/cache") if True else [])
    # w3tc common paths
    for p in (
        "/htdocs/wp-content/cache",
        "/htdocs/wp-content/w3tc-config",
        "/htdocs/wp-content/uploads",
    ):
        names = nlst(ftp, p)
        print(p, names[:40], ("…" if len(names) > 40 else ""))
    ftp.quit()


if __name__ == "__main__":
    main()
