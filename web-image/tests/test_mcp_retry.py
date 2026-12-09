"""web-image/tests/test_mcp_retry.py - the MCP hub's background reconnection retry (chudmax issue #38), the four
scenarios the spec requires: a startup failure recovers without a restart, the attempts are bounded, close() stops the
retry, and a lost connection recovers too.  Against the upstream fake MCP server (serve/mcp_fake_server.py) and, for
the end-to-end case, Strata's own mock engine and HTTP server - no GPU, no network beyond 127.0.0.1.

Run against the Strata checkout at STRATA_PIN with web-image/patches applied (the publish workflow does; locally:
PYTHONPATH=<checkout>/terminal python -m pytest web-image/tests/test_mcp_retry.py -v).
"""
from __future__ import annotations

import json
import socket
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path

from serve import mcp_fake_server as fake
from serve.frontend import ChatTemplate
from serve.mcp import DEFAULTS, McpHub, McpError
from serve.server import ByteTokenizer, MockEngine, Service, serve

ROOT = Path(fake.__file__).resolve().parents[1]       # the checkout's terminal/ (the tests' root, as upstream's)
FAKE = str(Path(fake.__file__))

# Fast, still real: the same knobs the config's "mcp" block takes, only smaller, so the tests stay quick and
# deterministic (no long sleeps; every wait is a bounded poll).
FAST = {"start_timeout_s": 2.0, "timeout_s": 5.0,
        "retry_initial_s": 0.2, "retry_max_s": 0.4, "retry_window_s": 20.0}


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def wait_until(predicate, timeout: float = 15.0, interval: float = 0.05) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(interval)
    return False


def get_json(base: str, path: str):
    with urllib.request.urlopen(base + path, timeout=10) as r:
        return r.status, json.loads(r.read().decode())


class StartupFailureRecovers(unittest.TestCase):
    """The issue end to end, over the real HTTP surface: the web server up, its MCP server down — /health 200 and no
    tools while it is down (degraded as designed), the tools on /v1/mcp/tools once it comes back.  No restart."""

    def test_startup_failure_then_recovery_without_restart(self):
        port = free_port()                    # nothing listens here yet: the upstream is "not ready"
        hub = McpHub({"tickets": {"url": f"http://127.0.0.1:{port}/mcp"}}, FAST)
        hub.start()
        self.assertTrue(wait_until(lambda: hub.servers["tickets"].status == "failed", 10))
        tok = ByteTokenizer()
        svc = Service(MockEngine(tok, ["\n\nhi"], max_context=8192), tok,
                      ChatTemplate(ROOT / "serve/chat_template.jinja"))
        svc.mcp = hub
        httpd = serve(svc, port=0)
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        try:
            self.assertEqual(get_json(base, "/health")[0], 200)
            self.assertEqual(get_json(base, "/health")[1]["status"], "ok")
            self.assertEqual(get_json(base, "/v1/mcp/tools")[1], [])
            # the chat's degraded path: a call of a tool the (failed) server would offer is a clear error, not a crash
            self.assertIn("no tool named", hub.call("tickets__echo", {"text": "x"})["text"])
            fake.http_server(port)            # the upstream MCP server becomes reachable
            self.assertTrue(wait_until(lambda: [t for t in get_json(base, "/v1/mcp/tools")[1]
                                                if t["function"]["name"].startswith("tickets__")], 15),
                            "the tools never came back")
            names = [t["function"]["name"] for t in get_json(base, "/v1/mcp/tools")[1]]
            self.assertIn("tickets__echo", names)
            self.assertIn("tickets__add", names)
            self.assertEqual(hub.servers["tickets"].status, "ready")
            self.assertEqual(get_json(base, "/health")[0], 200)      # the same process, still serving
        finally:
            httpd.shutdown()
            httpd.server_close()
            hub.close()


class BoundedRetry(unittest.TestCase):
    """The retry window bounds the attempts: after it expires the loop stops (and says so), and the backoff keeps a
    2 s window to a handful of tries, not hundreds."""

    @staticmethod
    def count(path: Path) -> int:
        return len(path.read_text().splitlines()) if path.exists() else 0

    def test_retry_attempts_are_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            counter = Path(tmp) / "attempts"
            fail_cmd = {"command": sys.executable,
                        "args": ["-c", "import sys; open(sys.argv[1], 'a').write('x\\n'); sys.exit(1)", str(counter)]}
            hub = McpHub({"broken": fail_cmd}, {**FAST, "retry_window_s": 2.0})
            hub.start()
            server = hub.servers["broken"]
            self.assertTrue(wait_until(lambda: server.retry_thread is not None
                                       and not server.retry_thread.is_alive(), 15),
                            "the retry loop did not end after the window")
            n = self.count(counter)
            self.assertGreaterEqual(n, 1)
            self.assertLessEqual(n, 12)
            time.sleep(1.0)                   # the loop is dead now: nothing may grow the count any more
            self.assertEqual(self.count(counter), n)
            hub.close()


class CloseStopsRetry(unittest.TestCase):
    def test_close_stops_the_retry(self):
        port = free_port()                    # nothing listens: the start fails fast (connection refused)
        hub = McpHub({"down": {"url": f"http://127.0.0.1:{port}/mcp"}}, FAST)
        hub.start()
        server = hub.servers["down"]
        self.assertTrue(wait_until(lambda: server.retry_thread is not None))
        hub.close()
        self.assertTrue(wait_until(lambda: not server.retry_thread.is_alive(), 5),
                        "close() did not stop the retry loop")


class LostConnection(unittest.TestCase):
    """A server that was ready and died: its tools stay listed (upstream behavior), a call restarts it lazily — and
    when that lazy restart fails, the background retry loop takes over and brings it back."""

    def test_lost_connection_recovers(self):
        hub = McpHub({"fake": {"command": sys.executable, "args": [FAKE]}}, FAST)
        hub.start(wait=True)
        server = hub.servers["fake"]
        self.assertEqual(server.status, "ready")
        try:
            server.transport.proc.terminate()
            server.transport.proc.wait(timeout=10)
            # 1) the lazy path still works (upstream behavior, unchanged): the next call restarts the server
            self.assertIn("back", hub.call("fake__echo", {"text": "back"})["text"])
            # 2) a lazy restart that FAILS hands the server to the background loop, which recovers it
            server.transport.proc.terminate()
            server.transport.proc.wait(timeout=10)
            real = server.cfg["command"]
            server.cfg["command"] = "/nonexistent-chudmax-test-binary"
            try:
                # the chat's degraded path: the failed restart is a tool-error text for the model, not a crash —
                # and it hands the server to the background retry loop
                r = hub.call("fake__echo", {"text": "x"})
                self.assertFalse(r.get("ok", True))
                self.assertIn("could not be started again", r["text"])
            finally:
                server.cfg["command"] = real
            self.assertTrue(wait_until(lambda: server.status == "ready", 15),
                            "the background loop did not recover the stopped server")
            self.assertIn("back", hub.call("fake__echo", {"text": "back"})["text"])
        finally:
            hub.close()


class Settings(unittest.TestCase):
    """The retry knobs: present in DEFAULTS, validated by settings_from, and a window of 0 turns the loop off."""

    def test_defaults_and_validation(self):
        self.assertEqual(DEFAULTS["retry_initial_s"], 5.0)
        self.assertEqual(DEFAULTS["retry_max_s"], 60.0)
        self.assertEqual(DEFAULTS["retry_window_s"], 1800.0)
        from serve.mcp import settings_from
        out = settings_from({"mcp": {"retry_initial_s": 1, "retry_max_s": 2.5, "retry_window_s": 0}})
        self.assertEqual(out, {"retry_initial_s": 1.0, "retry_max_s": 2.5, "retry_window_s": 0.0})
        with self.assertRaises(SystemExit):
            settings_from({"mcp": {"retry_window_s": -1}})

    def test_window_zero_disables_the_loop(self):
        port = free_port()
        hub = McpHub({"down": {"url": f"http://127.0.0.1:{port}/mcp"}},
                     {**FAST, "retry_window_s": 0})
        hub.start()
        self.assertTrue(wait_until(lambda: hub.servers["down"].status == "failed", 10))
        time.sleep(1.0)
        self.assertIsNone(hub.servers["down"].retry_thread)
        hub.close()


if __name__ == "__main__":
    unittest.main()
