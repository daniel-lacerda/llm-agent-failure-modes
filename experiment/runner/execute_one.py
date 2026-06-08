"""Executor de UMA execução do agente (company × model).

Função pura do ponto de vista da orquestração: monta provider + ctx + prompts,
chama o ReAct loop, persiste o trace. Sem dependência do runner — usável também
em scripts de debug pontual.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import structlog

from agent.config import (
    DomainsMapping,
    ExperimentConfig,
    LLMCredentials,
    ModelSpec,
)
from agent.db import MySQLReadOnlyPool
from agent.prompts.builder import build_system_prompt, build_user_prompt
from agent.providers.factory import make_provider
from agent.react_loop import run_react_loop
from agent.tools.base import ToolContext
from agent.tools.registry import ALL_TOOLS
from agent.trace import Trace, write_trace

_log = structlog.get_logger(__name__)


async def execute_one(
    *,
    company_id: str,
    model_spec: ModelSpec,
    config: ExperimentConfig,
    domains: DomainsMapping,
    opportunity_schema: dict[str, Any],
    credentials: LLMCredentials,
    pool: MySQLReadOnlyPool,
    experiment_root: Path,
) -> Trace:
    ctx = ToolContext(
        config=config,
        domains=domains,
        pool=pool,
        opportunity_schema=opportunity_schema,
        company_id=company_id,
        reference_month=config.reference_month,
    )

    system_prompt = build_system_prompt(experiment_root, config, company_id)
    user_prompt = build_user_prompt(company_id, config.reference_month)

    provider = make_provider(model_spec, credentials)
    try:
        trace = await run_react_loop(
            provider=provider,
            provider_name=model_spec.provider,
            tools=ALL_TOOLS,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            ctx=ctx,
            config=config,
        )
    finally:
        await provider.aclose()

    traces_dir = experiment_root / config.paths.traces_dir
    path = write_trace(trace, traces_dir)
    _log.info(
        "trace persisted",
        company_id=company_id,
        model=model_spec.id,
        status=trace.status,
        iterations=len(trace.iterations),
        tool_calls=trace.tool_call_count,
        cost_usd=trace.total_cost_usd,
        path=str(path),
    )
    return trace
