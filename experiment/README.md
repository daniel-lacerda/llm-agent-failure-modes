# Experimento — Modos de Falha de Agentes LLM (TCC)

Caracterização qualitativa de como agentes LLM de ponta (gpt-5.4 e claude-sonnet-4-6)
falham ao identificar oportunidades de negócio (carrinho abandonado e aniversário)
sobre o banco MySQL real da Zoppy, comparados com um motor de regras de referência
(PySpark/AWS Glue).

**Autor:** Daniel Lacerda Pereira — TCC pós-graduação em Ciência de Dados, UFMG.

---

## 👉 Comece por aqui

**[`HANDOFF_TCC.md`](HANDOFF_TCC.md)** — documento mestre, auto-contido. Tudo que importa
(tese, domínio, desenho experimental, resultados, modos de falha, limitações,
reprodutibilidade, prompts verbatim) está lá. Leia-o primeiro.

## Verificar integridade dos dados (rodar ao chegar num computador novo)

```bash
python3 verify_integrity.py
```

Confirma que os 60 traces, a Gold de referência e os relatórios chegaram inteiros.
**Não precisa de banco, API, nem dependências** — só Python 3.

## Estrutura rápida

| Caminho | Conteúdo |
|---|---|
| `HANDOFF_TCC.md` | 📄 Documento mestre — leia primeiro |
| `agent/` | Código do agente (5 ferramentas, 2 providers, ReAct loop) |
| `runner/` | Orquestração das execuções (piloto, resume) |
| `analysis/` | Cálculo de métricas (`process_metrics.py` é o atual) |
| `config/` | Configs versionados (mês, modelos, mapeamento de domínios, lista piloto) |
| `data/gold/` | ⭐ A referência: `revenue_engine_events_2026-04.parquet` (416 oportunidades) |
| `data/traces/` | ⭐ Os 60 traces JSON (dados primários, insubstituíveis) |
| `data/results/` | ⭐ Métricas + 5 relatórios de análise |

> ⭐ = dados insubstituíveis (não estão no git, o banco não está mais acessível). **Faça backup redundante.**

## Resultado em uma linha

Em 30 empresas: **cobertura 100%** (ambos modelos), **precisão 100% em carrinho abandonado**
mas **50–57% em aniversário** — 6 falsos positivos em casos de fronteira. Tese sustentada:
*agentes LLM acertam o tipo da decisão mas falham na aritmética da decisão.*

## Recalcular métricas a partir dos dados salvos (sem banco)

```bash
uv sync
GOLD_REFERENCE_PATH=data/gold/revenue_engine_events_2026-04.parquet \
  uv run python -m analysis.process_metrics
```

## Notas metodológicas

- Sem frameworks agênticos (LangChain etc.). SDKs nativos: OpenAI direto, Anthropic via
  AWS Bedrock (`bedrock-runtime`). O objeto de estudo é o modelo — camadas intermediárias
  introduziriam ruído.
- Temperatura e seed: defaults da API (não setados).
- Orçamento por execução: 50 tool calls. Esgotamento → `budget_exhausted`.
- Reprodutibilidade depende de versionar todos os inputs do modelo: prompts (`agent/prompts/`),
  schemas e mapeamentos (`config/`). O system prompt final está reproduzido verbatim no
  Apêndice A do `HANDOFF_TCC.md`.
