"""Configuration management for VulnAutomate."""

import os
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """LLM provider configuration."""
    provider: str = "claude"  # claude, openai, google
    model: str = "claude-opus-4-6"
    api_key: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000


@dataclass
class DatabaseConfig:
    """Database configuration."""
    type: str = "sqlite"  # sqlite, postgresql, mysql
    host: Optional[str] = None
    port: Optional[int] = None
    name: str = "vuln_tracker.db"
    username: Optional[str] = None
    password: Optional[str] = None


@dataclass
class Config:
    """VulnAutomate configuration."""

    # LLM Configuration
    llm: LLMConfig = field(default_factory=LLMConfig)

    # Database Configuration
    database: DatabaseConfig = field(default_factory=DatabaseConfig)

    # GitHub
    github_token: Optional[str] = None

    # Jira
    jira_url: Optional[str] = None
    jira_username: Optional[str] = None
    jira_api_token: Optional[str] = None
    jira_project_key: str = "INFRA"

    # Application Registry
    app_registry_file: str = "./app_registry.json"

    # Paths
    repo_path: str = "."
    output_dir: str = "./output"

    # Application
    log_level: str = "INFO"

    # Additional config
    extra: Dict[str, Any] = field(default_factory=dict)


class ConfigLoader:
    """Loads configuration from environment variables, JSON, or YAML."""

    @staticmethod
    def from_env() -> Config:
        """Load configuration from environment variables."""
        llm = LLMConfig(
            provider=os.getenv('LLM_PROVIDER', 'claude'),
            model=os.getenv('LLM_MODEL', 'claude-opus-4-6'),
            api_key=os.getenv('LLM_API_KEY') or os.getenv('ANTHROPIC_API_KEY'),
            temperature=float(os.getenv('LLM_TEMPERATURE', '0.7')),
            max_tokens=int(os.getenv('LLM_MAX_TOKENS', '2000')),
        )

        database = DatabaseConfig(
            type=os.getenv('DB_TYPE', 'sqlite'),
            host=os.getenv('DB_HOST'),
            port=int(os.getenv('DB_PORT')) if os.getenv('DB_PORT') else None,
            name=os.getenv('DB_NAME', 'vuln_tracker.db'),
            username=os.getenv('DB_USERNAME'),
            password=os.getenv('DB_PASSWORD'),
        )

        return Config(
            llm=llm,
            database=database,
            github_token=os.getenv('GITHUB_TOKEN'),
            jira_url=os.getenv('JIRA_URL'),
            jira_username=os.getenv('JIRA_USERNAME'),
            jira_api_token=os.getenv('JIRA_API_TOKEN'),
            jira_project_key=os.getenv('JIRA_PROJECT_KEY', 'INFRA'),
            app_registry_file=os.getenv('APP_REGISTRY_FILE', './app_registry.json'),
            repo_path=os.getenv('APP_REPO_PATH', '.'),
            output_dir=os.getenv('OUTPUT_DIR', './output'),
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
        )

    @staticmethod
    def from_json(config_path: str) -> Config:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
            return ConfigLoader._build_config(data)
        except Exception as e:
            logger.error(f"Failed to load JSON config from {config_path}: {e}")
            raise

    @staticmethod
    def from_yaml(config_path: str) -> Config:
        """Load configuration from YAML file."""
        try:
            import yaml
            with open(config_path, 'r') as f:
                data = yaml.safe_load(f)
            return ConfigLoader._build_config(data)
        except ImportError:
            raise ImportError("pyyaml package required: pip install pyyaml")
        except Exception as e:
            logger.error(f"Failed to load YAML config from {config_path}: {e}")
            raise

    @staticmethod
    def from_properties(config_path: str) -> Config:
        """Load configuration from .properties file."""
        try:
            data = {}
            with open(config_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        data[key.strip()] = value.strip()
            return ConfigLoader._build_config(data)
        except Exception as e:
            logger.error(f"Failed to load properties from {config_path}: {e}")
            raise

    @staticmethod
    def _build_config(data: dict) -> Config:
        """Build Config object from dictionary."""
        llm_data = data.get('llm', {})
        llm = LLMConfig(
            provider=llm_data.get('provider', 'claude'),
            model=llm_data.get('model', 'claude-opus-4-6'),
            api_key=llm_data.get('api_key') or data.get('anthropic_api_key'),
            temperature=float(llm_data.get('temperature', 0.7)),
            max_tokens=int(llm_data.get('max_tokens', 2000)),
        )

        db_data = data.get('database', {})
        database = DatabaseConfig(
            type=db_data.get('type', 'sqlite'),
            host=db_data.get('host'),
            port=db_data.get('port'),
            name=db_data.get('name', 'vuln_tracker.db'),
            username=db_data.get('username'),
            password=db_data.get('password'),
        )

        return Config(
            llm=llm,
            database=database,
            github_token=data.get('github_token'),
            jira_url=data.get('jira_url'),
            jira_username=data.get('jira_username'),
            jira_api_token=data.get('jira_api_token'),
            jira_project_key=data.get('jira_project_key', 'INFRA'),
            app_registry_file=data.get('app_registry_file', './app_registry.json'),
            repo_path=data.get('repo_path', '.'),
            output_dir=data.get('output_dir', './output'),
            log_level=data.get('log_level', 'INFO'),
            extra={k: v for k, v in data.items() if k not in [
                'llm', 'database', 'github_token', 'jira_url', 'jira_username',
                'jira_api_token', 'jira_project_key', 'app_registry_file',
                'repo_path', 'output_dir', 'log_level', 'anthropic_api_key'
            ]}
        )

    @staticmethod
    def from_file(config_path: str) -> Config:
        """
        Load configuration from file - auto-detects format.

        Args:
            config_path: Path to config file (.json, .yaml, .yml, or .properties)

        Returns:
            Config object

        Raises:
            ValueError: If file format is not supported
        """
        config_path = Path(config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        suffix = config_path.suffix.lower()

        if suffix == '.json':
            return ConfigLoader.from_json(str(config_path))
        elif suffix in ['.yaml', '.yml']:
            return ConfigLoader.from_yaml(str(config_path))
        elif suffix == '.properties':
            return ConfigLoader.from_properties(str(config_path))
        else:
            raise ValueError(f"Unsupported config format: {suffix}")

    @staticmethod
    def from_env_or_file(config_path: Optional[str] = None) -> Config:
        """Load configuration from file (if provided) or environment variables."""
        if config_path and Path(config_path).exists():
            return ConfigLoader.from_file(config_path)
        else:
            return ConfigLoader.from_env()
