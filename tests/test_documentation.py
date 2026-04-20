"""Tests for documentation handler."""

import unittest
import tempfile
import json
from pathlib import Path
from VulnAutomate.actions.documentation import DocumentationHandler, DocumentedIssue


class TestDocumentationHandler(unittest.TestCase):
    """Test cases for DocumentationHandler."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.output_dir = self.temp_dir.name
        self.handler = DocumentationHandler(output_dir=self.output_dir)

    def tearDown(self):
        """Clean up test fixtures."""
        self.temp_dir.cleanup()

    def test_documented_issue_dataclass(self):
        """Test DocumentedIssue dataclass."""
        from datetime import datetime
        issue = DocumentedIssue(
            finding_id="VULN-001",
            vulnerability_name="CVE-2023-1234",
            affected_package="test-pkg",
            affected_version="1.0.0",
            severity="High",
            description="Test description",
            reason_no_fix="No fix available",
            documented_at=datetime.now()
        )

        self.assertEqual(issue.finding_id, "VULN-001")
        self.assertEqual(issue.severity, "High")

    def test_document_no_fix_issue(self):
        """Test documenting a no-fix issue."""
        from datetime import datetime
        issue = self.handler.document_no_fix_issue(
            finding_id="TEST-001",
            vulnerability_name="Test Vulnerability",
            affected_package="test-pkg",
            affected_version="1.0.0",
            severity="Medium",
            description="Test description",
            reason="Test reason"
        )

        self.assertEqual(issue.finding_id, "TEST-001")
        self.assertIsNotNone(issue.documented_at)

    def test_get_documented_issues(self):
        """Test retrieving documented issues."""
        self.handler.document_no_fix_issue(
            finding_id="TEST-001",
            vulnerability_name="Test Vulnerability",
            affected_package="test-pkg",
            affected_version="1.0.0",
            severity="High",
            description="Test description",
        )

        issues = self.handler.get_documented_issues()
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].finding_id, "TEST-001")


if __name__ == "__main__":
    unittest.main()
