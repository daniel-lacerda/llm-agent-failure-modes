"""Execução completa: todas as empresas elegíveis × todos os modelos configurados.

Resume é automático. Para reiniciar do zero, apague data/traces/.

Uso:
    cd experiment && uv run python -m runner.full_run

A query de elegibilidade vem de config/eligible_companies.sql e o filtro segue
a especificação universal do handoff (cadastro >= 7 dias, não deletada, não teste).
"""

from __future__ import annotations

import asyncio

import structlog

from agent.config import (
    experiment_root,
    load_domains_mapping,
    load_experiment_config,
    load_llm_credentials,
    load_mysql_config,
    load_opportunity_schema,
)
from agent.db import MySQLReadOnlyPool
from runner._runner_core import run_batch
from runner.eligible_companies import resolve_eligible_companies


def _configure_logging() -> None:
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(colors=False),
        ]
    )


async def main() -> None:
    _configure_logging()
    log = structlog.get_logger("full_run")

    root = experiment_root()
    config = load_experiment_config(root)
    domains = load_domains_mapping(root, config.paths.domains_mapping)
    schema = load_opportunity_schema(root, config.paths.opportunity_schema)
    credentials = load_llm_credentials()
    mysql_cfg = load_mysql_config()

    pool = MySQLReadOnlyPool(mysql_cfg, minsize=2, maxsize=15)
    await pool.start()
    try:
        companies = await resolve_eligible_companies(root, config, pool)
        log.info(
            "full run starting",
            n_companies=len(companies),
            models=[m.id for m in config.models],
        )
        summary = await run_batch(
            companies=companies,
            config=config,
            domains=domains,
            opportunity_schema=schema,
            credentials=credentials,
            pool=pool,
            experiment_root=root,
        )
    finally:
        await pool.close()

    print(f"\nfull run finalizado: {summary}")


if __name__ == "__main__":
    asyncio.run(main())
