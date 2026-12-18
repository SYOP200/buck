import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from buck.cli import _host


class HostValidationTests(unittest.TestCase):
    def test_accepts_ipv4_and_dns_name(self):
        self.assertEqual(_host("127.0.0.1"), "127.0.0.1")
        self.assertEqual(_host("example.com"), "example.com")

    def test_rejects_shell_metacharacters_and_spaces(self):
        for value in ("example.com;touch", "example com", ""):
            with self.assertRaises(Exception):
                _host(value)


if __name__ == "__main__":
    unittest.main()
