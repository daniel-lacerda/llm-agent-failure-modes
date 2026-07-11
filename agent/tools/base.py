"""Contrato comum das ferramentas expostas ao agente.

Cada ferramenta:
- declara um `schema` (nome + descrição + JSON Schema dos parâmetros);
- implementa `execute(ctx, **args) -> dict`;
- opcionalmente sinaliza `terminates_loop=True` (caso de submit_opportunities).

O `ToolContext` carrega as dependências necessárias (pool MySQL, configs,
acumulador de estado). Passar via contexto explícito em vez de globals porque cada
execução do agente tem seu próprio escopo de logging/tracing.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from agent.config import DomainsMapping, ExperimentConfig
from agent.db import MySQLReadOnlyPool


@dataclass
class ToolContext:
    config: ExperimentConfig
    domains: DomainsMapping
    pool: MySQLReadOnlyPool
    opportunity_schema: dict[str, Any]
    company_id: str
    reference_month: str
    # Preenchido por submit_opportunities ao final da execução.
    submitted_opportunities: list[dict[str, Any]] | None = field(default=None)
    submission_validation: dict[str, Any] | None = field(default=None)
    terminated: bool = False


ToolExecutor = Callable[..., Awaitable[dict[str, Any]]]


class ToolSpec(Protocol):
    name: str
    description: str
    parameters_schema: dict[str, Any]
    terminates_loop: bool

    async def execute(self, ctx: ToolContext, **kwargs: Any) -> dict[str, Any]: ...


@dataclass
class Tool:
    """Implementação concreta de ToolSpec — usa composição em vez de herança."""
    name: str
    description: str
    parameters_schema: dict[str, Any]
    executor: ToolExecutor
    terminates_loop: bool = False

    async def execute(self, ctx: ToolContext, **kwargs: Any) -> dict[str, Any]:
        return await self.executor(ctx, **kwargs)
