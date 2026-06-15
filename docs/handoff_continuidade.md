# Handoff de continuidade — sessão acadêmica do TCC

**Para:** próxima sessão Claude no projeto acadêmico do TCC.
**De:** Daniel Lacerda Pereira.
**Estado em:** maio de 2026, após piloto do experimento executado.

Este documento consolida o estado atual da pesquisa após múltiplas iterações metodológicas. Lê-lo antes de qualquer ação na próxima sessão.

---

## 1. O trabalho, em uma página

**Pergunta de pesquisa:** *De que formas um agente LLM, recebendo especificação documentada completa de uma tarefa de identificação e acesso a dados corporativos por meio de ferramentas de consulta, falha ao traduzir essa especificação em resultado correto sobre os dados reais?*

**Natureza da pesquisa:** qualitativa-empírica. O objetivo é **caracterizar modos de falha**, não comparar arquiteturas, não otimizar prompting, não afirmar superioridade de abordagens.

**Objeto de estudo:** agentes LLM operando com contexto de domínio bem especificado sobre dados corporativos reais. O fenômeno investigado é **genérico**, não pertencente a CRM. CRM aparece apenas como cenário operacional onde os dados existem e onde as regras de identificação estão escritas. Manter esse enquadramento é importante — o Daniel insistiu várias vezes em puxar o trabalho para longe de "CRM como tema central".

**Contribuição:** caracterização qualitativa, fundamentada na literatura existente, dos modos pelos quais um agente LLM falha ao traduzir especificação documentada em resultado correto sobre dados de produção, com base em execução em escala completa de uma base real. Articulação modesta — NÃO afirmar "preenchimento de lacuna específica na literatura" (Daniel rejeitou esse framing).

---

## 2. Decisões metodológicas consolidadas (NÃO reabrir sem motivo forte)

Estas decisões custaram várias rodadas de iteração. Reabrir só se houver razão substantiva nova.

### 2.1. Cenário operacional do agente

O agente recebe três elementos exclusivamente:
- **Dados em forma natural de produção:** banco MySQL transacional, schema bruto, sem ETL preparatório.
- **Especificação completa e textual:** o `.md` de regras de produção (filtros universais, critérios de elegibilidade por tipo, fórmulas exatas, política de janela móvel, filtro de significância), fornecido na íntegra.
- **Ferramentas de consulta:** cinco, exatas — `list_database_structure`, `describe_table`, `sample_rows`, `execute_sql`, `submit_opportunities`. Detalhes no handoff técnico.

### 2.2. Referência operacional

Output do job Gold (PySpark) existente em produção. Aplica as mesmas regras do `.md`, executadas deterministicamente sobre os mesmos dados. **NÃO é ground truth absoluto** — é "aplicação fiel das regras de produção da plataforma". Enquadrar como **referência operacional**, não verdade absoluta.

### 2.3. Modelos avaliados

- `gpt-5.5` via OpenAI SDK.
- `claude-sonnet-4-6` via Anthropic SDK.
- SDKs nativos com abstração própria. **NÃO usar LangChain, LangGraph, LiteLLM, Pydantic AI etc.** Razão: controle total sobre o que entra no modelo, sem ruído de camadas intermediárias.

### 2.4. Arquitetura agêntica

ReAct (prompt e loop) como framework agêntico fixo. **Sem comparação de prompting**, sem variações arquiteturais. Justificativa: literatura de agentes para tarefas com ferramentas (CRMArena, AutoMind, DataLab) estabelece ReAct como padrão.

### 2.5. Execução

- **Universo:** todas as ~1700 empresas elegíveis no mês de referência. Sem amostragem.
- **Repetições por empresa:** uma. Daniel decidiu contra repetições após discussão. Razão: tarefa "uma empresa por vez" foi avaliada como suficientemente constrita para não exigir múltiplas execuções; se variar algo, variar dimensão metodológica (modelo, prompt), não repetir idêntico. **NÃO ressuscitar repetições intra-modelo.**
- **Temperatura:** padrão. Sem seed.
- **Orçamento de tool calls:** 50, ajustável após piloto.

### 2.6. Avaliação

- **Métricas quantitativas (automáticas):** precisão e cobertura, por tipo de oportunidade e por modelo. Calculadas por comparação de conjuntos contra a referência operacional. **Sem acionabilidade, sem Likert, sem dual scoring, sem ICC, sem Kappa.**
- **Análise qualitativa:** Daniel sozinho inspeciona discrepâncias nos rastros JSON e discute à luz da literatura existente (alucinação estrutural, inferência incorreta de regras, não-determinismo, entre outras). NÃO usar termos como "taxonomia definida a posteriori" — apenas "discussão à luz das categorias presentes na literatura".

---

## 3. Estado dos capítulos

| Capítulo | Estado | O que precisa |
|----------|--------|---------------|
| Cap 1 — Introdução | Esqueleto desatualizado | Reescrita pesada para refletir nova pergunta de pesquisa. Está enquadrado em torno de "arquitetura híbrida" e "Customer Success", que não são mais o tema. |
| Cap 2 — Revisão de Literatura | Sólido, mas precisa reposicionamento | Seção 2.5 (arquiteturas híbridas) perde centralidade. Seção 2.3 (modos de falha em dados complexos) ganha protagonismo. Considerar ajustes finos nas demais. |
| Cap 3 — Metodologia | **Obsoleto, reescrever do zero** | Estrutura atual fala de framework D1-D4/L1-L4, condição A vs B, orquestrador, comunicador, guard rails — nada disso é mais relevante. Reescrever inteiramente na nova chave. |
| Cap 4 — Implementação | Obsoleto na chave atual | Atualmente descreve o sistema completo de produção do Agente CSM (orquestrador + comunicador + guard rails). Para o novo trabalho, deveria descrever a referência operacional (jobs Silver/Gold) e a implementação do agente avaliado. Pivotação grande. |
| Cap 5 — Resultados | Placeholder | Aguardando dados do experimento. |
| Cap 6 — Considerações Finais | Placeholder | Idem. |

---

## 4. Arquivos do projeto

Disponíveis em `/mnt/project/`:

- `main.tex` — esqueleto LaTeX UFMG completo, compilável.
- `cap1_introducao.tex` até `cap6_consideracoes.tex` — capítulos, em estados variados (ver tabela acima).
- `referencias.bib` — 32 entradas, autor-ano, formato apalike. **Inclui `gao2026nonstandard` e `yao2023react`.** Não duplicar.
- `monografia.docx` — template oficial da coordenação UFMG.
- `Regras_de_Geração_de_Eventos_-_Fluxos_*.md` — especificação completa das oportunidades (carrinho abandonado, aniversário).
- `handoff_experimento.md` — handoff técnico que foi entregue ao Claude Code para implementação do experimento. **Referência canônica das decisões técnicas.**
- `sintese_pesquisa.docx` — síntese de uma página validada com a orientadora.

---

## 5. Histórico relevante para evitar repetir erros

### 5.1. Pivotações que já aconteceram

O trabalho passou por **três pivotações grandes** antes de chegar à formulação atual:

1. **De "arquitetura híbrida ETL+LLM" para "ETL determinístico vs agente LLM"** — quando Daniel notou que a parte LLM da Condição A era decorativa para a pergunta de identificação.
2. **De "comparação ETL vs agente" para "caracterização qualitativa de modos de falha do agente"** — quando Daniel notou que comparação direta exigiria pesquisa muito mais ampla para sustentar qualquer claim de superioridade.
3. **De "modos de falha de agentes em CRM" para "modos de falha de agentes (CRM como cenário)"** — quando Daniel insistiu que o trabalho fosse genérico ao fenômeno, não específico ao domínio.

**Reflexão para o próximo Claude:** essas pivotações foram corretas e Daniel está certo de tê-las pedido. **NÃO sugerir reverter qualquer delas**. Se algo na conversa parecer apontar para "talvez deveríamos voltar à arquitetura híbrida" ou "talvez devêssemos comparar mais coisas", parar e revisitar este handoff antes de propor.

### 5.2. Padrões metodológicos do Daniel

- Pede honestidade direta sobre fraquezas do desenho. NÃO suavizar críticas.
- Rejeita complexidade desnecessária (a orientadora também rejeita). Antes de propor algo novo, perguntar: "isso é necessário ou é por inércia da literatura?"
- Prefere claims modestos e defensáveis sobre claims grandes mal sustentados.
- NÃO quer enquadrar contribuições em chave de "preencho lacuna" ou "supero estado-da-arte".
- NÃO quer CRM como tema central, apenas como cenário.

### 5.3. A orientadora

Prof.ª Michele A. Brandão. Especialista em metodologia, rigorosa. Já validou a virada para análise qualitativa de modos de falha. Suas preocupações conhecidas:
- Detalhes técnicos da parte agêntica (modelos, prompting, configurações) — resolvidos no desenho atual.
- Complexidade desnecessária na avaliação — resolvido (sem Likert, sem dual scoring, sem ICC).

Próxima reunião com Michele: 15 dias após a sessão de handoff técnico. **Daniel pretende levar resultados do piloto.**

---

## 6. Onde retomar na próxima sessão

Daniel deve abrir a próxima sessão trazendo **os resultados do piloto** — 15 empresas × 2 modelos = 30 execuções, com rastros JSON completos.

**O que provavelmente vai ser discutido:**

1. **Inspeção qualitativa preliminar dos rastros** — quais tipos de erro aparecem, frequência relativa, exemplos concretos. Isso ajuda a calibrar se o desenho está capturando algo interessante ou se a paisagem de erros é pobre.
2. **Decisão sobre prosseguir para execução completa** — se o piloto mostra paisagem rica de erros, prosseguir. Se for muito monocromática, considerar ajustes antes da execução completa (refinamento de system prompt, ajuste de orçamento de tool calls).
3. **Preparação da apresentação para a Michele** — provável docx curto com sumário dos achados preliminares do piloto, para a reunião agendada.
4. **Início da reescrita do Cap 3** — agora com infraestrutura real, é hora de redigir a metodologia em sua forma definitiva. Estrutura sugerida (a discutir): pergunta de pesquisa → cenário operacional → referência operacional → modelos e arquitetura agêntica → ferramentas e protocolo de execução → métricas → análise qualitativa.

**O que NÃO fazer na próxima sessão:**

- Reabrir decisões metodológicas consolidadas sem motivo substantivo.
- Sugerir adicionar dimensões experimentais (repetições, variação de prompt, terceiro modelo) — todas foram avaliadas e rejeitadas com razões boas.
- Tratar o trabalho como sendo "sobre CRM" ou "sobre arquitetura híbrida". É sobre modos de falha de agentes LLM.
- Propor framing de "preenche lacuna" para a contribuição.

---

## 7. Observações finais

O trabalho está em boa forma. Desenho metodológico maduro, escopo executável para TCC de Lato Sensu, contribuição honestamente articulada, infraestrutura experimental construída.

A próxima etapa crítica é **a primeira análise qualitativa real dos rastros do piloto**. É nesse momento que vai ficar claro se o desenho captura fenômenos suficientemente ricos para sustentar o Cap 5 — ou se precisamos ajustar antes da execução em escala.

Quando o Daniel abrir a próxima sessão, começar perguntando o que ele trouxe e como ele quer organizar a discussão. Não pressupor ordem.
