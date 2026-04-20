"""Tests for configuration."""

import unittest
import tempfile
import json
import os
from VulnAutomate.utils.config import Config, ConfigLoader


class TestConfig(unittest.TestCase):
    """Test cases for configuration."""

    def test_config_dataclass(self):
        """Test Config dataclass."""
        config = Config(
            anthropic_api_key="test-key",
            repo_path="./test-repo",
            output_dir="./output"
        )

        self.assertEqual(config.anthropic_api_key, "test-key")
        self.assertEqual(config.repo_path, "./test-repo")

    def test_config_from_file(self):
        """Test loading config from file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_data = {
                "anthropic_api_key": "test-key",
                "repo_path": "./test-repo",
                "output_dir": "./output"
            }
            json.dump(config_data, f)
            config_file = f.name

        try:
            config = ConfigLoader.from_file(config_file)
            self.assertEqual(config.anthropic_api_key, "test-key")
            self.assertEqual(config.repo_path, "./test-repo")
        finally:
            os.unlink(config_file)

    def test_config_from_env(self):
        """Test loading config from environment."""
        os.environ['ANTHROPIC_API_KEY'] = 'env-key'
        os.environ['APP_REPO_PATH'] = './env-repo'

        try:
            config = ConfigLoader.from_env()
            self.assertEqual(config.anthropic_api_key, 'env-key')
            self.assertEqual(config.repo_path, './env-repo')
        finally:
            os.environ.pop('ANTHROPIC_API_KEY', None)
            os.environ.pop('APP_REPO_PATH', None)


if __name__ == "__main__":
    unittest.main()
