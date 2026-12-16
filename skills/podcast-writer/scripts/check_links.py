#!/usr/bin/env python3
"""Check that the links in a podcast-writer file (or given URLs) respond.

  python check_links.py FILE.md [FILE.md ...] [--timeout 10] [--json]
  python check_links.py --url URL [--url URL ...] [--json]

Each URL gets a HEAD request; when HEAD fails or is refused it falls back to GET (only the first
bytes are read). Redirects are followed and the final address is shown. User-Agent:
"podcast-writer-linkcheck". Results:
  ok       2xx/3xx
  broken   404, 410, other 4xx, 5xx, DNS/connection errors, timeouts
  unsure   401, 403, 429 (the site may block automated checks: open it in a browser)
It reports only. It never guesses or suggests a replacement address: a broken source is for the
researcher or the user to replace. Exit codes: 0 nothing broken, 1 at least one broken, 2 usage error.
Standard library only.
"""
import argparse
import json
import re
import socket
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

USER_AGENT = "podcast-writer-linkcheck"
URL_RX = re.compile(r"https?://[^\s<>\"'`«»\]\[)(]+(?:\([^\s()]*\)[^\s<>\"'`«»\]\[)(]*)*")
TRAILING = ".,;:!?،؛…'\"*_"
UNSURE = {401, 403, 429}


def extract_urls(text):
    seen, out = set(), []
    for m in URL_RX.finditer(text):
        url = m.group(0).rstrip(TRAILING)
        if url not in seen:
            seen.add(url)
            out.append(url)
    return out


def _open(req, timeout):
    return urllib.request.urlopen(req, timeout=timeout)


def _request(url, method, timeout):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with _open(req, timeout) as resp:
        if method == "GET":
            resp.read(1024)
        return resp.status if hasattr(resp, "status") else resp.getcode(), resp.geturl()


def check_url(url, timeout=10.0):
    result = {"url": url, "status": None, "final_url": None, "result": "broken", "error": None, "method": "HEAD"}
    for method in ("HEAD", "GET"):
        result["method"] = method
        try:
            status, final = _request(url, method, timeout)
            result.update(status=status, final_url=final if final != url else None, error=None)
            result["result"] = "ok" if 200 <= status < 400 else ("unsure" if status in UNSURE else "broken")
            if result["result"] == "ok":
                return result
        except urllib.error.HTTPError as e:
            result.update(status=e.code, error=f"HTTP {e.code}")
            result["result"] = "unsure" if e.code in UNSURE else "broken"
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError, ValueError) as e:
            reason = getattr(e, "reason", e)
            result.update(status=None, error=f"{type(reason).__name__}: {reason}", result="broken")
    return result


def check_all(urls, timeout=10.0, workers=8):
    with ThreadPoolExecutor(max_workers=max(1, min(workers, len(urls) or 1))) as ex:
        return list(ex.map(lambda u: check_url(u, timeout), urls))


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="Markdown files to scan for links")
    ap.add_argument("--url", action="append", default=[], help="a URL to check (repeatable)")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not a.files and not a.url:
        ap.print_usage(sys.stderr)
        print("error: give a file or --url", file=sys.stderr)
        return 2
    urls = list(a.url)
    for f in a.files:
        if not Path(f).is_file():
            print(f"error: no such file: {f}", file=sys.stderr)
            return 2
        for u in extract_urls(Path(f).read_text(encoding="utf-8-sig")):
            if u not in urls:
                urls.append(u)
    results = check_all(urls, a.timeout)
    broken = [r for r in results if r["result"] == "broken"]
    if a.json:
        print(json.dumps({"results": results, "broken": len(broken)}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            status = r["status"] if r["status"] is not None else "-"
            extra = f" -> {r['final_url']}" if r["final_url"] else ""
            err = f" ({r['error']})" if r["error"] and r["result"] != "ok" else ""
            print(f"{r['result']:<7} {status:<4} {r['url']}{extra}{err}")
        unsure = sum(1 for r in results if r["result"] == "unsure")
        print(f"{len(results)} link(s): {len(broken)} broken, {unsure} unsure (check in a browser)")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
