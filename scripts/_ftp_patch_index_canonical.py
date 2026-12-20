#!/usr/bin/env python3
"""Injeta redirect canonico no index.php do InfinityFree."""
from __future__ import annotations

import ftplib
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INDEX = b'''<?php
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


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP("ftpupload.net", timeout=120)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)
    ftp.storbinary("STOR /htdocs/index.php", BytesIO(INDEX))
    print("wrote /htdocs/index.php", len(INDEX), "bytes")

    # disable W3TC page cache if master.php present
    buf = BytesIO()
    try:
        ftp.retrbinary("RETR /htdocs/wp-content/w3tc-config/master.php", buf.write)
    except ftplib.error_perm as exc:
        print("no master.php", exc)
        ftp.quit()
        return 0

    raw = buf.getvalue()
    text = raw.decode("utf-8", "replace")
    print("master.php size", len(text))
    # Soft-disable by renaming advanced-cache if present
    try:
        ftp.rename(
            "/htdocs/wp-content/advanced-cache.php",
            "/htdocs/wp-content/advanced-cache.php.dsn-disabled",
        )
        print("renamed advanced-cache.php")
    except ftplib.error_perm as exc:
        print("advanced-cache rename skip", exc)

    ftp.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
