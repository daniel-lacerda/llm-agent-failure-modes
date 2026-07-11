"""Ferramenta execute_sql.

Executa SQL arbitrário com SELECT-only enforcement, timeout e truncamento.
Retorna sempre uma estrutura consistente (`rows`, `row_count`, `truncated`,
`execution_time_ms`) ou `{"error": ..., "query": ...}` em caso de falha — nunca
levanta exceção para o agente (a exceção interrompe o ReAct loop).
"""

from __future__ import annotations

from typing import Any

import aiomysql

from agent.db import SQLNotAllowedError
from agent.tools.base import Tool, ToolContext
from agent.tools.sample_rows import _jsonify_rows

_DESCRIPTION = (
    "Executa uma query SQL arbitrária (apenas SELECT). Retorna até "
    "execute_sql_max_rows linhas com indicador de truncamento. Tem timeout. "
    "Use para análises agregadas, joins, contagens, etc."
)


_PARAMETERS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {
            "type": "string",
            "description": "Query SQL. Apenas SELECT (com CTEs opcionais).",
        }
    },
    "required": ["query"],
    "additionalProperties": False,
}


async def _execute(ctx: ToolContext, query: str) -> dict[str, Any]:
    try:
        rows, truncated, elapsed_ms = await ctx.pool.fetch_select(
            query,
            timeout_seconds=ctx.config.sql_query_timeout_seconds,
            max_rows=ctx.config.execute_sql_max_rows,
        )
    except SQLNotAllowedError as e:
        return {"error": f"sql not allowed: {e}", "query": query}
    except TimeoutError:
        return {
            "error": (
                f"query excedeu timeout de {ctx.config.sql_query_timeout_seconds}s "
                "— tente reduzir o escopo (LIMIT, filtros mais agressivos)"
            ),
            "query": query,
        }
    except aiomysql.Error as e:
        return {"error": f"mysql error: {e}", "query": query}

    return {
        "rows": _jsonify_rows(rows),
        "row_count": len(rows),
        "truncated": truncated,
        "execution_time_ms": elapsed_ms,
    }


execute_sql = Tool(
    name="execute_sql",
    description=_DESCRIPTION,
    parameters_schema=_PARAMETERS_SCHEMA,
    executor=_execute,
)
