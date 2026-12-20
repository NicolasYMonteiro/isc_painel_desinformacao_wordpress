#!/usr/bin/env python3
"""Apaga o page cache do W3 Total Cache no InfinityFree."""
from __future__ import annotations

import ftplib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE_ROOT = "/htdocs/wp-content/cache/page_enhanced"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def clear_dir(ftp: ftplib.FTP, path: str) -> tuple[int, int]:
    """Remove arquivos e subdirs recursivamente. Retorna (files, dirs)."""
    files = 0
    dirs = 0
    try:
        ftp.cwd(path)
        entries = ftp.nlst()
    except ftplib.error_perm:
        return 0, 0

    for name in entries:
        if name in (".", ".."):
            continue
        full = f"{path.rstrip('/')}/{name}"
        # Try as directory first by attempting cwd
        is_dir = False
        try:
            ftp.cwd(full)
            ftp.cwd(path)
            is_dir = True
        except ftplib.error_perm:
            is_dir = False

        if is_dir:
            f, d = clear_dir(ftp, full)
            files += f
            dirs += d
            try:
                ftp.rmd(full)
                dirs += 1
            except ftplib.error_perm as exc:
                print("rmd fail", full, exc)
        else:
            try:
                ftp.delete(full)
                files += 1
            except ftplib.error_perm as exc:
                print("delete fail", full, exc)
    return files, dirs


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP("ftpupload.net", timeout=180)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)
    print("purging", CACHE_ROOT)
    # list top-level before
    try:
        ftp.cwd(CACHE_ROOT)
        before = [n for n in ftp.nlst() if n not in (".", "..")]
        print("before entries", len(before), before[:10])
    except ftplib.error_perm as exc:
        print("no cache dir", exc)
        return 0

    files, dirs = clear_dir(ftp, CACHE_ROOT)
    print(f"removed files={files} dirs={dirs}")

    try:
        ftp.cwd(CACHE_ROOT)
        after = [n for n in ftp.nlst() if n not in (".", "..")]
        print("after entries", len(after), after[:10])
    except ftplib.error_perm:
        print("cache root gone")
    ftp.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
