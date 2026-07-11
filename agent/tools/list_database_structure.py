"""Ferramenta list_database_structure.

Apresenta a estrutura do banco organizada por domínio funcional. Combina:
- INFORMATION_SCHEMA.TABLES de todos os schemas visíveis ao usuário (canônica);
- config/domains_mapping.yaml (mapeamento funcional curado).

Multi-schema: o servidor MySQL tem múltiplos schemas ([Plataforma], workflow). Todas as
tabelas são apresentadas qualificadas como `schema.Tabela` para o agente — o
schema é parte do identificador e o agente deve usá-lo nas demais ferramentas.

Tabelas presentes no banco mas não mapeadas vão para o domínio `outros`. Tabelas
listadas no mapping mas ausentes no banco são silenciosamente ignoradas.
"""

from __future__ import annotations

from typing import Any

from agent.tools.base import Tool, ToolContext

_DESCRIPTION = (
    "Retorna a estrutura do banco de dados organizada por domínio funcional. "
    "Cada domínio agrupa tabelas relacionadas. As tabelas são identificadas como "
    "'schema.Tabela' — use o nome qualificado nas demais ferramentas. "
    "Use esta ferramenta primeiro para se orientar antes de inspecionar tabelas."
)


_PARAMETERS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {},
    "additionalProperties": False,
}


async def _execute(ctx: ToolContext) -> dict[str, Any]:
    schemas = ctx.pool.available_schemas
    placeholders = ",".join(["%s"] * len(schemas))

    async with ctx.pool.acquire() as conn, conn.cursor() as cur:
        await cur.execute(
            "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
            f"WHERE TABLE_TYPE='BASE TABLE' AND TABLE_SCHEMA IN ({placeholders}) "
            "ORDER BY TABLE_SCHEMA, TABLE_NAME",
            tuple(schemas),
        )
        rows = await cur.fetchall()

    real_tables: set[str] = {f"{r['TABLE_SCHEMA']}.{r['TABLE_NAME']}" for r in rows}

    domains_out: dict[str, dict[str, Any]] = {}
    mapped: set[str] = set()
    for name, spec in ctx.domains.domains.items():
        # Mantém apenas tabelas qualificadas que realmente existem.
        present = sorted(t for t in spec.tables if t in real_tables)
        domains_out[name] = {
            "description": spec.description,
            "tables": present,
        }
        mapped.update(spec.tables)

    leftovers = sorted(real_tables - mapped)
    if leftovers:
        domains_out["outros"] = {
            "description": "Tabelas não classificadas em nenhum domínio.",
            "tables": leftovers,
        }

    return {
        "schemas_available": schemas,
        "domains": domains_out,
        "total_tables": len(real_tables),
    }


list_database_structure = Tool(
    name="list_database_structure",
    description=_DESCRIPTION,
    parameters_schema=_PARAMETERS_SCHEMA,
    executor=_execute,
)
