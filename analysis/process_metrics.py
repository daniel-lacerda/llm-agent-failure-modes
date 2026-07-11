"""Métricas de processo: além de P/C/F1, analisa COMO o agente chegou ao resultado.

Métricas extraídas diretamente dos traces (sem heurísticas de interpretação de texto):

- **Tabelas inspecionadas**: união dos nomes de tabela tocados em `describe_table`,
  `sample_rows` ou em qualquer query passada para `execute_sql`. Para execute_sql,
  extraímos os nomes via regex `FROM schema.Table | JOIN schema.Table`.

- **Cobertura de tabelas críticas**: % das 10 tabelas indispensáveis (definidas em
  CRITICAL_TABLES, derivadas do estudo dos ETLs) que o agente tocou.

- **Iteração até a primeira query crítica**: em qual iteração o agente fez a primeira
  query SQL que toca pelo menos uma tabela crítica. Mede tempo até "começar a fazer
  a coisa certa".

- **Distribuição de tools**: contagem de uso por ferramenta, por modelo.

- **Custo / iterações / tool_calls**: agregação por modelo (min/med/max/soma).

Também produz P/C/F1 com breakdown por **tier de dificuldade** (se a amostra está
configurada com tiers via sampled_companies.txt) — útil para identificar onde os
modelos quebram mais.

Uso:
    GOLD_REFERENCE_PATH=data/gold/...parquet uv run python -m analysis.process_metrics
"""

from __future__ import annotations

import json
import os
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from agent.config import experiment_root, load_experiment_config

# Tabelas indispensáveis para resolver as oportunidades (derivadas do estudo dos ETLs).
# Lista intencionalmente curta — são as que o ETL toca para identificar
# abandoned_cart e birthday + filtros universais.
# O schema real da plataforma foi anonimizado como `plataforma`; quem tiver os
# traces brutos (privados) deve substituir pelo nome real do schema antes de rodar.
CRITICAL_TABLES: frozenset[str] = frozenset({
    "plataforma.Companies",
    "plataforma.Clients",
    "plataforma.WcOrders",
    "plataforma.AbandonedCarts",
    "workflow.Workflows",
    "workflow.WorkflowSteps",
    "workflow.StepTriggers",
    "workflow.StepTriggerRules",
    "plataforma.WcCouponAlerts",
    "plataforma.Tasks",
})

# Regex para extrair pares (schema, table) de FROM/JOIN em SQL.
# Aceita backticks opcionais e ignora aliases.
_TABLE_REF_RE = re.compile(
    r"\b(?:FROM|JOIN)\s+`?(\w+)`?\.`?(\w+)`?",
    re.IGNORECASE,
)


def extract_tables_from_sql(sql: str) -> set[str]:
    """Extrai tabelas qualificadas (`schema.Table`) referenciadas em uma query."""
    return {f"{m[0]}.{m[1]}" for m in _TABLE_REF_RE.findall(sql or "")}


def collect_tables_inspected(trace: dict[str, Any]) -> set[str]:
    """Conjunto de tabelas que o agente tocou ao longo de toda a execução."""
    tables: set[str] = set()
    for it in trace["iterations"]:
        for tc in it["tool_calls"]:
            name = tc["name"]
            args = tc.get("args", {})
            if name in ("describe_table", "sample_rows"):
                tn = args.get("table_name", "")
                if tn:
                    # Mantém forma original; auto-resolve fica fora do escopo.
                    tables.add(tn)
            elif name == "execute_sql":
                tables.update(extract_tables_from_sql(args.get("query", "")))
    return tables


def first_iter_with_critical_query(trace: dict[str, Any]) -> int | None:
    """Primeira iteração em que o agente fez uma SQL tocando tabela crítica."""
    for it in trace["iterations"]:
        for tc in it["tool_calls"]:
            if tc["name"] == "execute_sql":
                tabs = extract_tables_from_sql(tc.get("args", {}).get("query", ""))
                if tabs & CRITICAL_TABLES:
                    return int(it["iteration_index"])
    return None


def load_tiers_from_sample(experiment_root_dir: Path, sample_file_rel: str) -> dict[str, str]:
    """Lê o sampled_companies.txt e infere tier de cada empresa via comentários `# TIER`.

    Convenção: linhas como `# BORDERLINE` ou `# (A) BORDERLINE` precedem o bloco
    de empresas daquele tier. Cada linha de UUID que vier depois recebe o tier.
    Empresas em arquivos sem essa convenção ficam sem tier.
    """
    tiers: dict[str, str] = {}
    current = None
    path = experiment_root_dir / sample_file_rel
    if not path.exists():
        return tiers
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            text = line.lstrip("# ").strip().upper()
            # Match em ordem de especificidade (mais específico primeiro).
            for keyword in (
                "GOLD_CLEAR", "NO_GOLD_ACTIVE", "NO_GOLD_NO_OPP",
                "WORKFLOW_AMB", "BORDERLINE", "OUTLIER",
                "BAIXO", "MÉDIO", "ALTO",
            ):
                if keyword in text:
                    current = keyword
                    break
            continue
        # Linha de UUID
        if current:
            tiers[line] = current
    return tiers


def compute_pcf_binary(
    traces: list[dict[str, Any]],
    gold_keys: set[tuple[str, str]],
    opportunity_types: list[str],
    tier_of: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Calcula TP/FP/FN/P/C/F1 por modelo × tipo (e opcionalmente por tier)."""
    processed = {str(t["company_id"]) for t in traces}
    gold_in_universe = {(c, ot) for (c, ot) in gold_keys if c in processed}

    # group by (model, tier?, opp_type)
    counts: dict[tuple, dict[str, int]] = defaultdict(
        lambda: {"tp": 0, "fp": 0, "fn": 0}
    )

    by_pair: dict[tuple[str, str], set[str]] = defaultdict(set)
    pairs_completed: set[tuple[str, str]] = set()
    for t in traces:
        if t.get("status") != "completed":
            continue
        c = str(t["company_id"])
        m = str(t["model_id"])
        pairs_completed.add((c, m))
        for opp in (t.get("submitted_opportunities") or []):
            by_pair[(c, m)].add(str(opp.get("opportunity_type")))

    # Itera sobre TODOS os pares com trace completed — inclusive os que
    # submeteram lista vazia. Iterar `by_pair.items()` pularia as submissões
    # vazias (`by_pair` só ganha entrada quando há ao menos uma oportunidade
    # submetida), o que zeraria os FN das empresas em que o agente decidiu não
    # submeter nada, inflando o recall.
    for (c, m) in pairs_completed:
        submitted = by_pair.get((c, m), set())
        tier = tier_of.get(c) if tier_of else None
        for ot in opportunity_types:
            in_sub = ot in submitted
            in_ref = (c, ot) in gold_in_universe
            key = (m, tier, ot)
            if in_sub and in_ref:
                counts[key]["tp"] += 1
            elif in_sub:
                counts[key]["fp"] += 1
            elif in_ref:
                counts[key]["fn"] += 1
    # FNs por empresas sem trace completed
    for c in {c for (c, _) in gold_in_universe}:
        for m in {str(t["model_id"]) for t in traces}:
            if (c, m) in pairs_completed:
                continue
            tier = tier_of.get(c) if tier_of else None
            for ot in opportunity_types:
                if (c, ot) in gold_in_universe:
                    counts[(m, tier, ot)]["fn"] += 1

    rows: list[dict[str, Any]] = []
    for (m, tier, ot), c in sorted(
        counts.items(),
        key=lambda x: (x[0][0], x[0][1] or "", x[0][2]),
    ):
        tp, fp, fn = c["tp"], c["fp"], c["fn"]
        p = tp / (tp + fp) if (tp + fp) else None
        r = tp / (tp + fn) if (tp + fn) else None
        f1 = (2 * p * r / (p + r)) if (p and r) else None
        rows.append({
            "model": m,
            "tier": tier or "(all)",
            "opportunity_type": ot,
            "tp": tp, "fp": fp, "fn": fn,
            "precision": p, "recall": r, "f1": f1,
        })
    return rows


def compute_process_metrics(
    traces: list[dict[str, Any]],
    tier_of: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Calcula métricas de processo por trace."""
    rows: list[dict[str, Any]] = []
    for t in traces:
        tables = collect_tables_inspected(t)
        critical_touched = tables & CRITICAL_TABLES
        rows.append({
            "company_id": t["company_id"],
            "model": t["model_id"],
            "tier": (tier_of or {}).get(t["company_id"], ""),
            "status": t["status"],
            "iterations": len(t["iterations"]),
            "tool_calls": t["tool_call_count"],
            "input_tokens": t["total_input_tokens"],
            "output_tokens": t["total_output_tokens"],
            "cost_usd": round(t["total_cost_usd"], 4),
            "tables_inspected_count": len(tables),
            "critical_tables_touched": len(critical_touched),
            "critical_coverage_pct": round(
                100 * len(critical_touched) / len(CRITICAL_TABLES), 1
            ),
            "first_critical_iter": first_iter_with_critical_query(t),
        })
    return rows


def _pct(x: float | None) -> str:
    return f"{x:.2f}" if x is not None else "N/A"


def main() -> None:
    root = experiment_root()
    config = load_experiment_config(root)

    # Gold
    reference_path = Path(os.environ["GOLD_REFERENCE_PATH"])
    gold_rows = pq.read_table(reference_path).to_pylist()
    gold_keys: set[tuple[str, str]] = set()
    rm = config.reference_month
    for row in gold_rows:
        rm_raw = str(row["reference_month"])
        if rm_raw[:7] != rm:
            continue
        gold_keys.add((str(row["company_id"]), str(row["engine_subtype"])))

    # Traces
    traces_dir = root / config.paths.traces_dir
    traces = [json.loads(p.read_text(encoding="utf-8"))
              for p in sorted(traces_dir.glob("*.json"))]
    print(f"Carregados: {len(traces)} traces, {len(gold_keys)} keys na Gold (mês {rm})")

    # Tiers
    tier_of = load_tiers_from_sample(root, config.paths.sampled_company_list)
    if tier_of:
        print(f"Tiers detectados: {Counter(tier_of.values())}")

    # ---- Binário (com breakdown por tier se houver) ----
    binary_overall = compute_pcf_binary(traces, gold_keys, config.opportunity_types, None)
    binary_by_tier = compute_pcf_binary(traces, gold_keys, config.opportunity_types, tier_of) if tier_of else []

    # ---- Processo ----
    process = compute_process_metrics(traces, tier_of)

    # ---- Saída para CSV ----
    results_dir = root / config.paths.results_dir
    results_dir.mkdir(parents=True, exist_ok=True)
    import csv
    for fname, rows in [
        ("binary_overall.csv", binary_overall),
        ("binary_by_tier.csv", binary_by_tier),
        ("process_per_trace.csv", process),
    ]:
        if not rows:
            (results_dir / fname).write_text("", encoding="utf-8")
            continue
        with (results_dir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    # ---- Relatório markdown ----
    md = []
    md.append("# Métricas (binárias + processo)\n")
    md.append(f"- Reference month: {rm}")
    md.append(f"- Traces: {len(traces)}")
    md.append(f"- Gold keys (mês alvo): {len(gold_keys)}")
    md.append(f"- Empresas processadas com trace: {len({t['company_id'] for t in traces})}")

    md.append("\n## P/R/F1 global por modelo × tipo\n")
    md.append("| modelo | tipo | TP | FP | FN | P | R | F1 |")
    md.append("|---|---|---|---|---|---|---|---|")
    for r in binary_overall:
        md.append(f"| {r['model']} | {r['opportunity_type']} | {r['tp']} | {r['fp']} | {r['fn']} | {_pct(r['precision'])} | {_pct(r['recall'])} | {_pct(r['f1'])} |")

    if binary_by_tier:
        md.append("\n## P/R/F1 por modelo × tier × tipo\n")
        md.append("| modelo | tier | tipo | TP | FP | FN | P | R | F1 |")
        md.append("|---|---|---|---|---|---|---|---|---|")
        for r in binary_by_tier:
            md.append(f"| {r['model']} | {r['tier']} | {r['opportunity_type']} | {r['tp']} | {r['fp']} | {r['fn']} | {_pct(r['precision'])} | {_pct(r['recall'])} | {_pct(r['f1'])} |")

    # Agregação processo por modelo
    md.append("\n## Métricas de processo (agregado por modelo)\n")
    md.append("| modelo | n | iter med | tool_calls med | cost_usd med | cost_usd soma | tabelas_inspecionadas med | crit_coverage_pct med | first_crit_iter med |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    by_model: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for p in process:
        by_model[p["model"]].append(p)
    def _med_int(rows_subset: list[dict[str, Any]], field: str) -> str:
        vals = [r[field] for r in rows_subset if r[field] is not None]
        return f"{int(statistics.median(vals))}" if vals else "—"

    def _med_flt(rows_subset: list[dict[str, Any]], field: str) -> str:
        vals = [r[field] for r in rows_subset if r[field] is not None]
        return f"{statistics.median(vals):.2f}" if vals else "—"

    for model, rows in sorted(by_model.items()):
        cost_sum = sum(r["cost_usd"] for r in rows)
        md.append(
            f"| {model} | {len(rows)} | {_med_int(rows, 'iterations')} | "
            f"{_med_int(rows, 'tool_calls')} | ${_med_flt(rows, 'cost_usd')} | "
            f"${cost_sum:.2f} | {_med_int(rows, 'tables_inspected_count')} | "
            f"{_med_flt(rows, 'critical_coverage_pct')}% | "
            f"{_med_int(rows, 'first_critical_iter')} |"
        )

    # Distribuição de tools
    md.append("\n## Uso de ferramentas (totais por modelo)\n")
    tools_by_model: dict[str, Counter] = defaultdict(Counter)
    for t in traces:
        for it in t["iterations"]:
            for tc in it["tool_calls"]:
                tools_by_model[t["model_id"]][tc["name"]] += 1
    all_tools = sorted(set().union(*[c.keys() for c in tools_by_model.values()]))
    md.append("| ferramenta | " + " | ".join(sorted(tools_by_model.keys())) + " |")
    md.append("|---|" + "|".join(["---"] * len(tools_by_model)) + "|")
    for tool in all_tools:
        row = f"| {tool} | " + " | ".join(
            str(tools_by_model[m][tool]) for m in sorted(tools_by_model.keys())
        ) + " |"
        md.append(row)

    # Top 5 por custo
    md.append("\n## Top 5 traces por custo\n")
    md.append("| modelo | empresa | tier | iter | calls | tabelas | crit% | first_crit | cost |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for p in sorted(process, key=lambda x: x["cost_usd"], reverse=True)[:5]:
        md.append(
            f"| {p['model']} | `{p['company_id'][:8]}…` | {p['tier'] or '—'} | "
            f"{p['iterations']} | {p['tool_calls']} | {p['tables_inspected_count']} | "
            f"{p['critical_coverage_pct']}% | {p['first_critical_iter']} | ${p['cost_usd']:.3f} |"
        )

    (results_dir / "metrics_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nRelatório escrito em {results_dir}/metrics_report.md")
    print("CSVs: binary_overall.csv, binary_by_tier.csv, process_per_trace.csv")
    print()
    for line in md:
        print(line)


if __name__ == "__main__":
    main()
