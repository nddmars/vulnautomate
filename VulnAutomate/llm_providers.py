"""LLM provider abstraction - support multiple AI models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """Configuration for LLM provider."""
    provider: str  # "claude", "openai", "google", "azure"
    api_key: str
    model: str = "claude-opus-4-6"  # Model identifier (e.g., "claude-opus-4-6", "gpt-4", "gemini-pro")
    api_endpoint: Optional[str] = None  # For custom endpoints
    temperature: float = 0.7
    max_tokens: int = 2000


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def classify(self, system_prompt: str, finding_data: dict) -> dict:
        """
        Classify a vulnerability using the LLM.

        Args:
            system_prompt: System instructions for the LLM
            finding_data: Vulnerability data to classify

        Returns:
            Classification result as dictionary
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Check if LLM provider is accessible."""
        pass


class ClaudeProvider(LLMProvider):
    """Claude AI provider implementation."""

    def __init__(self, config: LLMConfig):
        """Initialize Claude provider."""
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=config.api_key)
            self.model = config.model
            self.temperature = config.temperature
            self.max_tokens = config.max_tokens
            logger.info(f"Initialized Claude provider with model: {self.model}")
        except ImportError:
            raise ImportError("anthropic package required: pip install anthropic")

    def classify(self, system_prompt: str, finding_data: dict) -> dict:
        """Classify using Claude."""
        try:
            user_message = f"""Please classify this vulnerability:

Finding ID: {finding_data.get('finding_id')}
Vulnerability: {finding_data.get('vulnerability_name')}
Affected Package: {finding_data.get('affected_package')}
Description: {finding_data.get('description')}
Remediation Available: {finding_data.get('remediation', 'None provided')}

Respond only with a valid JSON object, no additional text."""

            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}]
            )

            import json
            result = json.loads(response.content[0].text)
            return result

        except Exception as e:
            logger.error(f"Claude classification failed: {e}")
            raise

    def health_check(self) -> bool:
        """Check Claude API connectivity."""
        try:
            self.client.messages.create(
                model=self.model,
                max_tokens=10,
                messages=[{"role": "user", "content": "ping"}]
            )
            return True
        except Exception as e:
            logger.warning(f"Claude health check failed: {e}")
            return False


class OpenAIProvider(LLMProvider):
    """OpenAI provider implementation."""

    def __init__(self, config: LLMConfig):
        """Initialize OpenAI provider."""
        try:
            import openai
            openai.api_key = config.api_key
            if config.api_endpoint:
                openai.api_base = config.api_endpoint
            self.client = openai.OpenAI(api_key=config.api_key)
            self.model = config.model
            self.temperature = config.temperature
            self.max_tokens = config.max_tokens
            logger.info(f"Initialized OpenAI provider with model: {self.model}")
        except ImportError:
            raise ImportError("openai package required: pip install openai")

    def classify(self, system_prompt: str, finding_data: dict) -> dict:
        """Classify using OpenAI."""
        try:
            user_message = f"""Please classify this vulnerability:

Finding ID: {finding_data.get('finding_id')}
Vulnerability: {finding_data.get('vulnerability_name')}
Affected Package: {finding_data.get('affected_package')}
Description: {finding_data.get('description')}
Remediation Available: {finding_data.get('remediation', 'None provided')}

Respond only with a valid JSON object, no additional text."""

            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ]
            )

            import json
            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            logger.error(f"OpenAI classification failed: {e}")
            raise

    def health_check(self) -> bool:
        """Check OpenAI API connectivity."""
        try:
            self.client.chat.completions.create(
                model=self.model,
                max_tokens=10,
                messages=[{"role": "user", "content": "ping"}]
            )
            return True
        except Exception as e:
            logger.warning(f"OpenAI health check failed: {e}")
            return False


class GoogleProvider(LLMProvider):
    """Google Gemini provider implementation."""

    def __init__(self, config: LLMConfig):
        """Initialize Google provider."""
        try:
            import google.generativeai as genai
            genai.configure(api_key=config.api_key)
            self.model = genai.GenerativeModel(config.model)
            self.temperature = config.temperature
            self.max_tokens = config.max_tokens
            logger.info(f"Initialized Google provider with model: {config.model}")
        except ImportError:
            raise ImportError("google-generativeai package required: pip install google-generativeai")

    def classify(self, system_prompt: str, finding_data: dict) -> dict:
        """Classify using Google Gemini."""
        try:
            user_message = f"""System: {system_prompt}

Please classify this vulnerability:

Finding ID: {finding_data.get('finding_id')}
Vulnerability: {finding_data.get('vulnerability_name')}
Affected Package: {finding_data.get('affected_package')}
Description: {finding_data.get('description')}
Remediation Available: {finding_data.get('remediation', 'None provided')}

Respond only with a valid JSON object, no additional text."""

            response = self.model.generate_content(
                user_message,
                generation_config={
                    "temperature": self.temperature,
                    "max_output_tokens": self.max_tokens,
                }
            )

            import json
            result = json.loads(response.text)
            return result

        except Exception as e:
            logger.error(f"Google classification failed: {e}")
            raise

    def health_check(self) -> bool:
        """Check Google API connectivity."""
        try:
            self.model.generate_content("ping", stream=False)
            return True
        except Exception as e:
            logger.warning(f"Google health check failed: {e}")
            return False


class LLMProviderFactory:
    """Factory for creating LLM provider instances."""

    _providers = {
        "claude": ClaudeProvider,
        "openai": OpenAIProvider,
        "google": GoogleProvider,
    }

    @classmethod
    def create(cls, config: LLMConfig) -> LLMProvider:
        """
        Create an LLM provider instance.

        Args:
            config: LLM configuration

        Returns:
            LLMProvider instance

        Raises:
            ValueError: If provider is not supported
        """
        provider_class = cls._providers.get(config.provider.lower())
        if not provider_class:
            supported = ", ".join(cls._providers.keys())
            raise ValueError(f"Unsupported provider: {config.provider}. Supported: {supported}")

        return provider_class(config)

    @classmethod
    def register_provider(cls, name: str, provider_class: type) -> None:
        """Register a custom provider."""
        cls._providers[name.lower()] = provider_class
