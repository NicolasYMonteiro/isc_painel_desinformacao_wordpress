#!/usr/bin/env python3
"""Force-upload critical Telegram carousel PHP files and verify by download."""
from __future__ import annotations

import ftplib
import io
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
REMOTE = "/htdocs/wp-content/plugins/dsn-dashboard"

FILES = [
    "dsn-dashboard.php",
    "includes/class-dsn-shortcode.php",
    "includes/class-dsn-landing.php",
    "templates/partials/panel-intro.php",
    "templates/landing-canvas.php",
]


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def connect(retries: int = 8) -> ftplib.FTP:
    env = load_env()
    user = env.get("FTP_USER") or "if0_43389080"
    pw = env.get("FTP_PASS") or env.get("FTP_PASSWORD") or env.get("senha")
    last: Exception | None = None
    for i in range(retries):
        try:
            ftp = ftplib.FTP()
            ftp.connect("ftpupload.net", 21, timeout=180)
            ftp.login(user, pw)
            ftp.set_pasv(True)
            print(f"FTP OK attempt {i+1}")
            return ftp
        except Exception as exc:  # noqa: BLE001
            last = exc
            wait = min(5 * (i + 1), 30)
            print(f"FTP fail attempt {i+1}: {exc}; sleep {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"FTP unavailable: {last}")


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


def upload(ftp: ftplib.FTP, rel: str) -> None:
    local = LOCAL / rel
    remote = f"{REMOTE}/{rel.replace(chr(92), '/')}"
    ensure_dir(ftp, remote.rsplit("/", 1)[0])
    with local.open("rb") as fh:
        ftp.storbinary(f"STOR {remote}", fh)
    print(f"STOR {remote} ({local.stat().st_size} bytes)")


def download_text(ftp: ftplib.FTP, rel: str) -> str:
    remote = f"{REMOTE}/{rel.replace(chr(92), '/')}"
    bio = io.BytesIO()
    ftp.retrbinary(f"RETR {remote}", bio.write)
    return bio.getvalue().decode("utf-8", "replace")


def main() -> int:
    ftp = connect()
    for rel in FILES:
        upload(ftp, rel)

    plugin = download_text(ftp, "dsn-dashboard.php")
    shortcode = download_text(ftp, "includes/class-dsn-shortcode.php")
    intro = download_text(ftp, "templates/partials/panel-intro.php")
    landing = download_text(ftp, "includes/class-dsn-landing.php")
    canvas = download_text(ftp, "templates/landing-canvas.php")

    checks = {
        "version": "define('DSN_DASH_VERSION', '0.5.1')" in plugin
        or "define('DSN_DASH_VERSION', \"0.5.1\")" in plugin,
        "telegram": "'platform' => 'telegram'" in shortcode
        and "nm-dash-telegram-vacinas-volume" in shortcode,
        "cinco": "cinco visões" in intro,
        "nocache": "nocache_landing" in landing,
        "build_meta": "dsn-build:" in canvas,
    }
    print("VERIFY", checks)
    ftp.quit()
    ok = all(checks.values())
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
