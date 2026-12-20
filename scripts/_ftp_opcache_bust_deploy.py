#!/usr/bin/env python3
"""Força revalidação OPcache no InfinityFree e republica o plugin."""
from __future__ import annotations

import ftplib
import time
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
REMOTE = "/htdocs/wp-content/plugins/dsn-dashboard"
HOST = "ftpupload.net"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def ensure_dir(ftp: ftplib.FTP, path: str) -> None:
    parts = [p for p in path.strip("/").split("/") if p]
    cur = ""
    for part in parts:
        cur += "/" + part
        try:
            ftp.cwd(cur)
        except ftplib.error_perm:
            try:
                ftp.mkd(cur)
            except ftplib.error_perm:
                pass
            ftp.cwd(cur)


def upload_tree(ftp: ftplib.FTP, local: Path, remote: str) -> tuple[int, int]:
    files = 0
    bytes_ = 0
    ensure_dir(ftp, remote)
    for path in sorted(local.rglob("*")):
        rel = path.relative_to(local).as_posix()
        if path.is_dir():
            ensure_dir(ftp, f"{remote}/{rel}")
            continue
        if path.name.startswith("."):
            continue
        remote_file = f"{remote}/{rel}"
        ensure_dir(ftp, remote_file.rsplit("/", 1)[0])
        with path.open("rb") as fh:
            ftp.storbinary(f"STOR {remote_file}", fh)
        files += 1
        bytes_ += path.stat().st_size
    return files, bytes_


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP(HOST, timeout=240)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)

    # .user.ini: timestamps + revalidate agressivo (InfinityFree LiteSpeed/PHP)
    user_ini = (
        "; dsn deploy opcache bust 2026-11-29\n"
        "opcache.validate_timestamps=1\n"
        "opcache.revalidate_freq=0\n"
        "opcache.revalidate_path=1\n"
    ).encode("utf-8")
    ftp.storbinary("STOR /htdocs/.user.ini", BytesIO(user_ini))
    print("wrote /htdocs/.user.ini")

    # Touch marker inside plugin
    marker = f"opcache bust {time.time()}\n".encode("utf-8")
    ftp.storbinary(f"STOR {REMOTE}/_opcache_bust.txt", BytesIO(marker))

    print("uploading plugin tree…")
    n, b = upload_tree(ftp, LOCAL, REMOTE)
    print(f"uploaded files={n} bytes={b}")

    # Verify version on disk
    buf = BytesIO()
    ftp.retrbinary(f"RETR {REMOTE}/dsn-dashboard.php", buf.write)
    text = buf.getvalue().decode("utf-8", "replace")
    print("remote version 0.5.3:", "0.5.3" in text)
    print("remote opcache-bust comment:", "opcache-bust" in text)

    # Clear page cache again
    cache = "/htdocs/wp-content/cache/page_enhanced"
    try:
        ftp.cwd(cache)
        for name in list(ftp.nlst()):
            if name in (".", ".."):
                continue
            full = f"{cache}/{name}"
            # only delete files at top; recursive purge already empty usually
            try:
                ftp.delete(full)
                print("deleted cache file", name)
            except ftplib.error_perm:
                pass
    except ftplib.error_perm as exc:
        print("cache skip", exc)

    ftp.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
