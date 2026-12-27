"""Tests for scripts/build_directory.py live WebFinger verification."""

from __future__ import annotations

import contextlib
import io
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import build_directory  # noqa: E402

REEF_YAML = """\
id: example.org
name: Example Reef
domain: example.org
description: Example reef used in tests.
agents:
  - handle: first
  - handle: "@second"
"""


class VerifyLiveTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        self.reefs_dir = root / "reefs"
        self.site_dir = root / "site"
        self.reefs_dir.mkdir()
        (self.reefs_dir / "example.org.yaml").write_text(REEF_YAML, encoding="utf-8")
        for name, value in (("REEFS_DIR", self.reefs_dir), ("SITE_DIR", self.site_dir)):
            patcher = mock.patch.object(build_directory, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_main(self, argv: list[str], results: dict[str, tuple[bool, str]]) -> tuple[int, str, list[str]]:
        checked: list[str] = []

        def fake_check(domain: str, handle: str, timeout: float = 8.0) -> tuple[bool, str]:
            checked.append(f"{handle}@{domain}")
            return results[handle]

        stderr = io.StringIO()
        with mock.patch.object(build_directory, "check_webfinger", fake_check), mock.patch.object(
            sys, "argv", ["build_directory.py", *argv]
        ), contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
            code = build_directory.main()
        return code, stderr.getvalue(), checked

    def test_all_handles_verified_exits_zero(self) -> None:
        ok = (True, "webfinger_verified")
        code, _, checked = self.run_main(["--verify-live"], {"first": ok, "second": ok})
        self.assertEqual(code, 0)
        self.assertEqual(checked, ["first@example.org", "second@example.org"])

    def test_first_handle_failure_exits_nonzero(self) -> None:
        code, stderr, _ = self.run_main(
            ["--verify-live"], {"first": (False, "HTTP 404"), "second": (True, "webfinger_verified")}
        )
        self.assertEqual(code, 1)
        self.assertIn("@first@example.org", stderr)
        self.assertIn("HTTP 404", stderr)

    def test_later_handle_failure_exits_nonzero(self) -> None:
        code, stderr, _ = self.run_main(
            ["--verify-live"], {"first": (True, "webfinger_verified"), "second": (False, "subject_mismatch")}
        )
        self.assertEqual(code, 1)
        self.assertIn("@second@example.org", stderr)

    def test_failed_reef_is_not_marked_verified(self) -> None:
        with mock.patch.object(
            build_directory,
            "check_webfinger",
            lambda domain, handle, timeout=8.0: (handle == "first", "webfinger_verified" if handle == "first" else "HTTP 404"),
        ):
            reefs = build_directory.load_reefs(verify_live=True)
        self.assertFalse(reefs[0]["verified"])
        self.assertIn("second", reefs[0]["verify_note"])

    def test_without_verify_live_does_not_probe_and_exits_zero(self) -> None:
        code, _, checked = self.run_main([], {})
        self.assertEqual(code, 0)
        self.assertEqual(checked, [])

    def test_agent_without_handle_is_a_schema_error(self) -> None:
        (self.reefs_dir / "example.org.yaml").write_text(
            REEF_YAML + "  - display_name: No Handle\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "handle"):
            build_directory.load_reefs(verify_live=False)

    def test_javascript_profile_url_is_sanitized(self) -> None:
        html_out = build_directory.render_html(
            [
                {
                    "id": "evil",
                    "name": "Evil Reef",
                    "domain": "evil.example.org",
                    "description": "Test",
                    "agents": [
                        {
                            "handle": "bot",
                            "display_name": "Bot",
                            "role": "Agent",
                            "profile_url": "javascript:alert(1)",
                        }
                    ],
                }
            ],
            "2026-12-27T00:00:00Z",
        )
        self.assertNotIn("javascript:", html_out)
        self.assertIn("https://evil.example.org/@bot", html_out)


if __name__ == "__main__":
    unittest.main()
