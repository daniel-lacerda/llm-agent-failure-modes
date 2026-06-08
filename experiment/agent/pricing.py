"""Tabela de preços por modelo (USD por 1M de tokens).

Valores podem ficar defasados — a tabela de preços oficial muda. O custo é
estimado para inspeção rápida durante a execução; o trace já carrega os tokens
brutos, então recalcular o custo a posteriori com preços atualizados é trivial.

Quando o modelo não está na tabela, retornamos 0.0 e logamos um aviso (uma única
vez por modelo, para não poluir o log).
"""

from __future__ import annotations

import structlog

_log = structlog.get_logger(__name__)


# USD por 1M tokens. Atualize quando a Anthropic/OpenAI publicar novos preços.
# Os valores aqui são uma referência inicial — confirmar antes de citar números
# no TCC.
_PRICING: dict[str, dict[str, float]] = {
    # OpenAI GPT-5 family — preços iniciais conforme tabela pública.
    # TODO_DANIEL: confirmar preços vigentes para gpt-5.4 na data da execução.
    "gpt-5.4": {"input": 1.25, "output": 10.0},
    # Anthropic Claude Sonnet 4.6 (mesmo preço via SDK direto ou via AWS Bedrock).
    "claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
    "global.anthropic.claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
}

_WARNED: set[str] = set()


def estimate_cost_usd(model_id: str, input_tokens: int, output_tokens: int) -> float:
    pricing = _PRICING.get(model_id)
    if pricing is None:
        if model_id not in _WARNED:
            _log.warning("model not in pricing table — cost stays at 0", model_id=model_id)
            _WARNED.add(model_id)
        return 0.0
    return (
        input_tokens * pricing["input"] / 1_000_000
        + output_tokens * pricing["output"] / 1_000_000
    )
