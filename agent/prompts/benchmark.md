Taxas de conversão de mercado para o mês de referência **2026-04**, calculadas pelo job Glue `revenue_engine_events` a partir do mês anterior (2026-03). Fonte: tabela Gold de produção.

- **Carrinho Abandonado:** `benchmark_conversion = 11.89%`
- **Aniversário:** `benchmark_conversion = 0.58%`

Use estes valores como `benchmark_conversion` nas fórmulas:

```
expected_revenue = opportunity_value × benchmark_conversion / 100
```

Notas:

- Valores globais por flow_type (sem segmentação por porte de empresa).
- A diferença de ordem de grandeza entre os dois é estrutural: aniversariantes têm intenção de compra menos ativa que abandonadores de carrinho, e isso se reflete na taxa.
- Estes são os MESMOS números que o motor de regras de referência usa para projetar `expected_revenue`.
