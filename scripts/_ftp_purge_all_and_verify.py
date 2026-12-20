#!/usr/bin/env python3
"""Purge amplo de caches W3TC + confere paths /att e versão do plugin."""
from __future__ import annotations

import ftplib
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"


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
    files = 0
    dirs = 0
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
            except ftplib.error_perm:
                pass
        else:
            try:
                ftp.delete(full)
                files += 1
            except ftplib.error_perm:
                pass
    return files, dirs


def nlst(ftp: ftplib.FTP, path: str) -> list[str]:
    try:
        ftp.cwd(path)
        return [n for n in ftp.nlst() if n not in (".", "..")]
    except ftplib.error_perm:
        return []


def retr_text(ftp: ftplib.FTP, path: str) -> str:
    buf = BytesIO()
    ftp.retrbinary(f"RETR {path}", buf.write)
    return buf.getvalue().decode("utf-8", "replace")


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP("ftpupload.net", timeout=240)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)

    print("htdocs top:", nlst(ftp, "/htdocs")[:40])
    print("plugins:", nlst(ftp, "/htdocs/wp-content/plugins"))
    # Look for att / staging
    for base in ("/htdocs", "/htdocs/att", "/htdocs/wp-content/plugins"):
        names = nlst(ftp, base)
        att = [n for n in names if "att" in n.lower() or "dsn" in n.lower()]
        if att:
            print(f"interesting in {base}:", att)

    cache_root = "/htdocs/wp-content/cache"
    print("cache children:", nlst(ftp, cache_root))
    for child in nlst(ftp, cache_root):
        path = f"{cache_root}/{child}"
        f, d = clear_dir(ftp, path)
        print(f"purged {path}: files={f} dirs={d}")

    # Force re-upload critical PHP/templates that define slides + version
    critical = [
        "dsn-dashboard.php",
        "includes/class-dsn-dashboard.php",
        "includes/class-dsn-shortcode.php",
        "includes/class-dsn-landing.php",
        "templates/landing.php",
        "templates/landing-canvas.php",
        "templates/partials/panel-slide-vac-desinfo.php",
        "templates/partials/panel-intro.php",
        "assets/css/vac-desinfo-maps.css",
        "assets/js/dsn-vac-desinfo-maps.js",
        "data/vac-desinfo.json",
    ]
    remote_root = "/htdocs/wp-content/plugins/dsn-dashboard"
    for rel in critical:
        local = LOCAL / rel
        remote = f"{remote_root}/{rel}"
        with local.open("rb") as fh:
            ftp.storbinary(f"STOR {remote}", fh)
        print(f"reup {rel} size={local.stat().st_size}")

    php = retr_text(ftp, f"{remote_root}/dsn-dashboard.php")
    landing = retr_text(ftp, f"{remote_root}/templates/landing.php")
    shortcode = retr_text(ftp, f"{remote_root}/includes/class-dsn-shortcode.php")
    print("version 0.5.2:", "0.5.2" in php)
    print("landing calls plataforma:", "page' => 'plataforma'" in landing or 'page" => "plataforma"' in landing or "['page' => 'plataforma'" in landing)
    print("shortcode vac_desinfo_slide:", "vac_desinfo_slide" in shortcode)
    print("shortcode nm_platform_slides:", "nm_platform_slides" in shortcode)
    ftp.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
