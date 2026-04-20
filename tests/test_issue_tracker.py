"""Tests for issue tracking."""

import unittest
import tempfile
from datetime import datetime
from VulnAutomate.issue_tracker import (
    Issue, IssueStatus, IssueSource, SQLiteIssueStore, IssueHistory
)


class TestIssueTracking(unittest.TestCase):
    """Test issue tracking functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.store = SQLiteIssueStore(self.temp_db.name)

    def test_create_issue(self):
        """Test creating an issue."""
        issue = Issue(
            issue_id="TEST-001",
            source=IssueSource.PRISMA.value,
            finding_id="VULN-001",
            vulnerability_name="Test Vulnerability",
            affected_component="test-pkg",
            affected_version="1.0.0",
            severity="High",
            status=IssueStatus.OPEN.value
        )

        self.assertEqual(issue.issue_id, "TEST-001")
        self.assertEqual(issue.status, IssueStatus.OPEN.value)

    def test_add_and_get_issue(self):
        """Test adding and retrieving an issue."""
        issue = Issue(
            issue_id="TEST-002",
            source=IssueSource.PRISMA.value,
            finding_id="VULN-002",
            vulnerability_name="Test Vuln",
            affected_component="test-pkg",
            affected_version="2.0.0",
            severity="Medium"
        )

        result = self.store.add_issue(issue)
        self.assertTrue(result)

        retrieved = self.store.get_issue("TEST-002")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.finding_id, "VULN-002")

    def test_update_issue_status(self):
        """Test updating issue status."""
        issue = Issue(
            issue_id="TEST-003",
            source=IssueSource.PRISMA.value,
            finding_id="VULN-003",
            vulnerability_name="Test",
            affected_component="pkg",
            affected_version="1.0",
            severity="Low"
        )

        self.store.add_issue(issue)
        result = self.store.update_status("TEST-003", IssueStatus.RESOLVED.value, "Fixed in 1.1")
        self.assertTrue(result)

    def test_get_statistics(self):
        """Test getting issue statistics."""
        for i in range(3):
            issue = Issue(
                issue_id=f"STAT-{i}",
                source=IssueSource.PRISMA.value,
                finding_id=f"VULN-STAT-{i}",
                vulnerability_name="Test",
                affected_component="pkg",
                affected_version="1.0",
                severity="High" if i < 2 else "Low"
            )
            self.store.add_issue(issue)

        stats = self.store.get_statistics()
        self.assertEqual(stats["total_issues"], 3)
        self.assertIn("by_severity", stats)


if __name__ == "__main__":
    unittest.main()
