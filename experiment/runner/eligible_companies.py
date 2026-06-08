"""Resolve a lista de empresas elegíveis no mês de referência.

A query é carregada de `config/eligible_companies.sql` (versionada, revisada por
humano). O placeholder `{reference_month_start}` é substituído pelo primeiro dia
do mês de referência em formato `YYYY-MM-01`.

Critério oficial (handoff): cadastro >= 7 dias antes do início do mês de
referência, não-deletada, não-teste.

A query é validada pelo mesmo gate SELECT-only que `execute_sql` usa, mas como
ela vem de arquivo versionado e não do modelo, o risco é baixo. Mantemos o gate
por defesa em profundidade.
"""

from __future__ import annotations

from pathlib import Path

import structlog

from agent.config import ExperimentConfig
from agent.db import MySQLReadOnlyPool, assert_select_only

_log = structlog.get_logger(__name__)


async def resolve_eligible_companies(
    experiment_root: Path,
    config: ExperimentConfig,
    pool: MySQLReadOnlyPool,
) -> list[str]:
    sql_template_path = experiment_root / "config" / "eligible_companies.sql"
    sql_template = sql_template_path.read_text(encoding="utf-8")
    if "TODO_DANIEL" in sql_template:
        raise RuntimeError(
            "config/eligible_companies.sql ainda contém TODO_DANIEL — revisar query."
        )

    reference_month_start = f"{config.reference_month}-01"
    sql = sql_template.format(reference_month_start=reference_month_start)
    assert_select_only(sql)

    async with pool.acquire() as conn, conn.cursor() as cur:
        await cur.execute(sql)
        rows = await cur.fetchall()

    companies = [str(row["company_id"]) for row in rows]
    _log.info(
        "eligible companies resolved",
        count=len(companies),
        reference_month=config.reference_month,
    )
    return companies


def load_pilot_companies(experiment_root: Path, config: ExperimentConfig) -> list[str]:
    path = experiment_root / config.paths.pilot_company_list
    companies: list[str] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        companies.append(line)
    if not companies:
        raise RuntimeError(
            f"{config.paths.pilot_company_list} está vazio — adicionar as 15 empresas "
            "do piloto antes de rodar."
        )
    return companies
