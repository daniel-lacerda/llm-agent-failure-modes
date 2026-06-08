"""Ferramenta describe_table.

Retorna metadados de uma tabela: colunas (nome/tipo/nullability), chave primária,
chaves estrangeiras conhecidas. Sem dados — apenas schema.

Aceita `schema.Tabela` (forma canônica) ou só `Tabela` (resolve automaticamente
se existir em apenas um schema; em caso de ambiguidade retorna a lista de
candidatos para que o modelo qualifique).

Quando a tabela não existe, retorna `{"error": "table not found", ...}` em vez de
levantar exceção. Isso é deliberado: o agente recebe o erro como mensagem de
ferramenta e pode reagir (ex.: chamar list_database_structure).
"""

from __future__ import annotations

from typing import Any

from agent.tools.base import Tool, ToolContext

_DESCRIPTION = (
    "Descreve uma tabela específica: lista colunas com tipo e nullability, "
    "chave primária e chaves estrangeiras. Aceita 'schema.Tabela' ou apenas "
    "'Tabela' (este último resolve se a tabela existir em um único schema). "
    "Não retorna linhas — use sample_rows para isso."
)


_PARAMETERS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "table_name": {
            "type": "string",
            "description": "Nome da tabela. Preferencialmente qualificado como 'schema.Tabela'.",
        }
    },
    "required": ["table_name"],
    "additionalProperties": False,
}


async def _execute(ctx: ToolContext, table_name: str) -> dict[str, Any]:
    schema, table, candidates = await ctx.pool.resolve_table_ref(table_name)

    if schema is None and len(candidates) == 0:
        return {"error": "table not found", "table_name": table_name}
    if schema is None and len(candidates) > 1:
        return {
            "error": "table name is ambiguous across schemas — qualify as schema.Table",
            "table_name": table_name,
            "candidates": [f"{c}.{table}" for c in candidates],
        }
    assert schema is not None  # narrowing para mypy

    async with ctx.pool.acquire() as conn, conn.cursor() as cur:
        await cur.execute(
            """
            SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_DEFAULT, EXTRA
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
            """,
            (schema, table),
        )
        columns_raw = await cur.fetchall()

        await cur.execute(
            """
            SELECT k.COLUMN_NAME, k.REFERENCED_TABLE_SCHEMA, k.REFERENCED_TABLE_NAME,
                   k.REFERENCED_COLUMN_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE k
            WHERE k.TABLE_SCHEMA = %s AND k.TABLE_NAME = %s
              AND k.REFERENCED_TABLE_NAME IS NOT NULL
            """,
            (schema, table),
        )
        fks_raw = await cur.fetchall()

    fk_by_column: dict[str, str] = {}
    for row in fks_raw:
        ref_schema = row["REFERENCED_TABLE_SCHEMA"] or schema
        fk_by_column[row["COLUMN_NAME"]] = (
            f"{ref_schema}.{row['REFERENCED_TABLE_NAME']}.{row['REFERENCED_COLUMN_NAME']}"
        )

    columns: list[dict[str, Any]] = []
    primary_key: list[str] = []
    for row in columns_raw:
        col_name = row["COLUMN_NAME"]
        is_pk = row["COLUMN_KEY"] == "PRI"
        if is_pk:
            primary_key.append(col_name)
        col: dict[str, Any] = {
            "name": col_name,
            "type": row["COLUMN_TYPE"],
            "nullable": row["IS_NULLABLE"] == "YES",
            "primary_key": is_pk,
        }
        fk = fk_by_column.get(col_name)
        if fk:
            col["foreign_key"] = fk
        columns.append(col)

    return {
        "table_name": f"{schema}.{table}",
        "primary_key": primary_key,
        "columns": columns,
    }


describe_table = Tool(
    name="describe_table",
    description=_DESCRIPTION,
    parameters_schema=_PARAMETERS_SCHEMA,
    executor=_execute,
)
