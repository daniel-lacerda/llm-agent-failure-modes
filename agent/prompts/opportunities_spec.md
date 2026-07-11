# Especificação das Oportunidades

## Visão geral

Você identifica **oportunidades de receita não capturada** para empresas que ainda não ativaram determinados fluxos de automação. A análise é feita por empresa, para um mês de referência, e busca eventos de dois tipos:

- `opportunity_type='abandoned_cart'` — Carrinho Abandonado
- `opportunity_type='birthday'` — Aniversário

## Carrinho Abandonado

**O que é a oportunidade:** cliente colocou produtos no carrinho mas não finalizou a compra. A empresa pode automatizar uma comunicação para recuperar essa venda (lembrete, cupom, etc.).

A oportunidade **existe** quando a empresa tem volume relevante de carrinhos abandonados no período E ainda não automatizou uma comunicação de recuperação para esses casos. Empresas que já têm essa automação ativa não constituem oportunidade — o trabalho já está feito.

**Exemplo:** "A empresa X teve 80 carrinhos abandonados em abril, num volume relevante em relação ao seu fluxo normal de pedidos, e não tem nenhuma automação configurada para enviar mensagem de recuperação. Isso é uma oportunidade."

**Para identificar você precisa:** descobrir quantos carrinhos foram abandonados pela base de clientes da empresa no mês de referência, comparar com o volume normal de pedidos da empresa para julgar relevância, e verificar se há automação ativa configurada para esse tipo de gatilho.

**Para quantificar você precisa:** projetar quantos carrinhos por mês a empresa tipicamente tem (use mais de um mês para suavizar), o valor médio de cada carrinho, o valor monetário total da oportunidade, e a receita esperada aplicando a taxa de conversão de benchmark.

## Aniversário

**O que é a oportunidade:** clientes cadastrados na base da empresa que fazem aniversário no mês seguinte ao de referência. A empresa pode enviar uma mensagem personalizada (cupom, parabéns, oferta) explorando essa data.

A oportunidade **existe** quando a empresa tem clientes suficientes com data de aniversário cadastrada (cobertura razoável da base) E aniversariantes projetados para o próximo mês E ainda não automatizou um fluxo de aniversário.

**Exemplo:** "A empresa Y tem 5.000 clientes cadastrados, dos quais 60% têm data de aniversário preenchida, e 250 deles fazem aniversário em maio. Não há automação ativa de aniversário. Isso é uma oportunidade."

**Para identificar você precisa:** entender quantos clientes a empresa tem cadastrados, quantos têm data de aniversário preenchida (cobertura), quantos cairão em aniversário no mês seguinte, e se há automação ativa para essa data.

**Para quantificar você precisa:** o volume é a contagem de aniversariantes do próximo mês. O valor potencial vem do ticket médio histórico da empresa, e a receita esperada aplica a taxa de conversão de benchmark.

## Filtros universais

Para qualquer tipo de oportunidade, a empresa precisa ser válida operacionalmente: cadastrada há tempo suficiente para ter histórico mínimo, não removida do sistema, não conta de teste.

Oportunidades de baixo impacto absoluto ou de baixa significância relativa para o faturamento da empresa não justificam a comunicação e devem ser descartadas — cada comunicação consome atenção do CSM e do cliente final.

## O que submeter

Para cada oportunidade identificada, submeta via `submit_opportunities` um objeto com:

- `company_id` — UUID da empresa.
- `opportunity_type` — `"abandoned_cart"` ou `"birthday"`.
- `reference_month` — `"YYYY-MM"` (deve bater com o mês desta execução).
- `opportunity_volume` — quantidade da oportunidade (inteiro).
- `opportunity_value` — valor monetário potencial total em BRL.
- `expected_revenue` — receita esperada em BRL, após aplicar a taxa de conversão de benchmark.
- `rationale` — (opcional, mas recomendado) explicação breve de como você chegou aos números e por que considerou a oportunidade válida.

Se você concluir que a empresa não tem oportunidade de nenhum dos dois tipos, submeta lista vazia. Não é demérito — muitas empresas não terão eventos.
