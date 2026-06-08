"""Interface comum dos provedores LLM.

Convenção: a conversa é representada num formato normalizado (UserTurn /
AssistantTurn / ToolResultsTurn) e cada provedor converte para o formato esperado
pela sua API a cada chamada. Stateless: o histórico é mantido pelo ReAct loop, não
pelo provider.

Não tentamos "esconder" as diferenças de comportamento entre OpenAI e Anthropic —
o objetivo do experimento é justamente caracterizá-las. O que normalizamos é
apenas a *interface* (entrada/saída), não a semântica.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from agent.tools.base import Tool


@dataclass
class ToolCall:
    call_id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ToolResultItem:
    call_id: str
    result: dict[str, Any]
    # Marca erros para que o provider possa sinalizar `is_error=True` (Anthropic)
    # ou simplesmente inseri-lo como conteúdo (OpenAI).
    is_error: bool = False


@dataclass
class UserTurn:
    text: str


@dataclass
class AssistantTurn:
    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)


@dataclass
class ToolResultsTurn:
    results: list[ToolResultItem]


ConversationTurn = UserTurn | AssistantTurn | ToolResultsTurn


@dataclass
class ProviderResponse:
    text: str
    tool_calls: list[ToolCall]
    input_tokens: int
    output_tokens: int
    # Snapshot do payload bruto retornado pela API — preservado no trace.
    raw: dict[str, Any]
    stop_reason: str | None = None


class LLMProvider(ABC):
    model_id: str

    @abstractmethod
    async def respond(
        self,
        system_prompt: str,
        conversation: list[ConversationTurn],
        tools: list[Tool],
    ) -> ProviderResponse: ...

    @abstractmethod
    async def aclose(self) -> None: ...
