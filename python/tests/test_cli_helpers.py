import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from buck.cli import _host, append_session


class HostValidationTests(unittest.TestCase):
    def test_accepts_ipv4_and_dns_name(self):
        self.assertEqual(_host("127.0.0.1"), "127.0.0.1")
        self.assertEqual(_host("example.com"), "example.com")

    def test_rejects_shell_metacharacters_and_spaces(self):
        for value in ("example.com;touch", "example com", ""):
            with self.assertRaises(Exception):
                _host(value)

    def test_appends_session_record(self):
        import os
        import tempfile
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"BUCK_SESSION_DIR": directory}):
            append_session("user", "hello")
            records = (Path(directory) / "default.jsonl").read_text()
        self.assertIn('"role": "user"', records)
        self.assertIn('"content": "hello"', records)


if __name__ == "__main__":
    unittest.main()
