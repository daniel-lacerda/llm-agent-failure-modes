# Data availability

This study ran two LLM agents against the production MySQL database of a
Brazilian B2B SaaS CRM platform (anonymized throughout this repository and the
thesis as **[Plataforma]**). The primary data are therefore proprietary
production data, and most of them contain information about the platform's
client companies and their end customers. They are **not distributed** in this
repository. This document states exactly what is public, what is private, and
why.

## What is public (in this repository)

| Artifact | Location | Treatment applied |
|---|---|---|
| Agent implementation, tools, prompts | `agent/` | Platform name replaced by `[Plataforma]`; database schema renamed to `plataforma` |
| Experiment configuration | `config/` | Company UUIDs replaced by pseudonyms `C01`–`C30`; schema renamed |
| Reference PySpark jobs (AWS Glue) | `reference/` | Bucket names, AWS account ID and IAM role replaced by placeholders |
| Business rules specification | `reference/regras_geracao_eventos.md` | Published as used (contains no identifying data) |
| Qualitative codings, 60 executions | `analysis/coding/codings/` | Pseudonymized (`C01`–`C30`); real store names replaced by `[empresa C##]`; platform name and schema anonymized |
| Coding protocol, master table, divergence log, narrative reports | `analysis/coding/` | Same treatment |
| Process-fidelity metrics scripts | `analysis/` | Schema name anonymized (see note in `process_metrics.py`) |

The pseudonymization is consistent across all public artifacts: the same
company is always `C##`. Internal database row identifiers quoted inside coding
evidence (e.g. workflow-template UUIDs) were retained: they identify rows of a
private database, not companies or persons, and are meaningless without access
to that database.

## What is private (and why)

| Artifact | Reason |
|---|---|
| 60 raw execution traces (JSON, ~10 MB) | Contain verbatim SQL results from the production database, including end-customer personal data (names, e-mail addresses) and per-company revenue figures |
| Gold reference table (Parquet) | Production data: per-company revenue opportunities |
| Per-trace digests | Quote raw trace content extensively, including personal data |
| Execution logs | Same as traces |
| Company pseudonym mapping | De-anonymization key |
| Database credentials (`.env`) | Secrets |

The production database itself is no longer accessible, which makes the frozen
traces the primary record of the experiment. They are archived redundantly
offline by the author.

## Integrity

The private archive is kept with per-file checksums frozen together with the
dataset (2026-05-25), allowing any holder of the data to verify that the
traces and the Gold reference are intact.

## Access requests

Access to the private artifacts may be granted for scholarly verification
(e.g. examination committee), subject to written authorization from the
platform and to the removal or protection of end-customer personal data.
Contact: Daniel Lacerda Pereira, daniellacerda2001@gmail.com.
