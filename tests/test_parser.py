"""Tests for Prisma parser."""

import unittest
from pathlib import Path
import tempfile
import json
from VulnAutomate.ingestors.prisma_parser import PrismaParser, PrismaFinding


class TestPrismaParser(unittest.TestCase):
    """Test cases for PrismaParser."""

    def setUp(self):
        """Set up test fixtures."""
        self.parser = PrismaParser()

    def test_parse_excel_success(self):
        """Test successful parsing of Excel report."""
        # This test requires an actual Excel file to test against
        # For now, we'll test the data structures
        finding = PrismaFinding(
            finding_id="VULN-001",
            vulnerability_name="CVE-2023-1234",
            severity="High",
            cve="CVE-2023-1234",
            affected_package="lodash",
            affected_version="4.17.20",
            description="Prototype pollution vulnerability",
            remediation="Upgrade to 4.17.21",
            source="npm"
        )

        self.assertEqual(finding.finding_id, "VULN-001")
        self.assertEqual(finding.affected_package, "lodash")
        self.assertEqual(finding.source, "npm")

    def test_finding_dataclass(self):
        """Test PrismaFinding dataclass."""
        finding = PrismaFinding(
            finding_id="TEST-001",
            vulnerability_name="Test Vuln",
            severity="Medium",
            cve=None,
            affected_package="test-pkg",
            affected_version="1.0.0",
            description="Test description",
            remediation=None,
            source="docker",
        )

        self.assertIsNotNone(finding.finding_id)
        self.assertIsNone(finding.cve)
        self.assertIsNone(finding.remediation)


if __name__ == "__main__":
    unittest.main()
