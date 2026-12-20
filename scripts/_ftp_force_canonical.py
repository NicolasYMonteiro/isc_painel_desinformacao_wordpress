#!/usr/bin/env python3
"""Instala .htaccess canônico, reenvia assets críticos e limpa caches."""
from __future__ import annotations

import ftplib
import time
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
HOST = "ftpupload.net"

HTACCESS = """# DSN Dashboard - URL canonica (InfinityFree)
# Remove ?i=1 e outros sufixos que geram versoes/caches distintos.
<IfModule mod_rewrite.c>
RewriteEngine On

# Mantem wp-admin / wp-login / arquivos reais
RewriteCond %{REQUEST_URI} !^/wp-admin
RewriteCond %{REQUEST_URI} !^/wp-login\\.php
RewriteCond %{REQUEST_URI} !^/wp-json
RewriteCond %{QUERY_STRING} (^|&)(i|nocache|dsn_bust|att)=[^&]* [NC]
RewriteRule ^(.*)$ /$1? [R=301,L]
</IfModule>

# BEGIN WordPress
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteRule .* - [E=HTTP_AUTHORIZATION:%{HTTP:Authorization}]
RewriteBase /
RewriteRule ^index\\.php$ - [L]
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule . /index.php [L]
</IfModule>
# END WordPress
""".encode("ascii")

USER_INI = (
    f"; dsn deploy opcache bust {time.strftime('%Y-%m-%dT%H:%MZ')}\n"
    "opcache.validate_timestamps=1\n"
    "opcache.revalidate_freq=0\n"
    "opcache.revalidate_path=1\n"
).encode("utf-8")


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


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP(HOST, timeout=240)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)

    # .htaccess canônico
    ftp.storbinary("STOR /htdocs/.htaccess", BytesIO(HTACCESS))
    print("wrote /htdocs/.htaccess")

    ftp.storbinary("STOR /htdocs/.user.ini", BytesIO(USER_INI))
    print("wrote /htdocs/.user.ini")

    # Remover index2.html residual se existir
    try:
        ftp.delete("/htdocs/index2.html")
        print("deleted /htdocs/index2.html")
    except ftplib.error_perm as exc:
        print("index2.html skip", exc)

    # Purge cache
    f, d = clear_dir(ftp, "/htdocs/wp-content/cache/page_enhanced")
    print(f"purged page_enhanced files={f} dirs={d}")

    # Reenviar PHP/imagem críticos (delete + store para forçar tamanho)
    critical = [
        "dsn-dashboard.php",
        "includes/class-dsn-landing.php",
        "templates/landing.php",
        "templates/landing-canvas.php",
        "assets/img/landing/hero-syringe.png",
        "assets/css/landing.css",
    ]
    remote_root = "/htdocs/wp-content/plugins/dsn-dashboard"
    for rel in critical:
        local = LOCAL / rel
        remote = f"{remote_root}/{rel}"
        try:
            ftp.delete(remote)
        except ftplib.error_perm:
            pass
        with local.open("rb") as fh:
            ftp.storbinary(f"STOR {remote}", fh)
        remote_sz = ftp.size(remote)
        print(f"reup {rel} local={local.stat().st_size} remote={remote_sz}")

    # Touch marker
    ftp.storbinary(
        f"STOR {remote_root}/_opcache_bust.txt",
        BytesIO(f"bust {time.time()}\n".encode()),
    )
    print("ok")
    ftp.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
