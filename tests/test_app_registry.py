"""Tests for application registry."""

import unittest
from VulnAutomate.app_registry import (
    Application, Component, GitRepository, AppServer,
    DatabaseServer, AppRegistry
)


class TestAppRegistry(unittest.TestCase):
    """Test application registry functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.registry = AppRegistry()

    def test_add_app(self):
        """Test adding an application."""
        app = Application(name="TestApp", description="Test application")
        self.registry.add_app(app)

        self.assertIn("TestApp", self.registry.apps)
        self.assertEqual(self.registry.get_app("TestApp").name, "TestApp")

    def test_add_component(self):
        """Test adding a component to an app."""
        app = Application(name="TestApp")
        self.registry.add_app(app)

        component = Component(name="api-service", description="API service")
        self.registry.add_component("TestApp", component)

        self.assertIn("api-service", app.components)

    def test_get_git_repos(self):
        """Test retrieving git repositories."""
        app = Application(name="TestApp")
        component = Component(
            name="api-service",
            description="API service",
            git_repos=[
                GitRepository(name="api", url="https://github.com/test/api.git"),
            ]
        )
        app.add_component(component)
        self.registry.add_app(app)

        repos = self.registry.get_git_repos("TestApp", "api-service")
        self.assertEqual(len(repos), 1)
        self.assertEqual(repos[0].url, "https://github.com/test/api.git")

    def test_get_app_servers(self):
        """Test retrieving app servers."""
        app = Application(name="TestApp")
        component = Component(
            name="api-service",
            description="API service",
            app_servers=[
                AppServer(name="api-1", host="api.example.com", port=443, environment="prod"),
            ]
        )
        app.add_component(component)
        self.registry.add_app(app)

        servers = self.registry.get_app_servers("TestApp", environment="prod")
        self.assertEqual(len(servers), 1)
        self.assertEqual(servers[0].host, "api.example.com")

    def test_to_dict(self):
        """Test exporting to dictionary."""
        app = Application(name="TestApp", description="Test")
        component = Component(name="api", description="API")
        app.add_component(component)
        self.registry.add_app(app)

        data = self.registry.to_dict()
        self.assertIn("TestApp", data)
        self.assertIn("api", data["TestApp"]["components"])


if __name__ == "__main__":
    unittest.main()
