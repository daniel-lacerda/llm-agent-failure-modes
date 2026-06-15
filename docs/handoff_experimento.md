# Handoff — Experimento de Caracterização de Modos de Falha de Agentes LLM

**Para:** agente de código (Claude Code) responsável pela implementação.
**De:** Daniel Lacerda Pereira.
**Contexto:** TCC de pós-graduação Lato Sensu em Ciência de Dados, UFMG. Orientadora: Prof.ª Michele A. Brandão.

Este documento especifica a implementação do experimento empírico. Não cobre a parte acadêmica do trabalho. Para perguntas sobre justificação metodológica, consultar o Capítulo 3 do TCC (em revisão paralela, fora do escopo deste handoff).

---

## 1. Objetivo do experimento

Caracterizar qualitativamente os modos de falha de agentes LLM com contexto de domínio bem especificado quando incumbidos de identificar oportunidades documentadas (Carrinho Abandonado e Aniversário) sobre dados corporativos reais.

A implementação deve permitir, ao final da execução, dois artefatos de análise:

1. **Métricas quantitativas automáticas:** precisão e cobertura do agente em relação à referência operacional, por tipo de oportunidade e por modelo.
2. **Artefatos qualitativos:** rastro completo de cada execução do agente, permitindo análise qualitativa post-hoc das discrepâncias (Cap. 5 do TCC).

A análise propriamente dita (qualitativa e estatística) NÃO faz parte deste handoff. Esta entrega é a infraestrutura experimental que produz os dados sobre os quais a análise será feita.

---

## 2. Cenário operacional

### 2.1. Onde o experimento roda

- **Banco de dados:** dump local do MySQL de produção da Zoppy. Acesso direto via conexão MySQL, sem camada intermediária.
- **Ambiente de execução do agente:** local. Sem custos de cloud para a execução do agente em si.
- **APIs LLM:** OpenAI e Anthropic, com créditos disponíveis.
- **Referência operacional:** jobs PySpark Silver e Gold já existentes no repositório (pasta `etl/`). Rodam mensalmente em AWS Glue em ambiente de produção. Para o experimento, os outputs Gold já estarão disponíveis como tabelas/arquivos a serem consultados.

### 2.2. O que NÃO fazer

- NÃO reimplementar as regras de identificação de oportunidades — elas já existem nos jobs PySpark Silver/Gold.
- NÃO usar frameworks agênticos prontos (LangChain, LangGraph, Pydantic AI, LiteLLM, etc.). Implementação em SDKs nativos da OpenAI e Anthropic. Razão: o trabalho estuda comportamento do modelo, e qualquer camada intermediária introduz ruído metodológico não controlável.
- NÃO usar abstrações que ocultam o prompt final enviado ao modelo. Tudo que o modelo vê deve ser inspecionável e versionado.

---

## 3. Especificação do agente

### 3.1. Modelos

Duas execuções independentes para cada empresa:

- **Modelo 1:** `gpt-5.5` via OpenAI SDK (`openai` package).
- **Modelo 2:** `claude-sonnet-4-6` via Anthropic SDK (`anthropic` package).

**Configuração comum aos dois:**
- Temperatura: padrão da API (não setar explicitamente).
- Seed: não fornecer.
- Repetições por empresa: 1 (uma execução).

### 3.2. Arquitetura agêntica

**ReAct loop manual**, implementado pela aplicação. Estrutura por iteração:

1. Modelo recebe histórico de mensagens + ferramentas disponíveis.
2. Modelo emite resposta contendo (a) raciocínio textual (`thought`) e (b) opcionalmente, chamadas de ferramentas (`tool_calls`).
3. Aplicação executa as ferramentas chamadas e adiciona os resultados como mensagens de `tool_result` no histórico.
4. Loop repete até o modelo chamar a ferramenta `submit_opportunities` ou o orçamento de tool calls se esgotar.

**Orçamento de tool calls por execução:** 50. Esgotamento marca a execução como `incomplete` e é registrado como modo de falha. Esse valor é generoso para o piloto; pode ser ajustado após análise dos resultados iniciais.

### 3.3. Ferramentas disponíveis ao agente

Exatamente cinco ferramentas. Nenhuma a mais, nenhuma a menos.

#### `list_database_structure() -> dict`

Retorna visão estruturada do banco organizada por domínio funcional. Construída a partir do `INFORMATION_SCHEMA` do MySQL combinado com um mapeamento de domínios fornecido no setup (arquivo de configuração `domains_mapping.yaml`, a ser criado).

Formato de retorno:
```python
{
    "domains": {
        "vendas": {
            "description": "Pedidos, itens, pagamentos, carrinhos",
            "tables": ["orders", "order_items", "payments", "abandoned_carts", ...]
        },
        "clientes": {
            "description": "Cadastro de clientes finais das empresas",
            "tables": ["customers", "customer_addresses", ...]
        },
        ...
    },
    "total_tables": 287
}
```

Domínios e mapeamento de tabelas a domínios serão fornecidos pelo Daniel via `domains_mapping.yaml`. Tabelas não mapeadas são agrupadas em domínio `outros`.

#### `describe_table(table_name: str) -> dict`

Retorna metadados da tabela: colunas (nome, tipo, nullability), chave primária, chaves estrangeiras conhecidas. Sem dados.

```python
{
    "table_name": "abandoned_carts",
    "columns": [
        {"name": "id", "type": "bigint", "nullable": False, "primary_key": True},
        {"name": "company_id", "type": "bigint", "nullable": False, "foreign_key": "companies.id"},
        ...
    ]
}
```

Se a tabela não existe, retornar `{"error": "table not found"}` sem lançar exceção.

#### `sample_rows(table_name: str, n: int = 5) -> list[dict]`

Retorna `n` linhas aleatórias da tabela (TABLESAMPLE ou `ORDER BY RAND() LIMIT n`). Cada linha como `dict`. Limite máximo: `n=20`.

#### `execute_sql(query: str) -> dict`

Executa SQL arbitrário. Restrições aplicadas pela camada de implementação (antes do envio ao MySQL):

- Apenas `SELECT` permitido. Qualquer outro DDL/DML retorna erro sem executar.
- Timeout: 30 segundos.
- Truncamento: máximo 100 linhas no retorno. Se a query retornaria mais, truncar e incluir aviso.

Formato de retorno:
```python
{
    "rows": [{"col1": ..., "col2": ...}, ...],
    "row_count": 100,
    "truncated": True,
    "execution_time_ms": 1245
}
```

Em caso de erro SQL, retornar:
```python
{
    "error": "syntax error near...",
    "query": "<query original>"
}
```

#### `submit_opportunities(opportunities: list[Opportunity]) -> dict`

Encerra a execução do agente, registrando suas conclusões.

Schema de `Opportunity` deve seguir exatamente o schema da tabela Gold final do job de oportunidades. Daniel fornecerá o schema completo no arquivo `opportunity_schema.json`. Campos esperados (a confirmar contra o schema real do Gold):

```python
{
    "company_id": int,
    "opportunity_type": "abandoned_cart" | "birthday",
    "reference_month": "YYYY-MM",
    "opportunity_volume": float,
    "opportunity_value": float,
    "expected_revenue": float,
    # ... demais campos do schema do Gold
}
```

Validação do schema é feita pela aplicação. Se o agente submeter um output que falha a validação, isso é registrado como modo de falha (tipo `invalid_submission`) e a execução é encerrada com `status=failed`.

A ferramenta retorna `{"received": True, "validation": "passed" | "failed", "errors": [...]}` para o agente, mas a execução já terminou.

### 3.4. System prompt

Estrutura do system prompt (a ser refinada após primeiro piloto):

```
Você é um agente analítico encarregado de identificar oportunidades de negócio sobre dados corporativos reais.

CONTEXTO DA PLATAFORMA
{breve descrição do produto Zoppy em alto nível — fornecido pelo Daniel}

ESPECIFICAÇÃO DAS OPORTUNIDADES
{conteúdo INTEGRAL do arquivo Regras_de_Geração_de_Eventos_-_Fluxos.md fornecido pelo Daniel}

BENCHMARK DE MERCADO (dado externo)
Para o mês de referência {reference_month}:
- Taxa média de conversão para Carrinho Abandonado: {X}%
- Taxa média de conversão para Aniversário: {Y}%

ESTRUTURA DO BANCO (orientação inicial)
{descrição mínima fornecida pelo Daniel, replicando o que um analista sênior daria como ponto de partida}

FERRAMENTAS DISPONÍVEIS
{descrição das 5 ferramentas com parâmetros e retornos}

PROTOCOLO DE EXECUÇÃO
Use o ciclo ReAct: a cada passo, exprima seu raciocínio (thought) e em seguida chame uma ferramenta (action). Quando tiver concluído sua análise, chame submit_opportunities com a lista de oportunidades identificadas para a empresa especificada.
```

User prompt: simples, contendo `company_id` e `reference_month` da empresa a analisar.

### 3.5. Logging por execução

Cada execução do agente (= um par `company_id` × `model`) deve produzir um arquivo de rastro completo. Estrutura sugerida (formato JSON):

```python
{
    "execution_id": "uuid",
    "company_id": int,
    "reference_month": "YYYY-MM",
    "model": "gpt-5.5" | "claude-sonnet-4-6",
    "started_at": "ISO timestamp",
    "ended_at": "ISO timestamp",
    "status": "completed" | "budget_exhausted" | "invalid_submission" | "error",
    "system_prompt": "<conteúdo completo>",
    "user_prompt": "<conteúdo completo>",
    "iterations": [
        {
            "iteration_index": 0,
            "model_response": {
                "thought": "<texto>",
                "tool_calls": [
                    {"name": "list_database_structure", "args": {}, "call_id": "..."}
                ]
            },
            "tool_results": [
                {"call_id": "...", "result": {...}}
            ],
            "tokens": {"input": int, "output": int}
        },
        ...
    ],
    "submitted_opportunities": [...] | None,
    "tool_call_count": int,
    "total_tokens": {"input": int, "output": int},
    "total_cost_usd": float
}
```

Esses arquivos são os artefatos primários para análise qualitativa posterior. **Toda decisão de design da implementação deve preservar inspectabilidade total deste rastro.**

---

## 4. Pipeline de execução

### 4.1. Piloto

Antes de rodar na base inteira, executar piloto:

- **Tamanho do piloto:** 15 empresas selecionadas pelo Daniel (lista a ser fornecida).
- **Execução:** ambos os modelos sobre essas 15 empresas.
- **Output:** 30 execuções (15 × 2 modelos).
- **Pausa para análise:** Daniel inspeciona os rastros, valida que a implementação está correta, decide ajustes (orçamento de tool calls, refinamentos no system prompt, etc.) antes de prosseguir.

### 4.2. Execução completa

Após validação do piloto:

- **Universo:** todas as empresas elegíveis no mês de referência selecionado, conforme filtros universais da especificação (cadastro há ≥ 7 dias, não-deletada, não-teste).
- **Estimativa:** ~1700 empresas × 2 modelos = ~3400 execuções.
- **Paralelismo:** execução paralela é OK, com limite razoável (ex.: 10 execuções simultâneas por modelo) para não estourar rate limits das APIs.
- **Checkpointing:** após cada execução, persistir o rastro JSON imediatamente em disco. Pipeline deve ser resumível — se interrompido, retomar do ponto onde parou, identificando execuções já completas pelo par `(company_id, model)`.

### 4.3. Cálculo automático de métricas

Após o término da execução completa, um script separado deve:

1. Ler a tabela Gold (referência operacional) para o mês de referência. Conjunto de oportunidades reais = oportunidades produzidas pelo Gold.
2. Ler todos os rastros de execução. Para cada execução, extrair `submitted_opportunities` (se a execução teve sucesso).
3. Para cada par `(company_id, model)`, comparar oportunidades submetidas pelo agente com oportunidades da referência. Calcular, por tipo de oportunidade:
   - **Verdadeiros positivos:** oportunidades submetidas que existem na referência.
   - **Falsos positivos:** oportunidades submetidas que NÃO existem na referência.
   - **Falsos negativos:** oportunidades na referência que NÃO foram submetidas.
4. Agregar por modelo e por tipo:
   - **Precisão = VP / (VP + FP)**
   - **Cobertura = VP / (VP + FN)**
5. Persistir resultados em arquivo CSV/Parquet para análise posterior pelo Daniel.

Critério de correspondência entre oportunidade do agente e oportunidade da referência: igualdade de `(company_id, opportunity_type, reference_month)`. Tolerância numérica nos campos calculados (volume, value, expected_revenue) NÃO é considerada na comparação binária de presença/ausência — será analisada qualitativamente em etapa posterior.

---

## 5. Organização sugerida do repositório

```
.
├── etl/                          # JÁ EXISTE — jobs PySpark Silver/Gold de produção
│   ├── silver/
│   └── gold/
│
├── experiment/                   # NOVO — código do experimento
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── providers/
│   │   │   ├── base.py           # Interface comum LLMProvider
│   │   │   ├── openai_provider.py
│   │   │   └── anthropic_provider.py
│   │   ├── tools/
│   │   │   ├── list_database_structure.py
│   │   │   ├── describe_table.py
│   │   │   ├── sample_rows.py
│   │   │   ├── execute_sql.py
│   │   │   └── submit_opportunities.py
│   │   ├── react_loop.py         # Implementação do loop ReAct
│   │   └── prompts/
│   │       ├── system_prompt_template.md
│   │       └── domain_overview.md  # Orientação mínima do banco
│   ├── runner/
│   │   ├── pilot.py              # Roda piloto em N empresas
│   │   ├── full_run.py           # Roda experimento completo com checkpointing
│   │   └── eligible_companies.py # Identifica empresas elegíveis no mês
│   ├── analysis/
│   │   └── compute_metrics.py    # Calcula precisão/cobertura
│   ├── config/
│   │   ├── domains_mapping.yaml
│   │   ├── opportunity_schema.json
│   │   └── experiment_config.yaml  # Mês de referência, paths, etc.
│   └── data/
│       ├── traces/               # Rastros JSON por execução
│       └── results/              # CSVs de métricas
│
└── README.md
```

---

## 6. Dependências e setup

**Python:** 3.12+.

**Bibliotecas principais:**
- `openai>=1.x`
- `anthropic>=0.x`
- `pymysql` ou `mysql-connector-python` para conexão MySQL.
- `pyarrow` para leitura de Parquet da referência Gold.
- `pyyaml` para configurações.
- `pydantic` para validação de schemas (especialmente `Opportunity`).

**Variáveis de ambiente esperadas:**
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`

**Sem Docker para o experimento** — execução local direta.

---

## 7. O que o Daniel fornecerá além deste handoff

Para a implementação avançar, ainda preciso entregar ao Claude Code:

- [ ] `domains_mapping.yaml` — mapeamento de tabelas a domínios funcionais.
- [ ] `opportunity_schema.json` — schema exato da tabela Gold final, para validação do `submit_opportunities`.
- [ ] `domain_overview.md` — descrição mínima da estrutura geral do banco para o system prompt.
- [ ] Descrição em alto nível da plataforma Zoppy (1-2 parágrafos) para o system prompt.
- [ ] Benchmark de mercado a ser fornecido como dado externo no system prompt — valores numéricos das taxas de conversão de referência por tipo de oportunidade, para o mês de referência escolhido.
- [ ] Lista de 15 empresas para o piloto.
- [ ] Mês de referência exato do experimento.

---

## 8. Critério de "pronto" da entrega

A entrega está pronta quando:

1. Piloto roda end-to-end nas 15 empresas, gerando 30 rastros JSON inspecionáveis.
2. Daniel valida os rastros e aprova a implementação.
3. Pipeline completo roda na base inteira com checkpointing e resume.
4. Script de cálculo de métricas produz CSV/Parquet de resultados.

**Não fazer:**
- Análise qualitativa dos rastros (responsabilidade do Daniel, no Cap. 5 do TCC).
- Visualização ou dashboards (não escopados).
- Otimização agressiva de custo de API (já dimensionado).

---

## 9. Notas finais para o agente de código

- Priorize código legível e inspeção fácil dos rastros sobre elegância arquitetural.
- Toda decisão de design não trivial deve ser documentada em comentário no código.
- Em caso de ambiguidade no handoff, **perguntar ao Daniel antes de assumir**.
- A reprodutibilidade depende de versionar TUDO que entra no modelo: prompts, configurações, mapeamentos. Use git para isso.
