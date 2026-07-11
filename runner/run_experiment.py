"""Roda o experimento sobre as empresas listadas em config/sampled_companies.txt.

Saída: traces JSON em data/traces/, uma para cada par (company_id, model).
Resume é automático — re-executar pula pares já presentes.

Uso:
    uv run python -m runner.run_experiment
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
from runner.eligible_companies import load_sampled_companies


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
    log = structlog.get_logger("experiment")

    root = experiment_root()
    config = load_experiment_config(root)
    domains = load_domains_mapping(root, config.paths.domains_mapping)
    schema = load_opportunity_schema(root, config.paths.opportunity_schema)
    credentials = load_llm_credentials()
    mysql_cfg = load_mysql_config()

    companies = load_sampled_companies(root, config)
    log.info("experiment starting", n_companies=len(companies), models=[m.id for m in config.models])

    pool = MySQLReadOnlyPool(mysql_cfg, minsize=1, maxsize=10)
    await pool.start()
    try:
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

    print(f"\nexperimento finalizado: {summary}")


if __name__ == "__main__":
    asyncio.run(main())
