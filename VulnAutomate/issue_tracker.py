"""Issue tracking and persistence layer."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import Optional, List
from datetime import datetime
from enum import Enum
import json
import logging
from pathlib import Path
import sqlite3

logger = logging.getLogger(__name__)


class IssueStatus(Enum):
    """Issue status enumeration."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    WAIVED = "waived"
    DUPLICATE = "duplicate"
    CLOSED = "closed"


class IssueSource(Enum):
    """Issue source enumeration."""
    PRISMA = "prisma"
    QUALYS = "qualys"
    SNYK = "snyk"
    CHECKMARX = "checkmarx"
    OTHER = "other"


@dataclass
class IssueHistory:
    """History entry for an issue."""
    timestamp: datetime
    status: str
    notes: Optional[str] = None
    actor: Optional[str] = None


@dataclass
class Issue:
    """Tracked vulnerability issue."""
    issue_id: str
    source: str  # PRISMA, QUALYS, etc.
    finding_id: str  # From scanning tool
    vulnerability_name: str
    affected_component: str
    affected_version: str
    severity: str
    cve: Optional[str] = None
    description: Optional[str] = None
    status: str = IssueStatus.OPEN.value
    created_at: Optional[datetime] = None
    last_updated: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    assigned_to: Optional[str] = None
    jira_ticket: Optional[str] = None
    pr_url: Optional[str] = None
    history: List[IssueHistory] = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now()
        if not self.last_updated:
            self.last_updated = datetime.now()
        if not self.history:
            self.history = []


class IssueStore(ABC):
    """Abstract base class for issue storage."""

    @abstractmethod
    def add_issue(self, issue: Issue) -> bool:
        """Add or update an issue."""
        pass

    @abstractmethod
    def get_issue(self, issue_id: str) -> Optional[Issue]:
        """Get issue by ID."""
        pass

    @abstractmethod
    def update_status(self, issue_id: str, status: str, notes: Optional[str] = None) -> bool:
        """Update issue status."""
        pass

    @abstractmethod
    def get_issues_by_status(self, status: str) -> List[Issue]:
        """Get all issues with a specific status."""
        pass

    @abstractmethod
    def get_issues_by_component(self, component: str) -> List[Issue]:
        """Get all issues for a component."""
        pass


class SQLiteIssueStore(IssueStore):
    """SQLite-based issue storage."""

    def __init__(self, db_path: str = "./vuln_issues.db"):
        """
        Initialize SQLite issue store.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Issues table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS issues (
                issue_id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                finding_id TEXT NOT NULL,
                vulnerability_name TEXT NOT NULL,
                affected_component TEXT NOT NULL,
                affected_version TEXT NOT NULL,
                severity TEXT NOT NULL,
                cve TEXT,
                description TEXT,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP,
                last_updated TIMESTAMP,
                resolved_at TIMESTAMP,
                assigned_to TEXT,
                jira_ticket TEXT,
                pr_url TEXT,
                UNIQUE(source, finding_id)
            )
        """)

        # Issue history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS issue_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                issue_id TEXT NOT NULL,
                timestamp TIMESTAMP,
                status TEXT,
                notes TEXT,
                actor TEXT,
                FOREIGN KEY(issue_id) REFERENCES issues(issue_id)
            )
        """)

        conn.commit()
        conn.close()
        logger.info(f"Initialized SQLite database at {self.db_path}")

    def add_issue(self, issue: Issue) -> bool:
        """Add or update an issue."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO issues (
                    issue_id, source, finding_id, vulnerability_name,
                    affected_component, affected_version, severity, cve,
                    description, status, created_at, last_updated,
                    resolved_at, assigned_to, jira_ticket, pr_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                issue.issue_id, issue.source, issue.finding_id,
                issue.vulnerability_name, issue.affected_component,
                issue.affected_version, issue.severity, issue.cve,
                issue.description, issue.status, issue.created_at,
                issue.last_updated, issue.resolved_at, issue.assigned_to,
                issue.jira_ticket, issue.pr_url
            ))

            # Record history
            if issue.history:
                for hist in issue.history:
                    cursor.execute("""
                        INSERT INTO issue_history (issue_id, timestamp, status, notes, actor)
                        VALUES (?, ?, ?, ?, ?)
                    """, (issue.issue_id, hist.timestamp, hist.status, hist.notes, hist.actor))

            conn.commit()
            conn.close()
            logger.debug(f"Added/updated issue {issue.issue_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to add issue: {e}")
            return False

    def get_issue(self, issue_id: str) -> Optional[Issue]:
        """Get issue by ID."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM issues WHERE issue_id = ?
            """, (issue_id,))

            row = cursor.fetchone()
            if not row:
                return None

            # Get history
            cursor.execute("""
                SELECT timestamp, status, notes, actor FROM issue_history
                WHERE issue_id = ? ORDER BY timestamp
            """, (issue_id,))

            history = [
                IssueHistory(row[0], row[1], row[2], row[3])
                for row in cursor.fetchall()
            ]

            conn.close()

            return Issue(
                issue_id=row[0],
                source=row[1],
                finding_id=row[2],
                vulnerability_name=row[3],
                affected_component=row[4],
                affected_version=row[5],
                severity=row[6],
                cve=row[7],
                description=row[8],
                status=row[9],
                created_at=row[10],
                last_updated=row[11],
                resolved_at=row[12],
                assigned_to=row[13],
                jira_ticket=row[14],
                pr_url=row[15],
                history=history
            )

        except Exception as e:
            logger.error(f"Failed to get issue {issue_id}: {e}")
            return None

    def update_status(self, issue_id: str, status: str, notes: Optional[str] = None,
                     actor: Optional[str] = None) -> bool:
        """Update issue status."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE issues SET status = ?, last_updated = ? WHERE issue_id = ?
            """, (status, datetime.now(), issue_id))

            # Record history
            cursor.execute("""
                INSERT INTO issue_history (issue_id, timestamp, status, notes, actor)
                VALUES (?, ?, ?, ?, ?)
            """, (issue_id, datetime.now(), status, notes, actor))

            conn.commit()
            conn.close()
            logger.info(f"Updated issue {issue_id} to status {status}")
            return True

        except Exception as e:
            logger.error(f"Failed to update issue {issue_id}: {e}")
            return False

    def get_issues_by_status(self, status: str) -> List[Issue]:
        """Get all issues with a specific status."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT issue_id FROM issues WHERE status = ?
            """, (status,))

            issue_ids = [row[0] for row in cursor.fetchall()]
            conn.close()

            return [self.get_issue(iid) for iid in issue_ids if self.get_issue(iid)]

        except Exception as e:
            logger.error(f"Failed to get issues by status {status}: {e}")
            return []

    def get_issues_by_component(self, component: str) -> List[Issue]:
        """Get all issues for a component."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT issue_id FROM issues WHERE affected_component = ?
            """, (component,))

            issue_ids = [row[0] for row in cursor.fetchall()]
            conn.close()

            return [self.get_issue(iid) for iid in issue_ids if self.get_issue(iid)]

        except Exception as e:
            logger.error(f"Failed to get issues for component {component}: {e}")
            return []

    def get_statistics(self) -> dict:
        """Get issue statistics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM issues")
            total = cursor.fetchone()[0]

            cursor.execute("SELECT status, COUNT(*) FROM issues GROUP BY status")
            status_counts = {row[0]: row[1] for row in cursor.fetchall()}

            cursor.execute("SELECT severity, COUNT(*) FROM issues GROUP BY severity")
            severity_counts = {row[0]: row[1] for row in cursor.fetchall()}

            conn.close()

            return {
                "total_issues": total,
                "by_status": status_counts,
                "by_severity": severity_counts
            }

        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}
