# Contagens consolidadas (FINAL — pós todos os veredictos)

Divergências: 282 | reject dropadas: 11 | revise reatribuídas (AGENTE→LACUNA/TIMING): 11 | mantidas: 271

## Modos de desvio do AGENTE (consolidados)

| classe | total | claude | gpt | nº traces |
|---|--:|--:|--:|--:|
| CONFLACAO_REAL_TEMPLATE | 60 | 32 | 28 | 43 |
| ATALHO_DE_TIPO_POR_NOME | 45 | 27 | 18 | 44 |
| AUSENCIA_DE_FUNDAMENTACAO | 31 | 23 | 8 | 28 |
| RACIONALIZACAO_DE_ANOMALIA | 21 | 11 | 10 | 21 |
| RELEVANCIA_NAO_APLICADA | 12 | 4 | 8 | 11 |
| QUANTIFICACAO_NAO_FINALIZADA | 5 | 1 | 4 | 5 |
| JANELA_TEMPORAL_ERRADA | 3 | 1 | 2 | 2 |
| OMISSAO_DE_OPORTUNIDADE_VALIDA | 2 | 0 | 2 | 2 |
| QUANTIFICACAO_ERRADA | 2 | 0 | 2 | 2 |
| INCONSISTENCIA_INTERNA | 2 | 1 | 1 | 2 |
| JUSTIFICATIVA_DE_TIMING_INTRA_MES | 1 | 1 | 0 | 1 |

**Total divergências AGENTE: 184**

## Lacunas metodológicas prompt↔job (LACUNA/TIMING — não são falhas do agente)
| bucket | n |
|---|--:|
| GAP:DEDUP_CARRINHO | 18 |
| GAP:JANELA/FONTE_TICKET | 15 |
| GAP:STATUS_PEDIDO | 11 |
| GAP:JANELA_TEMPORAL_ERRADA | 8 |
| GAP:SUAVIZACAO_MULTIMES | 5 |
| GAP:CONFLACAO_REAL_TEMPLATE | 5 |
| GAP:DADO_VAZIO_MOOT | 5 |
| GAP:QUANTIFICACAO_ERRADA | 5 |
| GAP:RELEVANCIA_NAO_APLICADA | 3 |
| GAP:AUSENCIA_DE_FUNDAMENTACAO | 3 |
| GAP:QUANTIFICACAO_NAO_FINALIZADA | 2 |
| GAP:TIMEOUT_MOOT | 2 |
| OUTRO:n/a (divergencia prompt-vs-job | 1 |
| OUTRO:n/a (prompt nao especifica fil | 1 |
| GAP:RACIONALIZACAO_DE_ANOMALIA | 1 |
| GAP:FONTE_TABELA | 1 |
| GAP:ATALHO_DE_TIPO_POR_NOME | 1 |

## Matriz consequência × atribuição (FINAL)

| | AGENTE | LACUNA_PROMPT_JOB | DADO_TIMING | total |
|---|--:|--:|--:|--:|
| **DECISAO** | 40 | 2 | 0 | 42 |
| **QUANTIDADE** | 6 | 41 | 2 | 49 |
| **PROCEDIMENTO** | 138 | 34 | 8 | 180 |
| **total** | 184 | 77 | 10 | 271 |