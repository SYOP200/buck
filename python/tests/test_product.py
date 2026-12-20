import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from buck.models import available_models, default_model
from buck.antlers import discover_antlers


class ProductTests(unittest.TestCase):
    def test_default_model_is_qwen(self):
        self.assertIn("qwen", default_model())

    def test_model_profiles(self):
        self.assertGreaterEqual(len(available_models()), 3)

    def test_antler_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "plugin.json").write_text('{"name":"test","enabled":false}')
            found = list(discover_antlers(root))
        self.assertEqual(found[0]["name"], "test")


if __name__ == "__main__":
    unittest.main()
