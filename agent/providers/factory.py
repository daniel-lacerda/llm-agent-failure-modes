"""Factory: monta o provider correto a partir de `ModelSpec`."""

from __future__ import annotations

from agent.config import LLMCredentials, ModelSpec
from agent.providers.anthropic_provider import AnthropicProvider
from agent.providers.base import LLMProvider
from agent.providers.openai_provider import OpenAIProvider


def make_provider(spec: ModelSpec, creds: LLMCredentials) -> LLMProvider:
    if spec.provider == "openai":
        if not creds.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY ausente — necessário para provider 'openai'")
        return OpenAIProvider(api_key=creds.openai_api_key, model_id=spec.id)
    if spec.provider == "anthropic":
        # Anthropic via Bedrock — botocore lê AWS_BEARER_TOKEN_BEDROCK do ambiente.
        # api_key não é usado pelo provider, mas validamos presença para falhar cedo.
        if not creds.aws_bedrock_bearer_token:
            raise RuntimeError(
                "AWS_BEARER_TOKEN_BEDROCK ausente — necessário para provider 'anthropic' (via Bedrock)"
            )
        return AnthropicProvider(model_id=spec.id)
    raise ValueError(f"provider desconhecido: {spec.provider!r}")
