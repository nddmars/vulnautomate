"""Tests for vulnerability classifier."""

import unittest
from unittest.mock import Mock
from VulnAutomate.classifier.vulnerability_classifier import VulnerabilityClassifier, ClassificationResult


class TestVulnerabilityClassifier(unittest.TestCase):
    """Test cases for VulnerabilityClassifier."""

    def setUp(self):
        """Set up test fixtures."""
        # Mock LLM provider
        self.mock_provider = Mock()
        self.classifier = VulnerabilityClassifier(llm_provider=self.mock_provider)

    def test_classification_result(self):
        """Test ClassificationResult dataclass."""
        result = ClassificationResult(
            finding_id="VULN-001",
            classification="APPLICATION",
            confidence=0.95,
            reasoning="This is an application dependency",
            fix_available=True
        )

        self.assertEqual(result.finding_id, "VULN-001")
        self.assertEqual(result.classification, "APPLICATION")
        self.assertGreaterEqual(result.confidence, 0.0)
        self.assertLessEqual(result.confidence, 1.0)

    def test_classification_infrastructure(self):
        """Test infrastructure classification."""
        result = ClassificationResult(
            finding_id="INFRA-001",
            classification="INFRASTRUCTURE",
            confidence=0.88,
            reasoning="This is an infrastructure vulnerability",
            fix_available=None
        )

        self.assertEqual(result.classification, "INFRASTRUCTURE")
        self.assertIsNone(result.fix_available)


if __name__ == "__main__":
    unittest.main()
