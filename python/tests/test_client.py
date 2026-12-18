import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1]))

from buck.client import AgentClient


class ClientTests(unittest.TestCase):
    @patch("buck.client.httpx.Client")
    def test_health(self, client_class):
        client_class.return_value.__enter__.return_value.get.return_value.json.return_value = {"ok": True}
        client_class.return_value.__enter__.return_value.get.return_value.raise_for_status.return_value = None

        self.assertEqual(AgentClient("http://localhost:8080").health(), {"ok": True})

    def test_url_must_include_scheme(self):
        with self.assertRaises(ValueError):
            AgentClient("localhost:8080")


if __name__ == "__main__":
    unittest.main()

