"""Application and component registry."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class GitRepository:
    """Git repository information."""
    name: str
    url: str
    branch: str = "main"
    type: str = "component"  # "component", "infrastructure", "deployment"


@dataclass
class AppServer:
    """Application server configuration."""
    name: str
    host: str
    port: int
    environment: str  # "dev", "staging", "prod"
    credentials_ref: Optional[str] = None  # Reference to credential store


@dataclass
class DatabaseServer:
    """Database server configuration."""
    name: str
    host: str
    port: int
    type: str  # "mysql", "postgres", "mongodb", etc.
    environment: str
    credentials_ref: Optional[str] = None


@dataclass
class Component:
    """Application component with repositories and runtime info."""
    name: str
    description: str
    git_repos: List[GitRepository] = field(default_factory=list)
    app_servers: List[AppServer] = field(default_factory=list)
    databases: List[DatabaseServer] = field(default_factory=list)
    owner_team: Optional[str] = None
    critical: bool = False  # Whether component is business-critical


@dataclass
class Application:
    """Application containing multiple components."""
    name: str
    components: Dict[str, Component] = field(default_factory=dict)
    description: Optional[str] = None
    owner_team: Optional[str] = None

    def add_component(self, component: Component) -> None:
        """Add a component to this application."""
        self.components[component.name] = component


class AppRegistry:
    """Registry for applications and their components."""

    def __init__(self):
        """Initialize app registry."""
        self.apps: Dict[str, Application] = {}

    def add_app(self, app: Application) -> None:
        """Add an application."""
        self.apps[app.name] = app
        logger.info(f"Added application: {app.name}")

    def add_component(self, app_name: str, component: Component) -> None:
        """Add a component to an application."""
        if app_name not in self.apps:
            raise ValueError(f"Application not found: {app_name}")
        self.apps[app_name].components[component.name] = component
        logger.info(f"Added component {component.name} to app {app_name}")

    def get_app(self, app_name: str) -> Optional[Application]:
        """Get application by name."""
        return self.apps.get(app_name)

    def get_component(self, app_name: str, component_name: str) -> Optional[Component]:
        """Get component by app and component name."""
        app = self.get_app(app_name)
        return app.components.get(component_name) if app else None

    def get_git_repos(self, app_name: str, component_name: Optional[str] = None) -> List[GitRepository]:
        """
        Get git repositories for an app or component.

        Args:
            app_name: Application name
            component_name: Optional specific component

        Returns:
            List of git repositories
        """
        repos = []
        app = self.get_app(app_name)
        if not app:
            return repos

        if component_name:
            component = app.components.get(component_name)
            return component.git_repos if component else []
        else:
            # Return all repos for all components
            for component in app.components.values():
                repos.extend(component.git_repos)
            return repos

    def get_app_servers(self, app_name: str, component_name: Optional[str] = None,
                       environment: Optional[str] = None) -> List[AppServer]:
        """Get app servers for an application or component."""
        servers = []
        app = self.get_app(app_name)
        if not app:
            return servers

        for component in app.components.values():
            if component_name and component.name != component_name:
                continue
            for server in component.app_servers:
                if environment and server.environment != environment:
                    continue
                servers.append(server)

        return servers

    def get_databases(self, app_name: str, component_name: Optional[str] = None,
                     environment: Optional[str] = None) -> List[DatabaseServer]:
        """Get databases for an application or component."""
        databases = []
        app = self.get_app(app_name)
        if not app:
            return databases

        for component in app.components.values():
            if component_name and component.name != component_name:
                continue
            for db in component.databases:
                if environment and db.environment != environment:
                    continue
                databases.append(db)

        return databases

    def to_dict(self) -> dict:
        """Export to dictionary."""
        return {
            app_name: {
                "description": app.description,
                "owner_team": app.owner_team,
                "components": {
                    comp_name: {
                        "description": comp.description,
                        "owner_team": comp.owner_team,
                        "critical": comp.critical,
                        "git_repos": [
                            {"name": r.name, "url": r.url, "branch": r.branch, "type": r.type}
                            for r in comp.git_repos
                        ],
                        "app_servers": [
                            {"name": s.name, "host": s.host, "port": s.port, "environment": s.environment}
                            for s in comp.app_servers
                        ],
                        "databases": [
                            {"name": d.name, "host": d.host, "port": d.port, "type": d.type, "environment": d.environment}
                            for d in comp.databases
                        ]
                    }
                    for comp_name, comp in app.components.items()
                }
            }
            for app_name, app in self.apps.items()
        }

    def save_to_file(self, filepath: str) -> None:
        """Save registry to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
        logger.info(f"Registry saved to {filepath}")

    @classmethod
    def load_from_file(cls, filepath: str) -> "AppRegistry":
        """Load registry from JSON file."""
        registry = cls()
        with open(filepath, 'r') as f:
            data = json.load(f)

        for app_name, app_data in data.items():
            app = Application(
                name=app_name,
                description=app_data.get("description"),
                owner_team=app_data.get("owner_team")
            )

            for comp_name, comp_data in app_data.get("components", {}).items():
                git_repos = [
                    GitRepository(**repo_data)
                    for repo_data in comp_data.get("git_repos", [])
                ]
                app_servers = [
                    AppServer(**server_data)
                    for server_data in comp_data.get("app_servers", [])
                ]
                databases = [
                    DatabaseServer(**db_data)
                    for db_data in comp_data.get("databases", [])
                ]

                component = Component(
                    name=comp_name,
                    description=comp_data.get("description"),
                    git_repos=git_repos,
                    app_servers=app_servers,
                    databases=databases,
                    owner_team=comp_data.get("owner_team"),
                    critical=comp_data.get("critical", False)
                )
                app.add_component(component)

            registry.add_app(app)

        logger.info(f"Registry loaded from {filepath}")
        return registry
