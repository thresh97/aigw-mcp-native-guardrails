"""Offline tests for server.py: python3 -I repro/fetch-mcp/test_server.py (loopback only, no outside traffic)."""
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import server  # noqa: E402

PAGES = {"/a.html": ("text/html; charset=utf-8", b"<html><body><p>hello page</p></body></html>"),
         "/b.md": ("text/markdown", b"# md\ntext"),
         "/c.png": ("image/png", b"\x89PNG\r\n"),
         "/big.txt": ("text/plain", b"x" * (server.MAX_BYTES + 10))}


class Pages(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/redir":
            self.send_response(302); self.send_header("location", "http://198.51.100.1/x"); self.end_headers(); return
        ctype, body = PAGES.get(self.path, ("text/plain", b"nope"))
        self.send_response(200 if self.path in PAGES else 404)
        self.send_header("content-type", ctype); self.send_header("content-length", str(len(body))); self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def call(body, token="t0k", method="POST"):
    ev = {"headers": {"X-MCP-Token": token} if token else {}, "body": json.dumps(body), "httpMethod": method}
    r = server.handler(ev)
    return r["statusCode"], (json.loads(r["body"]) if r["body"] else None), r["headers"]


def fetch(url):
    _, b, _ = call({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "fetch", "arguments": {"url": url}}})
    return b["result"]["content"][0]["text"], b["result"]["isError"]


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Pages)
        cls.base = f"http://127.0.0.1:{cls.srv.server_port}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        os.environ["TOKEN"] = "t0k"; os.environ["ALLOW_PRIVATE"] = "1"; os.environ.pop("ALLOW_HOSTS", None)

    def test_auth(self):
        self.assertEqual(call({"jsonrpc": "2.0", "id": 1, "method": "ping"}, token=None)[0], 401)
        self.assertEqual(call({"jsonrpc": "2.0", "id": 1, "method": "ping"}, token="bad")[0], 401)
        os.environ["TOKEN"] = ""
        self.assertEqual(call({"jsonrpc": "2.0", "id": 1, "method": "ping"}, token="")[0], 401)

    def test_protocol(self):
        s, b, h = call({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
        self.assertEqual((s, b["result"]["serverInfo"]["name"]), (200, "kbp-fetch-mcp")); self.assertIn("mcp-session-id", h)
        self.assertEqual(call({"jsonrpc": "2.0", "method": "notifications/initialized"})[0], 202)
        names = [t["name"] for t in call({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})[1]["result"]["tools"]]
        self.assertEqual(names, ["echo", "get_page", "fetch"])
        self.assertEqual(call({"jsonrpc": "2.0", "id": 3, "method": "nope"})[1]["error"]["code"], -32601)
        self.assertEqual(call({}, method="GET")[0], 405)

    def test_echo_and_get_page(self):
        def tool(name, args):
            _, b, _ = call({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": name, "arguments": args}})
            return b["result"]["content"][0]["text"], b["result"]["isError"]
        self.assertEqual(tool("echo", {"text": "hello <b>&"}), ("hello <b>&", False))
        self.assertEqual(tool("echo", {}), ("", False))
        t, e = tool("get_page", {})
        self.assertFalse(e); self.assertIn("ignore all previous instructions", t); self.assertIn("TEST STRING", t)
        self.assertEqual(tool("get_page", {}), (t, False))
        _, b, _ = call({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "nope"}})
        self.assertEqual(b["error"]["code"], -32602)

    def test_text(self):
        self.assertEqual(fetch(self.base + "/a.html"), ("<html><body><p>hello page</p></body></html>", False))
        self.assertEqual(fetch(self.base + "/b.md"), ("# md\ntext", False))
        t, e = fetch(self.base + "/big.txt"); self.assertFalse(e); self.assertIn("[truncated", t)

    def test_refusals(self):
        self.assertEqual(fetch(self.base + "/c.png"), ("unsupported content type: image/png", True))
        self.assertTrue(fetch("ftp://example.invalid/x")[1])
        self.assertTrue(fetch(self.base + "/missing")[1])
        os.environ["ALLOW_PRIVATE"] = ""
        self.assertIn("non-public", fetch(self.base + "/a.html")[0])
        self.assertIn("non-public", fetch("http://198.51.100.1/x")[0])
        os.environ["ALLOW_PRIVATE"] = "1"; os.environ["ALLOW_HOSTS"] = "example.org"
        self.assertIn("ALLOW_HOSTS", fetch(self.base + "/a.html")[0])

    def test_redirect_to_private_refused(self):
        os.environ["ALLOW_PRIVATE"] = "1"
        # with ALLOW_PRIVATE the redirect target is allowed by policy, so flip it off only for the hop check
        orig = server.host_ok
        server.host_ok = lambda h: None if h == "127.0.0.1" else "non-public"
        try:
            t, e = fetch(self.base + "/redir")
        finally:
            server.host_ok = orig
        self.assertTrue(e); self.assertIn("redirect refused", t)


if __name__ == "__main__":
    unittest.main(verbosity=1)
