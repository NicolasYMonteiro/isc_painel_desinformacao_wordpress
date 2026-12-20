#!/usr/bin/env python3
"""Build base64 gzipped tarball for Vercel sandbox FTP deploy."""
from __future__ import annotations

import base64
import io
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
OUT = Path(__file__).with_name("_sandbox_payload.b64")

FILES = [
    "dsn-dashboard.php",
    "includes/class-dsn-shortcode.php",
    "includes/class-dsn-landing.php",
    "templates/partials/panel-intro.php",
    "templates/landing-canvas.php",
]

DEPLOY_SCRIPT = r'''#!/usr/bin/env python3
import ftplib
import io
import os
import sys
import time
from pathlib import Path

USER = os.environ["FTP_USER"]
PW = os.environ["FTP_PASS"]
REMOTE = "/htdocs/wp-content/plugins/dsn-dashboard"
LOCAL = Path("plugin")
FILES = [
    "dsn-dashboard.php",
    "includes/class-dsn-shortcode.php",
    "includes/class-dsn-landing.php",
    "templates/partials/panel-intro.php",
    "templates/landing-canvas.php",
]


def connect():
    last = None
    for i in range(8):
        try:
            ftp = ftplib.FTP()
            ftp.connect("ftpupload.net", 21, timeout=120)
            ftp.login(USER, PW)
            ftp.set_pasv(True)
            print("FTP OK", i + 1)
            return ftp
        except Exception as e:  # noqa: BLE001
            last = e
            print("fail", i + 1, e)
            time.sleep(min(5 * (i + 1), 30))
    raise SystemExit(f"FTP unavailable: {last}")


def ensure(ftp, path):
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


ftp = connect()
for rel in FILES:
    remote = f"{REMOTE}/{rel}"
    ensure(ftp, remote.rsplit("/", 1)[0])
    data = (LOCAL / rel).read_bytes()
    ftp.storbinary(f"STOR {remote}", io.BytesIO(data))
    print("STOR", remote, len(data))

bio = io.BytesIO()
ftp.retrbinary(f"RETR {REMOTE}/dsn-dashboard.php", bio.write)
text = bio.getvalue().decode("utf-8", "replace")
ok = "0.5.1" in text
print("VERSION_OK", ok)

bio = io.BytesIO()
ftp.retrbinary(f"RETR {REMOTE}/includes/class-dsn-shortcode.php", bio.write)
sc = bio.getvalue().decode("utf-8", "replace")
tg = "'platform' => 'telegram'" in sc and "nm-dash-telegram-vacinas-volume" in sc
print("TELEGRAM_OK", tg)

bio = io.BytesIO()
ftp.retrbinary(f"RETR {REMOTE}/templates/partials/panel-intro.php", bio.write)
intro = bio.getvalue().decode("utf-8", "replace")
print("CINCO_OK", "cinco vis" in intro.lower())

ftp.quit()
sys.exit(0 if ok and tg else 1)
'''


def main() -> None:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for rel in FILES:
            p = PLUGIN / rel
            data = p.read_bytes()
            info = tarfile.TarInfo(name=f"plugin/{rel}")
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        data = DEPLOY_SCRIPT.encode()
        info = tarfile.TarInfo(name="deploy_ftp.py")
        info.size = len(data)
        info.mode = 0o755
        tar.addfile(info, io.BytesIO(data))
    raw = buf.getvalue()
    OUT.write_text(base64.b64encode(raw).decode("ascii"), encoding="ascii")
    print(f"wrote {OUT} raw={len(raw)} b64={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
