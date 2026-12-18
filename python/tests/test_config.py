import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from buck.config import AgentConfig, Capabilities


class ConfigTests(unittest.TestCase):
    def test_capabilities_default_to_disabled(self):
        capabilities = Capabilities()
        self.assertFalse(capabilities.shell)
        self.assertFalse(capabilities.filesystem)
        self.assertFalse(capabilities.network)

    def test_agent_defaults(self):
        config = AgentConfig()
        self.assertEqual(config.backend_url, "http://localhost:8080")
        self.assertEqual(config.model, "local-default")

    def test_environment_configuration(self):
        import os
        from unittest.mock import patch

        with patch.dict(os.environ, {
            "BUCK_BACKEND_URL": "http://127.0.0.1:9090",
            "BUCK_MODEL": "qwen-test",
            "BUCK_CAP_NETWORK": "true",
        }, clear=True):
            config = AgentConfig.from_env()

        self.assertEqual(config.backend_url, "http://127.0.0.1:9090")
        self.assertEqual(config.model, "qwen-test")
        self.assertTrue(config.capabilities.network)
        self.assertFalse(config.capabilities.shell)


if __name__ == "__main__":
    unittest.main()

