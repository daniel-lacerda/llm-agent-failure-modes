# Regras de Geração de Eventos - Fluxos

## Visão Geral

O job identifica **oportunidades de receita não capturada** para empresas que ainda não ativaram determinados fluxos de automação. Para cada empresa elegível, gera **um evento por motor de receita** contendo a oportunidade projetada e o benchmark do mercado para embasar a conversa do CSM.

Granularidade: `company_id × reference_month × engine_subtype × opportunity_type`

---

## Filtros Universais (aplicados a todos os eventos)

Antes de qualquer verificação de elegibilidade específica, a empresa precisa satisfazer:

| Condição | Regra |
| --- | --- |
| Empresa válida | Não deletada, não é conta de teste |
| Maturidade mínima | Cadastro há **≥ 7 dias** (`company_lt_days`) |
| Fluxo inativo | `is_active = false` — empresa ainda não usa o fluxo |
|  |  |

---

## Evento 1 — Abandoned Cart Activation

**O que é:** A empresa tem carrinhos abandonados recorrentes mas não possui um fluxo de recuperação ativo.

### Critérios de elegibilidade

| Critério | Regra |
| --- | --- |
|  |  |
| Relevância do problema | `abandoned_cart_ratio ≥ 5%` , carrinhos abandonados contam pelo menos 5% da contagem de pedidos no mês referência |
|  |  |
|  |  |

### Como a oportunidade é calculada

```
opportunity_volume  = média mensal de carrinhos
opportunity_value   = opportunity_volume × valor médio do carrinho
expected_revenue    = opportunity_value × average_conversion / 100
```

O volume e o valor médio usam a **média da janela de 3 meses** (não só o mês corrente) para projeções mais estáveis.

---

## Evento 2 — Birthday Activation

**O que é:** A empresa tem clientes com aniversário no mês seguinte e cobertura de datas suficiente, mas não possui um fluxo de aniversário ativo.

### Critérios de elegibilidade

| Critério | Regra |
| --- | --- |
| Aniversariantes projetados | `birthdays_next_month ≥ 1` |
| Cobertura de datas de nascimento | `birthdate_coverage_ratio ≥ 20%` da base de clientes |
|  |  |

### Como a oportunidade é calculada

```
opportunity_volume  = birthdays_next_month
opportunity_value   = birthdays_next_month × company_avg_ticket
expected_revenue    = opportunity_value × average_conversion / 100
```

---

## Filtro de Significância

Após calcular os eventos, oportunidades de baixo impacto são descartadas:

> `expected_revenue / company_total_revenue × 100 ≥ 1%`
> 

Ou seja: só gera evento se a receita esperada representar **pelo menos 1% da receita mensal** da empresa.

---

## Média de Conversão

O `benchmark_conversion` é a taxa de conversão de referência usada nas projeções, calculada a partir do mercado ativo na plataforma.

### Como é construído

1. **Pool de empresas elegíveis:** apenas empresas com `conversion_rate` conhecido, ≥ 5 contatos (mensagens + tarefas) e taxa de conversão ≤ 50% (hard cap contra outliers).
2. **Proteção estatística:** empresas acima do P95 de conversão por segmento são excluídas.
3. **Janela:** últimos **3 meses** para suavizar sazonalidade.
4. **Fórmula:** `SUM(converted_orders) / SUM(messages + tasks) × 100` (média ponderada).
5. **Comportamento Global:** benchmark é global agregado de todo o `flow_type`.

---