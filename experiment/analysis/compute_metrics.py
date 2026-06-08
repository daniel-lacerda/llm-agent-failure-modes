"""Cálculo de precisão e cobertura a partir dos traces.

Pipeline:
1. Carrega a referência operacional (tabela Gold) — uma linha por
   `(company_id, opportunity_type, reference_month)`.
2. Carrega todos os traces JSON em `data/traces/`. Para execuções com
   `status=completed`, extrai as oportunidades submetidas.
3. Para cada par `(company_id, model)`:
   - VP = oportunidades submetidas que existem na referência.
   - FP = oportunidades submetidas que NÃO existem na referência.
   - FN = oportunidades na referência que NÃO foram submetidas.
   Critério de correspondência: igualdade de
   `(company_id, opportunity_type, reference_month)`. Tolerância numérica é
   responsabilidade da análise qualitativa posterior.
4. Agrega por modelo × tipo: precisão e cobertura.
5. Persiste resultados em `data/results/`:
   - metrics_summary.csv: agregação por modelo × tipo.
   - per_company.csv: granularidade fina (linha por company × model × type).
   - failure_modes.csv: distribuição de `status` por modelo.

Uso:
    cd experiment && uv run python -m analysis.compute_metrics
    # Opcional: especificar o caminho da referência Gold via env GOLD_REFERENCE_PATH
"""

from __future__ import annotations

import csv
import json
import os
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agent.config import experiment_root, load_experiment_config


@dataclass(frozen=True)
class OppKey:
    company_id: str
    opportunity_type: str
    reference_month: str


def load_reference(reference_path: Path, reference_month: str) -> set[OppKey]:
    """Carrega a referência operacional do Gold (`metrics-db.revenue_engine_events`).

    Suporta dois formatos:
    - .parquet: lido via pyarrow (formato nativo do Gold).
    - .csv: lido com csv.DictReader.

    Espera colunas do schema Gold:
    - `company_id` (UUID/string)
    - `engine_subtype` (abandoned_cart | birthday)  ← mapeia para `opportunity_type`
    - `reference_month` (YYYY-MM-DD ou YYYY-MM)

    Filtros aplicados:
    - Apenas linhas onde `reference_month` (normalizado a YYYY-MM) == mês alvo.
    - Apenas `engine_type='workflow'` e `opportunity_type='activation'` (constantes
      no MVP — defensive filtering caso o Gold evolua).
    """
    suffix = reference_path.suffix.lower()
    if suffix == ".parquet":
        import pyarrow.parquet as pq
        table = pq.read_table(reference_path)
        rows = table.to_pylist()
    elif suffix == ".csv":
        with reference_path.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    else:
        raise ValueError(f"formato não suportado para referência: {suffix}")

    keys: set[OppKey] = set()
    for row in rows:
        rm_raw = str(row["reference_month"])
        # Normaliza para YYYY-MM (aceita YYYY-MM-DD do Gold).
        rm = rm_raw[:7] if len(rm_raw) >= 7 else rm_raw
        if rm != reference_month:
            continue
        # MVP do Gold: engine_type='workflow', opportunity_type='activation'.
        # Se a Gold evoluir com optimization/outros engines, filtramos defensivamente.
        if "engine_type" in row and str(row["engine_type"]) != "workflow":
            continue
        if "opportunity_type" in row and str(row["opportunity_type"]) != "activation":
            continue
        engine_subtype = str(row.get("engine_subtype") or row.get("opportunity_type", ""))
        keys.add(OppKey(
            company_id=str(row["company_id"]),
            opportunity_type=engine_subtype,
            reference_month=rm,
        ))
    return keys


def load_traces(traces_dir: Path) -> list[dict[str, Any]]:
    if not traces_dir.exists():
        return []
    out: list[dict[str, Any]] = []
    for path in sorted(traces_dir.glob("company=*__model=*.json")):
        try:
            out.append(json.loads(path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            print(f"WARN: trace corrompido, ignorado: {path}", file=sys.stderr)
    return out


def compute_metrics(
    traces: list[dict[str, Any]],
    reference: set[OppKey],
    opportunity_types: list[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Retorna (summary_by_model_type, per_company, failure_modes)."""
    # Universo de avaliação: SÓ as empresas que tiveram pelo menos um trace
    # processado (qualquer status). Isso restringe a Gold ao subconjunto
    # comparável — essencial para o piloto, e correto também no full run
    # (empresas elegíveis mas sem trace algum não devem entrar no denominador
    # da cobertura — elas indicam falha de orquestração, não de identificação).
    processed_companies: set[str] = {str(t["company_id"]) for t in traces}

    # Referência indexada por (company_id, opportunity_type), restrita ao universo.
    ref_by_company_type: set[tuple[str, str]] = {
        (k.company_id, k.opportunity_type)
        for k in reference if k.company_id in processed_companies
    }
    ref_companies: set[str] = {
        k.company_id for k in reference if k.company_id in processed_companies
    }

    # Conta TP/FP/FN por (model, type). FN exige iterar TODAS as combinações
    # (company × type) da referência cujo agente NÃO submeteu.
    counts: dict[tuple[str, str], dict[str, int]] = defaultdict(
        lambda: {"tp": 0, "fp": 0, "fn": 0}
    )
    per_company_rows: list[dict[str, Any]] = []
    failure_modes: dict[tuple[str, str], int] = defaultdict(int)

    # Mapeamento: (company_id, model) → lista de tipos submetidos.
    submitted_by_pair: dict[tuple[str, str], set[str]] = defaultdict(set)
    pairs_with_completed: set[tuple[str, str]] = set()

    for trace in traces:
        company_id = str(trace["company_id"])
        model = str(trace["model_id"])
        status = str(trace["status"])
        failure_modes[(model, status)] += 1

        if status != "completed":
            # Não submetidas validas — não contam para precisão/cobertura.
            continue
        pairs_with_completed.add((company_id, model))

        for opp in trace.get("submitted_opportunities") or []:
            opp_type = str(opp.get("opportunity_type"))
            submitted_by_pair[(company_id, model)].add(opp_type)

    # Conjunto de modelos vistos no diretório de traces.
    models_seen: set[str] = {str(t["model_id"]) for t in traces}

    for (company_id, model), submitted_types in submitted_by_pair.items():
        for opp_type in opportunity_types:
            in_ref = (company_id, opp_type) in ref_by_company_type
            in_sub = opp_type in submitted_types
            if in_sub and in_ref:
                counts[(model, opp_type)]["tp"] += 1
                outcome = "tp"
            elif in_sub and not in_ref:
                counts[(model, opp_type)]["fp"] += 1
                outcome = "fp"
            elif (not in_sub) and in_ref:
                counts[(model, opp_type)]["fn"] += 1
                outcome = "fn"
            else:
                outcome = "tn"
            per_company_rows.append({
                "company_id": company_id,
                "model": model,
                "opportunity_type": opp_type,
                "submitted": in_sub,
                "in_reference": in_ref,
                "outcome": outcome,
            })

    # FNs por empresas que tiveram trace `completed` mas não submeteram NADA
    # daquele tipo já foram contadas. Mas e empresas da referência que NÃO
    # tiveram nenhuma execução `completed`? Esse é um modo de falha relevante —
    # contamos como FN também, separadamente, para preservar a cobertura "real".
    for model in models_seen:
        for company_id in ref_companies:
            if (company_id, model) in pairs_with_completed:
                continue
            for opp_type in opportunity_types:
                if (company_id, opp_type) in ref_by_company_type:
                    counts[(model, opp_type)]["fn"] += 1
                    per_company_rows.append({
                        "company_id": company_id,
                        "model": model,
                        "opportunity_type": opp_type,
                        "submitted": False,
                        "in_reference": True,
                        "outcome": "fn_no_completed_trace",
                    })

    summary: list[dict[str, Any]] = []
    for (model, opp_type), c in sorted(counts.items()):
        tp, fp, fn = c["tp"], c["fp"], c["fn"]
        precision = tp / (tp + fp) if (tp + fp) else None
        coverage = tp / (tp + fn) if (tp + fn) else None
        summary.append({
            "model": model,
            "opportunity_type": opp_type,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": precision,
            "coverage": coverage,
        })

    failure_rows: list[dict[str, Any]] = [
        {"model": m, "status": s, "count": c}
        for (m, s), c in sorted(failure_modes.items())
    ]

    return summary, per_company_rows, failure_rows


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    root = experiment_root()
    config = load_experiment_config(root)

    traces_dir = root / config.paths.traces_dir
    results_dir = root / config.paths.results_dir

    reference_path_str = os.environ.get("GOLD_REFERENCE_PATH")
    if not reference_path_str:
        raise RuntimeError(
            "GOLD_REFERENCE_PATH não setado. Aponte para o CSV/Parquet do Gold."
        )
    reference_path = Path(reference_path_str)
    reference = load_reference(reference_path, config.reference_month)
    print(f"referência carregada: {len(reference)} oportunidades (mês {config.reference_month})")

    traces = load_traces(traces_dir)
    print(f"traces carregados: {len(traces)}")

    summary, per_company, failure_modes = compute_metrics(
        traces, reference, config.opportunity_types
    )

    _write_csv(results_dir / "metrics_summary.csv", summary)
    _write_csv(results_dir / "per_company.csv", per_company)
    _write_csv(results_dir / "failure_modes.csv", failure_modes)

    print(f"\nresumo escrito em {results_dir}/")
    for row in summary:
        print(
            f"  {row['model']:>30s}  {row['opportunity_type']:>16s}  "
            f"P={row['precision']}  C={row['coverage']}  "
            f"(TP={row['tp']} FP={row['fp']} FN={row['fn']})"
        )


if __name__ == "__main__":
    main()
