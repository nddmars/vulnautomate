"""Application upgrade handler - bumps versions and creates PRs."""

from dataclasses import dataclass
from typing import Optional
import logging
import subprocess
import json
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class UpgradeResult:
    """Result of an application upgrade attempt."""

    finding_id: str
    package_name: str
    old_version: str
    new_version: str
    pr_url: Optional[str] = None
    success: bool = False
    error_message: Optional[str] = None


class AppUpgradeHandler:
    """Handles automated application dependency upgrades and PR creation."""

    def __init__(self, repo_path: str, github_token: Optional[str] = None):
        """
        Initialize upgrade handler.

        Args:
            repo_path: Path to application repository
            github_token: GitHub personal access token for PR creation
        """
        self.repo_path = Path(repo_path)
        self.github_token = github_token

    def upgrade_npm_package(self, package_name: str, target_version: str,
                           finding_id: str) -> UpgradeResult:
        """
        Upgrade an npm package and create a PR.

        Args:
            package_name: Name of npm package to upgrade
            target_version: Target version to upgrade to
            finding_id: Prisma finding ID for reference

        Returns:
            UpgradeResult with upgrade status
        """
        try:
            # Read current package.json
            package_json_path = self.repo_path / "package.json"
            if not package_json_path.exists():
                return UpgradeResult(
                    finding_id=finding_id,
                    package_name=package_name,
                    old_version="unknown",
                    new_version=target_version,
                    success=False,
                    error_message="package.json not found"
                )

            with open(package_json_path, 'r') as f:
                package_data = json.load(f)

            # Get old version
            old_version = package_data.get('dependencies', {}).get(package_name, "unknown")
            if old_version == "unknown":
                old_version = package_data.get('devDependencies', {}).get(package_name, "unknown")

            logger.info(f"Upgrading {package_name} from {old_version} to {target_version}")

            # Update package.json
            if 'dependencies' in package_data and package_name in package_data['dependencies']:
                package_data['dependencies'][package_name] = target_version
            elif 'devDependencies' in package_data and package_name in package_data['devDependencies']:
                package_data['devDependencies'][package_name] = target_version
            else:
                return UpgradeResult(
                    finding_id=finding_id,
                    package_name=package_name,
                    old_version=old_version,
                    new_version=target_version,
                    success=False,
                    error_message=f"{package_name} not found in dependencies"
                )

            # Write updated package.json
            with open(package_json_path, 'w') as f:
                json.dump(package_data, f, indent=2)

            logger.info(f"Updated {package_name} to {target_version}")

            # Create branch and commit
            branch_name = f"security/vuln-{finding_id}-{package_name}"
            pr_url = self._create_pr(package_name, target_version, old_version, finding_id, branch_name)

            return UpgradeResult(
                finding_id=finding_id,
                package_name=package_name,
                old_version=old_version,
                new_version=target_version,
                pr_url=pr_url,
                success=True
            )

        except Exception as e:
            logger.error(f"Failed to upgrade {package_name}: {e}")
            return UpgradeResult(
                finding_id=finding_id,
                package_name=package_name,
                old_version="unknown",
                new_version=target_version,
                success=False,
                error_message=str(e)
            )

    def upgrade_python_package(self, package_name: str, target_version: str,
                              finding_id: str) -> UpgradeResult:
        """
        Upgrade a Python package and create a PR.

        Args:
            package_name: Name of Python package to upgrade
            target_version: Target version to upgrade to
            finding_id: Prisma finding ID for reference

        Returns:
            UpgradeResult with upgrade status
        """
        try:
            # Check for requirements.txt or pyproject.toml
            requirements_path = self.repo_path / "requirements.txt"
            if not requirements_path.exists():
                return UpgradeResult(
                    finding_id=finding_id,
                    package_name=package_name,
                    old_version="unknown",
                    new_version=target_version,
                    success=False,
                    error_message="requirements.txt not found"
                )

            with open(requirements_path, 'r') as f:
                requirements = f.read()

            # Find and extract old version
            old_version = self._extract_version_from_requirements(requirements, package_name)

            logger.info(f"Upgrading {package_name} from {old_version} to {target_version}")

            # Update requirements.txt
            updated_requirements = self._update_requirement(requirements, package_name, target_version)

            with open(requirements_path, 'w') as f:
                f.write(updated_requirements)

            logger.info(f"Updated {package_name} to {target_version}")

            # Create branch and commit
            branch_name = f"security/vuln-{finding_id}-{package_name}"
            pr_url = self._create_pr(package_name, target_version, old_version, finding_id, branch_name)

            return UpgradeResult(
                finding_id=finding_id,
                package_name=package_name,
                old_version=old_version,
                new_version=target_version,
                pr_url=pr_url,
                success=True
            )

        except Exception as e:
            logger.error(f"Failed to upgrade {package_name}: {e}")
            return UpgradeResult(
                finding_id=finding_id,
                package_name=package_name,
                old_version="unknown",
                new_version=target_version,
                success=False,
                error_message=str(e)
            )

    def _extract_version_from_requirements(self, requirements: str, package_name: str) -> str:
        """Extract version of package from requirements.txt content."""
        for line in requirements.split('\n'):
            if line.strip().startswith(package_name):
                parts = line.split('==')
                if len(parts) > 1:
                    return parts[1].strip()
        return "unknown"

    def _update_requirement(self, requirements: str, package_name: str, new_version: str) -> str:
        """Update package version in requirements.txt content."""
        lines = []
        for line in requirements.split('\n'):
            if line.strip().startswith(package_name):
                lines.append(f"{package_name}=={new_version}")
            else:
                lines.append(line)
        return '\n'.join(lines)

    def _create_pr(self, package_name: str, new_version: str, old_version: str,
                   finding_id: str, branch_name: str) -> Optional[str]:
        """
        Create a pull request for the upgrade.
        (Stub - requires GitHub API integration)
        """
        # This would integrate with GitHub API to create a PR
        logger.info(f"Would create PR for {package_name}: {old_version} -> {new_version}")
        return None  # Placeholder
