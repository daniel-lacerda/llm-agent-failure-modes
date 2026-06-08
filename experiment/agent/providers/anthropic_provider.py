"""Provedor Anthropic via AWS Bedrock (boto3 bedrock-runtime).

Usa o endpoint Bedrock da AWS em us-east-1 para chamar `global.anthropic.claude-sonnet-4-6`.
Auth via `AWS_BEARER_TOKEN_BEDROCK` (variável de ambiente lida automaticamente
pelo botocore — `boto3.client('bedrock-runtime', region_name='us-east-1')` já
resolve sem precisar passar a chave explicitamente).

Body e response seguem o wrapper Anthropic Messages exposto pelo Bedrock:
- request body: `{anthropic_version, max_tokens, system, messages, tools}` (JSON bytes).
- response body: `{content, usage, stop_reason, ...}` (JSON, lido de `response['body']`).

boto3 é síncrono — embrulhamos cada chamada em `asyncio.to_thread()` para preservar
a interface async do `LLMProvider`. Sem dependência adicional (aioboto3).

Retry para throttling: captura `ClientError` com `Error.Code == 'ThrottlingException'`,
respeita `Retry-After` quando o header chega, senão backoff exponencial. Outras
falhas borbulham e são marcadas como `status=error` no trace.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

import boto3
import structlog
from botocore.config import Config
from botocore.exceptions import ClientError

from agent.providers.base import (
    AssistantTurn,
    ConversationTurn,
    LLMProvider,
    ProviderResponse,
    ToolCall,
    ToolResultsTurn,
    UserTurn,
)
from agent.tools.base import Tool

# Margem confortável para raciocínio + tool calls numa única resposta.
_MAX_TOKENS = 8192
# Versão do payload Anthropic exposto pelo Bedrock (constante hoje).
_ANTHROPIC_VERSION = "bedrock-2023-05-31"

# Retry config para ThrottlingException (rate limit AWS). Em Tier 2 Anthropic
# direto raramente disparava; em Bedrock o limite é por conta AWS e pode variar.
_MAX_RETRIES = 8
_BASE_BACKOFF_S = 2.0

_log = structlog.get_logger(__name__)


class AnthropicProvider(LLMProvider):
    """Provedor Claude via Bedrock. Mantém o nome `AnthropicProvider` para que o
    factory e o resto do código não precisem mudar — a mudança é interna."""

    def __init__(self, *, api_key: str | None = None, model_id: str):
        # api_key é mantido na assinatura por compatibilidade com a factory,
        # mas não é usado: boto3 lê AWS_BEARER_TOKEN_BEDROCK do ambiente.
        _ = api_key
        self.model_id = model_id
        # Reduz timeout default do botocore (~60s) — chamadas Bedrock que
        # demoram muito provavelmente travaram; é melhor falhar e retentar.
        boto_config = Config(
            region_name="us-east-1",
            read_timeout=120,
            connect_timeout=10,
            retries={"max_attempts": 1},  # retry nosso é mais informado
        )
        self._client = boto3.client("bedrock-runtime", config=boto_config)

    async def aclose(self) -> None:
        # boto3 client não tem aclose real; .close() existe e libera o pool HTTP.
        await asyncio.to_thread(self._client.close)

    async def respond(
        self,
        system_prompt: str,
        conversation: list[ConversationTurn],
        tools: list[Tool],
    ) -> ProviderResponse:
        messages = self._convert_messages(conversation)
        tool_specs = [self._convert_tool(t) for t in tools]

        body = json.dumps({
            "anthropic_version": _ANTHROPIC_VERSION,
            "max_tokens": _MAX_TOKENS,
            "system": system_prompt,
            "messages": messages,
            "tools": tool_specs,
        }).encode("utf-8")

        raw = await self._invoke_with_retry(body)

        text_chunks: list[str] = []
        tool_calls: list[ToolCall] = []
        for block in raw.get("content", []):
            btype = block.get("type")
            if btype == "text":
                text_chunks.append(block.get("text", ""))
            elif btype == "tool_use":
                args = block.get("input")
                if not isinstance(args, dict):
                    args = {}
                tool_calls.append(ToolCall(
                    call_id=block["id"],
                    name=block["name"],
                    arguments=args,
                ))
            # thinking/redacted_thinking/etc: ignorados (não habilitados).

        usage = raw.get("usage") or {}
        return ProviderResponse(
            text="".join(text_chunks),
            tool_calls=tool_calls,
            input_tokens=int(usage.get("input_tokens", 0)),
            output_tokens=int(usage.get("output_tokens", 0)),
            raw=raw,
            stop_reason=raw.get("stop_reason"),
        )

    # --- chamada com retry --------------------------------------------------

    async def _invoke_with_retry(self, body: bytes) -> dict[str, Any]:
        """Chama Bedrock invoke_model com retry em ThrottlingException."""
        for attempt in range(_MAX_RETRIES):
            try:
                response = await asyncio.to_thread(
                    self._client.invoke_model,
                    modelId=self.model_id,
                    body=body,
                    contentType="application/json",
                    accept="application/json",
                )
                payload = response["body"].read()
                return json.loads(payload)
            except ClientError as e:
                code = e.response.get("Error", {}).get("Code")
                if code != "ThrottlingException":
                    raise
                if attempt == _MAX_RETRIES - 1:
                    raise
                # `Retry-After` (segundos) quando disponível.
                retry_after_raw = (
                    e.response.get("ResponseMetadata", {})
                    .get("HTTPHeaders", {})
                    .get("retry-after")
                )
                wait_s: float
                if retry_after_raw:
                    try:
                        wait_s = float(retry_after_raw)
                    except ValueError:
                        wait_s = _BASE_BACKOFF_S * (2 ** attempt)
                else:
                    wait_s = _BASE_BACKOFF_S * (2 ** attempt)
                wait_s = min(wait_s, 90.0)
                _log.warning(
                    "bedrock throttling; waiting before retry",
                    attempt=attempt + 1,
                    wait_s=wait_s,
                    model_id=self.model_id,
                )
                await asyncio.sleep(wait_s)
        raise RuntimeError("throttling retry budget exhausted")

    # --- conversões ---------------------------------------------------------

    @staticmethod
    def _convert_tool(t: Tool) -> dict[str, Any]:
        # Bedrock Anthropic aceita o mesmo schema do SDK direto.
        return {
            "name": t.name,
            "description": t.description,
            "input_schema": t.parameters_schema,
        }

    @staticmethod
    def _convert_messages(conversation: list[ConversationTurn]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for turn in conversation:
            if isinstance(turn, UserTurn):
                out.append({"role": "user", "content": turn.text})
            elif isinstance(turn, AssistantTurn):
                content_blocks: list[dict[str, Any]] = []
                if turn.text:
                    content_blocks.append({"type": "text", "text": turn.text})
                for tc in turn.tool_calls:
                    content_blocks.append({
                        "type": "tool_use",
                        "id": tc.call_id,
                        "name": tc.name,
                        "input": tc.arguments,
                    })
                if not content_blocks:
                    content_blocks.append({"type": "text", "text": ""})
                out.append({"role": "assistant", "content": content_blocks})
            elif isinstance(turn, ToolResultsTurn):
                blocks = [
                    {
                        "type": "tool_result",
                        "tool_use_id": r.call_id,
                        "content": json.dumps(r.result, ensure_ascii=False, default=str),
                        "is_error": r.is_error,
                    }
                    for r in turn.results
                ]
                out.append({"role": "user", "content": blocks})
        return out
