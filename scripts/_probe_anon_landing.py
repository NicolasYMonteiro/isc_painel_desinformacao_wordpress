#!/usr/bin/env python3
import http.cookiejar
import re
import urllib.request

ua = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

for url in [
    "https://isc-painel-dsn.infinityfreeapp.com/",
    "https://isc-painel-dsn.infinityfreeapp.com/?i=1",
    "https://isc-painel-dsn.infinityfreeapp.com/?v=anonprobe",
]:
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html"})
    with opener.open(req, timeout=60) as r:
        body = r.read().decode("utf-8", "replace")
        print("URL", url, "status", r.status, "len", len(body))
        interesting = {
            k: v
            for k, v in r.headers.items()
            if any(x in k.lower() for x in ("cache", "age", "etag", "expires", "x-", "cf-"))
        }
        print("headers", interesting)
        print("cookies", [c.name for c in cj])
        titles = re.findall(r'class="dsn-title__heading">([^<]+)', body)
        print("titles", titles)
        print(
            "slides",
            body.count("dsn-slide--institutional"),
            "vacmap",
            "data-dsn-vacmap" in body,
            "ver048",
            "0.4.8" in body,
            "cobertura",
            "Cobertura vacinal" in body,
        )
        m = re.search(r"Vis[^\n]{0,80}?de\s*(\d+)", body)
        print("status_match", m.group(0).strip() if m else None)
        for marker in ("w3tc", "W3TOTALCACHE", "litespeed", "autoptimize", "wp-rocket", "cache-control"):
            if marker.lower() in body.lower():
                print("found_marker", marker)
        print("---")
