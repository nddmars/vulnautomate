"""Tests for Jira ticket creator."""

import unittest
from VulnAutomate.actions.jira_ticket_creator import JiraTicketCreator, JiraTicket


class TestJiraTicketCreator(unittest.TestCase):
    """Test cases for JiraTicketCreator."""

    def setUp(self):
        """Set up test fixtures."""
        self.creator = JiraTicketCreator(
            jira_url="https://test.atlassian.net",
            username="test@example.com",
            api_token="test-token",
            project_key="TEST"
        )

    def test_ticket_dataclass(self):
        """Test JiraTicket dataclass."""
        ticket = JiraTicket(
            finding_id="VULN-001",
            title="Infrastructure Vulnerability",
            description="Test description",
            priority="High"
        )

        self.assertEqual(ticket.finding_id, "VULN-001")
        self.assertEqual(ticket.priority, "High")

    def test_severity_to_priority_mapping(self):
        """Test severity to priority mapping."""
        self.assertEqual(self.creator._map_severity_to_priority("critical"), "Highest")
        self.assertEqual(self.creator._map_severity_to_priority("high"), "High")
        self.assertEqual(self.creator._map_severity_to_priority("medium"), "Medium")
        self.assertEqual(self.creator._map_severity_to_priority("low"), "Low")


if __name__ == "__main__":
    unittest.main()
