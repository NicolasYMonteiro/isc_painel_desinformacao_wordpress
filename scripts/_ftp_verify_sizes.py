#!/usr/bin/env python3
"""Confere tamanhos no FTP vs locais após deploy."""
from __future__ import annotations

import ftplib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "wp-content" / "plugins" / "dsn-dashboard"
REMOTE = "/htdocs/wp-content/plugins/dsn-dashboard"
CHECKS = [
    "dsn-dashboard.php",
    "assets/css/vac-desinfo-maps.css",
    "assets/js/dsn-vac-desinfo-maps.js",
    "data/vac-desinfo.json",
    "templates/partials/panel-slide-vac-desinfo.php",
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


def main() -> int:
    env = load_env(ROOT / ".env")
    ftp = ftplib.FTP("ftpupload.net", timeout=180)
    ftp.login(env["FTP_USER"], env["FTP_PASS"])
    ftp.set_pasv(True)
    ok = True
    for rel in CHECKS:
        local = LOCAL / rel
        remote = f"{REMOTE}/{rel}"
        local_size = local.stat().st_size
        try:
            remote_size = ftp.size(remote)
        except Exception as exc:  # noqa: BLE001
            print(f"MISS {rel}: {exc}")
            ok = False
            continue
        match = local_size == remote_size
        print(f"{'OK' if match else 'DIFF'} {rel}: local={local_size} remote={remote_size}")
        if not match:
            ok = False
            # re-upload mismatch
            parent = remote.rsplit("/", 1)[0]
            try:
                ftp.cwd(parent)
            except ftplib.error_perm:
                pass
            with local.open("rb") as fh:
                ftp.storbinary(f"STOR {remote}", fh)
            new_size = ftp.size(remote)
            print(f"  reuploaded → remote={new_size}")
            if new_size != local_size:
                ok = False
    # spot-check version string via SIZE only already done; download php head
    from io import BytesIO

    buf = BytesIO()
    ftp.retrbinary(f"RETR {REMOTE}/dsn-dashboard.php", buf.write)
    text = buf.getvalue().decode("utf-8", "replace")
    print("php has 0.5.2:", "0.5.2" in text)
    if "0.5.2" not in text:
        ok = False
    buf2 = BytesIO()
    ftp.retrbinary(f"RETR {REMOTE}/assets/js/dsn-vac-desinfo-maps.js", buf2.write)
    js = buf2.getvalue().decode("utf-8", "replace")
    print("js buildAggregateCharts:", "buildAggregateCharts" in js)
    print("js display false y-title:", "display: false" in js)
    if "buildAggregateCharts" not in js:
        ok = False
    buf3 = BytesIO()
    ftp.retrbinary(f"RETR {REMOTE}/data/vac-desinfo.json", buf3.write)
    jsond = buf3.getvalue().decode("utf-8", "replace")
    print("json aggregates:", '"aggregates"' in jsond and '"topics"' in jsond)
    if '"aggregates"' not in jsond:
        ok = False
    ftp.quit()
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
