#!/usr/bin/env python3
"""Upload do plugin dsn-dashboard para InfinityFree via FTP (credenciais em .env)."""
from __future__ import annotations

import ftplib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
HOST = "ftpupload.net"
REMOTE_CANDIDATES = [
    "/htdocs/wp-content/plugins/dsn-dashboard",
    "/wp-content/plugins/dsn-dashboard",
]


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
        parent = remote_file.rsplit("/", 1)[0]
        ensure_dir(ftp, parent)
        with path.open("rb") as fh:
            ftp.storbinary(f"STOR {remote_file}", fh)
        files += 1
        bytes_ += path.stat().st_size
        if files % 25 == 0:
            print(f"  … {files} arquivos ({bytes_ // 1024} KiB)")
    return files, bytes_


def detect_remote_root(ftp: ftplib.FTP) -> str:
    # Prefer existing plugin path.
    for candidate in REMOTE_CANDIDATES:
        parent = candidate.rsplit("/", 1)[0]
        try:
            ftp.cwd(parent)
            names = ftp.nlst()
            if "dsn-dashboard" in names or any(n.endswith("dsn-dashboard") for n in names):
                print(f"plugin encontrado em {candidate}")
                return candidate
        except ftplib.error_perm:
            continue
    # Fallback: explore /htdocs
    for base in ("/htdocs", "/"):
        try:
            ftp.cwd(base)
        except ftplib.error_perm:
            continue
        try:
            names = ftp.nlst()
        except ftplib.error_perm:
            names = []
        print(f"list {base}: {names[:20]}")
        if "wp-content" in names:
            return f"{base.rstrip('/')}/wp-content/plugins/dsn-dashboard"
    return REMOTE_CANDIDATES[0]


def ensure_canonical_index(ftp: ftplib.FTP) -> None:
    """Garante redirect de ?i=1 (e afins) no index.php para URL unica."""
    from io import BytesIO

    index = b'''<?php
// DSN: URL canonica unica (remove ?i=1 e sufixos de cache do host)
$junk = array('i', 'nocache', 'dsn_bust', 'att', 'v');
$qs = isset($_SERVER['QUERY_STRING']) ? $_SERVER['QUERY_STRING'] : '';
if ($qs !== '') {
  parse_str($qs, $params);
  $dirty = false;
  foreach ($junk as $k) {
    if (array_key_exists($k, $params)) {
      unset($params[$k]);
      $dirty = true;
    }
  }
  if ($dirty) {
    $path = parse_url(isset($_SERVER['REQUEST_URI']) ? $_SERVER['REQUEST_URI'] : '/', PHP_URL_PATH);
    if (!$path) {
      $path = '/';
    }
    $target = $path;
    if (!empty($params)) {
      $target .= '?' . http_build_query($params);
    }
    header('Cache-Control: no-store, no-cache, must-revalidate');
    header('Location: ' . $target, true, 301);
    exit;
  }
}

/**
 * Front to the WordPress application. This file doesn't do anything, but loads
 * wp-blog-header.php which does and tells WordPress to load the theme.
 *
 * @package WordPress
 */

/**
 * Tells WordPress to load the WordPress theme and output it.
 *
 * @var bool
 */
define( 'WP_USE_THEMES', true );

/** Loads the WordPress Environment and Template */
require __DIR__ . '/wp-blog-header.php';
'''
    ftp.storbinary("STOR /htdocs/index.php", BytesIO(index))
    print("canonical index.php OK")


def main() -> int:
    env = load_env(ROOT / ".env")
    senha = (
        env.get("FTP_PASS")
        or env.get("FTP_PASSWORD")
        or env.get("senha")
        or env.get("SENHA")
        or env.get("password")
    )
    users = []
    for key in ("FTP_USER", "ftp_user", "user", "USER"):
        val = env.get(key)
        if val and val not in users:
            users.append(val)
    # Conta documentada no runbook InfinityFree.
    if "if0_43389080" not in users:
        users.append("if0_43389080")
    if not senha:
        print("Credenciais FTP ausentes em .env (FTP_PASS/senha).", file=sys.stderr)
        return 1
    if not LOCAL.is_dir():
        print(f"Plugin local não encontrado: {LOCAL}", file=sys.stderr)
        return 1

    print(f"Conectando {HOST}…")
    ftp: ftplib.FTP | None = None
    logged = False
    last_err: Exception | None = None
    for user in users:
        try:
            if ftp is not None:
                try:
                    ftp.quit()
                except Exception:
                    try:
                        ftp.close()
                    except Exception:
                        pass
            ftp = ftplib.FTP(HOST, timeout=180)
            ftp.login(user, senha)
            print(f"login OK como {user[:6]}…")
            logged = True
            break
        except ftplib.error_perm as exc:
            last_err = exc
            print(f"login falhou para {user[:6]}… ({exc})")
        except OSError as exc:
            last_err = exc
            print(f"conexão falhou para {user[:6]}… ({exc})")
    if not logged or ftp is None:
        print(f"Não autenticou em nenhum usuário FTP. Último erro: {last_err}", file=sys.stderr)
        return 1
    ftp.set_pasv(True)
    print(f"pwd={ftp.pwd()}")

    remote = detect_remote_root(ftp)
    print(f"upload → {remote}")
    t0 = time.time()
    n, b = upload_tree(ftp, LOCAL, remote)
    ensure_canonical_index(ftp)
    ftp.quit()
    dt = time.time() - t0
    print(f"OK {n} arquivos / {b / 1024:.1f} KiB em {dt:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
