"""Provedor OpenAI usando o SDK oficial (`openai`).

Usa a Chat Completions API. Sem parâmetros opcionais além dos definidos pelo desenho do experimento:
sem `temperature`, sem `seed`, sem `top_p`. Apenas `model`, `messages`, `tools`.
Isso preserva os defaults da API — qualquer comportamento estocástico observado
é responsabilidade do modelo, não da nossa configuração.

Nota: para modelos da família GPT-5 com reasoning, a Responses API seria o caminho
mais moderno; se Daniel decidir migrar, este arquivo é o ponto de mudança isolado.
A interface ConversationTurn sobrevive intacta.
"""

from __future__ import annotations

import json
import uuid
from typing import Any

from openai import AsyncOpenAI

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


class OpenAIProvider(LLMProvider):
    def __init__(self, *, api_key: str, model_id: str):
        self.model_id = model_id
        self._client = AsyncOpenAI(api_key=api_key)

    async def aclose(self) -> None:
        await self._client.close()

    async def respond(
        self,
        system_prompt: str,
        conversation: list[ConversationTurn],
        tools: list[Tool],
    ) -> ProviderResponse:
        messages = self._convert_messages(system_prompt, conversation)
        tool_specs = [self._convert_tool(t) for t in tools]

        response = await self._client.chat.completions.create(
            model=self.model_id,
            messages=messages,
            tools=tool_specs,
        )

        choice = response.choices[0]
        msg = choice.message

        tool_calls: list[ToolCall] = []
        for tc in (msg.tool_calls or []):
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"__raw_arguments__": tc.function.arguments}
            tool_calls.append(ToolCall(
                call_id=tc.id,
                name=tc.function.name,
                arguments=args,
            ))

        return ProviderResponse(
            text=msg.content or "",
            tool_calls=tool_calls,
            input_tokens=response.usage.prompt_tokens if response.usage else 0,
            output_tokens=response.usage.completion_tokens if response.usage else 0,
            raw=response.model_dump(),
            stop_reason=choice.finish_reason,
        )

    # --- conversões --------------------------------------------------------

    @staticmethod
    def _convert_tool(t: Tool) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters_schema,
            },
        }

    @staticmethod
    def _convert_messages(
        system_prompt: str,
        conversation: list[ConversationTurn],
    ) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
        for turn in conversation:
            if isinstance(turn, UserTurn):
                out.append({"role": "user", "content": turn.text})
            elif isinstance(turn, AssistantTurn):
                msg: dict[str, Any] = {"role": "assistant", "content": turn.text or None}
                if turn.tool_calls:
                    msg["tool_calls"] = [
                        {
                            "id": tc.call_id,
                            "type": "function",
                            "function": {
                                "name": tc.name,
                                "arguments": json.dumps(tc.arguments, ensure_ascii=False),
                            },
                        }
                        for tc in turn.tool_calls
                    ]
                out.append(msg)
            elif isinstance(turn, ToolResultsTurn):
                # OpenAI espera uma mensagem `tool` por resultado, com tool_call_id.
                for result in turn.results:
                    out.append({
                        "role": "tool",
                        "tool_call_id": result.call_id,
                        "content": json.dumps(result.result, ensure_ascii=False, default=str),
                    })
        return out


def make_call_id() -> str:
    """ID estável para tool calls quando precisarmos gerar do nosso lado.

    Não usado no fluxo normal (a OpenAI gera IDs), mas serve para reusar a mesma
    convenção em ramos de teste/recuperação.
    """
    return f"call_{uuid.uuid4().hex[:24]}"
