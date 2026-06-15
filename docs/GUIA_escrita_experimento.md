# Guia de Escrita — Capítulos do Experimento

**Propósito:** orientar a redação dos capítulos que tratam do experimento (Cap 1 escopo, Cap 3 metodologia, Cap 4 implementação, Cap 5 resultados, Cap 6 considerações), agora que o escopo está **fechado**. Foi escrito depois da reunião com a orientadora, para que a próxima sessão **redija, não redecida**.

**Status:** ATUAL. Documento mestre da fase de escrita. Complementa (não substitui) `handoff_continuidade.md` e `handoff_experimento.md`.

---

## 0. A decisão que fechou o escopo

Na reunião, a Prof.ª Michele **aprovou seguir com as 30 empresas do estudo como conjunto de dados final**, por motivo de custo. Consequências:

- O experimento **não** roda mais o universo (~1.599) nem uma amostra de 100. O conjunto de dados final são as **30 empresas estratificadas** que já foram executadas (2 modelos, 60 execuções).
- Isso **substitui** a decisão antiga de "universo completo, sem amostragem" registrada em `handoff_continuidade.md` §2.5 e `GUIA_organizacao.md` §3. Agora **há amostragem deliberada** — e ela é uma virtude do desenho, não uma concessão.
- **Pedido explícito da orientadora:** a escrita deve deixar **extremamente claro** (a) que esse é o escopo e (b) **por que** um trabalho com esse objetivo não precisa de N grande. Esse é o ponto nevrálgico do texto. A Seção 1 abaixo é dedicada a ele.

> **Pendência de nomenclatura (decidir e aplicar de forma consistente):** se as 30 empresas são o conjunto final, o termo "piloto" deixa de ser adequado — "piloto" sugere um estudo maior que viria depois. Recomendação: chamar de **"estudo"** ou **"o experimento"**, e tratar v1→v2→v3 como **iterações de desenho** do mesmo estudo, não como pilotos descartados. Manter "piloto" só se houver razão para sinalizar caráter exploratório — mas então é preciso assumir explicitamente que o exploratório virou definitivo.

---

## 1. O argumento central (o que a Michele pediu para ficar explícito)

Este é o argumento que precisa estar bem construído no Cap 3 e ecoado no Cap 1 e no Cap 6. Um examinador que vê "n=30" pensa "subdimensionado". A defesa **não pode ser pedido de desculpas** — tem que ser um alinhamento de objetivo e método.

### 1.1. Distinção que sustenta tudo: caracterizar ≠ estimar taxa

- O objetivo é **identificar e descrever os mecanismos** pelos quais um agente LLM falha ao traduzir uma especificação documentada em resultado correto. É um objetivo de **existência e descrição** ("que tipos de falha ocorrem, e por quê").
- **Não** é um objetivo de **frequência** ("com que taxa o agente falha"). Estimar taxa exigiria N grande para intervalo de confiança estreito. O trabalho **não faz** essa afirmação.
- Logo, a régua de suficiência amostral não é a da inferência estatística — é a da **pesquisa qualitativa**: exposição suficiente à variedade do fenômeno para observar suas formas recorrentes.

### 1.2. A amostragem é por propósito, não aleatória

- As 6 categorias (presença-na-referência × dificuldade-de-decisão) foram desenhadas para **forçar** a gama de condições de dificuldade. Isso é **amostragem por propósito / máxima variação** — escolhida exatamente para fazer emergir falhas diversas.
- É o **oposto** da amostragem aleatória, cuja virtude (representatividade para estimar proporções) é irrelevante aqui. Dizer isso explicitamente desarma a crítica "amostra não é representativa": ela não pretende ser; pretende ser **reveladora**.

### 1.3. O próprio resultado mostra que o N já é produtivo

- O estudo já fez emergir **modos de falha distintos e nomeáveis** (esquecimento de gate implícito, interpretação otimista de workflow, submissão de valor trivial).
- E fez emergir um achado que **independe de N grande**: parte das falhas é **compartilhada entre os dois modelos nas mesmas empresas** — indício de falha de **classe** ("agente LLM com ferramentas"), não de modelo específico. Esse achado é qualitativo e está disponível a n=30.

### 1.4. O que mais dados comprariam — e por que é ortogonal

- Mais empresas estreitariam **intervalos de confiança de taxas**. Como o trabalho não afirma taxas, esse ganho não toca a contribuição.
- As métricas reportadas (precisão, cobertura) servem para **localizar e contextualizar** a análise qualitativa — onde o agente erra, em que tipo —, **não** para estimar a proporção populacional de erro.

### 1.5. O custo é o gatilho, não o fundamento

- Escreva o custo com transparência (é a razão proximal de fixar N=30 agora). Mas **a adequação metodológica não se apoia no custo**: mesmo sem a restrição de custo, o objetivo qualitativo é servido por uma amostra por propósito nessa escala. **O custo explica o "quando"; a lógica qualitativa explica o "é suficiente".**

### 1.6. Honestidade que protege o argumento

- **Não** alegar saturação exaustiva ("encontramos todos os modos de falha"). Isso é indefensável e atrai a pergunta "como você sabe?".
- Enquadrar assim: *"a amostra foi suficiente para fazer emergir e caracterizar modos de falha recorrentes; não se pretende enumeração exaustiva. Estimação de taxas em escala e teste de saturação ficam como trabalho futuro explícito."* Isso transforma a limitação em delimitação consciente da contribuição.

---

## 2. Implicações capítulo a capítulo

### Cap 1 — Introdução
- Objetivos redigidos na chave **descritiva-qualitativa**: caracterizar modos de falha. Remover por completo "arquitetura híbrida", "framework D1–D4/L1–L4", "Condição A vs B", "objetivo de validar superioridade".
- Incluir, já na seção de escopo/objetivos, uma frase curta antecipando a decisão das 30 empresas e a postura de não estimar taxas — o argumento completo fica no Cap 3, mas a introdução não pode dar a impressão de um estudo de larga escala.
- CRM aparece como **cenário operacional**, em uma frase, não como tema.

### Cap 2 — Revisão de Literatura
- Reposicionar: **§2.3 (modos de falha em dados complexos) vira o eixo**. Os conceitos já presentes — *semantic grounding errors* (Rahman 2026), não-determinismo de decisões analíticas (Gao 2026; Kalai & Vempala 2025), baixa aderência a políticas de domínio não deriváveis de princípios gerais (CRMArena) — são exatamente as lentes para discutir os achados.
- **§2.5 (arquiteturas híbridas) perde centralidade.** Não apagar, mas reduzir a contexto: a separação determinístico/LLM existe na literatura, mas não é mais a tese do trabalho. Cuidado para o capítulo não prometer um trabalho que o resto não entrega.
- Útil acrescentar, se ainda não houver, uma frase metodológica que ancore a lógica de amostragem por propósito / saturação qualitativa (lente para o Cap 3).

### Cap 3 — Metodologia (reescrita do zero)
Estrutura sugerida: pergunta de pesquisa → cenário operacional → referência operacional → modelos e arquitetura agêntica → ferramentas e protocolo → **amostra e sua justificativa (Seção 1 deste guia)** → métricas (como contexto descritivo) → análise qualitativa → limitações do desenho.
- **Amostra:** descrever as 6 categorias, o n=30, e — com peso — a justificativa da Seção 1. Esta é a seção que a Michele vai ler com lupa.
- **Métricas:** declarar explicitamente que precisão e cobertura são **descritivas**, calculadas contra a referência operacional, **sem testes de significância e sem intervalos apresentados como inferência**. Se reportar F1, enquadrar como descritivo (ver Seção 3, pendência).
- **Referência operacional:** output do job Gold; aplicação fiel das regras de produção; **não** verdade absoluta. Reconhecer que seus gates (ex.: 20% de cobertura de base, R$50) são decisões de produto.
- **Iterações de desenho (v1→v3):** disclosure honesto de que a especificação mudou entre versões (confound para comparação entre versões); a análise final é **dentro da v3**.
- **Não-determinismo:** declarar execução com defaults de API (sem seed), uma execução por empresa; variância intra-modelo **não medida** — limitação, não número.

### Cap 4 — Implementação (repivotar o foco)
- O sujeito do capítulo deixa de ser o sistema de produção completo (orquestrador + comunicador + guard rails). Esse sistema vira, no máximo, **contexto** de onde vêm as regras.
- O sujeito passa a ser: **(i) a referência operacional** (jobs Silver/Gold que aplicam as regras deterministicamente) e **(ii) o agente avaliado** (loop ReAct, 5 ferramentas, 2 providers, protocolo de execução).
- **Incluir as duas queries determinísticas de elegibilidade (carrinho vs. aniversário) lado a lado.** Elas são *evidência* do achado central: carrinho = filtro direto em uma tabela; aniversário = cadeia de 4 junções (`Workflows → WorkflowSteps → StepTriggers → StepTriggerRules`, filtro `BIRTH_DATE`). A assimetria de precisão acompanha a assimetria de descoberta de schema. Esse é um dos pontos mais fortes do trabalho — ancorá-lo no código.

### Cap 5 — Resultados (as 30 empresas SÃO os resultados)
- **Liderar pelo qualitativo:** os modos de falha, a tese "acertam o tipo, falham na aritmética", a convergência entre modelos. O quantitativo entra como andaime, não como protagonista.
- **Tabela quantitativa:** apresentar precisão e cobertura **"dentro deste conjunto"**. Para birthday, **reportar contagens cruas** ("3 de 6 submissões foram falsos positivos") em vez de só "50%", para não convidar leitura inferencial sobre denominador pequeno.
- **Assimetria carrinho/aniversário:** amarrar à complexidade de descoberta de schema (remete ao Cap 4).
- **Cobertura 100% e precisão:** descritivos do conjunto, nunca generalizados para "agentes sempre cobrem tudo".
- **Casos representativos:** descrever os FPs com detalhe suficiente para evidenciar o mecanismo, sem expor dado proprietário (usar identificadores anonimizados e grandezas relativas, como já feito).

### Cap 6 — Considerações Finais
- **Limitações em primeiro plano:** amostra pequena e por propósito → **sem generalização de taxas**; domínio único; não-determinismo não medido; referência operacional com gates específicos de produto; especificação mudou entre iterações.
- **Trabalho futuro = exatamente o que ficou fora de escopo agora:** estimação de taxas em escala, variância intra-modelo (repetições), réplica em outros domínios, baseline humano. Apresentar isso como agenda deliberada, o que reforça que as escolhas atuais foram conscientes.

---

## 3. Claims licenciados vs. não-licenciados

| ✅ Pode afirmar | ❌ Não pode afirmar |
|---|---|
| "Observamos os seguintes modos de falha recorrentes…" | "Agentes LLM falham em X% dos casos" |
| "Neste conjunto, a cobertura foi total; os erros foram de precisão" | "Agentes sempre alcançam cobertura total" |
| "A assimetria carrinho/aniversário acompanha a complexidade de descoberta de schema" | "Aniversário é intrinsecamente mais difícil para qualquer LLM" |
| "Parte dos modos de falha é compartilhada entre modelos (indício de falha de classe)" | "Modelo A é mais preciso que o modelo B" (como afirmação geral) |
| "A referência operacional aplica fielmente as regras de produção" | "A referência operacional é a verdade fundamental" |
| "Caracterizamos os modos de falha observados" | "Enumeramos exaustivamente os modos de falha" / "preenchemos a lacuna Y" |

---

## 4. Vocabulário e enquadramento (consistência em todo o texto)

**Usar:** referência operacional · cenário operacional (CRM) · caracterização / modos de falha · amostra estratificada por propósito · contexto descritivo (para as métricas) · estudo / experimento.

**Evitar / aposentar:** verdade fundamental (ground truth) · CRM como tema · benchmark de taxa · amostra representativa · arquitetura híbrida · Condição A/B · framework D1–D4/L1–L4 · orquestrador/comunicador como sujeito · "piloto" (ver pendência §0).

---

## 5. Pendências de decisão para o Daniel (pequenas, antes de redigir)

1. **Nomenclatura "piloto" → "estudo"?** (recomendo trocar — §0).
2. **Reportar F1?** Recomendo manter só **precisão + cobertura** em texto, com contagens cruas; F1 opcional em tabela, rotulado como descritivo. (Coerente com "sem métricas inferenciais".)
3. **Incluir as duas queries SQL no Cap 4?** Recomendo **sim** — são evidência do achado central.
4. **Quanto do sistema de produção sobra no Cap 4?** Decidir o teto: o necessário para situar de onde vêm as regras, sem reintroduzir o sistema completo como sujeito.

---

## 6. Higiene: documentos que ficaram desatualizados com a decisão

Para "recomeçar com a casa arrumada", corrigir onde ainda se lê o escopo antigo:

- `handoff_continuidade.md` **§2.5** — "universo, ~1700, sem amostragem" → **amostra estratificada por propósito de 30 empresas, aprovada pela orientadora por custo**. (E §6, item sobre execução completa, idem.)
- `GUIA_organizacao.md` **§3 (memória)** — mesma correção; e "piloto de 15 empresas" → **estudo de 30 empresas (v3)**.
- **Memória do projeto Claude.ai** — já atualizada nesta sessão (escopo de 30, decisão da orientadora, pedido de tornar a justificativa explícita).
- `sintese_pesquisa.docx` — revisar para refletir o escopo final na próxima passada.

---

## 7. Ordem de escrita sugerida

1. **Cap 3** primeiro (define o trabalho; é onde mora o argumento da Seção 1).
2. **Cap 4** (referência operacional + agente + as duas queries).
3. **Cap 5** (resultados das 30; qualitativo na frente).
4. **Cap 1** (alinhar objetivos/escopo ao que o 3–5 efetivamente entrega).
5. **Reposicionar Cap 2** (puxar §2.3 para o centro, reduzir §2.5).
6. **Cap 6** (limitações e trabalho futuro como agenda deliberada).

**Princípio:** redigir, não redecidir. Se a escrita parecer exigir uma decisão nova, é sinal de falta de clareza em algo já decidido — consultar este guia e os handoffs antes de reabrir.
