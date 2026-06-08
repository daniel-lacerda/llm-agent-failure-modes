# LLM Agent Failure Modes

Infraestrutura experimental e resultados de um estudo sobre **como agentes LLM de
ponta falham** ao identificar oportunidades de negócio sobre dados corporativos
reais — comparados contra um motor de regras determinístico de produção.

> **TCC — Pós-graduação Lato Sensu em Ciência de Dados, UFMG**
> **Autor:** Daniel Lacerda Pereira · **Orientadora:** Prof.ª Michele A. Brandão
> **Dados congelados:** piloto v3 (2026-05-25) — 30 empresas × 2 modelos = 60 execuções

---

## 👉 Comece por aqui

**[`experiment/HANDOFF_TCC.md`](experiment/HANDOFF_TCC.md)** é o **documento mestre,
auto-contido**: tese, domínio, desenho experimental, resultados, modos de falha,
limitações, reprodutibilidade e os prompts verbatim. Se você só vai ler uma coisa,
leia esse arquivo.

## A pergunta

Como agentes LLM (gpt-5.4 via OpenAI e claude-sonnet-4-6 via AWS Bedrock), com um
loop ReAct manual e 5 ferramentas de exploração de banco, falham ao identificar
oportunidades de **Carrinho Abandonado** e **Aniversário** sobre o banco MySQL real
de uma plataforma SaaS B2B de e-commerce (Zoppy) — sem receberem o algoritmo pronto?

## Resultado em uma linha

Em 30 empresas estratificadas por dificuldade: **cobertura 100%** (ambos modelos),
**precisão 100% em carrinho abandonado** mas **50–57% em aniversário** — 6 falsos
positivos em casos de fronteira. Tese sustentada: *agentes LLM acertam o tipo da
decisão mas falham na aritmética da decisão.*

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| [`experiment/`](experiment/) | O experimento: agente (ReAct + 5 ferramentas + 2 providers), runner, análise de métricas, configs e prompts. Ver [`experiment/README.md`](experiment/README.md). |
| [`experiment/HANDOFF_TCC.md`](experiment/HANDOFF_TCC.md) | 📄 Documento mestre — leia primeiro. |
| [`etl/`](etl/) | Os jobs PySpark/AWS Glue que produzem a referência ("Gold"): `revenue_engine_events` (Silver→Gold) e `workflow_analytics_monthly` (Bronze→Silver). |

## ⭐ Sobre os dados (não estão neste repositório)

Os dados primários — os **60 traces JSON**, a **Gold** de referência (Parquet) e os
**relatórios de métricas** — são **dados reais de produção da Zoppy** e
**insubstituíveis** (o banco não está mais acessível). Por serem dados de clientes
e este repositório ser público, eles **não são versionados** (ver `.gitignore`) e
devem ter **backup redundante por fora**.

Quem tiver os dados localmente em `experiment/data/` pode confirmar a integridade
sem banco, API nem dependências:

```bash
cd experiment && python3 verify_integrity.py
```

E recalcular todas as métricas a partir dos dados salvos (sem banco):

```bash
cd experiment && uv sync
GOLD_REFERENCE_PATH=data/gold/revenue_engine_events_2026-04.parquet \
  uv run python -m analysis.process_metrics
```

## Licença

[MIT](LICENSE) — o código. Os dados de produção da Zoppy não são distribuídos.
