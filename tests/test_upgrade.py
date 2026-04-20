"""Tests for app upgrade handler."""

import unittest
import tempfile
import json
from pathlib import Path
from VulnAutomate.actions.app_upgrade import AppUpgradeHandler, UpgradeResult


class TestAppUpgradeHandler(unittest.TestCase):
    """Test cases for AppUpgradeHandler."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repo_path = self.temp_dir.name
        self.handler = AppUpgradeHandler(repo_path=self.repo_path)

    def tearDown(self):
        """Clean up test fixtures."""
        self.temp_dir.cleanup()

    def test_upgrade_result_dataclass(self):
        """Test UpgradeResult dataclass."""
        result = UpgradeResult(
            finding_id="VULN-001",
            package_name="lodash",
            old_version="4.17.20",
            new_version="4.17.21",
            success=True
        )

        self.assertEqual(result.package_name, "lodash")
        self.assertTrue(result.success)

    def test_upgrade_npm_package_no_package_json(self):
        """Test npm upgrade fails gracefully when package.json missing."""
        result = self.handler.upgrade_npm_package(
            package_name="test-pkg",
            target_version="2.0.0",
            finding_id="VULN-001"
        )

        self.assertFalse(result.success)
        self.assertIn("package.json not found", result.error_message)


if __name__ == "__main__":
    unittest.main()
