# Documento de Remediação — Alinhamento dos Capítulos ao Trabalho Atual

**Propósito:** mapear, capítulo a capítulo e seção a seção, as alterações de texto necessárias para alinhar os arquivos LaTeX (hoje desatualizados no Overleaf) ao trabalho como ele existe após todas as pivotações metodológicas.

**Como usar:** este documento é o roteiro da reescrita dos Capítulos 1, 2 e 3. Na sessão de escrita, atacar capítulo por capítulo seguindo as instruções abaixo. Itens marcados com 🔴 são reescrita pesada; 🟡 são ajuste moderado; 🟢 são mantém com retoque mínimo.

---

## Contexto: o que mudou desde a versão atual dos arquivos

Os arquivos `.tex` no Overleaf refletem uma versão **três pivotações atrás** do trabalho. Eles descrevem:

- Uma "arquitetura híbrida" ETL + LLM como contribuição central — **ABANDONADO**.
- Uma comparação experimental "Condição A (híbrida) vs Condição B (agente LLM)" — **ABANDONADO**.
- Um framework de critérios D1–D4 / L1–L4 como contribuição metodológica testada — **REBAIXADO** (não é mais contribuição testada; no máximo, contexto).
- CRM / Customer Success como tema central — **ABANDONADO** (CRM é só cenário operacional).
- Métricas de acionabilidade, avaliação por especialistas, Likert, Kappa, ICC — **ABANDONADO**.

O trabalho **atual** é:

> Caracterização qualitativa-empírica dos **modos de falha de agentes LLM** na tradução de especificações documentadas em resultados corretos sobre dados corporativos reais. CRM é cenário, não tema. Sem comparação de arquiteturas. Sem otimização de prompting. Contribuição descritiva e modesta.

**Título novo do trabalho:**
> Modos de Falha de Agentes LLM na Tradução de Especificações Documentadas em Dados Corporativos Reais: Uma Caracterização Empírica

---

## main.tex

🟡 **Título (capa e folha de rosto).** Substituir o título antigo ("Arquitetura Híbrida para Agentes Analíticos em CRM...") pelo título novo acima, nos dois lugares (capa e folha de rosto).

🔴 **Resumo.** Reescrever por completo. O resumo atual fala de arquitetura híbrida, separação determinística/LLM, validação em 50 empresas, avaliação por especialistas de CS. Nada disso vale mais. Novo resumo deve cobrir: problema (agentes LLM falham ao traduzir especificações documentadas em dados reais), abordagem (caracterização qualitativa-empírica de modos de falha, dois modelos, ReAct, base completa de ~1700 empresas), e tipo de contribuição (descritiva). Palavras-chave novas: agentes LLM; modos de falha; dados corporativos; identificação de oportunidades; avaliação empírica.

🔴 **Abstract.** Idem, tradução do novo resumo.

🟢 **Preâmbulo, estrutura de capítulos, macros.** Mantém. A infraestrutura LaTeX (margens, fontes, `\fonte`, babel, natbib) está correta e compila. Não mexer.

🟡 **Número de capítulos.** Decidir se mantém 6 capítulos. Com o trabalho atual, a estrutura provável é: 1 Introdução, 2 Revisão de Literatura, 3 Metodologia, 4 Implementação (referência operacional + agente), 5 Resultados, 6 Considerações. Confirmar com a orientadora se 6 está OK ou se comprime.

---

## Capítulo 1 — Introdução

Estado atual: esqueleto avançado, mas enquadrado na chave antiga (arquitetura híbrida, Customer Success no centro).

🟡 **1.1 Contextualização.** O primeiro parágrafo abre com "automação de Customer Success em plataformas de CRM". Reorientar: abrir pelo fenômeno geral — agentes LLM aplicados a tarefas analíticas sobre dados corporativos, e a observação de que sua performance degrada em ambientes reais. O segundo parágrafo (sobre degradação em benchmarks corporativos: 86% genérico vs <65% corporativo vs ~10% Spider 2.0) é bom e pode ser mantido quase como está — ele já sustenta o trabalho atual. CRM entra só como exemplo de ambiente operacional, não como tema.

🔴 **1.2 Problema.** Reescrever. O texto atual (em itálico, placeholder) afirma que a tese é sobre "separação determinística vs LLM" e "framework de decisão". Novo problema: agentes LLM, mesmo com especificação documentada completa de uma tarefa e acesso a ferramentas de consulta, falham ao traduzir essa especificação em resultado correto sobre dados reais — e os modos dessa falha são pouco caracterizados na literatura, que avalia majoritariamente sobre dados sintéticos ou tarefas benchmark.

🔴 **1.3 Motivação.** Reescrever. A motivação atual fala da experiência construindo "o Agente CSM" e de "onde traçar a fronteira ETL/LLM". Nova motivação: a relevância prática de entender como agentes falham em tarefas operacionais reais (antes de confiar neles em produção), e a relevância acadêmica de caracterizar empiricamente esses modos de falha sobre dados de produção, com especificação fiel — algo que benchmarks sintéticos não capturam. Pode manter a âncora de que o autor tem acesso privilegiado a um ambiente de produção real (a plataforma), o que viabiliza o estudo.

🔴 **1.4 Objetivos.** Reescrever objetivo geral e específicos.
- Objetivo geral novo: caracterizar empiricamente os modos de falha de agentes LLM na tradução de especificações documentadas em resultados corretos sobre dados corporativos reais.
- Específicos novos (sugestão): (i) implementar um agente LLM que recebe especificação documentada e ferramentas de consulta a dados de produção; (ii) executar o agente sobre a base completa, com dois modelos de estado da arte; (iii) calcular precisão e cobertura do agente contra a referência operacional; (iv) caracterizar qualitativamente os modos de falha observados, discutindo-os à luz da literatura.

🔴 **1.5 Contribuições.** Reescrever. As três contribuições antigas (framework D1-D4, avaliação comparativa, documentação de produção) não valem. Nova contribuição, em chave modesta: caracterização qualitativa de modos de falha, fundamentada na literatura, com base em execução em escala completa de uma base real. **NÃO usar framing de "preenche lacuna".**

🟡 **1.6 Estrutura do Documento.** Atualizar as descrições dos capítulos para refletir os novos conteúdos. Mecânico, depois que os demais capítulos estiverem definidos.

---

## Capítulo 2 — Revisão de Literatura

Estado atual: o capítulo mais sólido dos três. Bem escrito, bem referenciado. Precisa de **reposicionamento**, não de demolição. O problema é de ênfase: ele foi construído para culminar na justificativa da arquitetura híbrida (Seção 2.5), e esse telos mudou.

🟢 **2.1 Estado da Arte em Agentes LLM para Análise de Dados.** Mantém quase intacto. É pano de fundo geral, continua válido. Talvez um retoque no parágrafo de fechamento para não apontar para "arquitetura híbrida".

🟢 **2.2 Benchmarks e Suas Limitações.** Mantém. Esta seção agora é MAIS central do que era — ela estabelece que os benchmarks existentes são sintéticos / de schema simplificado, o que justifica diretamente o trabalho atual (avaliar sobre dados reais). Pode até ganhar uma ou duas frases reforçando esse ponto. A tabela comparativa de benchmarks é boa; só revisar a linha "Este trabalho" para descrever o trabalho atual corretamente (não "ground truth por especialista de domínio" — agora é "referência operacional determinística").

🟡 **2.3 Falhas de Agentes em Dados Corporativos Complexos.** Esta vira o **núcleo conceitual** do trabalho. Hoje ela está boa mas serve a outro propósito. Ajustes: (a) reforçar que é a seção que fundamenta a investigação central; (b) as três subseções (alucinação estrutural, alucinação de raciocínio analítico, falhas de confiabilidade/não-determinismo) são exatamente as categorias que vão informar a discussão qualitativa dos resultados — deixar isso mais explícito ao fim da seção, dizendo que essas categorias da literatura serão a lente para discutir os modos de falha observados. O parágrafo de Gao & Xiao (2026) já está aqui e continua perfeito. **Não remover.**

🟡 **2.4 Mecanismos de Grounding Semântico e Seus Limites.** Mantém com retoque. A seção continua útil — ela explica por que fornecer especificação/contexto ao agente não garante acerto (o que é exatamente a premissa do trabalho: damos contexto completo e ainda assim ele falha). Reorientar o fechamento da seção para essa conclusão, em vez de apontar para "codificação determinística como solução". A tabela de mecanismos de grounding é boa, mantém.

🔴 **2.5 Arquiteturas Híbridas.** Esta é a seção problemática. Foi escrita como clímax do argumento "por isso propomos arquitetura híbrida". Esse argumento morreu. Duas opções:

- **Opção A (recomendada): cortar a seção quase inteira.** A literatura de arquiteturas híbridas não é mais central. No máximo, sobra um parágrafo curto, deslocado para dentro da Seção 2.4 ou 2.3, mencionando que uma resposta comum na literatura para as falhas de agentes é a separação determinística — mas que o foco deste trabalho não é propor solução, e sim caracterizar as falhas. Isso fecha o capítulo na chave certa.
- **Opção B: reduzir a um parágrafo de "trabalhos relacionados sobre mitigação".** Mantém uma menção curta às arquiteturas híbridas como uma das abordagens de mitigação conhecidas, sem desenvolvê-la, deixando claro que mitigação está fora do escopo.

Decidir A ou B com a orientadora. Inclinação: A.

🟡 **Encadeamento final do Capítulo 2.** Hoje o capítulo termina apontando para "o framework do Cap 3". Precisa terminar apontando para "a investigação empírica dos modos de falha do Cap 3". Reescrever o parágrafo de transição.

---

## Capítulo 3 — Metodologia

Estado atual: 🔴 **OBSOLETO. Reescrever inteiramente.** O Cap 3 atual é o mais desalinhado de todos. Descreve framework D1-D4/L1-L4, estruturação de contexto entre camadas, Condição A vs Condição B, métricas de acionabilidade, protocolo de avaliação por especialistas, Kappa, ICC. Quase nada se aproveita.

Estrutura nova proposta (a validar na sessão de escrita):

**3.1 Questão de Pesquisa e Abordagem.** Apresentar a pergunta de pesquisa (modos de falha na tradução de especificação documentada). Justificar a escolha por abordagem qualitativa-empírica em vez de comparativa: não se busca afirmar superioridade de abordagens, mas caracterizar um fenômeno. Conectar com a lacuna de avaliação sobre dados reais identificada no Cap 2.

**3.2 Cenário Operacional.** Descrever o cenário em que o agente opera: dados em forma natural de produção (sem ETL preparatório), especificação documentada completa fornecida na íntegra, ferramentas de consulta. Enfatizar que o agente recebe contexto de domínio completo — o que torna as falhas observadas significativas (não são por falta de informação).

**3.3 Referência Operacional.** Descrever o conjunto de oportunidades produzido pelas regras determinísticas de produção (jobs Silver/Gold) como referência. **Enquadrar explicitamente como "referência operacional", não ground truth absoluto** — é a aplicação fiel das regras de produção, desenvolvidas e validadas em operação. A divergência agente vs referência é o material empírico.

**3.4 O Agente Avaliado.** Especificar: arquitetura ReAct (prompt + loop), justificada pela literatura como padrão para agentes com ferramentas; os dois modelos (gpt-5.5, claude-sonnet-4-6); SDKs nativos sem framework; as cinco ferramentas (`list_database_structure`, `describe_table`, `sample_rows`, `execute_sql`, `submit_opportunities`) com descrição funcional; o orçamento de tool calls; o protocolo de execução (uma execução por empresa, temperatura padrão, sem seed). Justificar a escolha de uma execução única (tarefa constrita por empresa; variação metodológica relevante já vem da comparação entre dois modelos).

**3.5 Corpus.** Todas as ~1700 empresas elegíveis no mês de referência, segundo os filtros universais da especificação. Sem amostragem. Descrever os critérios de elegibilidade (cadastro ≥ 7 dias, não-deletada, não-teste).

**3.6 Métricas Quantitativas.** Precisão e cobertura, por tipo de oportunidade e por modelo, calculadas automaticamente por comparação de conjuntos contra a referência operacional. Definir formalmente VP/FP/FN no contexto. Critério de correspondência: igualdade de (company_id, opportunity_type, reference_month). **Sem acionabilidade, sem Likert, sem Kappa, sem ICC.**

**3.7 Análise Qualitativa dos Modos de Falha.** O coração do trabalho. Cada discrepância (falso positivo, falso negativo) é inspecionada à luz do rastro completo da execução (consultas SQL, dados recuperados, raciocínio, output) e discutida à luz das categorias presentes na literatura (Cap 2.3: alucinação estrutural, inferência incorreta de regras, não-determinismo, entre outras pertinentes). Análise conduzida pelo pesquisador. **NÃO descrever como "taxonomia definida a posteriori"** — descrever como "discussão fundamentada nas categorias da literatura".

**3.8 Limitações do Desenho.** Honesto: especificidade de uma única plataforma; referência operacional não é verdade absoluta; uma execução por empresa não captura variância intra-modelo (decisão consciente); dois modelos não esgotam o espaço de modelos. Documentar como delimitação de escopo.

---

## Resumo das prioridades da sessão de escrita

| Ordem | Tarefa | Esforço |
|-------|--------|---------|
| 1 | Cap 3 inteiro (é o mais obsoleto e define o resto) | 🔴 Alto |
| 2 | Cap 1 (Problema, Motivação, Objetivos, Contribuições) | 🔴 Alto |
| 3 | Cap 2 reposicionamento (Seção 2.5 + transições + ênfases) | 🟡 Médio |
| 4 | main.tex (título, resumo, abstract) | 🟡 Médio |
| 5 | Cap 1.6 Estrutura + encadeamentos finais | 🟢 Baixo |

**Sugestão de sequência:** começar pelo Cap 3, porque ele define concretamente o que o trabalho É. Com o Cap 3 fechado, o Cap 1 (que aponta para o 3) e o Cap 2 (que culmina no 3) se escrevem com clareza. main.tex por último, quando o conteúdo todo estiver estável.

---

## Notas importantes para a sessão de escrita

- **Não reabrir decisões metodológicas.** Estão consolidadas no `handoff_continuidade.md`. A sessão de escrita é para REDIGIR, não REDECIDIR.
- **Manter CRM como cenário, nunca como tema.** Em toda redação, o fenômeno é sobre agentes LLM; a plataforma é onde o estudo acontece.
- **Claims modestos.** Caracterização, não generalização. Descrição, não otimização. Sem "preenche lacuna", sem "supera estado da arte".
- **Aproveitar o que o Cap 2 já tem de bom.** Ele é o capítulo mais maduro; a maior parte do trabalho ali é reposicionar ênfases, não reescrever.
