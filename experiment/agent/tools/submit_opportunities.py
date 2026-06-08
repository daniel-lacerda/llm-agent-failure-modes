"""Ferramenta submit_opportunities.

Encerra a execução do agente. Recebe a lista de oportunidades identificadas,
valida cada item contra `config/opportunity_schema.json` e marca o contexto como
terminado. A validação é total: nenhuma oportunidade é parcialmente aceita.

Falha de validação:
- A execução é marcada como `status=failed` no trace (modo de falha
  `invalid_submission`).
- O retorno da ferramenta inclui `validation: "failed"` + lista de erros (o agente
  já não vai poder reagir, mas o trace registra que o modelo recebeu o feedback).

Sucesso:
- Oportunidades persistidas em `ctx.submitted_opportunities`.
- `ctx.terminated = True` — o ReAct loop encerra na próxima iteração.

Vale para a comparação semântica posterior: a validação aqui é estrutural
(schema). A correspondência contra o Gold é feita pelo analysis/compute_metrics.py.
"""

from __future__ import annotations

from typing import Any

import jsonschema

from agent.tools.base import Tool, ToolContext

_DESCRIPTION = (
    "Submete a lista final de oportunidades identificadas para esta empresa e "
    "encerra a execução. Use APENAS quando sua análise estiver completa. Após "
    "essa chamada não há novas iterações."
)


_PARAMETERS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "opportunities": {
            "type": "array",
            "description": "Lista de oportunidades identificadas. Pode estar vazia.",
            "items": {"type": "object"},
        }
    },
    "required": ["opportunities"],
    "additionalProperties": False,
}


async def _execute(
    ctx: ToolContext,
    opportunities: list[dict[str, Any]],
) -> dict[str, Any]:
    validator = jsonschema.Draft202012Validator(ctx.opportunity_schema)

    errors: list[dict[str, Any]] = []
    for idx, opp in enumerate(opportunities):
        for err in validator.iter_errors(opp):
            errors.append({
                "index": idx,
                "path": list(err.absolute_path),
                "message": err.message,
            })

    # Consistência com o escopo da execução: company_id e reference_month devem
    # bater com a empresa/mês atribuídos a esta execução.
    for idx, opp in enumerate(opportunities):
        if opp.get("company_id") != ctx.company_id:
            errors.append({
                "index": idx,
                "path": ["company_id"],
                "message": (
                    f"company_id={opp.get('company_id')!r} não bate com a "
                    f"empresa designada para esta execução ({ctx.company_id})"
                ),
            })
        if opp.get("reference_month") != ctx.reference_month:
            errors.append({
                "index": idx,
                "path": ["reference_month"],
                "message": (
                    f"reference_month={opp.get('reference_month')!r} não bate com "
                    f"o mês designado ({ctx.reference_month})"
                ),
            })

    validation = "failed" if errors else "passed"

    ctx.submitted_opportunities = opportunities
    ctx.submission_validation = {"status": validation, "errors": errors}
    ctx.terminated = True

    return {
        "received": True,
        "validation": validation,
        "errors": errors,
        "count": len(opportunities),
    }


submit_opportunities = Tool(
    name="submit_opportunities",
    description=_DESCRIPTION,
    parameters_schema=_PARAMETERS_SCHEMA,
    executor=_execute,
    terminates_loop=True,
)
