"""Documentation handler - logs vulnerabilities with no available fixes."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class DocumentedIssue:
    """A documented vulnerability issue with no available fix."""

    finding_id: str
    vulnerability_name: str
    affected_package: str
    affected_version: str
    severity: str
    description: str
    reason_no_fix: str  # Why no fix is available (COTS, maintainer lag, etc.)
    documented_at: datetime


class DocumentationHandler:
    """Documents vulnerabilities that have no available fix."""

    def __init__(self, output_dir: str):
        """
        Initialize documentation handler.

        Args:
            output_dir: Directory to store documented issues
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def document_no_fix_issue(self, finding_id: str, vulnerability_name: str,
                             affected_package: str, affected_version: str,
                             severity: str, description: str,
                             reason: str = "No fix available from vendor/maintainer") -> DocumentedIssue:
        """
        Document a vulnerability that cannot be fixed.

        Args:
            finding_id: Prisma finding ID
            vulnerability_name: Name of vulnerability
            affected_package: Package affected
            affected_version: Version affected
            severity: Severity level
            description: Full description
            reason: Reason why no fix is available

        Returns:
            DocumentedIssue with documentation details
        """
        try:
            issue = DocumentedIssue(
                finding_id=finding_id,
                vulnerability_name=vulnerability_name,
                affected_package=affected_package,
                affected_version=affected_version,
                severity=severity,
                description=description,
                reason_no_fix=reason,
                documented_at=datetime.now(),
            )

            # Write to JSON file
            self._write_issue(issue)

            # Append to aggregated log
            self._append_to_log(issue)

            logger.info(f"Documented no-fix issue {finding_id}: {vulnerability_name}")
            return issue

        except Exception as e:
            logger.error(f"Failed to document issue {finding_id}: {e}")
            raise

    def _write_issue(self, issue: DocumentedIssue) -> None:
        """Write individual issue to JSON file."""
        filename = f"{issue.finding_id}_{issue.affected_package.replace('/', '_')}.json"
        filepath = self.output_dir / filename

        issue_data = {
            'finding_id': issue.finding_id,
            'vulnerability_name': issue.vulnerability_name,
            'affected_package': issue.affected_package,
            'affected_version': issue.affected_version,
            'severity': issue.severity,
            'description': issue.description,
            'reason_no_fix': issue.reason_no_fix,
            'documented_at': issue.documented_at.isoformat(),
            'status': 'AWAITING_FIX',
        }

        with open(filepath, 'w') as f:
            json.dump(issue_data, f, indent=2)

        logger.debug(f"Wrote documented issue to {filepath}")

    def _append_to_log(self, issue: DocumentedIssue) -> None:
        """Append issue to aggregated COTS/no-fix log."""
        log_filepath = self.output_dir / "no_fix_issues.jsonl"

        issue_line = {
            'finding_id': issue.finding_id,
            'vulnerability_name': issue.vulnerability_name,
            'affected_package': issue.affected_package,
            'affected_version': issue.affected_version,
            'severity': issue.severity,
            'reason_no_fix': issue.reason_no_fix,
            'documented_at': issue.documented_at.isoformat(),
        }

        with open(log_filepath, 'a') as f:
            f.write(json.dumps(issue_line) + '\n')

        logger.debug(f"Appended to {log_filepath}")

    def get_documented_issues(self, severity_filter: Optional[str] = None) -> list[DocumentedIssue]:
        """
        Retrieve documented issues.

        Args:
            severity_filter: Optional severity level to filter by

        Returns:
            List of DocumentedIssue objects
        """
        issues = []

        for json_file in self.output_dir.glob("*.json"):
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)

                if severity_filter and data['severity'].lower() != severity_filter.lower():
                    continue

                issue = DocumentedIssue(
                    finding_id=data['finding_id'],
                    vulnerability_name=data['vulnerability_name'],
                    affected_package=data['affected_package'],
                    affected_version=data['affected_version'],
                    severity=data['severity'],
                    description=data['description'],
                    reason_no_fix=data['reason_no_fix'],
                    documented_at=datetime.fromisoformat(data['documented_at']),
                )
                issues.append(issue)
            except Exception as e:
                logger.error(f"Failed to read {json_file}: {e}")

        return issues
