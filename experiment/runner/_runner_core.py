"""Núcleo comum do pilot e do full_run.

Dado um conjunto de empresas e a lista de modelos:
- Para cada par (company_id, model), agenda uma execução.
- Aplica concorrência limitada por modelo (sem cross-cancellation entre modelos).
- Pula pares cujo trace já existe (resume).
- Reporta progresso para stdout.

Pode parecer over-engineered para um piloto de 30 execuções, mas a infra é a
mesma para os ~3400 da rodada completa. Manter as duas vias usando o mesmo core
elimina divergência silenciosa de comportamento entre piloto e produção.
"""

from __future__ import annotations

import asyncio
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
from agent.trace import find_completed_executions
from runner.execute_one import execute_one

_log = structlog.get_logger(__name__)


async def run_batch(
    *,
    companies: list[str],
    config: ExperimentConfig,
    domains: DomainsMapping,
    opportunity_schema: dict[str, Any],
    credentials: LLMCredentials,
    pool: MySQLReadOnlyPool,
    experiment_root: Path,
) -> dict[str, Any]:
    """Roda todas as combinações (empresa × modelo) com resume e concorrência."""
    traces_dir = experiment_root / config.paths.traces_dir
    already_done = find_completed_executions(traces_dir)

    # Filtra modelos cujo provedor não tem credencial disponível. Útil para
    # rodar o piloto com apenas um lado (e.g., só OpenAI) antes de obter a outra
    # chave — re-rodar depois adiciona as execuções do segundo modelo (resume).
    active_models = [m for m in config.models if credentials.has_provider(m.provider)]
    skipped_models = [m.id for m in config.models if m not in active_models]
    if skipped_models:
        _log.warning(
            "skipping models without credentials",
            skipped=skipped_models,
            active=[m.id for m in active_models],
        )

    _log.info(
        "resume status",
        already_completed=len(already_done),
        total_planned=len(companies) * len(active_models),
    )

    # Semaphore por MODELO — os limites de rate são por provedor, não globais.
    # Compartilhar um único semaphore subutilizaria a capacidade do mais rápido.
    semaphores: dict[str, asyncio.Semaphore] = {
        spec.id: asyncio.Semaphore(config.max_concurrent_per_model)
        for spec in active_models
    }

    async def _one(company_id: str, spec: ModelSpec) -> None:
        async with semaphores[spec.id]:
            try:
                await execute_one(
                    company_id=company_id,
                    model_spec=spec,
                    config=config,
                    domains=domains,
                    opportunity_schema=opportunity_schema,
                    credentials=credentials,
                    pool=pool,
                    experiment_root=experiment_root,
                )
            except Exception:
                # `execute_one` já persiste o trace em caso de erro do loop.
                # Esta cláusula pega falhas pré-loop (e.g. construção do prompt).
                _log.exception(
                    "execute_one crashed pre-loop",
                    company_id=company_id,
                    model=spec.id,
                )

    coros = []
    skipped = 0
    for company_id in companies:
        for spec in active_models:
            if (company_id, spec.id) in already_done:
                skipped += 1
                continue
            coros.append(_one(company_id, spec))

    print(f"agendadas: {len(coros)} execuções (puladas: {skipped})")
    completed_count = 0
    total = len(coros)
    for fut in asyncio.as_completed(coros):
        await fut
        completed_count += 1
        if completed_count % 10 == 0 or completed_count == total:
            print(f"progresso: {completed_count}/{total}")

    return {
        "scheduled": len(coros),
        "skipped": skipped,
        "completed": completed_count,
    }
