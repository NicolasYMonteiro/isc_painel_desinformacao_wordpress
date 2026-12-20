#!/usr/bin/env python3
"""Desativa cache de HTML (W3TC) e publica headers no-store na home/painel."""
from __future__ import annotations

import ftplib
import json
import re
import time
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
REMOTE = "/htdocs/wp-content/plugins/dsn-dashboard"
W3TC = "/htdocs/wp-content/w3tc-config/master.php"
HTACCESS = "/htdocs/.htaccess"
HOST = "ftpupload.net"

DSN_HTACCESS_MARK_BEGIN = "# BEGIN DSN HTML No-Cache"
DSN_HTACCESS_MARK_END = "# END DSN HTML No-Cache"
DSN_HTACCESS_BLOCK = """# BEGIN DSN HTML No-Cache
# HTML/PHP do painel nunca em cache de browser (assets usam ?ver=).
<IfModule mod_headers.c>
    <FilesMatch "\\.(html|htm|php)$">
        Header set Cache-Control "no-store, no-cache, must-revalidate, max-age=0"
        Header set Pragma "no-cache"
        Header set Expires "0"
    </FilesMatch>
    # Home e páginas do painel (quando servidas via rewrite, sem extensão)
    SetEnvIf Request_URI "^/$" DSN_NOCACHE_HTML
    SetEnvIf Request_URI "^/inicio(/|$)" DSN_NOCACHE_HTML
    SetEnvIf Request_URI "^/por-plataforma(/|$)" DSN_NOCACHE_HTML
    SetEnvIf Request_URI "^/por-tema(/|$)" DSN_NOCACHE_HTML
    Header set Cache-Control "no-store, no-cache, must-revalidate, max-age=0" env=DSN_NOCACHE_HTML
    Header set Pragma "no-cache" env=DSN_NOCACHE_HTML
    Header set Expires "0" env=DSN_NOCACHE_HTML
</IfModule>
# END DSN HTML No-Cache
"""


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def retr(ftp: ftplib.FTP, path: str) -> bytes:
    buf = BytesIO()
    ftp.retrbinary(f"RETR {path}", buf.write)
    return buf.getvalue()


def stor(ftp: ftplib.FTP, path: str, data: bytes) -> None:
    ftp.storbinary(f"STOR {path}", BytesIO(data))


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


def patch_w3tc(raw: str) -> str:
    prefix = ""
    body = raw
    if body.startswith("<?php"):
        # <?php exit; ?>{...}
        idx = body.find("{")
        prefix = body[:idx]
        body = body[idx:]
    cfg = json.loads(body)
    cfg["browsercache.html.cache.control"] = True
    cfg["browsercache.html.cache.policy"] = "cache_no_store"
    cfg["browsercache.html.lifetime"] = 0
    cfg["browsercache.html.expires"] = False
    cfg["pgcache.cache.home"] = False
    cfg["pgcache.reject.front_page"] = True
    # Não re-cachear a home após purge
    cfg["pgcache.purge.front_page"] = True
    # Rejeitar URIs do painel
    reject = list(cfg.get("pgcache.reject.uri") or [])
    for pat in (
        "^/$",
        "inicio",
        "por-plataforma",
        "por-tema",
    ):
        if pat not in reject:
            reject.append(pat)
    cfg["pgcache.reject.uri"] = reject
    return prefix + json.dumps(cfg, ensure_ascii=False, indent=4)


def patch_htaccess(text: str) -> str:
    # Remove bloco DSN anterior, se houver
    text = re.sub(
        re.escape(DSN_HTACCESS_MARK_BEGIN) + r".*?" + re.escape(DSN_HTACCESS_MARK_END) + r"\n?",
        "",
        text,
        flags=re.S,
    )
    # Soften W3TC HTML FilesMatch Cache-Control if present (best-effort)
    text = re.sub(
        r'(<FilesMatch "\\\.\(html\|htm[^"]*"\>[\s\S]*?</FilesMatch>)',
        lambda m: m.group(1)
        if "DSN" in m.group(1)
        else m.group(1).replace(
            "Header set Cache-Control",
            '# DSN override below\n    # Header set Cache-Control',
        ),
        text,
        count=1,
    )
    # Insert DSN block at top after any initial comments / before W3TC
    if "# BEGIN W3TC" in text:
        text = text.replace("# BEGIN W3TC", DSN_HTACCESS_BLOCK + "\n# BEGIN W3TC", 1)
    else:
        text = DSN_HTACCESS_BLOCK + "\n" + text
    return text


def upload_files(ftp: ftplib.FTP, rels: list[str]) -> None:
    for rel in rels:
        local = LOCAL / rel
        remote = f"{REMOTE}/{rel}"
        with local.open("rb") as fh:
            ftp.storbinary(f"STOR {remote}", fh)
        print(f"up {rel} ({local.stat().st_size} B)")


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP(HOST, timeout=240)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)

    # 1) W3TC config
    w3_raw = retr(ftp, W3TC).decode("utf-8", "replace")
    w3_new = patch_w3tc(w3_raw)
    stor(ftp, W3TC, w3_new.encode("utf-8"))
    print("patched W3TC master.php (html no-store, no home page cache)")

    # 2) .htaccess
    ht_raw = retr(ftp, HTACCESS).decode("utf-8", "replace")
    ht_new = patch_htaccess(ht_raw)
    stor(ftp, HTACCESS, ht_new.encode("utf-8"))
    print("patched .htaccess DSN HTML No-Cache block")

    # 3) Plugin files
    upload_files(
        ftp,
        [
            "dsn-dashboard.php",
            "includes/class-dsn-landing.php",
            "templates/landing-canvas.php",
        ],
    )

    # 4) Purge page cache
    f, d = clear_dir(ftp, "/htdocs/wp-content/cache/page_enhanced")
    print(f"purged page_enhanced files={f} dirs={d}")

    # marker
    stor(ftp, f"{REMOTE}/_nocache_deploy.txt", f"ok {time.time()}\n".encode())
    ftp.quit()
    print("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
