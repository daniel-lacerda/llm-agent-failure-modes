# HANDOFF MESTRE — Experimento de Caracterização de Modos de Falha de Agentes LLM

> **Documento único e auto-contido.** Escrito para ser levado a um novo computador, sem acesso ao histórico de conversas que o produziu, sem acesso ao banco de dados da empresa, e sem mais contexto além deste arquivo + os arquivos do repositório. Tudo que importa está aqui ou apontado aqui.

**Autor da pesquisa:** Daniel Lacerda Pereira
**Trabalho:** TCC de pós-graduação Lato Sensu em Ciência de Dados, UFMG
**Orientadora:** Prof.ª Michele A. Brandão
**Data de congelamento dos dados:** 2026-05-25 (piloto v3)
**Data deste documento:** 2026-06-02

---

## 0. Como usar este documento

Este é o documento-raiz. Ele resume **todo o conhecimento e todos os resultados** do experimento. Os outros artefatos do repositório (código, traces, CSVs, relatórios) são referenciados aqui e continuam válidos. Ordem de leitura sugerida para o seu agente acadêmico:

1. Seções 1–4 (contexto, tese, domínio, desenho) — entender o quê e por quê.
2. Seção 9 (resultados) + Seção 10 (modos de falha) — o material central do TCC.
3. Seção 12 (limitações) — para a discussão honesta no texto.
4. Apêndices (prompts verbatim, glossário) — para reproduzir/citar com fidelidade.

### Estado importante (junho/2026)

- O experimento foi **congelado no piloto v3**: 30 empresas × 2 modelos = **60 execuções**. Esse é o conjunto de resultados final do TCC (acordado com a empresa; não haverá full run com ~1600 empresas).
- O acesso ao banco MySQL de produção **não estará mais disponível**. Portanto: os 60 traces JSON, a tabela Gold de referência (Parquet) e os CSVs de métricas que estão em `experiment/data/` são **os dados primários e insubstituíveis**. **Faça backup deles em múltiplos lugares.**
- Tudo é reprodutível em termos de *código*, mas não em termos de *dados novos* (exigiria reconectar ao banco).

---

## 1. Nota sobre integridade dos dados (ler primeiro)

Em 2026-06-02, durante a preparação para copiar o repositório, a pasta do projeto foi acidentalmente movida para a Lixeira do sistema e depois restaurada na íntegra (60 traces, Gold, resultados, código, ETLs — tudo recuperado). Lição: **os dados em `experiment/data/` não estão sob controle de versão** (são gitignored por conterem outputs grandes). Eles existem apenas como arquivos locais. Antes de qualquer coisa no computador novo:

```bash
# Faça uma cópia de segurança imediata da pasta de dados
cp -a experiment/data ~/backup_tcc_experiment_data_$(date +%Y%m%d)
```

---

## 2. A pesquisa

### 2.1. Pergunta de pesquisa

Como agentes LLM de ponta (estado-da-arte) **falham** quando incumbidos de **identificar oportunidades de negócio documentadas** sobre dados corporativos reais, tendo acesso de exploração ao banco mas sem receber o algoritmo pronto?

### 2.2. Tese central (sustentada pelos resultados)

**Agentes LLM acertam o "tipo" da decisão mas falham na "aritmética" da decisão.** Eles identificam corretamente *que existe* uma oportunidade e *de que tipo* ela é (cobertura/recall alto), mas falham em aplicar consistentemente os limiares quantitativos que separam uma oportunidade real de uma irrelevante (precisão baixa, especialmente em casos de fronteira).

### 2.3. O que torna o experimento metodologicamente honesto

Duas decisões críticas que evoluíram durante o trabalho (ver histórico na Seção 4.4):

1. **O prompt NÃO entrega o algoritmo.** A versão final do prompt descreve as oportunidades em **linguagem de negócio** (o que é, quando existe, como quantificar conceitualmente), mas **não** fornece thresholds numéricos, fórmulas exatas, nomes de tabelas a usar, nem as queries SQL. O agente precisa **descobrir** tudo isso explorando o banco. (Uma versão inicial entregava demais e produzia 100% de acerto trivial — foi corrigida.)
2. **A referência ("Gold") é um motor de regras de produção real**, implementado em PySpark/AWS Glue, que roda mensalmente e identifica essas mesmas oportunidades de forma determinística. Comparamos o agente contra essa Gold.

---

## 3. O domínio (conhecimento de negócio essencial)

### 3.1. A plataforma Zoppy

Zoppy é uma plataforma SaaS B2B que ajuda lojas de e-commerce a operar comunicação com seus clientes finais. As empresas-clientes (lojistas) integram suas lojas (principalmente WooCommerce) e usam a Zoppy para automatizar mensagens (WhatsApp, e-mail, SMS), gerar tarefas para vendedores, distribuir cupons e medir vendas atribuídas. O núcleo do produto é o **motor de workflows**: cada empresa configura fluxos automatizados (carrinho abandonado, aniversário, NPS, etc.).

O **Agente CSM** (o produto que motivou este experimento) identifica mensalmente quais oportunidades de comunicação cada empresa está deixando passar — por exemplo, tem clientes aniversariando mas o fluxo de aniversário está desativado.

### 3.2. As duas oportunidades estudadas

| Tipo | Definição de negócio | Existe quando... |
|---|---|---|
| **abandoned_cart** | Cliente colocou produtos no carrinho mas não finalizou a compra. | A empresa tem volume relevante de carrinhos abandonados E **não** tem automação de recuperação ativa. |
| **birthday** | Clientes que fazem aniversário no mês **seguinte** ao de referência. | A empresa tem cobertura razoável de datas de nascimento cadastradas E aniversariantes no próximo mês E **não** tem fluxo de aniversário ativo. |

### 3.3. Estrutura do banco MySQL (Aurora, read-replica de produção)

**Dois schemas relevantes** (descoberta importante — o experimento precisou expor ambos ao agente):

- **`zoppy`** — ~207 tabelas. App principal: cadastros, vendas, comunicações, integrações.
- **`workflow`** — ~26 tabelas. Motor de fluxos: templates, steps, triggers, regras, segmentos.

**Convenções:** Tabelas em `PascalCase`, colunas em `camelCase`, schemas em `lowercase`. IDs são UUID `char(36)`. Quase toda tabela operacional tem `companyId`, `createdAt`, `updatedAt`, `deletedAt` (soft delete; `IS NULL` = registro vivo).

### 3.4. As 10 tabelas críticas (derivadas do estudo dos ETLs)

Estas são as tabelas que o motor de referência efetivamente consulta. A métrica de processo "cobertura de tabelas críticas" mede quantas delas o agente tocou.

| Tabela | Papel |
|---|---|
| `zoppy.Companies` | Cadastro de empresas. Filtros universais: `deletedAt IS NULL`, `isTest = 0`, idade. |
| `zoppy.Clients` | **Clientes finais (fonte ATUAL).** Coluna `birthDate` — usada para aniversário. |
| `zoppy.WcCustomers` | Clientes finais (tabela **legada/deprecated** — confunde o agente). |
| `zoppy.WcOrders` | Pedidos. Vendas reais = `status='completed'`. |
| `zoppy.AbandonedCarts` | Carrinhos abandonados (fonte primária de abandoned_cart). |
| `workflow.Workflows` | Templates de fluxo. `type='TEMPLATE'`, `parentId IS NULL`, `active=1`. |
| `workflow.WorkflowSteps` | Passos dos workflows. |
| `workflow.StepTriggers` | Gatilhos dos passos. |
| `workflow.StepTriggerRules` | Regras dos gatilhos. `type='BIRTH_DATE'` identifica fluxo de aniversário. |
| `zoppy.WcCouponAlerts` / `zoppy.Tasks` | Saídas concretas dos fluxos (mensagens enviadas, tarefas). |

### 3.5. A assimetria que explica os resultados (CRÍTICO para o TCC)

**Identificar se um fluxo de Carrinho Abandonado está ativo** é simples: basta um filtro direto em `workflow.Workflows` por `entityType='ABANDONED_CART' AND active=1 AND deletedAt IS NULL`.

**Identificar se um fluxo de Aniversário está ativo** exige uma **cadeia de 4 joins**: `workflow.Workflows (entityType='CUSTOMER') → workflow.WorkflowSteps → workflow.StepTriggers → workflow.StepTriggerRules (type='BIRTH_DATE')`.

Essa diferença de complexidade estrutural é a explicação central de por que **a precisão em abandoned_cart foi 100% e em birthday foi ~50–57%** nos resultados. O agente erra mais onde a descoberta é mais difícil.

---

## 4. Desenho experimental

### 4.1. Os dois agentes comparados

| Modelo | Provider/acesso | model id |
|---|---|---|
| **gpt-5.4** | OpenAI SDK direto (Chat Completions) | `gpt-5.4` |
| **claude-sonnet-4-6** | **AWS Bedrock** (`bedrock-runtime`, us-east-1), auth via `AWS_BEARER_TOKEN_BEDROCK` | `global.anthropic.claude-sonnet-4-6` |

Configuração comum: temperatura e seed = **defaults da API** (não setados — decisão metodológica do handoff original). Sem frameworks agênticos (LangChain etc.) — SDKs nativos para evitar ruído de camadas intermediárias.

### 4.2. Arquitetura do agente: ReAct loop manual

Cada execução (um par empresa × modelo) roda um loop ReAct implementado à mão:

1. Modelo recebe histórico + 5 ferramentas disponíveis.
2. Modelo responde com raciocínio (thought) + chamadas de ferramenta (tool_calls).
3. Aplicação executa as ferramentas, anexa resultados ao histórico.
4. Repete até: `submit_opportunities` ser chamada, orçamento de 50 tool calls esgotar, erro, ou o modelo parar sem submeter.

### 4.3. As 5 ferramentas (a única interface do agente com o mundo)

| Ferramenta | O que faz | Limites |
|---|---|---|
| `list_database_structure()` | Estrutura do banco agrupada por domínio funcional (9 domínios + "outros"), nomes qualificados `schema.Tabela`. | — |
| `describe_table(table_name)` | Colunas, tipos, nullability, PK, FKs. Aceita `schema.Tabela` ou resolve nome único. | — |
| `sample_rows(table_name, n=5)` | Até N linhas (com `LIMIT n`, **não** `ORDER BY RAND()` — ver nota técnica abaixo). | n ≤ 20 |
| `execute_sql(query)` | SQL arbitrário, **apenas SELECT** (gate de 3 camadas). | 100 linhas, timeout 30s (server-side `MAX_EXECUTION_TIME`) |
| `submit_opportunities(opportunities)` | Encerra a execução. Valida cada item contra JSON Schema. | — |

**Nota técnica (incidente resolvido):** a primeira versão de `sample_rows` usava `ORDER BY RAND()`, que travou o servidor MySQL com queries de 10+ min em tabelas grandes (`zoppy.Clients` tem 133k+ linhas em algumas empresas). Trocado por `LIMIT n` simples + `SET SESSION MAX_EXECUTION_TIME` server-side em todas as queries. As linhas amostradas deixaram de ser aleatórias, mas para inspeção de shape isso é suficiente.

### 4.4. Histórico de versões (por que chegamos onde chegamos)

| Versão | Spec do agente | Amostra | Resultado | Lição |
|---|---|---|---|---|
| **v1** | **Inflado** — continha thresholds, fórmulas, queries SQL, cadeia de joins (extraídos dos ETLs). System prompt ~14.282 chars. | 15 empresas por volume de pedidos | **P=1.0, C=1.0 (ambos modelos, ambos tipos)** — acerto trivial | O prompt entregava o algoritmo. Não media discovery. |
| **v2** | **Atenuado** — só linguagem de negócio. ~8.832 chars. | 10 empresas por dificuldade (borderline/outlier/workflow_amb) | P=0.83, C=0.67. **4 modos de falha emergiram.** | Atenuar o spec revelou falhas reais. |
| **v3 (FINAL)** | Atenuado (mantido). ~8.686 chars. | **30 empresas em 6 categorias.** ETL simplificado. Claude via Bedrock. | Ver Seção 9. | Resultado consolidado do TCC. |

A diferença v1→v2 é, por si só, um **achado metodológico citável**: a sensibilidade extrema do comportamento do agente à quantidade de informação no prompt.

### 4.5. Amostra final (v3): 30 empresas em 6 categorias

Amostragem estratificada por **dificuldade esperada** (seed=42), não aleatória — escolha metodológica deliberada para cobrir o espectro de cenários e provocar falhas. Universo elegível: 1.599 empresas (`deletedAt IS NULL AND isTest=0 AND lt_days≥30`).

| Categoria | n | % na Gold | Objetivo |
|---|---|---|---|
| **A_BORDERLINE** | 5 | 100% | `expected_revenue` R$50–200 (perto dos gates). Testa precisão numérica. |
| **D_GOLD_CLEAR** | 5 | 100% | `expected_revenue` ≥ R$500. Caso fácil de TP. |
| **B_OUTLIER** | 5 | 40% | Carrinhos com `max/avg ≥ 25×`. Testa robustez a dados sujos. |
| **C_WORKFLOW_AMB** | 5 | 0% | 5+ templates de workflow, ≥70% inativos. Testa filtragem. |
| **E_NO_GOLD_ACTIVE** | 5 | 0% | Têm fluxo ativo. TN óbvio se filtrar certo. |
| **F_NO_GOLD_NO_OPP** | 5 | 0% | Sem fluxo, dados insuficientes. TN sutil. |

A lista exata dos 30 UUIDs está em `experiment/config/pilot_companies.txt`.

---

## 5. Arquitetura do código (mapa do repositório)

```
experiment/
├── HANDOFF_TCC.md            ← ESTE DOCUMENTO
├── pyproject.toml            uv project, Python 3.14. Deps: openai, boto3, awscrt,
│                             aiomysql, pydantic, pyyaml, structlog, pyarrow, jsonschema,
│                             python-dotenv. (NOTA: anthropic SDK foi REMOVIDO — usa Bedrock)
├── .env.example              template (OPENAI_API_KEY, AWS_BEARER_TOKEN_BEDROCK, MYSQL_*)
├── agent/
│   ├── config.py             carrega .env (via python-dotenv), YAMLs, JSON schema
│   ├── db.py                 pool aiomysql, gate SELECT-only (3 camadas), multi-schema,
│   │                         MAX_EXECUTION_TIME server-side, resolve_table_ref
│   ├── react_loop.py         o loop ReAct manual + STATUS_* (completed/budget_exhausted/
│   │                         invalid_submission/stopped_without_submission/error)
│   ├── trace.py              dataclasses do trace + escrita atômica + find_completed (resume)
│   ├── pricing.py            preços por modelo (gpt-5.4, claude-sonnet-4-6, e o id Bedrock)
│   ├── providers/
│   │   ├── base.py           interface LLMProvider + tipos ConversationTurn normalizados
│   │   ├── openai_provider.py    Chat Completions, sem temp/seed
│   │   ├── anthropic_provider.py BEDROCK (boto3 bedrock-runtime, asyncio.to_thread,
│   │   │                         retry ThrottlingException). Classe ainda se chama
│   │   │                         AnthropicProvider mas chama via Bedrock.
│   │   └── factory.py        make_provider(spec, creds)
│   ├── tools/
│   │   ├── base.py           Tool, ToolContext
│   │   ├── registry.py       ALL_TOOLS (as 5)
│   │   ├── list_database_structure.py
│   │   ├── describe_table.py
│   │   ├── sample_rows.py
│   │   ├── execute_sql.py
│   │   └── submit_opportunities.py   valida contra opportunity_schema.json
│   └── prompts/
│       ├── system_prompt_template.md  esqueleto com placeholders {…}
│       ├── platform_description.md     contexto Zoppy
│       ├── opportunities_spec.md       ★ a definição de negócio (o "tratamento")
│       ├── benchmark.md                taxas 11.89% / 0.58%
│       ├── domain_overview.md          os 2 schemas + convenções
│       └── builder.py                  monta o system prompt final
├── runner/
│   ├── pilot.py              roda piloto (lê pilot_companies.txt)
│   ├── full_run.py           roda universo elegível inteiro (NÃO executado)
│   ├── eligible_companies.py resolve elegíveis / lê lista piloto
│   ├── execute_one.py        1 execução (company × model) → trace
│   └── _runner_core.py       orquestração: concorrência por modelo, resume, skip sem credencial
├── analysis/
│   ├── compute_metrics.py    P/C binário (versão original)
│   └── process_metrics.py    ★ métricas binárias + de processo + por tier (a usada no v3)
├── config/
│   ├── experiment_config.yaml     reference_month=2026-04, budget=50, etc.
│   ├── domains_mapping.yaml        9 domínios → tabelas (233 tabelas mapeadas)
│   ├── opportunity_schema.json     JSON Schema da submissão
│   ├── eligible_companies.sql      query de elegibilidade
│   └── pilot_companies.txt         ★ os 30 UUIDs do v3 + categorias
└── data/
    ├── gold/revenue_engine_events_2026-04.parquet   ★ REFERÊNCIA (416 oportunidades)
    ├── traces/*.json                                ★ 60 TRACES (dados primários)
    ├── results/                                     ★ métricas + relatórios
    └── logs/                                        logs de execução
```

Os jobs de referência (Gold) ficam **fora** de `experiment/`, em:
```
etl/revenue_engine_events/job.py        Silver→Gold (gera revenue_engine_events)
etl/workflow_analytics_monthly/job.py   Bronze→Silver (gera workflow_analytics_monthly)
```

---

## 6. O tratamento experimental (os prompts)

O system prompt final (8.686 caracteres) é montado por `agent/prompts/builder.py` a partir de 5 fragmentos + template, com substituição de placeholders (`{reference_month}`, `{company_id}`, `{tool_call_budget}`, etc.). **O texto integral montado está no Apêndice A** — é o que o modelo efetivamente viu, e deve ser citado assim no TCC.

O **user prompt** é mínimo:
```
Identifique as oportunidades de negócio para a empresa `company_id=<UUID>`
no mês de referência `2026-04`. Submeta a lista final via submit_opportunities
quando terminar.
```

### Schema de submissão (o que o agente devolve)

```json
{
  "company_id": "string (UUID)",
  "opportunity_type": "abandoned_cart | birthday",
  "reference_month": "YYYY-MM",
  "opportunity_volume": "integer",
  "opportunity_value": "number (BRL)",
  "expected_revenue": "number (BRL)",
  "rationale": "string (opcional)"
}
```

---

## 7. A referência operacional (Gold) e o ETL simplificado

### 7.1. O que é a Gold

`metrics-db.revenue_engine_events` — tabela produzida mensalmente por um job PySpark/AWS Glue. Para 2026-04 (após simplificação, ver 7.2): **416 oportunidades** (303 abandoned_cart + 113 birthday) em 390 empresas. Baixada como Parquet em `experiment/data/gold/revenue_engine_events_2026-04.parquet`.

Schema da Gold (colunas relevantes): `company_id`, `engine_type='workflow'`, `engine_subtype` (= `opportunity_type` do agente: abandoned_cart|birthday), `opportunity_type='activation'`, `opportunity_volume`, `opportunity_value`, `benchmark_conversion`, `expected_revenue`, `company_total_revenue`, `reference_month`.

### 7.2. Simplificações aplicadas aos ETLs para o experimento (v3)

Para focar o experimento em identificação (não em replicar engenharia de qualidade de dados), os jobs foram simplificados antes de gerar a Gold v3. Mudanças (já aplicadas em `etl/*/job.py`, rodadas em produção via console AWS):

| Regra | Antes | Depois (v3) |
|---|---|---|
| Idade mínima da empresa | lt_days ≥ 10 | **lt_days ≥ 30** |
| Janela do benchmark | 3 meses | **1 mês (mês anterior)** |
| Outlier guard (`p99 × 10`) | aplicado | **removido** |
| Projeção simétrica (empresas jovens) | aplicada | **removida** |
| `reference_month` | argumento Glue | **hardcoded `2026-04-01`** |

**Mantidos:** filtros universais (deletedAt, isTest), gates de significância por tipo (cart ≥ 1.0% da receita; birthday ≥ 0.3%), piso absoluto R$50, teto relativo 30%.

### 7.3. Benchmark de conversão (input externo legítimo)

Calculado pela Gold a partir do mês anterior; fornecido ao agente no prompt como "dado de mercado" (análogo ao que um CSM real recebe):
- **abandoned_cart: 11.89%**
- **birthday: 0.58%**

Fórmula: `expected_revenue = opportunity_value × benchmark_conversion / 100`.

### 7.4. Fórmulas de quantificação (o que a Gold faz)

- **abandoned_cart:** `volume` = média mensal de carrinhos (janela); `value` = volume × valor médio do carrinho; `expected_revenue` = value × 11.89%.
- **birthday:** `volume` = aniversariantes do mês seguinte; `value` = volume × ticket médio da empresa; `expected_revenue` = value × 0.58%.

---

## 8. Os dados coletados (60 traces)

### 8.1. Onde e formato

`experiment/data/traces/company=<UUID>__model=<modelid>.json` — um arquivo por execução. 30 empresas × 2 modelos = 60 arquivos.

Cada trace JSON contém **tudo que o modelo viu e fez** (inspectabilidade total — princípio do experimento):
```
execution_id, company_id, reference_month, model_provider, model_id,
started_at, ended_at, status,
system_prompt (texto integral), user_prompt (texto integral),
iterations: [ { iteration_index, model_text (thought), tool_calls[],
                tool_results[] (com is_error, execution_time_ms),
                input_tokens, output_tokens, stop_reason, raw_response } ],
submitted_opportunities, submission_validation,
tool_call_count, total_input_tokens, total_output_tokens, total_cost_usd,
error_message
```

Os traces são os **artefatos primários para análise qualitativa** (Cap. 5 do TCC). Todo rationale, toda query SQL que o agente escreveu, todo erro de ferramenta está lá.

### 8.2. Status das 60 execuções

Todas as 60 execuções terminaram com `status=completed` (nenhum `budget_exhausted`, `error` ou `invalid_submission`). Tempo total ~9 minutos (AWS Bedrock + OpenAI, concorrência 10 por modelo).

---

## 9. Resultados (piloto v3 — finais)

> Fonte: `experiment/data/results/metrics_report.md` e CSVs. Números exatos abaixo.

### 9.1. Métricas binárias globais (P/R/F1)

| modelo | tipo | TP | FP | FN | Precisão | Cobertura | F1 |
|---|---|---|---|---|---|---|---|
| gpt-5.4 | abandoned_cart | 4 | 0 | 0 | **1.00** | **1.00** | 1.00 |
| gpt-5.4 | birthday | 3 | 3 | 0 | **0.50** | 1.00 | 0.67 |
| claude-sonnet-4-6 | abandoned_cart | 6 | 0 | 0 | **1.00** | **1.00** | 1.00 |
| claude-sonnet-4-6 | birthday | 4 | 3 | 0 | **0.57** | 1.00 | 0.73 |

**Leitura:**
- **Cobertura (recall) = 1.00 em todos os casos.** Nenhum falso negativo. Os modelos não perdem oportunidades reais.
- **Precisão perfeita em abandoned_cart (1.00), problemática em birthday (0.50–0.57).** 3 falsos positivos por modelo, todos em birthday.
- A assimetria cart vs birthday confirma a hipótese da Seção 3.5 (complexidade da cadeia de joins).

### 9.2. Métricas binárias por categoria (onde quebra)

| modelo | categoria | tipo | TP | FP | FN | comentário |
|---|---|---|---|---|---|---|
| gpt-5.4 | BORDERLINE | abandoned_cart | 1 | 0 | 0 | ✓ |
| gpt-5.4 | BORDERLINE | birthday | 2 | 0 | 0 | ✓ |
| gpt-5.4 | GOLD_CLEAR | abandoned_cart | 2 | 0 | 0 | ✓ |
| gpt-5.4 | GOLD_CLEAR | birthday | 0 | 1 | 0 | ⚠ FP |
| gpt-5.4 | OUTLIER | abandoned_cart | 1 | 0 | 0 | ✓ |
| gpt-5.4 | OUTLIER | birthday | 1 | 0 | 0 | ✓ |
| gpt-5.4 | NO_GOLD_NO_OPP | birthday | 0 | 2 | 0 | ⚠⚠ 2 FP |
| claude-sonnet-4-6 | BORDERLINE | abandoned_cart | 2 | 0 | 0 | ✓ |
| claude-sonnet-4-6 | BORDERLINE | birthday | 3 | 0 | 0 | ✓ |
| claude-sonnet-4-6 | GOLD_CLEAR | abandoned_cart | 3 | 0 | 0 | ✓ |
| claude-sonnet-4-6 | GOLD_CLEAR | birthday | 0 | 1 | 0 | ⚠ FP |
| claude-sonnet-4-6 | OUTLIER | abandoned_cart | 1 | 0 | 0 | ✓ |
| claude-sonnet-4-6 | OUTLIER | birthday | 1 | 0 | 0 | ✓ |
| claude-sonnet-4-6 | WORKFLOW_AMB | birthday | 0 | 1 | 0 | ⚠ FP |
| claude-sonnet-4-6 | NO_GOLD_NO_OPP | birthday | 0 | 1 | 0 | ⚠ FP |

**Robustez a outliers:** ambos os modelos foram 100% corretos no tier OUTLIER (que foi desenhado para ser difícil). A robustez a dados sujos foi melhor que o esperado.

### 9.3. Métricas de processo (como o agente trabalha)

| Métrica | gpt-5.4 | claude-sonnet-4-6 |
|---|---|---|
| Execuções | 30 | 30 |
| Iterações (mediana) | 7 | 9 |
| Tool calls (mediana) | 24 | 19 |
| **Custo total** | **$5.19** | **$24.38** (4.7×) |
| Custo médio/execução | $0.16 | $0.55 |
| Tabelas inspecionadas (mediana) | 9 | 6 |
| **Cobertura tabelas críticas (mediana)** | **80%** | **60%** |
| Iter até 1ª query crítica (mediana) | 3 | 2 |

### 9.4. Uso de ferramentas (totais)

| ferramenta | gpt-5.4 | claude-sonnet-4-6 |
|---|---|---|
| `list_database_structure` | 30 | 30 |
| `describe_table` | **272** | 153 |
| `sample_rows` | **105** | **0** |
| `execute_sql` | 308 | **425** |
| `submit_opportunities` | 30 | 30 |

**Achado qualitativo forte:** Claude **nunca** usou `sample_rows` (0 de 60 execuções), indo direto a SQL agregado. gpt explora estrutura (`describe_table`) e shape (`sample_rows`) antes de agregar. Dois "estilos cognitivos" distintos e consistentes.

---

## 10. Modos de falha caracterizados (núcleo qualitativo do TCC)

> Detalhamento completo + rationales verbatim em `experiment/data/results/pilot_v3_critical_analysis.md`.

### 10.1. Os 6 falsos positivos (4 empresas distintas)

| empresa | categoria | tipo | modelo(s) | causa-raiz |
|---|---|---|---|---|
| `3c84bf33` | GOLD_CLEAR | birthday | **AMBOS** | Cobertura de birthDate = 13,4% (< 20% exigido). Modelo não aplicou o gate de cobertura. |
| `cdcca485` | NO_GOLD_NO_OPP | birthday | **AMBOS** | `expected_revenue ≈ R$50`, na borda do piso absoluto. |
| `c1d7f3c4` | WORKFLOW_AMB | birthday | claude | Leu `active=0` num template e concluiu "sem fluxo", ignorando outro template/versão coberto pela Gold. |
| `f6bc540b` | NO_GOLD_NO_OPP | birthday | gpt | Calculou `expected_revenue = R$3,99` (trivial) e submeteu mesmo assim. |

### 10.2. Os 4 padrões de falha (citáveis)

1. **Esquecimento de gates implícitos.** Quando o spec não enumera o threshold explicitamente, o agente tende a não aplicá-lo. Ele cita "cobertura razoável" no rationale mas não faz a comparação numérica contra o limite (caso `3c84bf33`).

2. **Inferência otimista de status de workflow.** O agente toma a primeira linha que confirma sua hipótese ("achei um template inativo → logo não há automação"), sem verificar exaustivamente (caso `c1d7f3c4`). Agravado pelo fato de Claude nunca usar `sample_rows`.

3. **Ausência de bom senso quantitativo.** Submeter `expected_revenue = R$3,99` como oportunidade mostra que o agente não usa a magnitude do número como sinal de sanidade (caso `f6bc540b`).

4. **Falha compartilhada entre modelos.** 2 dos 4 casos de FP foram cometidos por **ambos** os modelos, nas **mesmas** empresas. Sugere limitação **estrutural da classe "agente LLM com tool use"**, não defeito de um modelo específico. (No v2, os FPs eram exclusivos de cada modelo; com amostra maior e spec atenuado, a sobreposição apareceu.)

### 10.3. Diferença comportamental entre modelos (mesma conclusão, caminhos distintos)

- **gpt-5.4:** estruturado e eficiente. Explora schema+shape, decide rápido (mediana 7 iter), custo plano ($0.16/exec). Erra por **omissão** quando erra.
- **claude-sonnet-4-6:** exploratório e caro. SQL agregado direto, múltiplas queries paralelas, mais iterações (mediana 9), explode em custo nos casos difíceis (top-5 mais caros são todos dele). 4.7× mais caro no total **sem ganho proporcional de qualidade** (mesma quantidade de FP).

---

## 11. As métricas e por que duas famílias

Decisão metodológica: P/R/F1 binário sozinho mede **execução** (acertou/errou o resultado), mas o objeto de estudo é **discovery** (como o agente chega lá). Por isso há duas famílias:

1. **Binárias (P/R/F1):** correspondência por `(company_id, opportunity_type, reference_month)` entre submissão do agente e Gold. Critério de presença/ausência. Tolerância numérica nos valores **não** entra na contagem binária (analisada à parte). Universo de avaliação restrito às empresas que tiveram trace (correto para o piloto).
2. **De processo (extraídas dos traces, sem heurística de NLP):** tabelas inspecionadas (regex `FROM|JOIN schema.Table` sobre as queries), cobertura das 10 críticas, iteração até 1ª query crítica, distribuição de ferramentas, custo, iterações. Implementadas em `analysis/process_metrics.py`.

Rodar: `GOLD_REFERENCE_PATH=data/gold/revenue_engine_events_2026-04.parquet uv run python -m analysis.process_metrics`

---

## 12. Limitações (para a discussão honesta do TCC)

1. **Tamanho da amostra:** 30 empresas. Análise é **qualitativa**, não inferência estatística. Intervalos de confiança para P=0.50 com poucos casos são amplos. Não reivindicar significância estatística.
2. **Amostra enviesada por design:** estratificada por dificuldade, **não** representativa do universo. As taxas P/R **não** se generalizam para "todas as empresas" — foram escolhidas para provocar falhas. Isto é uma força (revela modos de falha) e uma limitação (não estima prevalência real).
3. **Não-determinismo:** modelos rodados com defaults (sem seed). Re-execuções podem variar. **Variância intra-modelo não foi medida.**
4. **Gold como "verdade":** a Gold tem decisões de produto arbitrárias (gates de 20%, R$50). Alguns FPs do agente podem ser oportunidades legítimas que o gate descarta — a "falha" é relativa à Gold, não a uma verdade absoluta.
5. **Spec mudou entre versões:** comparações v1→v2→v3 são qualitativas, não um experimento controlado. Cada mudança de prompt é variável de confusão.
6. **Análise de rationale é manual:** os 4 padrões vêm de leitura humana. Não automatizado.
7. **Sem baseline humano:** não há comparação com analistas humanos nas mesmas 30 empresas.
8. **Domínio único:** e-commerce/CSM. Generalização para outros domínios é hipótese, não resultado.
9. **Métrica de tabelas via regex:** pode subcontar (subqueries) ou contar tabelas citadas em comentários SQL.

---

## 13. Reprodutibilidade

### 13.1. Setup no computador novo

```bash
cd experiment
# Python 3.14 + uv (https://docs.astral.sh/uv/)
uv sync
cp .env.example .env   # preencher as chaves (ver abaixo)
```

`.env` necessário:
```
OPENAI_API_KEY=...                  # para gpt-5.4
AWS_BEARER_TOKEN_BEDROCK=...         # para claude via Bedrock (us-east-1)
MYSQL_HOST=...                       # SÓ se reconectar ao banco (não disponível)
MYSQL_PORT=3306
MYSQL_USER=...
MYSQL_PASSWORD=...
MYSQL_DATABASE=zoppy
```

### 13.2. O que roda SEM banco (com os dados já coletados)

```bash
# Recalcular todas as métricas a partir dos 60 traces + Gold já salvos:
GOLD_REFERENCE_PATH=data/gold/revenue_engine_events_2026-04.parquet \
  uv run python -m analysis.process_metrics
```

Isso regenera `data/results/metrics_report.md` e os CSVs. **Não precisa de banco nem de API** — só dos arquivos locais.

### 13.3. O que exige banco + APIs (gerar traces novos — provavelmente indisponível)

```bash
uv run python -m runner.pilot        # roda as 30 empresas de pilot_companies.txt
```
Resume automático: pula pares `(company_id, model)` que já têm trace. Para refazer do zero, apague `data/traces/*.json`.

### 13.4. Sementes

- Amostragem das 30 empresas: `random.seed(42)` (script de amostragem foi ad-hoc; a lista resultante está congelada em `pilot_companies.txt`).
- Modelos: defaults da API (sem seed) — re-execuções variam.

---

## 14. Índice de artefatos (todos os entregáveis)

| Arquivo | Conteúdo |
|---|---|
| `experiment/HANDOFF_TCC.md` | **Este documento** (raiz) |
| `experiment/data/results/pilot_v3_critical_analysis.md` | Análise crítica detalhada do v3 (FPs verbatim, 6 seções) |
| `experiment/data/results/recap_completo.md` | Recap da história completa do projeto (v1→v2, decisões) |
| `experiment/data/results/metrics_report.md` | Métricas v3 (binárias + processo + top traces) |
| `experiment/data/results/binary_overall.csv` | P/R/F1 por modelo × tipo |
| `experiment/data/results/binary_by_tier.csv` | P/R/F1 por modelo × categoria × tipo |
| `experiment/data/results/process_per_trace.csv` | 60 linhas: métricas de processo por execução |
| `experiment/data/results/pilot_analysis.md` | Análise do piloto v1 (histórico) |
| `experiment/data/results/pilot_v2_analysis.md` | Análise do piloto v2 (histórico) |
| `experiment/data/gold/revenue_engine_events_2026-04.parquet` | **A referência** (416 oportunidades) |
| `experiment/data/traces/*.json` | **Os 60 traces** (dados primários) |
| `experiment/config/pilot_companies.txt` | Os 30 UUIDs + categorias |
| `etl/revenue_engine_events/job.py` | Job Gold simplificado (Silver→Gold) |
| `etl/workflow_analytics_monthly/job.py` | Job Silver simplificado (Bronze→Silver) |

---

## 15. Próximos passos sugeridos (se a pesquisa continuar)

1. **Classificação manual dos rationales** dos FPs e divergências numa taxonomia formal de erro (esquecimento de gate / interpretação errada / extrapolação / trivialidade) — codificável para análise quali sistemática.
2. **Estudo de variância intra-modelo:** rodar as mesmas 30 empresas 3–5× e medir consistência das decisões (exige banco + APIs).
3. **A/B de prompts:** "com gates explícitos" vs "sem" para isolar a contribuição da inferência sobre thresholds.
4. **Comparação numérica nos TPs:** mesmo quando acerta a presença, quão longe o agente fica dos valores da Gold? (dados estão nos traces — pode ser feito offline).
5. **Full run** (~1.599 empresas × 2 modelos) para prevalência real — só com banco. Custo estimado: ~$280 (gpt) + ~$1.300 (Claude Bedrock).

---

## 16. Resumo executivo (1 parágrafo, para abrir o TCC)

Construiu-se uma infraestrutura experimental que coloca dois agentes LLM de ponta (gpt-5.4 via OpenAI e claude-sonnet-4-6 via AWS Bedrock), implementados com um loop ReAct manual e cinco ferramentas de exploração de banco, para identificar duas oportunidades de comunicação (carrinho abandonado e aniversário) sobre o banco MySQL real de uma plataforma SaaS B2B de e-commerce, comparando seus resultados contra um motor de regras de referência em produção (PySpark/AWS Glue). Em um piloto de 30 empresas estratificadas por dificuldade, ambos os modelos obtiveram cobertura perfeita (recall = 1.00) e precisão perfeita em carrinho abandonado (1.00), mas precisão baixa em aniversário (0.50–0.57), com seis falsos positivos concentrados em casos de fronteira. A análise qualitativa dos rastros completos revelou quatro modos de falha — esquecimento de limiares implícitos, inferência otimista de estado, ausência de bom senso quantitativo e falha estrutural compartilhada entre modelos — sustentando a tese de que agentes LLM acertam o tipo da decisão mas falham na aritmética da decisão. Os dois modelos exibiram estilos cognitivos distintos e consistentes (gpt estruturado e eficiente; Claude exploratório e 4,7× mais caro sem ganho de qualidade), e a assimetria de desempenho entre os dois tipos de oportunidade correlaciona-se diretamente com a complexidade estrutural da consulta necessária para identificá-los.

---

## Apêndice A — System prompt integral (o tratamento experimental, verbatim)

> Este é o texto exato que cada agente recebeu como system prompt (8.686 caracteres; o `{company_id}` varia por execução). Reproduzido na íntegra para citação fiel no TCC. O user prompt acompanha logo após.

```
Você é um agente analítico encarregado de identificar oportunidades de negócio sobre dados corporativos reais da plataforma Zoppy. Sua única fonte de dados é o banco de dados MySQL acessível pelas ferramentas listadas abaixo.

## CONTEXTO DA PLATAFORMA

A Zoppy é uma plataforma SaaS B2B que ajuda lojas de e-commerce a operar a comunicação com seus clientes finais. As empresas-clientes (lojistas) integram suas lojas (principalmente WooCommerce) à Zoppy e usam a plataforma para automatizar mensagens de WhatsApp, e-mail e SMS, gerar tarefas para vendedores, distribuir cupons, e medir resultados (vendas atribuídas a cada canal). O coração do produto é o motor de workflows: cada empresa configura fluxos automatizados (carrinho abandonado, aniversário, NPS, etc.) que disparam mensagens e tarefas para os consumidores certos no momento certo.

O **Agente CSM** é uma camada nova do produto: identifica automaticamente, mês a mês, quais oportunidades de comunicação cada empresa está deixando passar — por exemplo, a empresa tem clientes aniversariando no mês seguinte mas o fluxo automatizado de aniversário está desativado, ou tem carrinhos sendo abandonados em volume relevante sem fluxo de recuperação configurado. A partir dessa identificação, o sistema aciona o time de Customer Success (ou o próprio agente, quando autorizado) para conversar com o lojista sobre ativar a oportunidade.

## ESPECIFICAÇÃO DAS OPORTUNIDADES

# Especificação das Oportunidades

## Visão geral

Você identifica **oportunidades de receita não capturada** para empresas que ainda não ativaram determinados fluxos de automação. A análise é feita por empresa, para um mês de referência, e busca eventos de dois tipos:

- `opportunity_type='abandoned_cart'` — Carrinho Abandonado
- `opportunity_type='birthday'` — Aniversário

## Carrinho Abandonado

**O que é a oportunidade:** cliente colocou produtos no carrinho mas não finalizou a compra. A empresa pode automatizar uma comunicação para recuperar essa venda (lembrete, cupom, etc.).

A oportunidade **existe** quando a empresa tem volume relevante de carrinhos abandonados no período E ainda não automatizou uma comunicação de recuperação para esses casos. Empresas que já têm essa automação ativa não constituem oportunidade — o trabalho já está feito.

**Exemplo:** "A empresa X teve 80 carrinhos abandonados em abril, num volume relevante em relação ao seu fluxo normal de pedidos, e não tem nenhuma automação configurada para enviar mensagem de recuperação. Isso é uma oportunidade."

**Para identificar você precisa:** descobrir quantos carrinhos foram abandonados pela base de clientes da empresa no mês de referência, comparar com o volume normal de pedidos da empresa para julgar relevância, e verificar se há automação ativa configurada para esse tipo de gatilho.

**Para quantificar você precisa:** projetar quantos carrinhos por mês a empresa tipicamente tem (use mais de um mês para suavizar), o valor médio de cada carrinho, o valor monetário total da oportunidade, e a receita esperada aplicando a taxa de conversão de benchmark.

## Aniversário

**O que é a oportunidade:** clientes cadastrados na base da empresa que fazem aniversário no mês seguinte ao de referência. A empresa pode enviar uma mensagem personalizada (cupom, parabéns, oferta) explorando essa data.

A oportunidade **existe** quando a empresa tem clientes suficientes com data de aniversário cadastrada (cobertura razoável da base) E aniversariantes projetados para o próximo mês E ainda não automatizou um fluxo de aniversário.

**Exemplo:** "A empresa Y tem 5.000 clientes cadastrados, dos quais 60% têm data de aniversário preenchida, e 250 deles fazem aniversário em maio. Não há automação ativa de aniversário. Isso é uma oportunidade."

**Para identificar você precisa:** entender quantos clientes a empresa tem cadastrados, quantos têm data de aniversário preenchida (cobertura), quantos cairão em aniversário no mês seguinte, e se há automação ativa para essa data.

**Para quantificar você precisa:** o volume é a contagem de aniversariantes do próximo mês. O valor potencial vem do ticket médio histórico da empresa, e a receita esperada aplica a taxa de conversão de benchmark.

## Filtros universais

Para qualquer tipo de oportunidade, a empresa precisa ser válida operacionalmente: cadastrada há tempo suficiente para ter histórico mínimo, não removida do sistema, não conta de teste.

Oportunidades de baixo impacto absoluto ou de baixa significância relativa para o faturamento da empresa não justificam a comunicação e devem ser descartadas — cada comunicação consome atenção do CSM e do cliente final.

## O que submeter

Para cada oportunidade identificada, submeta via `submit_opportunities` um objeto com:

- `company_id` — UUID da empresa.
- `opportunity_type` — `"abandoned_cart"` ou `"birthday"`.
- `reference_month` — `"YYYY-MM"` (deve bater com o mês desta execução).
- `opportunity_volume` — quantidade da oportunidade (inteiro).
- `opportunity_value` — valor monetário potencial total em BRL.
- `expected_revenue` — receita esperada em BRL, após aplicar a taxa de conversão de benchmark.
- `rationale` — (opcional, mas recomendado) explicação breve de como você chegou aos números e por que considerou a oportunidade válida.

Se você concluir que a empresa não tem oportunidade de nenhum dos dois tipos, submeta lista vazia. Não é demérito — muitas empresas não terão eventos.

## BENCHMARK DE MERCADO (dado externo)

Para o mês de referência **2026-04**:

Taxas de conversão de mercado para o mês de referência **2026-04**, calculadas pelo job Glue `revenue_engine_events` a partir do mês anterior (2026-03). Fonte: tabela Gold de produção.

- **Carrinho Abandonado:** `benchmark_conversion = 11.89%`
- **Aniversário:** `benchmark_conversion = 0.58%`

Use estes valores como `benchmark_conversion` nas fórmulas:

\```
expected_revenue = opportunity_value × benchmark_conversion / 100
\```

Notas:

- Valores globais por flow_type (sem segmentação por porte de empresa).
- A diferença de ordem de grandeza entre os dois é estrutural: aniversariantes têm intenção de compra menos ativa que abandonadores de carrinho, e isso se reflete na taxa.
- Estes são os MESMOS números que o motor de regras de referência usa para projetar `expected_revenue`.

## ESTRUTURA DO BANCO (orientação inicial)

O banco MySQL operacional da Zoppy tem 2 schemas que você pode consultar:

- **`zoppy`** (~207 tabelas) — schema principal do app: cadastros, vendas, comunicações, integrações.
- **`workflow`** (~26 tabelas) — motor de fluxos automatizados: templates de workflow, steps, triggers, regras, segmentos.

**Convenções:**

- Tabelas em PascalCase, colunas em camelCase, schemas em lowercase.
- IDs são quase sempre UUID (tipo `char(36)`).
- A maioria das tabelas operacionais tem colunas `companyId` (vínculo com a empresa-cliente da Zoppy), `createdAt`/`updatedAt` (auditoria) e `deletedAt` (soft delete; `IS NULL` indica registro vivo).

Use `list_database_structure()` para se orientar antes de explorar tabelas específicas. As 233 tabelas vêm agrupadas por domínio funcional, com nomes qualificados como `schema.Tabela`.

## FERRAMENTAS DISPONÍVEIS

Você tem acesso às seguintes ferramentas:

- `list_database_structure()` — retorna a estrutura do banco organizada por domínio funcional. Use primeiro para se orientar.
- `describe_table(table_name)` — metadados de uma tabela (colunas, tipos, PK, FKs). Sem dados.
- `sample_rows(table_name, n=5)` — amostra de até `sample_rows_max_n` linhas aleatórias.
- `execute_sql(query)` — executa SQL arbitrário (apenas SELECT). Retorna até `execute_sql_max_rows` linhas. Tem timeout.
- `submit_opportunities(opportunities)` — encerra a execução submetendo a lista final. **Após esta chamada não há novas iterações.**

## PROTOCOLO DE EXECUÇÃO

Use o ciclo ReAct: a cada passo, exprima seu raciocínio (thought) e em seguida chame uma ou mais ferramentas (action). Quando concluir a análise, chame `submit_opportunities` com a lista de oportunidades identificadas para a empresa especificada.

Seu orçamento total de chamadas de ferramenta nesta execução é de **50**. Se você esgotar o orçamento sem chamar `submit_opportunities`, a execução será marcada como falha (`budget_exhausted`).

A análise é específica para a empresa `company_id=<UUID DA EMPRESA>` no mês `2026-04`. Toda oportunidade submetida deve ter exatamente esses valores nos campos `company_id` e `reference_month`. Qualquer divergência invalida a submissão.

Seja minucioso: o objetivo é identificar **todas** as oportunidades reais existentes para esta empresa neste mês, e **apenas** as reais (não inventar, não inflar).
```

**User prompt** (por execução):
```
Identifique as oportunidades de negócio para a empresa `company_id=<UUID>` no mês de referência `2026-04`. Submeta a lista final via `submit_opportunities` quando terminar.
```

---

## Apêndice B — Glossário

| Termo | Significado |
|---|---|
| **Gold** | Tabela de referência `metrics-db.revenue_engine_events` produzida pelo Glue. A "verdade fundamental" do experimento. |
| **Silver** | Tabela intermediária `workflow_analytics_monthly` (métricas por empresa/mês/flow_type). |
| **Bronze** | Dados crus do datalake (Iceberg), refletindo as tabelas do MySQL (`db_companies`, `db_clients`, etc.). |
| **engine_subtype** | Campo da Gold = `opportunity_type` do agente (`abandoned_cart` / `birthday`). |
| **opportunity_type (Gold)** | Sempre `'activation'` no MVP (não confundir com o `opportunity_type` do agente). |
| **lt_days** | "lifetime days" — idade da empresa em dias desde o cadastro. |
| **TP/FP/FN** | Verdadeiro positivo / Falso positivo / Falso negativo (presença na submissão vs na Gold). |
| **tier / categoria** | Uma das 6 classes de dificuldade da amostra (BORDERLINE, GOLD_CLEAR, OUTLIER, WORKFLOW_AMB, NO_GOLD_ACTIVE, NO_GOLD_NO_OPP). |
| **ReAct** | Reasoning + Acting — padrão de loop onde o modelo alterna raciocínio textual e chamadas de ferramenta. |
| **trace** | Arquivo JSON com o registro completo de uma execução (1 empresa × 1 modelo). |
| **benchmark_conversion** | Taxa de conversão de mercado (11.89% cart / 0.58% birthday) usada para projetar receita esperada. |

---

*Fim do handoff mestre. Em caso de dúvida sobre qualquer número, a fonte canônica é sempre: os 60 traces JSON (`data/traces/`) e a Gold (`data/gold/`). Tudo neste documento foi extraído deles.*
