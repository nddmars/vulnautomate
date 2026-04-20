"""Configuration management for VulnAutomate."""

import os
import json
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class Config:
    """VulnAutomate configuration."""

    # API Keys
    anthropic_api_key: str
    github_token: Optional[str] = None
    jira_url: Optional[str] = None
    jira_username: Optional[str] = None
    jira_api_token: Optional[str] = None

    # Paths
    repo_path: str = "."
    output_dir: str = "./output"

    # Jira
    jira_project_key: str = "INFRA"

    # Application
    log_level: str = "INFO"


class ConfigLoader:
    """Loads configuration from environment variables or config file."""

    @staticmethod
    def from_env() -> Config:
        """Load configuration from environment variables."""
        return Config(
            anthropic_api_key=os.getenv('ANTHROPIC_API_KEY', ''),
            github_token=os.getenv('GITHUB_TOKEN'),
            jira_url=os.getenv('JIRA_URL'),
            jira_username=os.getenv('JIRA_USERNAME'),
            jira_api_token=os.getenv('JIRA_API_TOKEN'),
            repo_path=os.getenv('APP_REPO_PATH', '.'),
            output_dir=os.getenv('OUTPUT_DIR', './output'),
            jira_project_key=os.getenv('JIRA_PROJECT_KEY', 'INFRA'),
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
        )

    @staticmethod
    def from_file(config_path: str) -> Config:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)

            return Config(
                anthropic_api_key=data.get('anthropic_api_key', ''),
                github_token=data.get('github_token'),
                jira_url=data.get('jira_url'),
                jira_username=data.get('jira_username'),
                jira_api_token=data.get('jira_api_token'),
                repo_path=data.get('repo_path', '.'),
                output_dir=data.get('output_dir', './output'),
                jira_project_key=data.get('jira_project_key', 'INFRA'),
                log_level=data.get('log_level', 'INFO'),
            )
        except Exception as e:
            logger.error(f"Failed to load config from {config_path}: {e}")
            raise

    @staticmethod
    def from_env_or_file(config_path: Optional[str] = None) -> Config:
        """Load configuration from file (if provided) or environment variables."""
        if config_path and Path(config_path).exists():
            return ConfigLoader.from_file(config_path)
        else:
            return ConfigLoader.from_env()
