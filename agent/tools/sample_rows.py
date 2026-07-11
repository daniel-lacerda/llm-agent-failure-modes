"""Ferramenta sample_rows.

Retorna `n` linhas de uma tabela. Usa `LIMIT n` direto (sem `ORDER BY RAND()`)
porque RAND() força full scan + sort em tabelas grandes — em testes preliminares
isso travou o servidor com queries de 10+ minutos em `plataforma.Clients` com
muitas linhas. As linhas retornadas são "as primeiras do plano de execução
do MySQL", o que para inspeção de shape de dados é suficiente.

Aceita `schema.Tabela` (canônico) ou apenas `Tabela` (auto-resolve em schema único).

`n` é clampado em [1, sample_rows_max_n] (config). Valores fora do range não
levantam exceção — apenas saturam, e o retorno inclui o `n` efetivo.
"""

from __future__ import annotations

import re
from typing import Any

from agent.tools.base import Tool, ToolContext

_DESCRIPTION = (
    "Retorna até N linhas de uma tabela, como lista de dicionários. Útil para "
    "entender o shape real dos dados após descobrir a estrutura pela "
    "describe_table. As linhas NÃO são aleatórias — são as primeiras do plano "
    "de execução do MySQL (decisão deliberada: ORDER BY RAND() em tabelas "
    "grandes trava o servidor). Aceita 'schema.Tabela' ou apenas 'Tabela'."
)


# Identificador SQL simples: letras, dígitos, underscore. Bloqueia injeção via o
# argumento `table_name` (schema e table são validados separadamente).
_VALID_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


_PARAMETERS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "table_name": {
            "type": "string",
            "description": "Nome da tabela. Preferencialmente 'schema.Tabela'.",
        },
        "n": {
            "type": "integer",
            "description": "Número de linhas a amostrar (1 a sample_rows_max_n).",
            "minimum": 1,
            "default": 5,
        },
    },
    "required": ["table_name"],
    "additionalProperties": False,
}


async def _execute(
    ctx: ToolContext,
    table_name: str,
    n: int = 5,
) -> dict[str, Any]:
    schema, table, candidates = await ctx.pool.resolve_table_ref(table_name)

    if schema is None and len(candidates) == 0:
        return {"error": "table not found", "table_name": table_name}
    if schema is None and len(candidates) > 1:
        return {
            "error": "table name is ambiguous across schemas — qualify as schema.Table",
            "table_name": table_name,
            "candidates": [f"{c}.{table}" for c in candidates],
        }
    assert schema is not None

    if not _VALID_IDENT.match(schema) or not _VALID_IDENT.match(table):
        # Defesa em profundidade — resolve_table_ref já filtrou via parametrização.
        return {"error": "invalid identifier", "table_name": table_name}

    n_clamped = max(1, min(int(n), ctx.config.sample_rows_max_n))

    async with ctx.pool.acquire() as conn, conn.cursor() as cur:
        await cur.execute(f"SELECT * FROM `{schema}`.`{table}` LIMIT {n_clamped}")
        rows = await cur.fetchall()

    return {
        "table_name": f"{schema}.{table}",
        "n_requested": int(n),
        "n_returned": len(rows),
        "rows": _jsonify_rows(rows),
    }


def _jsonify_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for row in rows:
        out.append({k: _jsonify_value(v) for k, v in row.items()})
    return out


def _jsonify_value(v: Any) -> Any:
    # Tipos básicos passam direto.
    if v is None or isinstance(v, (str, int, float, bool)):
        return v
    # Decimal, datetime, date, time, bytes — convertidos para string.
    return str(v)


sample_rows = Tool(
    name="sample_rows",
    description=_DESCRIPTION,
    parameters_schema=_PARAMETERS_SCHEMA,
    executor=_execute,
)
