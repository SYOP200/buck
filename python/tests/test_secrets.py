import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

try:
    from cryptography.fernet import Fernet
except ImportError:
    Fernet = None


@unittest.skipUnless(Fernet, "cryptography optional dependency not installed")
class SecretsTests(unittest.TestCase):
    def test_round_trip(self):
        from buck.secrets import decrypt_config, encrypt_config

        encrypted = encrypt_config("BUCK_MODEL=qwen3:8b", "test-passphrase")
        self.assertEqual(decrypt_config(encrypted, "test-passphrase"), "BUCK_MODEL=qwen3:8b")


if __name__ == "__main__":
    unittest.main()
