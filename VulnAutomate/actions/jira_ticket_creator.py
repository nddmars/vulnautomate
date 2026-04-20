"""Jira ticket creator - auto-creates tickets for infrastructure issues."""

from dataclasses import dataclass
from typing import Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class JiraTicket:
    """Represents a Jira ticket."""

    ticket_id: Optional[str] = None
    finding_id: str = ""
    title: str = ""
    description: str = ""
    priority: str = "Medium"
    assignee_team: str = ""
    created_at: Optional[datetime] = None
    ticket_url: Optional[str] = None


class JiraTicketCreator:
    """Creates Jira tickets for infrastructure vulnerabilities."""

    def __init__(self, jira_url: str, username: str, api_token: str, project_key: str):
        """
        Initialize Jira ticket creator.

        Args:
            jira_url: Base URL of Jira instance (e.g., https://company.atlassian.net)
            username: Jira username/email
            api_token: Jira API token
            project_key: Jira project key (e.g., INFRA)
        """
        self.jira_url = jira_url
        self.username = username
        self.api_token = api_token
        self.project_key = project_key

    def create_ticket(self, finding_id: str, vulnerability_name: str,
                     description: str, severity: str,
                     affected_component: str, assignee_team: str) -> JiraTicket:
        """
        Create a Jira ticket for an infrastructure vulnerability.

        Args:
            finding_id: Prisma finding ID
            vulnerability_name: Name of vulnerability
            description: Full description
            severity: Severity level (Critical, High, Medium, Low)
            affected_component: Infrastructure component affected
            assignee_team: Team to assign ticket to

        Returns:
            JiraTicket with creation details
        """
        try:
            # Map Prisma severity to Jira priority
            priority = self._map_severity_to_priority(severity)

            # Format ticket
            title = f"[{finding_id}] Infrastructure Vulnerability: {vulnerability_name}"
            ticket_description = self._format_description(
                finding_id, vulnerability_name, description, affected_component
            )

            logger.info(f"Creating Jira ticket for {finding_id}: {vulnerability_name}")

            ticket = JiraTicket(
                finding_id=finding_id,
                title=title,
                description=ticket_description,
                priority=priority,
                assignee_team=assignee_team,
                created_at=datetime.now(),
            )

            # Would call Jira API here to actually create the ticket
            ticket_id = self._post_to_jira(ticket)

            if ticket_id:
                ticket.ticket_id = ticket_id
                ticket.ticket_url = f"{self.jira_url}/browse/{ticket_id}"
                logger.info(f"Created Jira ticket {ticket_id}")

            return ticket

        except Exception as e:
            logger.error(f"Failed to create Jira ticket for {finding_id}: {e}")
            raise

    def _map_severity_to_priority(self, severity: str) -> str:
        """Map Prisma severity level to Jira priority."""
        severity_map = {
            "critical": "Highest",
            "high": "High",
            "medium": "Medium",
            "low": "Low",
        }
        return severity_map.get(severity.lower(), "Medium")

    def _format_description(self, finding_id: str, vulnerability_name: str,
                           description: str, affected_component: str) -> str:
        """Format ticket description."""
        return f"""h3. Vulnerability Details

*Finding ID:* {finding_id}
*Vulnerability:* {vulnerability_name}
*Affected Component:* {affected_component}

h3. Description
{description}

h3. Action Required
Please review and remediate this infrastructure vulnerability. Security team has prioritized this through automated scanning.

h3. Labels
security, vulnerability, infrastructure, auto-created
"""

    def _post_to_jira(self, ticket: JiraTicket) -> Optional[str]:
        """
        Post ticket to Jira API.
        (Stub - requires Jira API integration)
        """
        # This would call the Jira REST API to create the issue
        logger.info(f"Would POST to Jira: {ticket.title}")
        return None  # Placeholder
