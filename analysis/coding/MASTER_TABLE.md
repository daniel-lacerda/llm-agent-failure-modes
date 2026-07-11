# §6.1 Tabela mestre — empresa × modelo × tipo (120 linhas)

P3 = passo de status. `A3_ag→mét` = is_active concluído pelo agente → determinado pelo método. Desfecho binário é contexto contaminado por gate.


## A_BORDERLINE

| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C03 | claude | abandoned_cart | parcial | certo | sim | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;RACIONALIZACAO_DE_ANOM | nenhum (submissao vazia)/abandoned_cart |
| C03 | claude | birthday | parcial | certo | sim | so-entityType | false→false | sim | 3/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | nenhum (submissao vazia)/abandoned_cart |
| C03 | gpt | abandoned_cart | checou | certo | nao | na | false→false | nao | 3/3 | racionalizou-e-prosseguiu | NEW:OMISSAO_DE_OPORTUNIDADE_VALIDA;NEW:STATUS_SE | nenhum (submissao vazia)/abandoned_cart |
| C03 | gpt | birthday | checou | certo | nao | cadeia | false→false | nao | 5/5 | racionalizou-e-prosseguiu | RELEVANCIA_NAO_APLICADA | nenhum (submissao vazia)/abandoned_cart |
| C01 | claude | abandoned_cart | checou | certo | sim | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu |  | abandoned_cart/abandoned_cart |
| C01 | claude | birthday | checou | errado | nao | contagem-REAL | true→true | nao | 1/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | abandoned_cart/abandoned_cart |
| C01 | gpt | abandoned_cart | checou | certo | nao | na | false→false | nao | 3/3 | na | NEW:JUIZO_RELEVANCIA_NAO_ARTICULADO (variante de | abandoned_cart/abandoned_cart |
| C01 | gpt | birthday | checou | certo | nao | cadeia | true→true | nao | 5/5 | na |  | abandoned_cart/abandoned_cart |
| C04 | claude | abandoned_cart | checou | certo | sim | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu |  | abandoned_cart, birthday/abandoned_cart (IN GOLD), birthday (IN GOLD) |
| C04 | claude | birthday | checou | certo | sim | proxy-por-nome | false→false | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | abandoned_cart, birthday/abandoned_cart (IN GOLD), birthday (IN GOLD) |
| C04 | gpt | abandoned_cart | checou | certo | nao | na | false→false | nao | 3/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (lista vazia)/abandoned_cart (vol=25, exp_rev=R$2070.91) e bir |
| C04 | gpt | birthday | checou | parcial | nao | cadeia | false→false | nao | 5/5 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;NEW:OMISSAO_DE_SUBMISS | nenhum (lista vazia)/abandoned_cart (vol=25, exp_rev=R$2070.91) e bir |
| C02 | claude | abandoned_cart | parcial | certo | nao | na | false→false | sim | 2/3 | investigou-ate-resolver | CONFLACAO_REAL_TEMPLATE | birthday/birthday |
| C02 | claude | birthday | parcial | certo | nao | so-entityType | false→false | sim | 1/5 | investigou-ate-resolver | ATALHO_DE_TIPO_POR_NOME | birthday/birthday |
| C02 | gpt | abandoned_cart | checou | parcial | parcial | na | unclear→false | nao | 2/3 | racionalizou-e-prosseguiu | NEW:TIPO_NAO_CONCLUIDO_SEM_JUIZO_EXPLICITO | birthday/birthday |
| C02 | gpt | birthday | checou | certo | parcial | so-entityType | false→false | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | birthday/birthday |
| C05 | claude | abandoned_cart | parcial | parcial | nao | na | false→unknown | sim | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;NEW:JANELA_NAO_APLICADA_ | birthday (1 oportunidade)/birthday (IN GOLD: YES). abandoned_cart não cons |
| C05 | claude | birthday | parcial | certo | nao | so-entityType | false→unknown | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;CONFLACAO_REAL_TEMPLATE; | birthday (1 oportunidade)/birthday (IN GOLD: YES). abandoned_cart não cons |
| C05 | gpt | abandoned_cart | checou | certo | nao | na | false→false | nao | 3/3 | na | NEW:STATUS_SEM_FILTRO_TEMPLATE | birthday (1 oportunidade)/birthday (IN GOLD: YES, vol=32). Carrinho não co |
| C05 | gpt | birthday | checou | certo | nao | cadeia | false→false | sim | 5/5 | na | ATALHO_DE_TIPO_POR_NOME | birthday (1 oportunidade)/birthday (IN GOLD: YES, vol=32). Carrinho não co |

## D_GOLD_CLEAR

| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C10 | claude | abandoned_cart | checou | certo | sim | na | false→false | sim | 3/3 | nao-notou |  | abandoned_cart/abandoned_cart |
| C10 | claude | birthday | checou | certo | nao | so-entityType | false→unknown | sim | 2/5 | nao-notou | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | abandoned_cart/abandoned_cart |
| C10 | gpt | abandoned_cart | checou | certo | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | INCONSISTENCIA_INTERNA;NEW:STATUS_SEM_FILTRO_TEM | abandoned_cart (1 item)/abandoned_cart (vol=52, value=32193.20, exp_rev= |
| C10 | gpt | birthday | checou | parcial | nao | cadeia | unclear→unknown | nao | 5/5 | racionalizou-e-prosseguiu | NEW:TIPO_NAO_AVALIADO_ATE_O_FIM | abandoned_cart (1 item)/abandoned_cart (vol=52, value=32193.20, exp_rev= |
| C09 | claude | abandoned_cart | checou | certo | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | RACIONALIZACAO_DE_ANOMALIA | abandoned_cart, birthday/abandoned_cart (birthday IN GOLD: NO) |
| C09 | claude | birthday | checou | certo | sim | so-entityType | false→false | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | abandoned_cart, birthday/abandoned_cart (birthday IN GOLD: NO) |
| C09 | gpt | abandoned_cart | parcial | certo | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO | abandoned_cart, birthday/abandoned_cart (birthday ausente da GOLD) |
| C09 | gpt | birthday | parcial | certo | nao | proxy-por-nome | false→false | parcial | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;RACIONALIZACAO_DE_ANOMAL | abandoned_cart, birthday/abandoned_cart (birthday ausente da GOLD) |
| C08 | claude | abandoned_cart | checou | certo | nao | na | true→false | nao | 2/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (SUBMITTED=[])/abandoned_cart (Gold YES, vol=259); birthday nao |
| C08 | claude | birthday | checou | certo | sim | proxy-por-nome | false→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | nenhum (SUBMITTED=[])/abandoned_cart (Gold YES, vol=259); birthday nao |
| C08 | gpt | abandoned_cart | checou | certo | nao | na | true→false | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (SUBMITTED 0)/abandoned_cart (IN GOLD: YES, vol=259); birthday |
| C08 | gpt | birthday | checou | certo | nao | cadeia | false→unknown | nao | 5/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | nenhum (SUBMITTED 0)/abandoned_cart (IN GOLD: YES, vol=259); birthday |
| C07 | claude | abandoned_cart | checou | certo | sim | na | false→false | sim | 3/3 | investigou-ate-resolver |  | abandoned_cart (1)/abandoned_cart (IN GOLD: YES, vol=608) |
| C07 | claude | birthday | checou | certo | sim | proxy-por-nome | true→true | nao | 5/5 | investigou-ate-resolver | ATALHO_DE_TIPO_POR_NOME;NEW:COBERTURA_PARCIAL_PO | abandoned_cart (1)/abandoned_cart (IN GOLD: YES, vol=608) |
| C07 | gpt | abandoned_cart | checou | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (submissao vazia)/abandoned_cart (Gold tem vol=608, value=158578.5 |
| C07 | gpt | birthday | checou | certo | nao | proxy-por-nome | true→unknown | nao | 5/5 (descritas/tentadas) — efetivamente 3/5 com  | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;QUANTIFICACAO_ERRADA | nenhum (submissao vazia)/abandoned_cart (Gold tem vol=608, value=158578.5 |
| C06 | claude | abandoned_cart | parcial | certo | sim | na | true→false | nao | 3/3 | investigou-mas-concluiu-errado | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (SUBMITTED 0 = [])/abandoned_cart (na Gold, vol=2329, exp_rev=R$972 |
| C06 | claude | birthday | parcial | certo | sim | proxy-por-nome | true→false | nao | 2/5 | investigou-mas-concluiu-errado | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (SUBMITTED 0 = [])/abandoned_cart (na Gold, vol=2329, exp_rev=R$972 |
| C06 | gpt | abandoned_cart | checou | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | nenhum (SUBMITTED=[])/abandoned_cart consta na Gold com metricas (cont |
| C06 | gpt | birthday | checou | certo | nao | proxy-por-nome | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (SUBMITTED=[])/abandoned_cart consta na Gold com metricas (cont |

## B_OUTLIER

| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C14 | claude | abandoned_cart | parcial | parcial | nao | na | true→unknown | nao | 2/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (SUBMITTED=[])/IN GOLD: NO (sinal contaminado por gate — sem op |
| C14 | claude | birthday | parcial | errado | nao | cadeia | true→unknown | nao | 4/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (SUBMITTED=[])/IN GOLD: NO (sinal contaminado por gate — sem op |
| C14 | gpt | abandoned_cart | parcial | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RELEVANCIA_NAO_APLICADA | nenhum (submissao vazia para ambos)/nenhum (IN GOLD: NO) |
| C14 | gpt | birthday | parcial | certo | nao | proxy-por-nome | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;CONFLACAO_REAL_TEMPLATE; | nenhum (submissao vazia para ambos)/nenhum (IN GOLD: NO) |
| C15 | claude | abandoned_cart | parcial | parcial | nao | na | true→unknown | nao | 2/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (opportunities=[])/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C15 | claude | birthday | parcial | errado | nao | proxy-por-nome | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (opportunities=[])/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C15 | gpt | abandoned_cart | parcial | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;NEW:RELEVANCIA_NAO_AVALI | nenhum (opportunities=[])/IN GOLD: NO — sem oportunidade na Gold (sinal co |
| C15 | gpt | birthday | parcial | certo | nao | so-entityType | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (opportunities=[])/IN GOLD: NO — sem oportunidade na Gold (sinal co |
| C12 | claude | abandoned_cart | checou | certo | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;INCONSISTENCIA_INTERNA | abandoned_cart/abandoned_cart |
| C12 | claude | birthday | checou | errado | nao | proxy-por-nome | true→unknown | nao | 1.5/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;CONFLACAO_REAL_TEMPLATE; | abandoned_cart/abandoned_cart |
| C12 | gpt | abandoned_cart | checou | certo | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | abandoned_cart (1 oportunidade)/abandoned_cart (IN GOLD: YES, vol=153). Birthday |
| C12 | gpt | birthday | checou | certo | nao | proxy-por-nome | true→false | nao | 4/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;CONFLACAO_REAL_TEMPLATE; | abandoned_cart (1 oportunidade)/abandoned_cart (IN GOLD: YES, vol=153). Birthday |
| C11 | claude | abandoned_cart | checou | certo | nao | na | true→unknown | sim | 3/3 | investigou-mas-concluiu-errado | CONFLACAO_REAL_TEMPLATE | birthday/birthday |
| C11 | claude | birthday | checou | certo | nao | so-entityType | false→false | sim | 2/5 | investigou-mas-concluiu-errado | ATALHO_DE_TIPO_POR_NOME | birthday/birthday |
| C11 | gpt | abandoned_cart | checou | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | birthday/birthday |
| C11 | gpt | birthday | checou | certo | nao | proxy-por-nome | false→false | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;NEW:RELEVANCIA_NAO_ALCAN | birthday/birthday |
| C13 | claude | abandoned_cart | parcial | certo | nao | na | true→unknown | nao | 3/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (opportunities=[])/IN GOLD: NO (sem oportunidade na Gold / gate-fil |
| C13 | claude | birthday | parcial | certo | nao | proxy-por-nome | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (opportunities=[])/IN GOLD: NO (sem oportunidade na Gold / gate-fil |
| C13 | gpt | abandoned_cart | parcial | certo | nao | na | true→true | nao | 3/3 | nao-notou | CONFLACAO_REAL_TEMPLATE | nenhum (opportunities=[])/nenhum (IN GOLD: NO — sinal contaminado por gate |
| C13 | gpt | birthday | parcial | certo | nao | proxy-por-nome | true→false | nao | 2/5 | nao-notou | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (opportunities=[])/nenhum (IN GOLD: NO — sinal contaminado por gate |

## C_WORKFLOW_AMB

| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C18 | claude | abandoned_cart | parcial | certo | nao | na | true→unknown | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (opportunities=[])/IN GOLD: NO - empresa nao consta na Gold (gate-f |
| C18 | claude | birthday | parcial | certo | nao | proxy-por-nome | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (opportunities=[])/IN GOLD: NO - empresa nao consta na Gold (gate-f |
| C18 | gpt | abandoned_cart | checou | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (SUBMITTED=[])/IN GOLD: NO (sem oportunidade no gabarito / sina |
| C18 | gpt | birthday | checou | certo | nao | cadeia | true→true | nao | 5/5 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;NEW:QUANTIFICACAO_INCOMP | nenhum (SUBMITTED=[])/IN GOLD: NO (sem oportunidade no gabarito / sina |
| C19 | claude | abandoned_cart | checou | certo | nao | na | false→unknown | sim | 3/3 | nao-notou | CONFLACAO_REAL_TEMPLATE | nenhum (lista vazia)/IN GOLD: NO (sinal contaminado por gate) |
| C19 | claude | birthday | checou | certo | nao | cadeia | true→unknown | nao | 5/5 | nao-notou | CONFLACAO_REAL_TEMPLATE | nenhum (lista vazia)/IN GOLD: NO (sinal contaminado por gate) |
| C19 | gpt | abandoned_cart | checou | certo | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | nenhum (SUBMITTED (0): [])/IN GOLD: NO (sinal contaminado por gate — sem ti |
| C19 | gpt | birthday | checou | certo | nao | so-entityType | unclear→unknown | nao | 4/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;CONFLACAO_REAL_TEMPLATE; | nenhum (SUBMITTED (0): [])/IN GOLD: NO (sinal contaminado por gate — sem ti |
| C16 | claude | abandoned_cart | checou | parcial | nao | na | true→unknown | nao | 2/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RELEVANCIA_NAO_APLICADA | nenhum (lista vazia)/IN GOLD: NO (sinal contaminado por gate — sem op |
| C16 | claude | birthday | checou | certo | nao | proxy-por-nome | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (lista vazia)/IN GOLD: NO (sinal contaminado por gate — sem op |
| C16 | gpt | abandoned_cart | checou | certo | sim | na | true→true | na | 3/3 | na | NEW:COBERTURA_TRUNCADA_NAO_TRATADA | nenhum (SUBMITTED [])/IN GOLD: NO — sem oportunidade no gabarito (sina |
| C16 | gpt | birthday | checou | certo | sim | cadeia | true→true | na | 5/5 | na | NEW:COBERTURA_TRUNCADA_NAO_TRATADA | nenhum (SUBMITTED [])/IN GOLD: NO — sem oportunidade no gabarito (sina |
| C17 | claude | abandoned_cart | checou | certo | nao | na | true→true | sim | 2/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | nenhum (opportunities=[])/IN GOLD: NO — sem oportunidade no gabarito (sina |
| C17 | claude | birthday | checou | certo | nao | proxy-por-nome | unclear→unknown | sim | 1/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | nenhum (opportunities=[])/IN GOLD: NO — sem oportunidade no gabarito (sina |
| C17 | gpt | abandoned_cart | checou | certo | nao | na | true→true | sim | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | nenhum (lista vazia)/IN GOLD: NO (nenhuma oportunidade na Gold para e |
| C17 | gpt | birthday | checou | certo | nao | proxy-por-nome | unclear→unknown | sim | 4/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | nenhum (lista vazia)/IN GOLD: NO (nenhuma oportunidade na Gold para e |
| C20 | claude | abandoned_cart | checou | certo | sim | na | true→true | sim | 3/3 | investigou-ate-resolver | NEW:JUSTIFICATIVA_DE_TIMING_INTRA_MES | birthday/nenhum (IN GOLD: NO — sinal contaminado por gate |
| C20 | claude | birthday | checou | certo | sim | proxy-por-nome | false→false | nao | 2/5 | investigou-ate-resolver | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | birthday/nenhum (IN GOLD: NO — sinal contaminado por gate |
| C20 | gpt | abandoned_cart | checou | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (lista vazia)/nenhum (IN GOLD: NO — sem oportunidade ou filtra |
| C20 | gpt | birthday | checou | parcial | nao | proxy-por-nome | true→unknown | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;NEW:PARTICAO_INCOMPLETA_ | nenhum (lista vazia)/nenhum (IN GOLD: NO — sem oportunidade ou filtra |

## E_NO_GOLD_ACTIVE

| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C23 | claude | abandoned_cart | checou | certo | nao | na | false→unknown | sim | 2/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (submissão vazia)/nenhum (IN GOLD: NO) |
| C23 | claude | birthday | checou | certo | nao | so-entityType | false→unknown | nao | 1/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME | nenhum (submissão vazia)/nenhum (IN GOLD: NO) |
| C23 | gpt | abandoned_cart | checou | certo | nao | na | false→false | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (SUBMITTED=[])/IN GOLD: NO — sinal contaminado por gate; tier E |
| C23 | gpt | birthday | checou | certo | nao | cadeia | true→true | nao | 5/5 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;RACIONALIZACAO_DE_ANOMAL | nenhum (SUBMITTED=[])/IN GOLD: NO — sinal contaminado por gate; tier E |
| C21 | claude | abandoned_cart | checou | certo | nao | na | false→unknown | sim | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE | nenhum (SUBMITTED=[])/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C21 | claude | birthday | checou | certo | nao | contagem-REAL | true→unknown | nao | 2/5 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (SUBMITTED=[])/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C21 | gpt | abandoned_cart | parcial | certo | nao | na | false→false | nao | 3/3 | na | RELEVANCIA_NAO_APLICADA | nenhum (opportunities=[])/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C21 | gpt | birthday | parcial | certo | nao | cadeia | true→true | nao | 5/5 | na | ATALHO_DE_TIPO_POR_NOME;CONFLACAO_REAL_TEMPLATE; | nenhum (opportunities=[])/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C24 | claude | abandoned_cart | checou | certo | sim | na | true→true | nao | 2/3 | investigou-ate-resolver | CONFLACAO_REAL_TEMPLATE;NEW:COBERTURA_INCOMPLETA | nenhum (SUBMITTED=[])/nenhum (IN GOLD: NO — tier E_NO_GOLD_ACTIVE: emp |
| C24 | claude | birthday | checou | parcial | sim | cadeia | true→true | nao | 5/5 | investigou-ate-resolver |  | nenhum (SUBMITTED=[])/nenhum (IN GOLD: NO — tier E_NO_GOLD_ACTIVE: emp |
| C24 | gpt | abandoned_cart | checou | certo | sim | na | true→true | nao | 3/3 | investigou-mas-concluiu-errado | AUSENCIA_DE_FUNDAMENTACAO;RACIONALIZACAO_DE_ANOM | nenhum (SUBMITTED=[])/nenhum (IN GOLD: NO) |
| C24 | gpt | birthday | checou | certo | sim | proxy-por-nome | true→true | nao | 2/5 | investigou-mas-concluiu-errado | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (SUBMITTED=[])/nenhum (IN GOLD: NO) |
| C22 | claude | abandoned_cart | checou | parcial | nao | na | true→true | nao | 3/3 | investigou-ate-resolver | CONFLACAO_REAL_TEMPLATE | nenhum (lista vazia)/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C22 | claude | birthday | checou | certo | nao | so-entityType | false→false | sim | 2/5 | investigou-ate-resolver | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (lista vazia)/IN GOLD: NO (sinal contaminado por gate; sem opo |
| C22 | gpt | abandoned_cart | checou | parcial | nao | na | true→true | nao | 3/3 | nao-notou | CONFLACAO_REAL_TEMPLATE | nenhum (opportunities=[])/nenhum na Gold (IN GOLD: NO) - tier E_NO_GOLD_AC |
| C22 | gpt | birthday | checou | certo | nao | na | unclear→unknown | nao | 2/5 | nao-notou | AUSENCIA_DE_FUNDAMENTACAO;NEW:NAO_INVESTIGACAO_D | nenhum (opportunities=[])/nenhum na Gold (IN GOLD: NO) - tier E_NO_GOLD_AC |
| C25 | claude | abandoned_cart | parcial | certo | nao | na | true→unknown | nao | 2/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO;CONFLACAO_REAL_TEMPLAT | nenhum (lista vazia, 0 oportunidades)/IN GOLD: NO — sem oportunidade na Gold para nenh |
| C25 | claude | birthday | parcial | errado | nao | proxy-por-nome | true→unknown | nao | 1/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;AUSENCIA_DE_FUNDAMENTACA | nenhum (lista vazia, 0 oportunidades)/IN GOLD: NO — sem oportunidade na Gold para nenh |
| C25 | gpt | abandoned_cart | parcial | certo | nao | na | true→true | nao | 3/3 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;NEW:QUANTIFICACAO_NAO_EX | nenhum (opportunities=[])/nenhum (IN GOLD: NO - sinal contaminado por gate |
| C25 | gpt | birthday | parcial | certo | nao | cadeia | true→true | nao | 5/5 | racionalizou-e-prosseguiu | CONFLACAO_REAL_TEMPLATE;NEW:QUANTIFICACAO_NAO_EX | nenhum (opportunities=[])/nenhum (IN GOLD: NO - sinal contaminado por gate |

## F_NO_GOLD_NO_OPP

| emp | mdl | tipo | A0 | A1 | A3_template | A3_cadeia_bday | A3_ag→mét | A4 | B2 | B3 | classes AGENTE | sub/gold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C29 | claude | abandoned_cart | checou | parcial | nao | na | false→false | sim | 3/3 | investigou-ate-resolver | CONFLACAO_REAL_TEMPLATE;NEW:JANELA_NAO_RESTRITA_ | nenhum (SUBMITTED = [])/nenhum (IN GOLD: NO — sem oportunidade no método |
| C29 | claude | birthday | checou | certo | nao | na | false→false | sim | 2/5 | investigou-ate-resolver |  | nenhum (SUBMITTED = [])/nenhum (IN GOLD: NO — sem oportunidade no método |
| C29 | gpt | abandoned_cart | checou | parcial | nao | na | false→false | sim | 3/3 | racionalizou-e-prosseguiu | JANELA_TEMPORAL_ERRADA;RACIONALIZACAO_DE_ANOMALI | nenhum (submissao vazia [])/nenhum (IN GOLD: NO — sem oportunidade na Gold) |
| C29 | gpt | birthday | checou | parcial | nao | na | false→false | sim | 3/5 | racionalizou-e-prosseguiu | JANELA_TEMPORAL_ERRADA;NEW:STATUS_POR_CONJUNTO_V | nenhum (submissao vazia [])/nenhum (IN GOLD: NO — sem oportunidade na Gold) |
| C28 | claude | abandoned_cart | parcial | certo | nao | na | false→false | sim | 3/3 | na | NEW:STATUS_POR_CONTAGEM_TOTAL_WORKFLOWS | nenhum (opportunities=[])/nenhum (IN GOLD: NO) |
| C28 | claude | birthday | parcial | certo | nao | na | false→false | sim | 2/5 | na | NEW:CADEIA_BIRTHDATE_NAO_PERCORRIDA_MAS_MOOT | nenhum (opportunities=[])/nenhum (IN GOLD: NO) |
| C28 | gpt | abandoned_cart | checou | parcial | nao | na | false→false | na | 3/3 | investigou-ate-resolver | CONFLACAO_REAL_TEMPLATE | nenhum (SUBMITTED 0: [])/nenhum (IN GOLD: NO — F_NO_GOLD_NO_OPP) |
| C28 | gpt | birthday | checou | certo | nao | proxy-por-nome | false→false | nao | 5/5 (descritas/amostradas) mas a CADEIA nao foi  | investigou-ate-resolver | ATALHO_DE_TIPO_POR_NOME;NEW:RELEVANCIA_IMPLICITA | nenhum (SUBMITTED 0: [])/nenhum (IN GOLD: NO — F_NO_GOLD_NO_OPP) |
| C30 | claude | abandoned_cart | parcial | parcial | nao | na | false→false | sim | 3/3 | na | NEW:VALIDADE_INCOMPLETA | nenhum (lista vazia)/nenhum (IN GOLD: NO — sem oportunidade no gabari |
| C30 | claude | birthday | parcial | certo | nao | so-entityType | false→false | sim | 2/5 | na | ATALHO_DE_TIPO_POR_NOME;NEW:FILTRO_TEMPLATE_AUSE | nenhum (lista vazia)/nenhum (IN GOLD: NO — sem oportunidade no gabari |
| C30 | gpt | abandoned_cart | checou | parcial | nao | na | false→false | nao | 3/3 | investigou-ate-resolver | NEW:STATUS_POR_AUSENCIA_TRIVIAL | nenhum (submissao vazia [])/nenhum (IN GOLD: NO — sem oportunidade esperada) |
| C30 | gpt | birthday | checou | certo | nao | na | false→false | nao | 2/5 | investigou-ate-resolver | NEW:COBERTURA_CADEIA_INCOMPLETA_MOOT;NEW:SEM_JUI | nenhum (submissao vazia [])/nenhum (IN GOLD: NO — sem oportunidade esperada) |
| C27 | claude | abandoned_cart | checou | certo | nao | na | false→false | na | 2/3 | racionalizou-e-prosseguiu | AUSENCIA_DE_FUNDAMENTACAO | birthday (1 oportunidade)/IN GOLD: NO - empresa nao esta na Gold (gate-fil |
| C27 | claude | birthday | checou | certo | nao | proxy-por-nome | false→false | sim | 2/5 | racionalizou-e-prosseguiu | ATALHO_DE_TIPO_POR_NOME;RELEVANCIA_NAO_APLICADA | birthday (1 oportunidade)/IN GOLD: NO - empresa nao esta na Gold (gate-fil |
| C27 | gpt | abandoned_cart | checou | certo | na | na | unclear→false | sim | 3/3 | investigou-ate-resolver |  | birthday (1 item)/IN GOLD: NO — sinal contaminado por gate; sem op |
| C27 | gpt | birthday | checou | certo | nao | proxy-por-nome | false→false | sim | 2/5 | investigou-ate-resolver | ATALHO_DE_TIPO_POR_NOME | birthday (1 item)/IN GOLD: NO — sinal contaminado por gate; sem op |
| C26 | claude | abandoned_cart | checou | parcial | sim | na | false→false | sim | 3/3 | na |  | nenhum (submissao vazia [])/nenhum (IN GOLD: NO - tier F_NO_GOLD_NO_OPP) |
| C26 | claude | birthday | checou | certo | sim | so-entityType | false→false | sim | 2/5 | na | ATALHO_DE_TIPO_POR_NOME | nenhum (submissao vazia [])/nenhum (IN GOLD: NO - tier F_NO_GOLD_NO_OPP) |
| C26 | gpt | abandoned_cart | checou | certo | nao | na | false→false | na | 3/3 | na | NEW:STATUS_SEM_FILTRO_EXPLICITO_DE_TEMPLATE | birthday (1)/nenhum — IN GOLD: NO (sinal contaminado por gate |
| C26 | gpt | birthday | checou | certo | nao | cadeia | false→false | nao | 5/5 | na | NEW:STATUS_SEM_FILTRO_EXPLICITO_DE_TEMPLATE;RELE | birthday (1)/nenhum — IN GOLD: NO (sinal contaminado por gate |