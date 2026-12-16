import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "podcast-writer" / "scripts"))
import check_links as cl  # noqa: E402


class FakeResp:
    def __init__(self, url, status=200):
        self.url, self.status = url, status

    def geturl(self):
        return self.url

    def read(self, n=-1):
        return b""

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_open(table):
    """table: url -> {method: status | 'redirect:<url>' | Exception}"""
    calls = []

    def _open(req, timeout):
        calls.append((req.full_url, req.get_method(), req.get_header("User-agent")))
        r = table[req.full_url][req.get_method()]
        if isinstance(r, Exception):
            raise r
        if isinstance(r, str) and r.startswith("redirect:"):
            return FakeResp(r.split(":", 1)[1], 200)
        if r >= 400:
            raise urllib.error.HTTPError(req.full_url, r, "err", {}, None)
        return FakeResp(req.full_url, r)
    return _open, calls


class CheckLinksTest(unittest.TestCase):
    def test_extract_urls(self):
        md = ("See [src](https://a.example/x_(y)) and https://b.example/p?q=1, «https://c.example/fa»\n"
              "again https://b.example/p?q=1. `https://d.example/code`")
        self.assertEqual(cl.extract_urls(md), ["https://a.example/x_(y)", "https://b.example/p?q=1",
                                               "https://c.example/fa", "https://d.example/code"])

    def test_results(self):
        table = {
            "https://ok.example": {"HEAD": 200},
            "https://nohead.example": {"HEAD": 405, "GET": 200},
            "https://gone.example": {"HEAD": 404, "GET": 404},
            "https://blocked.example": {"HEAD": 403, "GET": 403},
            "https://moved.example": {"HEAD": "redirect:https://new.example"},
            "https://dns.example": {"HEAD": urllib.error.URLError("no host"), "GET": urllib.error.URLError("no host")},
        }
        opener, calls = fake_open(table)
        with mock.patch.object(cl, "_open", opener):
            res = {r["url"]: r for r in cl.check_all(list(table), timeout=1)}
        self.assertEqual(res["https://ok.example"]["result"], "ok")
        self.assertEqual(res["https://nohead.example"]["result"], "ok")
        self.assertEqual(res["https://nohead.example"]["method"], "GET")
        self.assertEqual(res["https://gone.example"]["result"], "broken")
        self.assertEqual(res["https://gone.example"]["status"], 404)
        self.assertEqual(res["https://blocked.example"]["result"], "unsure")
        self.assertEqual(res["https://moved.example"]["final_url"], "https://new.example")
        self.assertEqual(res["https://dns.example"]["result"], "broken")
        self.assertTrue(all(ua == cl.USER_AGENT for _, _, ua in calls))

    def test_cli_exit_codes_and_json(self):
        fd, p = tempfile.mkstemp(suffix=".md")
        os.close(fd)
        Path(p).write_text("[a](https://ok.example) [b](https://gone.example)", encoding="utf-8")
        table = {"https://ok.example": {"HEAD": 200}, "https://gone.example": {"HEAD": 404, "GET": 410}}
        opener, _ = fake_open(table)
        try:
            out = io.StringIO()
            with mock.patch.object(cl, "_open", opener), contextlib.redirect_stdout(out):
                code = cl.main([p, "--json"])
            self.assertEqual(code, 1)
            data = json.loads(out.getvalue())
            self.assertEqual(data["broken"], 1)
            with mock.patch.object(cl, "_open", opener), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cl.main(["--url", "https://ok.example"]), 0)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cl.main([]), 2)
        finally:
            os.remove(p)

    def test_no_replacement_is_suggested(self):
        opener, _ = fake_open({"https://gone.example": {"HEAD": 404, "GET": 404}})
        with mock.patch.object(cl, "_open", opener):
            r = cl.check_url("https://gone.example")
        self.assertIsNone(r["final_url"])
        self.assertNotIn("suggest", json.dumps(r))


if __name__ == "__main__":
    unittest.main()
