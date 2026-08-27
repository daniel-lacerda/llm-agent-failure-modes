# Modos de Desvio de Agentes LLM ao Traduzir Especificações de Negócio em Procedimentos Analíticos sobre Dados Corporativos Reais

Este repositório contém a implementação, os artefatos de análise e a
monografia de um estudo empírico-qualitativo sobre onde e por que agentes LLM
desviam ao traduzir uma especificação de negócio escrita em linguagem natural
em procedimentos analíticos sobre um banco de dados de produção. Dois modelos de
ponta, de fornecedores distintos, atuaram como agentes autônomos — um loop
ReAct simples sobre os SDKs nativos dos provedores, sem frameworks de
orquestração — e processaram uma amostra estratificada de 30 empresas-clientes
de uma plataforma SaaS B2B de CRM (anonimizada aqui e na monografia como
*[Plataforma]*), totalizando 60 execuções. Em vez de comparar apenas a
resposta final do agente com a resposta correta, o caminho que cada agente
percorreu foi reconstruído passo a passo e comparado com o procedimento de
referência determinístico que opera em produção. Chama-se *desvio* cada ponto
em que os dois procedimentos diferem, o que não equivale a erro do agente: o
desvio pode vir do raciocínio do agente, da regra escrita que deixou parte do
procedimento em aberto, ou de dados que fogem do padrão pressuposto. A
contribuição é uma classificação descritiva dos desvios observados,
atribuindo cada um à sua origem. Não se propõe solução nem se estima
frequência dos desvios: os desvios são caracterizados, mostrando onde se
concentram e de onde vêm.

Trabalho de conclusão de curso — Pós-Graduação Lato Sensu em Ciência de Dados,
Universidade Federal de Minas Gerais (UFMG). Autor: Daniel Lacerda Pereira.
Orientadora: Prof.ª Michele A. Brandão.

English documentation: [README.md](README.md).

## Desenho do estudo

- **Tarefa.** Dada uma especificação de negócio documentada, identificar dois
  tipos de oportunidade de receita (*carrinho abandonado* e *aniversário*)
  para uma empresa e um mês de referência (2026-04), consultando um banco
  MySQL de produção (~233 tabelas em dois schemas) e submetendo um resultado
  estruturado.
- **Agentes.** GPT-5.4 (API OpenAI) e Claude Sonnet 4.6 (AWS Bedrock), cada um
  num loop ReAct manual com cinco ferramentas: `list_database_structure`,
  `describe_table`, `sample_rows`, `execute_sql` (somente SELECT, com gate) e
  `submit_opportunities`. Prompts idênticos para os dois modelos (transcritos
  no Apêndice A da monografia); sem frameworks de orquestração.
- **Amostra.** 30 empresas sorteadas de um universo elegível de 1.599 por
  amostragem estratificada (semente 42) em seis tipos de cenário escolhidos
  para expor comportamento de fronteira — receita limítrofe, casos claros,
  dados com outliers, configurações ambíguas de workflow e dois tipos de
  cenário de verdadeiro negativo. Artefatos da amostragem:
  `config/sampled_companies.txt` (pseudonimizado),
  `config/eligible_companies.sql`, `runner/eligible_companies.py`.
- **Referência.** O procedimento PySpark determinístico que opera em produção
  (`reference/`), aplicado ao mesmo mês, fornece as oportunidades de referência
  ("Gold") e o procedimento contra o qual o processo de cada agente é
  comparado.
- **Avaliação.** Análise de fidelidade de processo: cada um dos 60 traces foi
  codificado passo a passo contra o procedimento de referência (protocolo em
  `analysis/coding/CODING_SPEC.md`), e as divergências foram
  classificadas em modos de desvio atribuídos ao raciocínio do agente, a
  lacunas da especificação ou a dados atípicos. O bundle
  `analysis/coding/` é a análise autoritativa. As alegações são
  deliberadamente modestas: com N=30 por modelo, o estudo caracteriza modos de
  desvio; não estima sua prevalência.

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| `agent/` | Agente ReAct: loop, providers (OpenAI, Bedrock), ferramentas, prompts (o prompt de sistema espelha o Apêndice A da monografia) |
| `runner/` | Orquestração das execuções do experimento e resolução do universo elegível |
| `config/` | Configuração do experimento: schema de oportunidades, mapeamento de domínios das tabelas, empresas amostradas (pseudonimizadas) |
| `analysis/` | Métricas de fidelidade de processo (`process_metrics.py`), métricas de resultado e o bundle `coding/`: protocolo, codificações por trace, master table, log de divergências (anonimizado) |
| `reference/` | Os jobs PySpark/AWS Glue de referência de produção e a especificação de regras de negócio que eles implementam |
| `data/` | Não versionado, exceto `DATA_AVAILABILITY.md`; ver esse arquivo para o que é público e o que é privado |
| `thesis/` | A monografia defendida, versão final (PDF) |

## Reprodutibilidade

O banco de produção é proprietário e não está mais acessível, portanto o
experimento não pode ser re-executado de ponta a ponta por terceiros. O que
este repositório garante é: (a) a implementação completa e executável que
produziu os traces; (b) dependências com versões pinadas; (c) a cadeia de
análise completa, dos traces aos números reportados na monografia, executável
por quem detém os dados privados.

Ambiente (Python 3.14, [uv](https://docs.astral.sh/uv/)):

```
uv sync                      # instala as dependências pinadas do uv.lock
cp .env.example .env         # preencher credenciais
```

Etapas, na ordem do experimento:

```
uv run python -m runner.run_experiment       # roda o experimento (retomável)
uv run python -m analysis.compute_metrics    # métricas de resultado vs Gold
uv run python -m analysis.process_metrics    # métricas de fidelidade de processo
```

Sementes e congelamentos: a amostragem usou semente 42; os dados foram
congelados em 2026-05-25; identificadores de modelo e parâmetros
de decodificação estão pinados em `config/experiment_config.yaml`. Nota de
anonimização: o schema do banco da plataforma é referido como `plataforma` em
todo o código público; quem detém os traces brutos deve substituir pelo nome
real do schema onde indicado (`analysis/process_metrics.py`).

## Disponibilidade dos dados

Os dados primários são dados proprietários de produção da plataforma e contêm
informações pessoais de clientes finais; não são distribuídos. As
codificações qualitativas, o protocolo de codificação, a master table e o log
de divergências estão publicados em forma anonimizada e pseudonimizada em
`analysis/coding/`. Ver
[`data/DATA_AVAILABILITY.md`](data/DATA_AVAILABILITY.md) para a declaração
completa, o esquema de anonimização e as condições de acesso.

## Monografia

A versão final e defendida da monografia está disponível em PDF em
[`thesis/monografia-modos-de-desvio-de-agentes-llm.pdf`](thesis/monografia-modos-de-desvio-de-agentes-llm.pdf).

> **Modos de Desvio de Agentes LLM ao Traduzir Especificações de Negócio em
> Procedimentos Analíticos sobre Dados Corporativos Reais: Uma caracterização
> empírica** — Daniel Lacerda Pereira. Monografia apresentada ao Departamento
> de Estatística, do Instituto de Ciências Exatas da Universidade Federal de
> Minas Gerais, como requisito parcial à obtenção do título de Especialista em
> Ciência de Dados. Orientadora: Prof.ª Michele Amaral Brandão. Belo
> Horizonte, 2026.

## Citação

```bibtex
@mastersthesis{lacerda2026deviationmodes,
  author = {Lacerda Pereira, Daniel},
  title  = {Modos de Desvio de Agentes LLM ao Traduzir Especifica{\c{c}}{\~o}es
            de Neg{\'o}cio em Procedimentos Anal{\'i}ticos sobre Dados
            Corporativos Reais: Uma caracteriza{\c{c}}{\~a}o emp{\'i}rica},
  school = {Universidade Federal de Minas Gerais},
  year   = {2026},
  type   = {Monografia de Especializa{\c{c}}{\~a}o (P{\'o}s-Gradua{\c{c}}{\~a}o
            Lato Sensu em Ci{\^e}ncia de Dados)},
  address= {Belo Horizonte, Brazil}
}
```

Metadados legíveis por máquina: [`CITATION.cff`](CITATION.cff).

## Licença

[MIT](LICENSE), cobrindo o código e o texto deste repositório. Os dados de
produção não são distribuídos e não são cobertos por esta licença.
