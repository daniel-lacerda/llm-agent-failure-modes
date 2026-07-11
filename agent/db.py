"""Conexão read-only à réplica MySQL.

Camada fina sobre aiomysql:
- Pool compartilhado (criado uma vez, reaproveitado pelas ferramentas).
- Cursor dict (linhas como `dict`, não tuplas).
- Política SELECT-only enforced ANTES de enviar ao banco — defesa em profundidade
  além das permissões do usuário read-only.
- Timeout configurável por query.
- Truncamento por linha enforced na camada de ferramenta (não aqui).
- Suporte multi-schema: o pool conecta num schema "principal" (default) mas o
  agente pode referenciar `outroSchema.Tabela` em qualquer query. As ferramentas
  list_database_structure/describe_table/sample_rows trabalham com nomes
  qualificados (`schema.Tabela`).

Note: jamais usar parâmetros em SQL gerado pelo modelo — a query é input do agente.
A garantia anti-DML é por tipo de comando, não por sanitização de parâmetros.
"""

from __future__ import annotations

import asyncio
import re
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, ClassVar

import aiomysql

from agent.config import MySQLConfig


class SQLNotAllowedError(Exception):
    """Levantado quando a query submetida não é um SELECT puro."""


# Conjunto de keywords proibidas no INÍCIO de qualquer statement (após CTE).
# Lista conservadora — preferimos rejeitar queries legítimas a aceitar uma destrutiva.
_FORBIDDEN_LEADING = {
    "INSERT", "UPDATE", "DELETE", "REPLACE", "DROP", "ALTER", "CREATE", "TRUNCATE",
    "RENAME", "GRANT", "REVOKE", "LOCK", "UNLOCK", "SET", "CALL", "EXECUTE", "PREPARE",
    "DEALLOCATE", "LOAD", "HANDLER", "DO", "SIGNAL", "RESIGNAL", "ANALYZE", "OPTIMIZE",
    "REPAIR", "CHECK", "FLUSH", "RESET", "KILL", "SHUTDOWN", "INSTALL", "UNINSTALL",
    "BEGIN", "COMMIT", "ROLLBACK", "SAVEPOINT", "START", "USE", "XA",
}

# Para comentar a regex: strip de comentários `-- ...`, `# ...` e `/* ... */`.
_LINE_COMMENT_RE = re.compile(r"(--|#)[^\n]*")
_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


def _strip_comments(sql: str) -> str:
    sql = _BLOCK_COMMENT_RE.sub(" ", sql)
    sql = _LINE_COMMENT_RE.sub(" ", sql)
    return sql


def assert_select_only(sql: str) -> None:
    """Recusa qualquer coisa que não seja um único SELECT (com CTE opcional).

    Pode rejeitar SQL legítimo (e.g. `(SELECT ...) UNION (SELECT ...)` com parêntese
    inicial). Aceitamos esse falso negativo — o experimento não depende de queries
    sintaticamente exóticas, e o erro retorna ao agente que pode reescrever.
    """
    cleaned = _strip_comments(sql).strip()
    if not cleaned:
        raise SQLNotAllowedError("query vazia")

    # Múltiplas statements separadas por `;` (ignorando trailing).
    statements = [s.strip() for s in cleaned.rstrip(";").split(";") if s.strip()]
    if not statements:
        raise SQLNotAllowedError("query vazia")
    if len(statements) > 1:
        raise SQLNotAllowedError("apenas uma statement por chamada é permitida")

    statement = statements[0]
    # Primeiro token (palavra) determina o tipo.
    match = re.match(r"\s*(\w+)", statement)
    if not match:
        raise SQLNotAllowedError("não consegui identificar o tipo da statement")
    leading = match.group(1).upper()

    if leading in _FORBIDDEN_LEADING:
        raise SQLNotAllowedError(f"comando {leading} não permitido (apenas SELECT)")
    if leading not in {"SELECT", "WITH"}:
        raise SQLNotAllowedError(f"comando {leading} não reconhecido como leitura")

    # Em WITH..., garantir que o corpo principal eventualmente é um SELECT.
    # Heurística: rejeitar se aparecer INSERT/UPDATE/DELETE como palavra isolada.
    upper = " " + statement.upper() + " "
    for kw in ("INSERT", "UPDATE", "DELETE", "REPLACE", "DROP", "ALTER", "CREATE",
               "TRUNCATE", "GRANT", "REVOKE"):
        if re.search(rf"\b{kw}\b", upper):
            # Falso positivo possível em strings tipo 'INSERT something'. Aceitamos.
            raise SQLNotAllowedError(f"palavra reservada {kw} encontrada — recusado")


class MySQLReadOnlyPool:
    """Pool aiomysql configurado para leitura. Use como async context manager."""

    # Schemas de sistema: sempre escondidos do agente.
    _SYSTEM_SCHEMAS: ClassVar[set[str]] = {
        "information_schema", "performance_schema", "mysql", "sys",
    }

    def __init__(self, cfg: MySQLConfig, *, minsize: int = 1, maxsize: int = 5):
        self._cfg = cfg
        self._minsize = minsize
        self._maxsize = maxsize
        self._pool: aiomysql.Pool | None = None
        # Preenchido em start() após sondagem do servidor.
        self._available_schemas: list[str] = []

    @property
    def database(self) -> str:
        return self._cfg.database

    @property
    def available_schemas(self) -> list[str]:
        """Schemas visíveis ao usuário, ordenados com o principal primeiro."""
        return list(self._available_schemas)

    async def start(self) -> None:
        if self._pool is not None:
            return
        self._pool = await aiomysql.create_pool(
            host=self._cfg.host,
            port=self._cfg.port,
            user=self._cfg.user,
            password=self._cfg.password,
            db=self._cfg.database,
            minsize=self._minsize,
            maxsize=self._maxsize,
            autocommit=True,
            cursorclass=aiomysql.cursors.DictCursor,
            charset="utf8mb4",
        )

        # Sonda schemas visíveis ao usuário (uma vez). Mantém o principal na frente.
        async with self.acquire() as conn, conn.cursor() as cur:
            await cur.execute(
                "SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA ORDER BY SCHEMA_NAME"
            )
            all_schemas = [r["SCHEMA_NAME"] for r in await cur.fetchall()]
        primary = self._cfg.database
        others = [s for s in all_schemas if s not in self._SYSTEM_SCHEMAS and s != primary]
        self._available_schemas = ([primary] if primary in all_schemas else []) + others

    async def close(self) -> None:
        if self._pool is None:
            return
        self._pool.close()
        await self._pool.wait_closed()
        self._pool = None

    @asynccontextmanager
    async def acquire(self) -> AsyncIterator[aiomysql.Connection]:
        if self._pool is None:
            raise RuntimeError("pool não foi iniciado")
        async with self._pool.acquire() as conn:
            yield conn

    async def resolve_table_ref(
        self,
        table_ref: str,
    ) -> tuple[str | None, str, list[str]]:
        """Resolve `schema.Tabela` ou `Tabela` num par (schema, table).

        Retorna `(schema, table_name, candidates)`:
        - Se `table_ref` está qualificado e existe: `(schema, table, [schema])`.
        - Se não-qualificado e existe em UM schema: `(schema, table, [schema])`.
        - Se não-qualificado e ambíguo: `(None, table, [s1, s2, ...])`.
        - Se não existe: `(None, table, [])`.

        Esta resolução é a única que faz lookup em INFORMATION_SCHEMA — para
        evitar uma round-trip em cada describe/sample/etc., os callers podem
        cachear o resultado se útil.
        """
        if "." in table_ref:
            schema, table = table_ref.split(".", 1)
        else:
            schema, table = None, table_ref

        async with self.acquire() as conn, conn.cursor() as cur:
            if schema is not None:
                await cur.execute(
                    "SELECT TABLE_SCHEMA FROM INFORMATION_SCHEMA.TABLES "
                    "WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s",
                    (schema, table),
                )
                rows = await cur.fetchall()
                if rows:
                    return schema, table, [schema]
                return None, table, []

            placeholders = ",".join(["%s"] * len(self._available_schemas))
            await cur.execute(
                "SELECT TABLE_SCHEMA FROM INFORMATION_SCHEMA.TABLES "
                f"WHERE TABLE_NAME=%s AND TABLE_SCHEMA IN ({placeholders})",
                (table, *self._available_schemas),
            )
            candidates = [r["TABLE_SCHEMA"] for r in await cur.fetchall()]

        if len(candidates) == 1:
            return candidates[0], table, candidates
        return None, table, candidates

    async def fetch_select(
        self,
        sql: str,
        *,
        timeout_seconds: int,
        max_rows: int,
    ) -> tuple[list[dict[str, Any]], bool, int]:
        """Executa um SELECT validado e retorna (rows, truncated, execution_time_ms).

        Defesa em camadas para conter queries pesadas que o agente possa disparar:
        1. SESSION MAX_EXECUTION_TIME — MySQL ≥5.7 aborta queries acima desse limite
           NO SERVIDOR (sem depender do cliente). Setado na CONEXÃO antes do SELECT.
        2. asyncio.wait_for com margem extra — fallback caso o servidor não suporte
           o hint ou demore a aplicar. Se isso disparar, a query Python é cancelada
           mas a query no servidor já deve estar parando por (1).
        """
        assert_select_only(sql)

        # `MAX_EXECUTION_TIME` aceita milissegundos. Damos +5s de margem entre o
        # asyncio timeout e o server-side para garantir que o asyncio só dispara
        # APÓS o server-side ter chance de matar a query primeiro.
        server_timeout_ms = timeout_seconds * 1000
        asyncio_timeout_s = timeout_seconds + 5

        async def _run() -> list[dict[str, Any]]:
            async with self.acquire() as conn, conn.cursor() as cur:
                await cur.execute(f"SET SESSION MAX_EXECUTION_TIME = {server_timeout_ms}")
                await cur.execute(sql)
                fetched: list[dict[str, Any]] = []
                while True:
                    rows = await cur.fetchmany(min(max_rows + 1 - len(fetched), 1000))
                    if not rows:
                        break
                    fetched.extend(rows)
                    if len(fetched) > max_rows:
                        break
                return fetched

        start = time.perf_counter()
        rows = await asyncio.wait_for(_run(), timeout=asyncio_timeout_s)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        truncated = len(rows) > max_rows
        if truncated:
            rows = rows[:max_rows]
        return rows, truncated, elapsed_ms
