"""Registro das ferramentas disponíveis ao agente.

Centraliza a lista canônica das 5 ferramentas e fornece lookup por nome.
"""

from __future__ import annotations

from agent.tools.base import Tool
from agent.tools.describe_table import describe_table
from agent.tools.execute_sql import execute_sql
from agent.tools.list_database_structure import list_database_structure
from agent.tools.sample_rows import sample_rows
from agent.tools.submit_opportunities import submit_opportunities

ALL_TOOLS: list[Tool] = [
    list_database_structure,
    describe_table,
    sample_rows,
    execute_sql,
    submit_opportunities,
]

_BY_NAME: dict[str, Tool] = {t.name: t for t in ALL_TOOLS}


def get_tool(name: str) -> Tool | None:
    return _BY_NAME.get(name)


def tool_names() -> list[str]:
    return list(_BY_NAME.keys())
