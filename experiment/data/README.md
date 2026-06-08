# `data/` — dados primários (não versionados)

Esta pasta contém os artefatos **insubstituíveis** do experimento. Eles **não estão
no Git** (ver `.gitignore` na raiz) porque são dados reais de produção da Zoppy e o
repositório é público. O banco de origem **não está mais acessível**, então estes
arquivos só existem como cópias locais — **faça backup redundante** (ver
`../HANDOFF_TCC.md`, seções 1 e 2).

Estrutura esperada quando os dados estão presentes:

| Subpasta | Conteúdo |
|---|---|
| `traces/` | 60 traces JSON (30 gpt-5.4 + 30 claude via Bedrock) — dados primários. |
| `gold/`   | `revenue_engine_events_2026-04.parquet` — a referência (416 oportunidades). |
| `results/`| Relatórios de métricas (`metrics_report.md`, análises) + CSVs. |
| `logs/`   | Logs de execução. |

Para confirmar que os dados chegaram íntegros num computador novo (sem dependências):

```bash
cd .. && python3 verify_integrity.py
```
