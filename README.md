# Deviation Modes of LLM Agents Translating Business Specifications into Analytical Procedures over Real Corporate Data

This repository contains the implementation, analysis artifacts and thesis
of an empirical, qualitative study of where and why LLM agents deviate when
they translate a business specification written in natural language into
analytical procedures over a production database. Two frontier models, from distinct
providers, acted as autonomous agents — a plain ReAct loop over the providers'
native SDKs, without orchestration frameworks — and processed a stratified
sample of 30 client companies of a B2B SaaS CRM platform (anonymized here and
in the thesis as *[Plataforma]*), totaling 60 executions. Instead of comparing
only the agent's final answer with the correct one, the path each agent
followed was reconstructed step by step and compared with the deterministic
reference procedure that operates in production. A *deviation* is each point
at which the two procedures differ, which is not equivalent to an agent error:
a deviation may come from the agent's reasoning, from the written rule that
left part of the procedure open, or from data that depart from the expected
pattern. The contribution is a descriptive classification of the observed
deviations, attributing each to its source. No solution is proposed and no
deviation frequency is estimated: the deviations are characterized, showing
where they concentrate and where they come from.

*Trabalho de conclusão de curso* — Pós-Graduação Lato Sensu em Ciência de
Dados, Universidade Federal de Minas Gerais (UFMG). Author: Daniel Lacerda
Pereira. Advisor: Prof.ª Michele A. Brandão.

Documentação em português: [README.pt-BR.md](README.pt-BR.md).

## Study design

- **Task.** Given a documented business specification, identify two kinds of
  revenue opportunity (*abandoned cart* and *birthday*) for one company and
  one reference month (2026-04), querying a production MySQL database
  (~233 tables in two schemas) and submitting a structured result.
- **Agents.** GPT-5.4 (OpenAI API) and Claude Sonnet 4.6 (AWS Bedrock), each
  in a manual ReAct loop with five tools: `list_database_structure`,
  `describe_table`, `sample_rows`, `execute_sql` (SELECT-only, gated) and
  `submit_opportunities`. Same prompts for both models (transcribed in
  Appendix A of the thesis); no orchestration frameworks.
- **Sample.** 30 companies drawn from an eligible universe of 1,599 by
  stratified sampling (seed 42) across six scenario types chosen to expose
  boundary behavior — borderline revenue, clear cases, outlier data, ambiguous
  workflow configurations, and two kinds of true-negative scenario. Sampling
  artifacts: `config/sampled_companies.txt` (pseudonymized),
  `config/eligible_companies.sql`, `runner/eligible_companies.py`.
- **Reference.** The deterministic PySpark procedure that operates in
  production (`reference/`), applied to the same month, provides the
  ground-truth opportunities ("Gold") and the reference procedure against
  which each agent's process is compared.
- **Evaluation.** Process-fidelity analysis: each of the 60 traces was coded
  step by step against the reference procedure (protocol in
  `analysis/coding/CODING_SPEC.md`), and divergences were classified
  into deviation modes attributed to agent reasoning, specification gaps, or
  atypical data. The `analysis/coding/` bundle is the authoritative
  analysis. Claims are deliberately modest: with N=30 per model the study
  characterizes deviation modes; it does not estimate their prevalence.

## Repository structure

| Path | Contents |
|---|---|
| `agent/` | ReAct agent: loop, providers (OpenAI, Bedrock), tools, prompts (the system prompt mirrors Appendix A of the thesis) |
| `runner/` | Execution orchestration: experiment runs, eligible-company resolution |
| `config/` | Experiment configuration: opportunity schema, domain mapping of tables, sampled companies (pseudonymized) |
| `analysis/` | Process-fidelity metrics (`process_metrics.py`), outcome metrics, and the `coding/` bundle: protocol, per-trace codings, master table, divergence log (anonymized) |
| `reference/` | The production PySpark/AWS Glue reference jobs and the business rules specification they implement |
| `data/` | Not versioned except `DATA_AVAILABILITY.md`; see that file for what is public and what is private |
| `thesis/` | The defended thesis, final version (PDF) |

## Reproducibility

The production database is proprietary and no longer accessible, so the
experiment cannot be re-executed end to end by third parties. What this
repository guarantees is: (a) the complete, runnable implementation that
produced the traces; (b) pinned dependencies; (c) the full analysis chain from
traces to the numbers reported in the thesis, runnable by holders of the
private data.

Environment (Python 3.14, [uv](https://docs.astral.sh/uv/)):

```
uv sync                      # installs pinned dependencies from uv.lock
cp .env.example .env         # fill in credentials (see below)
```

Stages, in experiment order:

```
uv run python -m runner.run_experiment       # run the experiment (resumable)
uv run python -m analysis.compute_metrics    # outcome metrics vs Gold
uv run python -m analysis.process_metrics    # process-fidelity metrics
```

Seeds and freezes: sampling used seed 42; the dataset was frozen on
2026-05-25; model identifiers and decoding settings are pinned in
`config/experiment_config.yaml`. Anonymization note: the platform's database
schema is referred to as `plataforma` throughout the public code; holders of
the raw traces must substitute the real schema name where indicated
(`analysis/process_metrics.py`).

## Data availability

The primary data are proprietary production data of the platform and contain
end-customer personal information; they are not distributed. The qualitative
codings, coding protocol, master table and divergence log are published in
anonymized, pseudonymized form under `analysis/coding/`. See
[`data/DATA_AVAILABILITY.md`](data/DATA_AVAILABILITY.md) for the complete
statement, the anonymization scheme, and access conditions.

## Thesis

The final, defended version of the thesis is available as a PDF under
[`thesis/monografia-modos-de-desvio-de-agentes-llm.pdf`](thesis/monografia-modos-de-desvio-de-agentes-llm.pdf).

> **Modos de Desvio de Agentes LLM ao Traduzir Especificações de Negócio em
> Procedimentos Analíticos sobre Dados Corporativos Reais: Uma caracterização
> empírica** — Daniel Lacerda Pereira. Monografia de Especialização,
> Pós-Graduação *Lato Sensu* em Ciência de Dados, Departamentos de Ciência da
> Computação e Estatística, Instituto de Ciências Exatas, Universidade Federal
> de Minas Gerais. Advisor: Prof.ª Michele Amaral Brandão. Belo Horizonte,
> 2026.

## Citation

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

Machine-readable metadata: [`CITATION.cff`](CITATION.cff).

## License

[MIT](LICENSE), covering the code and text in this repository. The production
data are not distributed and are not covered by this license.
