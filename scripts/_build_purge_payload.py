#!/usr/bin/env python3
"""Build sandbox payload: verify plugin files + purge W3TC page cache."""
from __future__ import annotations

import base64
import io
import tarfile
from pathlib import Path

OUT = Path(__file__).with_name("_purge_payload.b64")

SCRIPT = r'''#!/usr/bin/env python3
import ftplib
import io
import os
import sys

USER = os.environ["FTP_USER"]
PW = os.environ["FTP_PASS"]
PLUGIN = "/htdocs/wp-content/plugins/dsn-dashboard"
CACHE_ROOT = "/htdocs/wp-content/cache"


def connect():
    ftp = ftplib.FTP()
    ftp.connect("ftpupload.net", 21, timeout=120)
    ftp.login(USER, PW)
    ftp.set_pasv(True)
    return ftp


def get(ftp, path):
    bio = io.BytesIO()
    ftp.retrbinary(f"RETR {path}", bio.write)
    return bio.getvalue().decode("utf-8", "replace")


def clear_dir(ftp, path):
    files = dirs = 0
    try:
        ftp.cwd(path)
        entries = [n for n in ftp.nlst() if n not in (".", "..")]
    except ftplib.error_perm:
        return 0, 0
    for name in entries:
        full = f"{path.rstrip('/')}/{name}"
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


ftp = connect()
print("pwd", ftp.pwd())

# Explore plugin locations
for cand in [
    "/htdocs/wp-content/plugins",
    "/htdocs",
]:
    try:
        ftp.cwd(cand)
        names = ftp.nlst()
        print("LIST", cand, [n for n in names if "dsn" in n.lower() or n in ("plugins", "cache", "wp-content")][:30])
    except Exception as e:
        print("LIST fail", cand, e)

plugin = get(ftp, f"{PLUGIN}/dsn-dashboard.php")
print("REMOTE_VERSION_LINE", [ln.strip() for ln in plugin.splitlines() if "Version" in ln or "DSN_DASH_VERSION" in ln][:5])
print("HAS_051", "0.5.1" in plugin)

shortcode = get(ftp, f"{PLUGIN}/includes/class-dsn-shortcode.php")
print("HAS_TG", "nm-dash-telegram-vacinas-volume" in shortcode)

intro = get(ftp, f"{PLUGIN}/templates/partials/panel-intro.php")
print("HAS_CINCO", "cinco vis" in intro.lower())

# List cache tree tops
for cache in [
    "/htdocs/wp-content/cache",
    "/htdocs/wp-content/cache/page_enhanced",
    "/htdocs/wp-content/cache/object",
    "/htdocs/wp-content/cache/db",
]:
    try:
        ftp.cwd(cache)
        entries = [n for n in ftp.nlst() if n not in (".", "..")]
        print("CACHE", cache, "n=", len(entries), "sample=", entries[:8])
    except ftplib.error_perm as e:
        print("CACHE miss", cache, e)

# Purge common cache dirs
for cache in [
    "/htdocs/wp-content/cache/page_enhanced",
    "/htdocs/wp-content/cache/object",
    "/htdocs/wp-content/cache/db",
    "/htdocs/wp-content/cache/minify",
]:
    f, d = clear_dir(ftp, cache)
    print(f"PURGED {cache} files={f} dirs={d}")

ftp.quit()
print("DONE")
'''


def main() -> None:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        data = SCRIPT.encode()
        info = tarfile.TarInfo(name="purge_verify.py")
        info.size = len(data)
        info.mode = 0o755
        tar.addfile(info, io.BytesIO(data))
    raw = buf.getvalue()
    OUT.write_text(base64.b64encode(raw).decode("ascii"), encoding="ascii")
    print(f"wrote {OUT} raw={len(raw)}")


if __name__ == "__main__":
    main()
