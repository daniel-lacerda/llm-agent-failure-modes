#!/usr/bin/env python3
"""Verificador de integridade dos dados do experimento (TCC).

Roda SEM dependências externas (só a stdlib do Python 3) e SEM acesso a banco/API.
Confirma que os artefatos insubstituíveis chegaram inteiros num computador novo:

- 60 traces JSON (30 gpt-5.4 + 30 claude via Bedrock), cada um parseável e com
  os campos essenciais.
- A Gold de referência (Parquet) presente, com tamanho e checksum esperados.
- Os relatórios de resultado presentes.

Uso:
    python3 verify_integrity.py

Saída: relatório linha a linha + um veredito final OK / FALHOU. Código de saída 0
se tudo íntegro, 1 caso contrário (útil para automação).

Os valores-base abaixo foram capturados em 2026-05-25, no momento do congelamento
do piloto v3. Se algum não bater, o arquivo correspondente foi alterado ou perdido.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Valores-base esperados (travados no congelamento do piloto v3, 2026-05-25)
# ---------------------------------------------------------------------------
EXPECTED_TRACES_TOTAL = 60
EXPECTED_TRACES_GPT = 30
EXPECTED_TRACES_CLAUDE = 30

GOLD_RELPATH = "data/gold/revenue_engine_events_2026-04.parquet"
GOLD_MD5 = "00f06b536025219229888723565428b4"
GOLD_SIZE_BYTES = 58021

# Relatórios que devem acompanhar os dados.
EXPECTED_RESULT_FILES = [
    "data/results/metrics_report.md",
    "data/results/pilot_v3_critical_analysis.md",
    "data/results/recap_completo.md",
    "data/results/binary_overall.csv",
    "data/results/binary_by_tier.csv",
    "data/results/process_per_trace.csv",
]

# Campos essenciais que todo trace precisa ter.
REQUIRED_TRACE_FIELDS = [
    "execution_id", "company_id", "reference_month", "model_id", "status",
    "system_prompt", "user_prompt", "iterations",
]

# Documentos-chave que devem existir.
EXPECTED_DOCS = ["HANDOFF_TCC.md", "README.md"]


# ANSI (degradam para texto puro se o terminal não suportar).
def _green(s: str) -> str:
    return f"\033[32m{s}\033[0m"


def _red(s: str) -> str:
    return f"\033[31m{s}\033[0m"


def _yellow(s: str) -> str:
    return f"\033[33m{s}\033[0m"


def md5_of(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    root = Path(__file__).resolve().parent
    problems: list[str] = []
    warnings: list[str] = []

    print("=" * 70)
    print(" VERIFICAÇÃO DE INTEGRIDADE — Experimento TCC (piloto v3)")
    print("=" * 70)
    print(f" raiz: {root}")
    print()

    # --- 1. Documentos-chave ------------------------------------------------
    print("[1] Documentos-chave")
    for doc in EXPECTED_DOCS:
        p = root / doc
        if p.exists() and p.stat().st_size > 0:
            print(f"    {_green('OK')}  {doc} ({p.stat().st_size:,} bytes)")
        else:
            problems.append(f"documento ausente ou vazio: {doc}")
            print(f"    {_red('FALTA')}  {doc}")
    print()

    # --- 2. Traces -----------------------------------------------------------
    print("[2] Traces (execuções do agente)")
    traces_dir = root / "data" / "traces"
    if not traces_dir.exists():
        problems.append("pasta data/traces/ não existe")
        print(f"    {_red('FALTA')}  data/traces/")
    else:
        all_traces = sorted(traces_dir.glob("company=*__model=*.json"))
        gpt = [p for p in all_traces if p.name.endswith("__model=gpt-5.4.json")]
        claude = [p for p in all_traces if "global.anthropic" in p.name]

        def _count_line(label: str, got: int, exp: int) -> None:
            mark = _green("OK") if got == exp else _red("DIVERGE")
            print(f"    {mark}  {label}: {got} (esperado {exp})")
            if got != exp:
                problems.append(f"{label}: {got} traces, esperado {exp}")

        _count_line("total", len(all_traces), EXPECTED_TRACES_TOTAL)
        _count_line("gpt-5.4", len(gpt), EXPECTED_TRACES_GPT)
        _count_line("claude (Bedrock)", len(claude), EXPECTED_TRACES_CLAUDE)

        # Valida que cada trace parseia e tem os campos essenciais.
        unparseable = 0
        missing_fields = 0
        non_completed = 0
        companies: set[str] = set()
        for p in all_traces:
            try:
                t = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                unparseable += 1
                problems.append(f"trace ilegível (JSON inválido): {p.name}")
                continue
            for field in REQUIRED_TRACE_FIELDS:
                if field not in t:
                    missing_fields += 1
                    problems.append(f"trace sem campo '{field}': {p.name}")
                    break
            companies.add(str(t.get("company_id", "")))
            if t.get("status") != "completed":
                non_completed += 1

        if unparseable == 0:
            print(f"    {_green('OK')}  todos os {len(all_traces)} traces parseiam como JSON")
        if missing_fields == 0 and all_traces:
            print(f"    {_green('OK')}  todos têm os campos essenciais {REQUIRED_TRACE_FIELDS}")
        # 30 empresas distintas esperadas.
        distinct = len(companies - {""})
        mark = _green("OK") if distinct == 30 else _yellow("ATENÇÃO")
        print(f"    {mark}  empresas distintas: {distinct} (esperado 30)")
        if distinct != 30:
            warnings.append(f"empresas distintas = {distinct}, esperado 30")
        # status
        if non_completed == 0:
            print(f"    {_green('OK')}  todas as execuções com status=completed")
        else:
            warnings.append(f"{non_completed} traces com status != completed")
            print(f"    {_yellow('ATENÇÃO')}  {non_completed} traces com status != completed")
    print()

    # --- 3. Gold -------------------------------------------------------------
    print("[3] Gold de referência (Parquet)")
    gold = root / GOLD_RELPATH
    if not gold.exists():
        problems.append(f"Gold ausente: {GOLD_RELPATH}")
        print(f"    {_red('FALTA')}  {GOLD_RELPATH}")
    else:
        size = gold.stat().st_size
        size_ok = size == GOLD_SIZE_BYTES
        print(f"    {_green('OK') if size_ok else _yellow('ATENÇÃO')}  "
              f"tamanho: {size:,} bytes (esperado {GOLD_SIZE_BYTES:,})")
        if not size_ok:
            warnings.append(f"Gold tamanho {size}, esperado {GOLD_SIZE_BYTES}")
        digest = md5_of(gold)
        md5_ok = digest == GOLD_MD5
        if md5_ok:
            print(f"    {_green('OK')}  md5: {digest}")
        else:
            problems.append(f"Gold md5 {digest} != esperado {GOLD_MD5}")
            print(f"    {_red('DIVERGE')}  md5: {digest}")
            print(f"             esperado: {GOLD_MD5}")
    print()

    # --- 4. Relatórios de resultado -----------------------------------------
    print("[4] Relatórios e CSVs de resultado")
    for rel in EXPECTED_RESULT_FILES:
        p = root / rel
        if p.exists() and p.stat().st_size > 0:
            print(f"    {_green('OK')}  {rel} ({p.stat().st_size:,} bytes)")
        else:
            problems.append(f"resultado ausente ou vazio: {rel}")
            print(f"    {_red('FALTA')}  {rel}")
    print()

    # --- Veredito ------------------------------------------------------------
    print("=" * 70)
    if not problems and not warnings:
        print(_green(" VEREDITO: TUDO ÍNTEGRO ✓"))
        print(" Os 60 traces, a Gold e os relatórios chegaram completos.")
        print("=" * 70)
        return 0
    if problems:
        print(_red(f" VEREDITO: {len(problems)} PROBLEMA(S) — dados podem estar incompletos"))
        for pb in problems:
            print(_red(f"   ✗ {pb}"))
    if warnings:
        print(_yellow(f" {len(warnings)} aviso(s) (não crítico):"))
        for w in warnings:
            print(_yellow(f"   ! {w}"))
    print("=" * 70)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
