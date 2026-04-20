"""Prisma vulnerability report parser - ingests Excel exports."""

import pandas as pd
from dataclasses import dataclass
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class PrismaFinding:
    """Represents a single Prisma vulnerability finding."""

    finding_id: str
    vulnerability_name: str
    severity: str
    cve: Optional[str]
    affected_package: str
    affected_version: str
    description: str
    remediation: Optional[str]
    source: str  # e.g., "npm", "docker", "infrastructure"


class PrismaParser:
    """Parses Prisma Excel vulnerability reports into structured findings."""

    REQUIRED_COLUMNS = [
        'Finding ID', 'Vulnerability', 'Severity', 'Affected Package',
        'Affected Version', 'Description', 'Source'
    ]

    OPTIONAL_COLUMNS = {
        'CVE': None,
        'Remediation': None,
    }

    def parse_excel(self, filepath: str) -> List[PrismaFinding]:
        """
        Parse Prisma Excel report into findings.

        Args:
            filepath: Path to Prisma Excel export

        Returns:
            List of PrismaFinding objects
        """
        try:
            df = pd.read_excel(filepath)
            logger.info(f"Loaded Excel file with {len(df)} rows")

            # Validate required columns
            missing = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
            if missing:
                raise ValueError(f"Missing required columns: {missing}")

            findings = []
            for idx, row in df.iterrows():
                finding = PrismaFinding(
                    finding_id=str(row['Finding ID']),
                    vulnerability_name=str(row['Vulnerability']),
                    severity=str(row['Severity']),
                    cve=str(row.get('CVE', '')).strip() or None,
                    affected_package=str(row['Affected Package']),
                    affected_version=str(row['Affected Version']),
                    description=str(row['Description']),
                    remediation=str(row.get('Remediation', '')).strip() or None,
                    source=str(row['Source']).lower(),
                )
                findings.append(finding)

            logger.info(f"Parsed {len(findings)} findings from Excel")
            return findings

        except Exception as e:
            logger.error(f"Failed to parse Prisma Excel: {e}")
            raise

    def parse_csv(self, filepath: str) -> List[PrismaFinding]:
        """
        Parse Prisma CSV vulnerability report into findings.

        Args:
            filepath: Path to Prisma CSV export

        Returns:
            List of PrismaFinding objects
        """
        try:
            df = pd.read_csv(filepath)
            logger.info(f"Loaded CSV file with {len(df)} rows")

            # Validate required columns
            missing = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
            if missing:
                raise ValueError(f"Missing required columns: {missing}")

            findings = []
            for idx, row in df.iterrows():
                finding = PrismaFinding(
                    finding_id=str(row['Finding ID']),
                    vulnerability_name=str(row['Vulnerability']),
                    severity=str(row['Severity']),
                    cve=str(row.get('CVE', '')).strip() or None,
                    affected_package=str(row['Affected Package']),
                    affected_version=str(row['Affected Version']),
                    description=str(row['Description']),
                    remediation=str(row.get('Remediation', '')).strip() or None,
                    source=str(row['Source']).lower(),
                )
                findings.append(finding)

            logger.info(f"Parsed {len(findings)} findings from CSV")
            return findings

        except Exception as e:
            logger.error(f"Failed to parse Prisma CSV: {e}")
            raise
