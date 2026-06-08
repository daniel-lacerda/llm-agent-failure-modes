"""Loop ReAct manual.

Algoritmo:
1. Inicializa conversation com [UserTurn(user_prompt)].
2. Chama provider.respond(system_prompt, conversation, tools).
3. Anexa AssistantTurn(text, tool_calls).
4. Se sem tool_calls e não terminou → status=stopped_without_submission.
5. Executa cada tool call sequencialmente (cada uma com try/except).
6. Anexa ToolResultsTurn.
7. Verifica condições de parada:
   - ctx.terminated → status final (completed ou invalid_submission).
   - tool_call_count >= budget → status=budget_exhausted.
8. Volta a 2.

Decisões deliberadas:
- Tool calls executadas **sequencialmente**, não em paralelo. Razões:
  (a) o experimento estuda o comportamento do modelo; paralelismo introduz
  variabilidade na ordem dos resultados que dificulta análise comparativa;
  (b) o pool MySQL tem maxsize pequeno; serial preserva headroom.
- Falha em uma tool call → tool_result com `is_error=True`, loop continua. O
  modelo decide se recupera ou desiste.
- Exceção fora de uma tool call (e.g. provider HTTP error) → trace marcado como
  `error`, com `error_message` populado.
"""

from __future__ import annotations

import asyncio
import time
import traceback
import uuid
from typing import Any

import structlog

from agent.config import ExperimentConfig
from agent.pricing import estimate_cost_usd
from agent.providers.base import (
    AssistantTurn,
    ConversationTurn,
    LLMProvider,
    ToolCall,
    ToolResultItem,
    ToolResultsTurn,
    UserTurn,
)
from agent.tools.base import Tool, ToolContext
from agent.tools.registry import get_tool
from agent.trace import (
    IterationRecord,
    IterationToolCall,
    IterationToolResult,
    Trace,
    now_iso,
)

_log = structlog.get_logger(__name__)


# Status finais possíveis. Documentado aqui (single source of truth) para que
# o analysis/compute_metrics.py possa enumerá-los sem repetir a lógica.
STATUS_COMPLETED = "completed"
STATUS_INVALID_SUBMISSION = "invalid_submission"
STATUS_BUDGET_EXHAUSTED = "budget_exhausted"
STATUS_STOPPED_WITHOUT_SUBMISSION = "stopped_without_submission"
STATUS_ERROR = "error"


async def run_react_loop(
    *,
    provider: LLMProvider,
    provider_name: str,
    tools: list[Tool],
    system_prompt: str,
    user_prompt: str,
    ctx: ToolContext,
    config: ExperimentConfig,
) -> Trace:
    """Executa um agente para uma empresa específica e retorna o Trace completo."""
    trace = Trace(
        execution_id=uuid.uuid4().hex,
        company_id=ctx.company_id,
        reference_month=ctx.reference_month,
        model_provider=provider_name,
        model_id=provider.model_id,
        started_at=now_iso(),
        ended_at=None,
        status=STATUS_ERROR,  # default pessimista, sobrescrito ao final
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    conversation: list[ConversationTurn] = [UserTurn(text=user_prompt)]
    iteration_index = 0

    try:
        while True:
            response = await provider.respond(
                system_prompt=system_prompt,
                conversation=conversation,
                tools=tools,
            )

            # Anexar AssistantTurn ANTES de executar tool calls — invariante
            # para que a próxima chamada veja o assistant na conversa.
            conversation.append(AssistantTurn(
                text=response.text,
                tool_calls=response.tool_calls,
            ))

            iteration = IterationRecord(
                iteration_index=iteration_index,
                model_text=response.text,
                tool_calls=[
                    IterationToolCall(name=tc.name, args=tc.arguments, call_id=tc.call_id)
                    for tc in response.tool_calls
                ],
                tool_results=[],
                input_tokens=response.input_tokens,
                output_tokens=response.output_tokens,
                stop_reason=response.stop_reason,
                raw_response=response.raw,
            )
            trace.total_input_tokens += response.input_tokens
            trace.total_output_tokens += response.output_tokens

            if not response.tool_calls:
                # Modelo parou sem submeter — modo de falha registrado.
                trace.iterations.append(iteration)
                trace.status = STATUS_STOPPED_WITHOUT_SUBMISSION
                break

            # Executa tool calls sequencialmente.
            tool_results: list[ToolResultItem] = []
            for tc in response.tool_calls:
                trace.tool_call_count += 1
                result_dict, is_error, elapsed_ms = await _execute_tool_call(tc, ctx)
                iteration.tool_results.append(IterationToolResult(
                    call_id=tc.call_id,
                    result=result_dict,
                    is_error=is_error,
                    execution_time_ms=elapsed_ms,
                ))
                tool_results.append(ToolResultItem(
                    call_id=tc.call_id,
                    result=result_dict,
                    is_error=is_error,
                ))

            conversation.append(ToolResultsTurn(results=tool_results))
            trace.iterations.append(iteration)

            # Terminação por submit_opportunities.
            if ctx.terminated:
                validation = (ctx.submission_validation or {}).get("status")
                trace.submitted_opportunities = ctx.submitted_opportunities
                trace.submission_validation = ctx.submission_validation
                trace.status = (
                    STATUS_COMPLETED if validation == "passed" else STATUS_INVALID_SUBMISSION
                )
                break

            # Orçamento esgotado.
            if trace.tool_call_count >= config.tool_call_budget:
                trace.status = STATUS_BUDGET_EXHAUSTED
                break

            iteration_index += 1

    except Exception as e:
        _log.exception(
            "react loop crashed",
            company_id=ctx.company_id,
            model=provider.model_id,
        )
        trace.status = STATUS_ERROR
        trace.error_message = f"{type(e).__name__}: {e}\n{traceback.format_exc()}"

    trace.ended_at = now_iso()
    trace.total_cost_usd = estimate_cost_usd(
        provider.model_id, trace.total_input_tokens, trace.total_output_tokens
    )
    return trace


async def _execute_tool_call(
    tc: ToolCall,
    ctx: ToolContext,
) -> tuple[dict[str, Any], bool, int]:
    """Executa uma tool call, capturando erros como tool_result com is_error.

    Retorna `(result_dict, is_error, execution_time_ms)`.
    """
    start = time.perf_counter()
    tool = get_tool(tc.name)
    if tool is None:
        elapsed = int((time.perf_counter() - start) * 1000)
        return (
            {"error": f"unknown tool: {tc.name}", "available_tools": [
                "list_database_structure",
                "describe_table",
                "sample_rows",
                "execute_sql",
                "submit_opportunities",
            ]},
            True,
            elapsed,
        )

    try:
        result = await tool.execute(ctx, **tc.arguments)
        elapsed = int((time.perf_counter() - start) * 1000)
        return result, False, elapsed
    except TypeError as e:
        # Argumentos errados (extras, ausentes, tipos inválidos). Esses são erros
        # do modelo, não da nossa implementação — devolvemos como tool_result.
        elapsed = int((time.perf_counter() - start) * 1000)
        return (
            {"error": f"invalid arguments to {tc.name}: {e}", "received_args": tc.arguments},
            True,
            elapsed,
        )
    except asyncio.CancelledError:
        raise
    except Exception as e:
        elapsed = int((time.perf_counter() - start) * 1000)
        _log.exception("tool execution error", tool=tc.name, args=tc.arguments)
        return (
            {"error": f"{type(e).__name__}: {e}", "tool": tc.name},
            True,
            elapsed,
        )
