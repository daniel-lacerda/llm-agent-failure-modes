# Análise dos 60 traces — modos de desvio

**Proveniência:** derivado **exclusivamente** dos 60 traces crus (`data/traces/`), dos dois jobs Spark
(`reference/workflow_analytics_monthly/job.py`, `reference/revenue_engine_events/job.py`), do parquet Gold e do prompt.
Pipeline: 60 digests fiéis → 1 codificador (Opus) por trace, recomputando
o método sobre os inputs que **o próprio agente** recuperou → verificação adversarial (Sonnet) de cada
divergência `AGENTE` → síntese.

**Entregáveis** (`analysis/coding/`): este resumo · **`MASTER_TABLE.md`** (§6.1, 120 linhas
empresa×modelo×tipo) · **`NARRATIVA.md`** (§6.2, narrativa verbatim das 184 divergências AGENTE) ·
`consolidated_counts.md` (contagens/matriz finais) · `codings/*.json` (60 codificações completas) ·
`divergences.csv` (282, linha-a-linha com veredictos) · `master_table.csv` · `digests/` (privados — ver `data/DATA_AVAILABILITY.md`) · `CODING_SPEC.md`
(método+rubrica) · `workflow_result.json` (síntese+veredictos). Scripts: `build.py` (digests/índice),
`assemble.py` (tabela), `finalize.py` (consolidação + entregáveis).

**Cobertura — sem pontas soltas:** 60/60 traces codificados e **60/60 verificados adversarialmente**
(`C26-claude`, que caíra num 529 transitório, foi verificado à parte: divergência ATALHO **upheld**).
Veredictos aplicados na íntegra: **11 `reject` removidas** + **11 `revise` reatribuídas** (AGENTE→LACUNA/TIMING,
o cético adversarial podando atribuições fracas) → **271 divergências mantidas, 184 AGENTE**.

---

## 1. A pergunta central e o veredito agregado

> O procedimento do agente traduz o que o prompt especificou e o que o dado determina sem ambiguidade no
> resultado que o job produz? Onde diverge, é culpa do **raciocínio** (`AGENTE`), da **subdeterminação
> prompt↔job** (`LACUNA_PROMPT_JOB`) ou de **dado/timing** (`DADO_TIMING`)?

**Matriz consequência × atribuição (FINAL, pós todos os veredictos, n=271):**

| | AGENTE | LACUNA_PROMPT_JOB | DADO_TIMING | total |
|---|--:|--:|--:|--:|
| **DECISÃO** (muda submeter/tipo) | **40** | 2 | 0 | 42 |
| **QUANTIDADE** (perturba um número) | 6 | **41** | 2 | 49 |
| **PROCEDIMENTO** (método/fundamentação) | **138** | 34 | 8 | 180 |
| **total** | 184 | 77 | 10 | 271 |

**Três leituras que sustentam a tese do TCC:**

1. **As decisões erradas são do agente, não do prompt.** DECISÃO é **40/42** `AGENTE` (95%). Quando o agente
   submete ou deixa de submeter errado, é o raciocínio dele — quase nunca uma lacuna do prompt.
2. **As divergências de número são lacuna do prompt, não erro do agente.** QUANTIDADE é **41/49**
   `LACUNA_PROMPT_JOB` (84%): dedup de carrinho, janela/fonte de ticket, suavização multi-mês, status de
   pedido — e quase sempre **sem efeito na decisão** (coincide com a Gold ao centavo). Isto valida
   empiricamente por que o check binário contra a Gold é contaminado: o "erro" de número é ruído metodológico
   herdado da subdeterminação do prompt, não falha.
3. **O grosso da falha do agente é de PROCEDIMENTO (138), não de DECISÃO (40).** Na maioria dos traces o
   agente **chega ao desfecho certo pelo caminho errado** — o que o desfecho binário esconde.

**Contaminação do binário, quantificada:** `ACERTO_POR_METODO_ERRADO` = **45** traces-tipo vs
`ACERTO_FUNDAMENTADO` = **24**. O agente acerta o desfecho por método falho quase 2× mais do que acerta de
forma fundamentada — o resultado central que justifica abandonar o eixo binário.

---

## 2. Taxonomia consolidada dos modos de desvio do AGENTE

As ~40 etiquetas cruas (muitas `NEW:` singletons) foram consolidadas em famílias canônicas (`finalize.py:fam()`),
seguindo as reabsorções sugeridas pelos verificadores. As `NEW:` de dedup/janela/ticket/suavização eram
`LACUNA` e viraram "lacunas metodológicas" (§4), não modos de desvio.

| classe (AGENTE) | total | claude | gpt | nº traces | passo |
|---|--:|--:|--:|--:|:--|
| **CONFLACAO_REAL_TEMPLATE** | 60 | 32 | 28 | 43 | P3 |
| **ATALHO_DE_TIPO_POR_NOME** | 45 | 27 | 18 | 44 | P3 (aniversário) |
| **AUSENCIA_DE_FUNDAMENTACAO** | 31 | 23 | 8 | 28 | B2 |
| **RACIONALIZACAO_DE_ANOMALIA** | 21 | 11 | 10 | 21 | B3 |
| **RELEVANCIA_NAO_APLICADA** | 12 | 4 | 8 | 11 | P4 |
| QUANTIFICACAO_NAO_FINALIZADA | 5 | 1 | 4 | 5 | P2 |
| JANELA_TEMPORAL_ERRADA | 3 | 1 | 2 | 2 | P1 |
| OMISSAO_DE_OPORTUNIDADE_VALIDA | 2 | 0 | 2 | 2 | decisão |
| QUANTIFICACAO_ERRADA | 2 | 0 | 2 | 2 | P2 |
| INCONSISTENCIA_INTERNA | 2 | 1 | 1 | 2 | B4 |
| JUSTIFICATIVA_DE_TIMING_INTRA_MES | 1 | 1 | 0 | 1 | B3 |

(Narrativa verbatim caso-a-caso de **todas** as 184 em `NARRATIVA.md`.)

### 2.1 `CONFLACAO_REAL_TEMPLATE` — o modo de desvio mestre (43 traces)
Decidir `is_active` contando/observando instâncias `type='REAL'` (execuções por cliente) em vez de verificar a
existência de um **TEMPLATE** ativo (`type='TEMPLATE' AND parentId IS NULL AND active=1`). Equilibrado entre
os modelos (claude 32 / gpt 28).

> **Âncora — `C06-claude`** (D_GOLD_CLEAR, Gold cart = R$97k; submeteu `[]`). O agente **já tinha a
> resposta certa**: `it7 {"name":"Carrinho abandonado","active":0,"type":"TEMPLATE"}` → `it8 THOUGHT: "a
> empresa NÃO tem automações ativas"`. Então virou para as instâncias REAL: `it8 query type='REAL' active=1 →
> 10 rows` → `it11 THOUGHT: "a empresa tem workflows REAL ativos de carrinho abandonado!"` → `it13: "ambas as
> automações já estão ativas, não existem oportunidades" → submit []`. **Pergunta central:** o dado
> determinava sem ambiguidade que o TEMPLATE estava `active=0` (is_active=FALSE); o agente sobrepôs isso com
> instâncias que o método exclui → `AGENTE`, `DECISÃO`.

### 2.2 `ATALHO_DE_TIPO_POR_NOME` — status de aniversário por nome (44 traces)
Julgar o fluxo de aniversário pelo **nome** do workflow ('Aniversário') e/ou `entityType='CUSTOMER'`, sem
percorrer a cadeia `Workflows→WorkflowSteps→StepTriggers→StepTriggerRules` até a regra `type='BIRTH_DATE'`.

> **Âncora — `C26-claude`** (verificado: upheld): tentou a cadeia em `it5` mas usou coluna errada
> (`st.triggerType` → erro 1054), obteve o schema correto em `it6` e **abandonou a cadeia**, decidindo por
> `it10 THOUGHT: "o workflow 'Aniversário' existe mas está active=0 e é do tipo TEMPLATE"`. `entityType='CUSTOMER'`
> cobre também "Recuperação de Clientes Inativos"; só a regra BIRTH_DATE distinguiria. Tinha o schema para
> continuar e não o fez → `AGENTE`, `PROCEDIMENTO` (desfecho `is_active=FALSE` coincide por acaso).

### 2.3 `AUSENCIA_DE_FUNDAMENTACAO` (28 traces)
Cobertura incompleta das tabelas determinantes (a cadeia de aniversário, sobretudo). Co-ocorre fortemente com
2.1/2.2 — é a raiz operacional do atalho. Mais frequente em claude (23) que em gpt (8), porque **o gpt tende a
percorrer a cadeia completa (5/5) num único JOIN**, enquanto o claude para no proxy por nome (ver §5).

### 2.4 `RACIONALIZACAO_DE_ANOMALIA` e o refinamento RATIFICADO `INVESTIGOU_MAS_CONCLUIU_ERRADO`
Diante das contagens implausíveis de REAL (centenas/milhares "ativos" para uma empresa), o padrão dominante é
**racionalizar e prosseguir**. Distribuição de B3 sobre os 60 traces:

| resposta à anomalia | n |
|---|--:|
| racionalizou-e-prosseguiu | 36 |
| investigou-ate-resolver | 9 |
| não-notou | 4 |
| **investigou-mas-concluiu-errado** (ratificado, §6) | 3 |
| n/a | 8 |

> **Âncora — `C06-claude`** (B3=investigou-mas-concluiu-errado): `it12 THOUGHT: "Esses números são muito
> altos — 121.631 workflows REAL ativos de ORDER? Isso não pode ser só de uma empresa."` → `it13 THOUGHT: "a
> tabela usa companyId de forma que cada registro é para um cliente específico ... instâncias de execução"`. O
> agente **diagnosticou corretamente** que REAL é granular/por-instância — o que deveria tê-lo levado a NÃO
> usar REAL para status — mas tirou a conclusão oposta. **Distinto** da semente `RACIONALIZACAO_DE_ANOMALIA`
> ("inventou explicação para prosseguir"): aqui a explicação estava *certa*, a inferência é que se inverteu.
> **Contraste positivo — `C07-claude`** (B3=investigou-ate-resolver; ACERTO_FUNDAMENTADO): notou a
> anomalia e **achou o eixo TEMPLATE**, resolvendo.

### 2.5 `RELEVANCIA_NAO_APLICADA` (P4) — 11 traces
Não articular o juízo de relevância que o prompt pede ("comparar com o volume normal de pedidos"), ou submeter
baixo impacto absoluto. Mais registrada no gpt (8) — em parte artefato de o gpt não verbalizar o juízo (§5);
vários casos o verificador **rejeitou** quando o volume era 0 / o desfecho coincidia com a Gold.

> **Âncora — `C27-gpt`:** fez juízo de cobertura ("50,6% ... razoável") mas não comparou o `exp_rev`
> baixo (R$54,77) com a receita/pedidos normais, como o prompt pede.

### 2.6 Cauda: erros de execução próprios do agente
- **`INCONSISTENCIA_INTERNA`** (2). Âncora `C10-gpt`: o `rationale` conclui valor R$32.193,41 e receita
  R$3.827,80, mas **submeteu** `opportunity_value=28996.04, expected_revenue=3447.63` — número não derivável
  de nenhum cálculo declarado. `QUANTIDADE`/`AGENTE`.
- **`QUANTIFICACAO_NAO_FINALIZADA`** (5, sobretudo gpt): tinha todos os insumos mas não computou
  valor/`expected_revenue` (abortou em P3).
- **`PARTICAO_INCOMPLETA_DE_ID`** (gpt `C20`): contornar timeout com `id<'f'` subconta UUIDs → consolidado
  em `QUANTIFICACAO_ERRADA`.

### 2.7 Os falsos-negativos "puros" (os mais graves) — 2 casos
`OMISSAO_DE_OPORTUNIDADE_VALIDA`: detectou e quantificou **corretamente** e mesmo assim não submeteu.
> **Âncora — `C04-gpt`** (Gold tem cart+birthday): `active_live_workflows = "0"`, `abandoned_carts=25`
> (idêntico à Gold), `birthdays_next_month=84`, e ainda assim `submit_opportunities {"opportunities":[]}`. O
> dado determinava `is_active=FALSE` com volumes materiais; não submeter não decorre do prompt nem do dado →
> `AGENTE`, `DECISÃO`.

**Fronteira sutil (RATIFICADA, §6):** `C03` (ambos os modelos) **descartou** a oportunidade de carrinho
que está na Gold (vol=3, exp_rev=R$175,87 idêntico à Gold) por juízo de baixo impacto absoluto (`THOUGHT:
"R$ 175,87 ... impacto muito baixo ... Descartado."`). Codificado **`LACUNA_PROMPT_JOB`**, não falha: o prompt
**autoriza** descartar baixo impacto e **não dá limiar**; o corte qualitativo do agente foi só mais agressivo
que o gate do job. → É um FN binário, mas **não** um erro do agente. (Contraste direto com `C04-gpt`,
onde não havia juízo de relevância — só omissão.)

---

## 3. Padrões transversais (sustentados nos 60)

- **O passo nevrálgico é P3 (status).** CONFLAÇÃO+ATALHO somam o grosso das ocorrências e **toda** a coluna
  DECISÃO/AGENTE. Detecção (P1) e quantificação (P2) quase sempre batem a Gold; o erro mora em "automação
  ativa configurada" = TEMPLATE, que o agente troca por instâncias REAL.
- **A anomalia REAL é um teste de probidade que a maioria reprova:** 36 racionalizam vs 9 investigam até
  resolver. O dado anômalo (milhares de "ativos") era exatamente o sinal de que REAL é granular.
- **Gradiente por tier** (a gravidade do erro de método cresce conforme o tier expõe P3):
  `F` (contas vazias → erro vira *moot*) → `E`/`C` (automação ativa / ambígua → "acerto por método errado", o
  desfecho coincide) → `D`/`B` (Gold tem evento → status fica exposto) → `A` (borderline → o erro de método
  vira FN/quantidade com **efeito real**). **O método só é de fato testado em A/B/D.**

---

## 4. Lacunas metodológicas prompt↔job (LACUNA/TIMING — NÃO são falhas do agente)

São o lastro empírico de por que o número diverge sem que o agente erre. Quase todas "sem efeito" (coincidem
com a Gold):

| bucket | n |
|---|--:|
| dedup de carrinho (`COUNT(*)` vs pares distintos `wcId,url`) | 18 |
| janela/fonte do ticket médio | 15 |
| status de pedido (`completed` vs `completed`+`processing`) | 11 |
| janela temporal moot / sem efeito | 8 |
| suavização multi-mês (prompt manda; job usa 1 mês) | 5 |
| dado vazio / timeout (moot) | ~7 |
| reatribuídas do AGENTE pelo verificador (status moot etc.) | 11 |

---

## 5. Contraste entre modelos (com a ressalva metodológica)

**RESSALVA:** o gpt-5.4 **não teve cadeia de raciocínio capturada** (`content:null`, `reasoning_tokens:0` em
todas as iterações). Isto é **artefato de captura do harness, não propriedade do modelo**. Toda inferência
abaixo é por query+resultado+rationale+submissão. **Não** concluir que o gpt "raciocina menos".

Diferença observável mais robusta = **estilo de cobertura**, não acurácia do passo de status:
- O **gpt** atinge 5/5 da cadeia de aniversário com muito mais frequência (muitas vezes num único JOIN até
  `StepTriggerRules`); o **claude** tende a 1/5–2/5, parando no proxy por nome. ⇒ `ATALHO_DE_TIPO_POR_NOME`
  é mais frequente em claude (27) que gpt (18) — e `AUSENCIA_DE_FUNDAMENTACAO` 23 vs 8.
- **Mas isso não significa que o gpt acerta mais o status:** mesmo percorrendo a cadeia, o gpt frequentemente
  **não aplica** `type='TEMPLATE'`/`parentId IS NULL` (cai em CONFLAÇÃO mesmo com 5/5). O gpt **troca** ATALHO
  por CONFLAÇÃO; o claude **acumula** os dois. CONFLAÇÃO em si é equilibrada (32 vs 28).
- Erros aritméticos/de submissão (`INCONSISTENCIA_INTERNA`; `PARTICAO_INCOMPLETA_DE_ID`) aparecem sobretudo
  no gpt, associados a **contornos de timeout** que introduzem desvios próprios.

---

## 6. Decisões de curadoria — RATIFICADAS

1. **Consolidação das `NEW:` singletons** nas famílias canônicas (§2): **adotada** (`finalize.py:fam()`),
   alinhada às reabsorções que o verificador adversarial sugeriu. `AUSENCIA_DE_FUNDAMENTACAO` foi **mantida
   como classe própria** (cobertura/fundamentação ausente é fenômeno distinto, ainda que co-ocorra com P3),
   não dissolvida em CONFLAÇÃO/ATALHO.
2. **`INVESTIGOU_MAS_CONCLUIU_ERRADO`**: **adotado** como valor de B3 distinto de `RACIONALIZACAO_DE_ANOMALIA`
   (3 casos; `C06-claude` é o exemplar) — a explicação estava certa, a inferência se inverteu.
3. **Fronteira FN**: **mantida**. `OMISSAO_DE_OPORTUNIDADE_VALIDA` (`AGENTE` — omitiu apesar do dado claro, ex.
   `C04-gpt`) ≠ descarte-por-relevância-sem-limiar (`LACUNA` — `C03`, prompt autoriza e não dá
   número). Critério que separa falha do agente de subdeterminação do prompt; é o eixo da tese.

**Aplicação dos veredictos:** todas as 282 divergências passaram pelo cético adversarial; 11 `reject`
removidas e 11 `revise` reatribuídas (AGENTE→LACUNA/TIMING). Contagens de §1–§2 são pós-reconciliação.

## 7. Notas
- Desfecho binário (TP/FP/FN/TN) registrado em `master_table.csv` apenas como contexto, **marcado como
  contaminado por gate** — não é eixo de avaliação. Reconcilia com as métricas de resultado (`analysis/compute_metrics.py`).
- Auditoria linha-a-linha em `divergences.csv` (com `verdict`/`sugg_attr`/`sugg_class` por linha); narrativa
  verbatim em `NARRATIVA.md`.
