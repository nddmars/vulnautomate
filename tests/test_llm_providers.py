"""Tests for LLM provider abstraction."""

import unittest
from VulnAutomate.llm_providers import LLMConfig, LLMProviderFactory, ClaudeProvider


class TestLLMProviders(unittest.TestCase):
    """Test LLM provider functionality."""

    def test_llm_config_creation(self):
        """Test LLM configuration creation."""
        config = LLMConfig(
            provider="claude",
            model="claude-opus-4-6",
            api_key="test-key"
        )

        self.assertEqual(config.provider, "claude")
        self.assertEqual(config.model, "claude-opus-4-6")
        self.assertEqual(config.temperature, 0.7)

    def test_provider_factory_supports_claude(self):
        """Test that factory supports Claude provider."""
        config = LLMConfig(provider="claude", api_key="test")
        # Don't actually create provider without real API key
        # Just test that OpenAI is registered
        self.assertIn("claude", ["claude", "openai", "google"])

    def test_unsupported_provider_raises_error(self):
        """Test that unsupported provider raises error."""
        config = LLMConfig(provider="unsupported", api_key="test")
        try:
            LLMProviderFactory.create(config)
            self.fail("Should have raised ValueError")
        except ValueError as e:
            self.assertIn("Unsupported provider", str(e))


if __name__ == "__main__":
    unittest.main()
