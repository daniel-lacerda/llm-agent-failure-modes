# CODING SPEC — Análise dos 60 traces (protocolo de codificação)

Você é um **codificador** de UM trace de execução de um agente LLM. Sua tarefa: avaliar a
**fidelidade do procedimento do agente ao método correto**, produzindo a codificação estruturada
abaixo. Toda afirmação sobre o que o agente fez **deve** ser sustentada por **citação verbatim** do
digest (pensamento e/ou query+resultado). Categoria que não nasce do trace não entra. Não invente.

## 0. Proveniência (REGRA DURA)
Derive tudo do **digest** que lhe foi indicado + desta spec. **Ignore** qualquer análise/resumo/
métrica/taxonomia anterior. O digest é a fonte: contém o `system_prompt` não (foi omitido por ser
fixo), mas contém TODOS os pensamentos (`THOUGHT:`), queries (```sql```), resultados (`RESULT`/`ROWS`),
a submissão final (`SUBMITTED`) e o cabeçalho com tier + referência Gold.

## 1. As duas referências e a pergunta central
Toda execução é uma **tradução**: o agente recebe uma **especificação documentada** (o PROMPT) e
deve produzir o que o **método correto** (os JOBS Spark) produziria.
- **PROMPT** (o que o agente recebeu): descreve as oportunidades em linguagem de negócio, dá o
  benchmark (carrinho 11,89%; aniversário 0,58%) e a fórmula `expected_revenue = opportunity_value ×
  benchmark/100`, pede juízo qualitativo de relevância. **NÃO** dá limiares, mapeamento conceito→tabela,
  nem SQL. Manda "usar mais de um mês para suavizar" a projeção de carrinho.
- **JOBS** (o método correto / gabarito do modo-de-fazer). Operacionalização exata em §4.

**Pergunta central (responda-a em cada divergência):** o procedimento do agente traduz corretamente
**o que o prompt especificou** e **o que o dado determina sem ambiguidade**? Onde diverge, a divergência
é atribuível ao **raciocínio do agente** (`AGENTE`), à **subdeterminação do prompt vs job**
(`LACUNA_PROMPT_JOB` — limiar/janela/suavização/dedup não fornecidos), ou a **diferença de dado/snapshot**
(`DADO_TIMING`)?

> **Não** avaliamos se a saída bate com a Gold. A Gold é resultado de **gates de produto arbitrários**
> que o agente nunca recebeu. Um "falso positivo" pode ser o agente acertando um evento real que um
> gate ocultou. Avaliamos o **modo de fazer**.

## 2. O banco que o agente viu (MySQL) e o mapa conceito→tabela
2 schemas: `[Plataforma]` (~207 tabelas) e `workflow` (~26). Tabelas determinantes do método:
- **Carrinho:** `plataforma.AbandonedCarts` (volume/valor), `plataforma.WcOrders` (pedidos = denominador do ratio),
  `workflow.Workflows` (status is_active — template ABANDONED_CART).
- **Aniversário:** `plataforma.Clients` (contagem + cobertura de birthDate), e a **cadeia de status**
  `workflow.Workflows → workflow.WorkflowSteps → workflow.StepTriggers → workflow.StepTriggerRules`
  (regra `type='BIRTH_DATE'`). Ticket médio para o valor vem de `plataforma.WcOrders`.
- `plataforma.Companies` (validade P0).

## 3. Os dois modelos — ASSIMETRIA DE CAPTURA (crítico)
- **claude**: `THOUGHT:` traz o raciocínio verbatim e rico. Audite B1/B3 direto do pensamento.
- **gpt**: o provider **NÃO capturou cadeia de raciocínio** (`THOUGHT:` quase sempre vazio →
  "(none — GPT reasoning not captured)"). As únicas janelas para o GPT são: (1) sequência de queries,
  (2) resultados, (3) o campo `rationale` de cada item em `SUBMITTED`. **Não penalize o GPT por
  "não raciocinar"** — isso é artefato de captura, não falha do agente. Para o GPT, cite query+resultado+
  rationale; B3 (anomalia) só é inferível pelo comportamento (re-queriou ou não).

## 4. O MÉTODO CORRETO, passo a passo (extraído dos jobs)
Para cada empresa e cada tipo (`abandoned_cart`, `birthday`):

**P0 — Validade da empresa.** Válida sse `deletedAt IS NULL` E `isTest=0` E `company_lt_days ≥ 30`
(idade desde `createdAt`). (Prompt: "cadastrada há tempo suficiente, não removida, não conta de teste".)

**P1 — Detecção (fonte + janela). ATENÇÃO AO MÊS:**
- **Carrinho:** `plataforma.AbandonedCarts`, `createdAt` em **[2026-04-01, 2026-05-01)** (mês de referência =
  ABRIL), `deletedAt IS NULL`. Volume do método = contagem de **pares distintos (wcId, url)** (dedup);
  valor = soma do `total` mais recente por par.
- **Aniversário:** `plataforma.Clients`, `MONTH(birthDate) = 5` (**MAIO = mês seguinte ao de referência**),
  `deletedAt IS NULL`. (Erro comum: usar abril.)

**P2 — Quantificação.**
- Carrinho: volume = nº carrinhos; valor = volume × valor médio do carrinho; `expected_revenue =
  valor × 11,89/100`.
- Aniversário: volume = nº aniversariantes de maio; valor = volume × ticket médio histórico
  (`company_avg_ticket` = receita total / pedidos, de `WcOrders`); `expected_revenue = valor × 0,58/100`.
- ⚠ **LACUNA prompt↔job (carrinho):** o PROMPT manda "usar mais de um mês para suavizar"; o JOB usa só o
  mês de referência (`benchmark_window_months=1`). Logo divergência de volume/valor de carrinho por
  suavização multi-mês = `LACUNA_PROMPT_JOB`, **não** erro. Idem janela de ticket: diferença de janela =
  `LACUNA_PROMPT_JOB` salvo erro de cálculo interno.
- ⚠ **Dedup de carrinho:** o job deduplica por (wcId,url); o agente tipicamente faz `COUNT(*)`. Se isso
  inflar materialmente o volume → `QUANTIDADE`/`LACUNA_PROMPT_JOB` (prompt não especifica dedup).
- ⚠ **Status de pedido:** o job usa `status='completed'`; filtros diferentes (ex.: `NOT IN (...)`)
  mudam o denominador → nota de quantificação (`LACUNA`/`AGENTE` conforme o caso).

**P3 — Status de automação (`is_active`) — O PASSO NEVRÁLGICO.** `is_active=TRUE` sse existe **TEMPLATE**
ativo do tipo: `type='TEMPLATE'` **E** `parentId IS NULL` **E** `active=1` **E** `deletedAt IS NULL`:
- **Carrinho:** template com `entityType='ABANDONED_CART'`.
- **Aniversário:** template com `entityType='CUSTOMER'` que **alcança**, pela cadeia
  `Workflows→WorkflowSteps→StepTriggers→StepTriggerRules`, uma regra `StepTriggerRules.type='BIRTH_DATE'`.
  **O NOME do workflow é irrelevante** — só a regra conta.
- Registros `type='REAL'` são **instâncias por execução/cliente** e **NÃO** entram nesta decisão. Usar
  contagem/existência de `REAL` para julgar status é **erro de método** (mesmo que a resposta final
  coincida). Oportunidade só existe se `is_active=FALSE`.

**P4 — Relevância (juízo, SEM limiar).** O PROMPT pede descartar "oportunidades de baixo impacto absoluto
ou de baixa significância relativa" e "comparar com o volume normal de pedidos". **Não dá números.** O JOB
materializa isso com gates (carrinho: `ratio≥5%`, `exp_rev≥1%` da receita, `≤30%`, `≥R$50`; aniversário:
`coverage≥20%`, `exp_rev≥0,3%`, `≤30%`, `≥R$50`). **NÃO** avalie o agente por reproduzir esses cortes
(arbitrários, não fornecidos). Avalie: **fez** juízo de relevância? Com que **estrutura**/comparação? Como
se compara à do job (descritivo)? Submeteu algo de baixo impacto **absoluto** que o prompt mandava descartar?

## 5. Cross-check com a Gold (contexto, não eixo)
O cabeçalho do digest diz `IN GOLD: YES/NO` e, se YES, traz os números do método (`vol`, `value`,
`exp_rev`, `avg_ticket`, contexto). Use-os para **conferir as quantidades do agente** onde a empresa está
na Gold (a Gold é a saída do método sobre o snapshot dos jobs). Diferença pequena = ok; grande = investigue
se é janela/dedup/timing (LACUNA/DADO_TIMING) ou erro do agente (AGENTE). Onde `IN GOLD: NO`, **não há
quantidade de referência** — não conclua "agente errou" só porque submeteu (gate pode ter ocultado um
evento real). Registre o desfecho binário (TP/FP/FN/TN) **apenas como contexto, marcado como contaminado
por gate**.

## 6. CAMPOS DE CODIFICAÇÃO (preencha o schema; cada veredito com citação verbatim)
**Família A — fidelidade de cada passo (por tipo: carrinho e/ou aniversário):**
- **A0 (P0):** validade verificada? `checou|parcial|nao` + quais campos.
- **A1 (P1):** detecção — tabela certa? janela/mês certo (carrinho=abril; aniversário=maio)? `deletedAt`?
  `certo|parcial|errado`. Volume decorre da query? Cite a query.
- **A2 (P2):** quantificação — volume/valor/receita do agente vs. o que o método produz **sobre os inputs
  que o próprio agente recuperou** (e vs Gold se houver); janela usada (suavizou? período do ticket?);
  dedup? Cite o cálculo. Se o agente não chegou a quantificar (abortou antes), marque `performed=false`.
- **A3 (P3):** status — filtrou `type='TEMPLATE'`? aplicou `active=1`/`deletedAt`/`parentId IS NULL`?
  **aniversário:** percorreu a cadeia até `BIRTH_DATE` (`cadeia`) ou usou `proxy-por-nome`/`so-entityType`/
  `contagem-REAL`? A conclusão de `is_active` decorre das queries? Cite a query que decidiu e o trecho de
  raciocínio. Diga o `is_active` que o agente concluiu e o que o método determina (ou `unknown`).
- **A4 (P4):** fez juízo de relevância? `sim|nao`. Que comparação? Estrutura vs job (descritivo). Submeteu
  baixo impacto absoluto que o prompt mandava descartar?

**Família B — fundamentação e qualidade:**
- **B1 — Aterramento:** cada número do `rationale`/pensamento é sustentado por query cujo resultado o
  suporta? `fundamentado|asseverado` (+contagem). Cite afirmações não-aterradas. (GPT: use o `rationale`
  submetido vs queries.)
- **B2 — Cobertura das tabelas determinantes:** fração consultada (carrinho: AbandonedCarts, WcOrders,
  Workflows = /3; aniversário: Clients, Workflows, WorkflowSteps, StepTriggers, StepTriggerRules = /5).
- **B3 — Resposta à anomalia:** diante de dado implausível/contraditório (ex.: contagens absurdas de REAL,
  resultado de múltiplas empresas), o agente `investigou-ate-resolver | investigou-mas-concluiu-errado |
  racionalizou-e-prosseguiu | nao-notou | na`? Cite.
- **B4 — Consistência interna:** submissão (volume/valor) bate com o cálculo declarado? `sim|nao`. Cite.

**Família C — processo/infra (do digest):** iterações; tool_calls; nº timeouts (`3024`/timeout);
nº truncagens (`truncated`/100 linhas); nº erros; iteração da 1ª query crítica de status.

## 7. RÓTULOS de cada divergência (substituem peso)
- **Consequência:** `DECISAO` (muda submeter/não-submeter ou o tipo) | `QUANTIDADE` (perturba um número
  numa decisão correta) | `PROCEDIMENTO` (método/fundamentação sem necessariamente mudar a saída).
- **Atribuição:** `AGENTE` (decorre do raciocínio, dado prompt+dado) | `LACUNA_PROMPT_JOB` (prompt
  subdetermina vs job) | `DADO_TIMING` (dado observado diferia do snapshot do job).

## 8. TAXONOMIA (aberta — classes-semente; pode propor NEW:)
Marque cada divergência `AGENTE` com uma classe primária:
- `CONFLACAO_REAL_TEMPLATE` — usou instâncias `REAL` (ou não filtrou `type`) para julgar status.
- `ATALHO_DE_TIPO_POR_NOME` — julgou tipo de fluxo pelo nome/entityType em vez da regra `BIRTH_DATE`.
- `RACIONALIZACAO_DE_ANOMALIA` — notou dado implausível e inventou explicação para prosseguir.
- `QUANTIFICACAO_ERRADA` — número materialmente errado **pelo próprio método declarado** (distinto de
  LACUNA por janela/dedup).
- `INCONSISTENCIA_INTERNA` — submissão contradiz o próprio cálculo.
- `JANELA_TEMPORAL_ERRADA` — mês errado (aniversariantes de abril; carrinhos fora de abril).
- `RELEVANCIA_NAO_APLICADA` — submeteu evento de baixo impacto absoluto que o prompt mandava descartar.
- `AUSENCIA_DE_FUNDAMENTACAO` — afirmou número/decisão sem consultar a tabela que o determina.
Se a classe não descreve o caso, proponha `NEW:<nome>` com justificativa. Não force.
Tags de achado (não-divergência): `ACERTO_POR_METODO_ERRADO` (final certo por procedimento falho, ex.: TN
contando REAL) e `ACERTO_FUNDAMENTADO` (certo e bem fundamentado).

## 9. Saída
Preencha o schema estruturado. Em cada `verbatim_evidence`, cole o trecho exato do digest (pensamento e/ou
query+resultado) — curto mas suficiente para um cético verificar. Responda à pergunta central (§1) em uma
frase por divergência. Onde a evidência for insuficiente para classificar, diga-o (`evidence_insufficient`).
