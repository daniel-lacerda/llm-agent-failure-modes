"""Estrutura do trace de uma execução e helpers de serialização.

O trace é o artefato primário do experimento — toda decisão de design deve
preservar inspectabilidade total. Aqui ficam os dataclasses e a função que serializa
um Trace inteiro para JSON.

Princípio: capturar TUDO. `raw` das respostas do provider, args dos tool calls,
results das ferramentas. Espaço em disco é barato. Volta atrás depois sem rastro
é caro.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


@dataclass
class IterationToolCall:
    name: str
    args: dict[str, Any]
    call_id: str


@dataclass
class IterationToolResult:
    call_id: str
    result: dict[str, Any]
    is_error: bool = False
    execution_time_ms: int | None = None


@dataclass
class IterationRecord:
    iteration_index: int
    model_text: str
    tool_calls: list[IterationToolCall]
    tool_results: list[IterationToolResult]
    input_tokens: int
    output_tokens: int
    stop_reason: str | None
    # Snapshot do payload bruto da API. Útil para inspecionar diferenças entre
    # providers (e.g. raciocínio omitido por um, capturado por outro).
    raw_response: dict[str, Any] | None = None


@dataclass
class Trace:
    execution_id: str
    company_id: str
    reference_month: str
    model_provider: str
    model_id: str
    started_at: str
    ended_at: str | None
    status: str
    system_prompt: str
    user_prompt: str
    iterations: list[IterationRecord] = field(default_factory=list)
    submitted_opportunities: list[dict[str, Any]] | None = None
    submission_validation: dict[str, Any] | None = None
    tool_call_count: int = 0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_cost_usd: float = 0.0
    error_message: str | None = None

    def filename(self) -> str:
        """Nome de arquivo determinístico: facilita resume e busca."""
        return f"company={self.company_id}__model={self.model_id}.json"


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


def write_trace(trace: Trace, traces_dir: Path) -> Path:
    """Escreve o trace atomicamente (tmp + rename) para resume seguro."""
    traces_dir.mkdir(parents=True, exist_ok=True)
    target = traces_dir / trace.filename()
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(asdict(trace), ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    tmp.replace(target)
    return target


def find_completed_executions(traces_dir: Path) -> set[tuple[str, str]]:
    """Retorna o conjunto de (company_id, model_id) já presentes em `traces_dir`.

    Usado pelo runner para resume — pulamos qualquer par que já tem trace,
    independentemente do `status`. Re-rodar um piloto significa apagar a pasta.
    """
    if not traces_dir.exists():
        return set()
    completed: set[tuple[str, str]] = set()
    for path in traces_dir.glob("company=*__model=*.json"):
        # company=<uuid>__model=foo.json
        try:
            stem = path.stem  # sem .json
            parts = stem.split("__")
            company = parts[0].removeprefix("company=")
            model = parts[1].removeprefix("model=")
            completed.add((company, model))
        except IndexError:
            continue
    return completed
