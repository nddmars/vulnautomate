"""Main orchestration engine for VulnAutomate - ties all components together."""

import logging
from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path

from VulnAutomate.ingestors.prisma_parser import PrismaParser, PrismaFinding
from VulnAutomate.classifier.vulnerability_classifier import VulnerabilityClassifier, ClassificationResult
from VulnAutomate.actions.app_upgrade import AppUpgradeHandler
from VulnAutomate.actions.jira_ticket_creator import JiraTicketCreator
from VulnAutomate.actions.documentation import DocumentationHandler
from VulnAutomate.utils.config import Config
from VulnAutomate.llm_providers import LLMProviderFactory
from VulnAutomate.app_registry import AppRegistry
from VulnAutomate.issue_tracker import SQLiteIssueStore, Issue, IssueSource

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    """Result of processing a single vulnerability finding."""

    finding_id: str
    classification: Optional[str] = None
    action_taken: Optional[str] = None
    status: str = "PENDING"  # PENDING, SUCCESS, FAILED
    details: Optional[str] = None


class VulnAutomatePipeline:
    """Main orchestration pipeline for vulnerability automation."""

    def __init__(self, config: Config):
        """
        Initialize the automation pipeline.

        Args:
            config: VulnAutomate configuration
        """
        self.config = config
        self.parser = PrismaParser()

        # Initialize LLM provider
        llm_provider = LLMProviderFactory.create(config.llm)
        self.classifier = VulnerabilityClassifier(llm_provider=llm_provider)

        self.upgrade_handler = AppUpgradeHandler(repo_path=config.repo_path,
                                                  github_token=config.github_token)
        self.doc_handler = DocumentationHandler(output_dir=config.output_dir)

        # Initialize issue tracking
        self.issue_store = SQLiteIssueStore(config.database.name)

        # Load app registry
        self.app_registry = None
        if Path(config.app_registry_file).exists():
            try:
                self.app_registry = AppRegistry.load_from_file(config.app_registry_file)
                logger.info(f"Loaded app registry from {config.app_registry_file}")
            except Exception as e:
                logger.warning(f"Failed to load app registry: {e}")

        # Initialize Jira if configured
        self.jira_creator = None
        if config.jira_url and config.jira_username and config.jira_api_token:
            self.jira_creator = JiraTicketCreator(
                jira_url=config.jira_url,
                username=config.jira_username,
                api_token=config.jira_api_token,
                project_key=config.jira_project_key,
            )

    def process_prisma_report(self, report_path: str) -> List[PipelineResult]:
        """
        Process a complete Prisma vulnerability report.

        Args:
            report_path: Path to Prisma Excel or CSV report

        Returns:
            List of PipelineResult for each finding
        """
        logger.info(f"Starting pipeline processing for {report_path}")

        try:
            # Step 1: Parse Prisma report
            logger.info("Step 1: Parsing Prisma report...")
            if report_path.endswith('.xlsx'):
                findings = self.parser.parse_excel(report_path)
            elif report_path.endswith('.csv'):
                findings = self.parser.parse_csv(report_path)
            else:
                raise ValueError(f"Unsupported file format: {report_path}")

            logger.info(f"Parsed {len(findings)} findings")

            # Step 2: Process each finding
            results = []
            for finding in findings:
                result = self._process_finding(finding)
                results.append(result)

            # Log summary
            self._log_summary(results)

            return results

        except Exception as e:
            logger.error(f"Pipeline processing failed: {e}")
            raise

    def _process_finding(self, finding: PrismaFinding) -> PipelineResult:
        """
        Process a single vulnerability finding through the full pipeline.

        Args:
            finding: PrismaFinding to process

        Returns:
            PipelineResult with processing outcome
        """
        result = PipelineResult(finding_id=finding.finding_id)

        try:
            logger.info(f"Processing finding {finding.finding_id}: {finding.vulnerability_name}")

            # Step 2: AI Classification
            logger.debug(f"  - Classifying {finding.finding_id}...")
            classification = self.classifier.classify(
                finding_id=finding.finding_id,
                vulnerability_name=finding.vulnerability_name,
                description=finding.description,
                affected_package=finding.affected_package,
                remediation=finding.remediation,
            )

            result.classification = classification.classification

            # Step 3: Decision Engine
            if classification.classification == "APPLICATION":
                logger.debug(f"  - Application issue detected")
                result = self._handle_app_issue(finding, classification, result)

            elif classification.classification == "INFRASTRUCTURE":
                logger.debug(f"  - Infrastructure issue detected")
                result = self._handle_infra_issue(finding, result)

            else:
                result.status = "FAILED"
                result.details = f"Unknown classification: {classification.classification}"

            logger.info(f"Completed {finding.finding_id}: {result.status} - {result.action_taken}")

            return result

        except Exception as e:
            logger.error(f"Failed to process {finding.finding_id}: {e}")
            result.status = "FAILED"
            result.details = str(e)
            return result

    def _handle_app_issue(self, finding: PrismaFinding, classification: ClassificationResult,
                         result: PipelineResult) -> PipelineResult:
        """Handle application-layer vulnerability."""
        try:
            # Check if fix is available
            if classification.fix_available:
                logger.info(f"  - Fix available for {finding.affected_package}")

                # Extract target version (in real implementation, would query package registries)
                target_version = self._get_fix_version(finding)

                if target_version:
                    # Attempt upgrade
                    if finding.source == "npm":
                        upgrade_result = self.upgrade_handler.upgrade_npm_package(
                            package_name=finding.affected_package,
                            target_version=target_version,
                            finding_id=finding.finding_id,
                        )
                    elif finding.source == "pypi" or finding.source == "python":
                        upgrade_result = self.upgrade_handler.upgrade_python_package(
                            package_name=finding.affected_package,
                            target_version=target_version,
                            finding_id=finding.finding_id,
                        )
                    else:
                        upgrade_result = None

                    if upgrade_result and upgrade_result.success:
                        result.action_taken = f"UPGRADED: {finding.affected_package} {upgrade_result.old_version} → {upgrade_result.new_version}"
                        result.status = "SUCCESS"
                        if upgrade_result.pr_url:
                            result.details = f"PR: {upgrade_result.pr_url}"
                    else:
                        result.action_taken = "UPGRADE_FAILED"
                        result.status = "FAILED"
                        if upgrade_result:
                            result.details = upgrade_result.error_message
                else:
                    result.action_taken = "NO_TARGET_VERSION"
                    result.status = "FAILED"

            else:
                # No fix available - document it
                logger.info(f"  - No fix available for {finding.affected_package}")
                self.doc_handler.document_no_fix_issue(
                    finding_id=finding.finding_id,
                    vulnerability_name=finding.vulnerability_name,
                    affected_package=finding.affected_package,
                    affected_version=finding.affected_version,
                    severity=finding.severity,
                    description=finding.description,
                    reason="No fix available from vendor/maintainer"
                )
                result.action_taken = "DOCUMENTED: No fix available"
                result.status = "SUCCESS"

            return result

        except Exception as e:
            logger.error(f"Failed to handle app issue {finding.finding_id}: {e}")
            result.status = "FAILED"
            result.details = str(e)
            return result

    def _handle_infra_issue(self, finding: PrismaFinding, result: PipelineResult) -> PipelineResult:
        """Handle infrastructure-layer vulnerability."""
        try:
            if not self.jira_creator:
                logger.warning("Jira not configured - skipping ticket creation")
                result.action_taken = "JIRA_NOT_CONFIGURED"
                result.status = "FAILED"
                return result

            # Create Jira ticket
            logger.info(f"  - Creating Jira ticket for {finding.finding_id}")

            ticket = self.jira_creator.create_ticket(
                finding_id=finding.finding_id,
                vulnerability_name=finding.vulnerability_name,
                description=finding.description,
                severity=finding.severity,
                affected_component=finding.affected_package,
                assignee_team="Infrastructure",  # Could be more dynamic
            )

            if ticket.ticket_id:
                result.action_taken = f"TICKET_CREATED: {ticket.ticket_id}"
                result.status = "SUCCESS"
                if ticket.ticket_url:
                    result.details = ticket.ticket_url
            else:
                result.action_taken = "TICKET_CREATION_FAILED"
                result.status = "FAILED"

            return result

        except Exception as e:
            logger.error(f"Failed to handle infra issue {finding.finding_id}: {e}")
            result.status = "FAILED"
            result.details = str(e)
            return result

    def _get_fix_version(self, finding: PrismaFinding) -> Optional[str]:
        """
        Get target version for upgrade.
        (In real implementation, would query package registries for latest safe version)
        """
        # Placeholder: return None to indicate no fix found
        # Real implementation would check npm registry, PyPI, etc.
        return None

    def _log_summary(self, results: List[PipelineResult]) -> None:
        """Log summary of pipeline execution."""
        successful = len([r for r in results if r.status == "SUCCESS"])
        failed = len([r for r in results if r.status == "FAILED"])
        pending = len([r for r in results if r.status == "PENDING"])

        logger.info(f"""
========== PIPELINE SUMMARY ==========
Total findings:  {len(results)}
Successful:      {successful}
Failed:          {failed}
Pending:         {pending}
======================================
        """)
