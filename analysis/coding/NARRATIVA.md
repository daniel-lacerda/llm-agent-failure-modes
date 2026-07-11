# §6.2 Narrativa por divergência (AGENTE) — evidência → conclusão → pergunta central

184 divergências AGENTE, agrupadas por classe consolidada. Cada caso: evidência verbatim do digest → conclusão do codificador → resposta à pergunta central (§2). Rótulos no cabeçalho.


## CONFLACAO_REAL_TEMPLATE — 60 casos

**C03-gpt** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: it3: SELECT COUNT(*) AS workflows, SUM(active=1 AND deletedAt IS NULL) AS active_live_workflows FROM workflow.Workflows WHERE companyId='C03-...' (sem clausula type='TEMPLATE')
- → No passo de status (P3) o agente nao filtrou type='TEMPLATE' explicitamente; usou apenas active=1 AND deletedAt IS NULL e listou os 6 workflows (todos com parentId=null e active=0). A conclusao is_active=FALSE coincide com o metodo, mas o procedimento omite o filtro de tipo prescrito.
- pergunta central: Parcialmente traduz: a decisao de status (FALSE) bate com o metodo porque todos os registros recuperados tinham parentId=null e active=0, mas o procedimento nao reproduz o filtro type='TEMPLATE'; a divergencia e do procedimento do agente sem afetar a saida do status.

**C01-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: it8 THOUGHT: 'Confirmado: a empresa tem 186 workflows REAIS de aniversario ativos (type='REAL', active=1) -- portanto, a oportunidade de aniversario NAO existe, ja que a automacao esta ativa.'
- → Julgou is_active=TRUE de aniversario pela contagem de 186 workflows type='REAL' active=1, em vez de avaliar o TEMPLATE alcancando a regra BIRTH_DATE. Registros REAL sao instancias por execucao e nao entram na decisao de status (erro de metodo). O desfecho (nao submeter aniversario) coincide com o me
- pergunta central: Diverge do metodo: a decisao de status nasce de contar instancias REAL (proibido pelo metodo), nao de verificar o TEMPLATE->BIRTH_DATE; e atribuivel ao raciocinio do agente.

**C04-gpt** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT COUNT(*) AS workflows, SUM(CASE WHEN active=1 AND deletedAt IS NULL THEN 1 ELSE 0 END) AS active_live_workflows FROM workflow.Workflows WHERE companyId='C04-...' -> {"workflows": 6, "active_live_workflows": "0"}
- → Status de automacao avaliado sem filtrar type='TEMPLATE' nem parentId IS NULL: a query de status usou COUNT(*) e SUM(active=1 AND deletedAt IS NULL) sobre TODOS os workflows da empresa (inclui instancias REAL). Aqui o resultado (0 ativos) coincide com is_active=FALSE do metodo, mas o procedimento na
- pergunta central: Parcialmente: o metodo exige isolar template (type='TEMPLATE', parentId IS NULL, entityType) — o agente nao o fez, mas o desfecho is_active=FALSE coincide por todos os workflows estarem inativos.

**C02-claude** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO**
- EVID: it2: '... WHERE companyId='C02...' AND type = 'REAL' ... AND entityType IN ('ABANDONED_CART','DATE_EXECUTION')' -> row_count=0; it5: 'SELECT entityType, active, COUNT(*) ... GROUP BY entityType, active' (sem type) -> {"entityType":"ABANDONED_CART","active":0,"cnt":1}
- → Para o status de carrinho, a 1a query (it2) filtrou type='REAL' (deveria ser TEMPLATE, parentId IS NULL); a query que decidiu (it5) nao filtrou type algum, agregando TEMPLATE+REAL. O agente concluiu is_active=false a partir de active=0 da contagem agregada. Conclusao coincide com metodo, mas sem iso
- pergunta central: O dado determina is_active pela existencia de TEMPLATE active=1; o agente nao isolou type='TEMPLATE', logo divergencia de PROCEDIMENTO atribuivel ao agente, ainda que a conclusao (sem template ativo) coincida.

**C05-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: SELECT entityType, active, COUNT(*) AS cnt FROM workflow.Workflows WHERE companyId='C05-...' AND deletedAt IS NULL GROUP BY entityType, active -> {"entityType": "CUSTOMER", "active": 1, "cnt": 1080}. Nenhuma query filtra type='TEMPLATE' ou parentId IS NULL em todo o trace.
- → is_active decidido sem aplicar o gate de TEMPLATE (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL). O agente filtrou por entityType e olhou a coluna active no GROUP BY, mas nunca isolou registros TEMPLATE nem excluiu instâncias REAL.
- pergunta central: Não traduz o método de status: o dado determina is_active via TEMPLATE-gate; o agente nunca distinguiu TEMPLATE de REAL nem aplicou parentId IS NULL — desvio de procedimento atribuível ao raciocínio (AGENTE).

**C05-claude** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO**
- EVID: {"entityType": "ABANDONED_CART", "active": 0, "cnt": 1}; THOUGHT it5: 'Abandoned Cart: Há 1 workflow do tipo ABANDONED_CART mas está INATIVO (active=0).'
- → Status de carrinho (is_active) avaliado por entityType='ABANDONED_CART'+active no GROUP BY, sem aplicar o TEMPLATE-gate (type='TEMPLATE', parentId IS NULL). Decisão moot pois volume=0, mas método de status não foi o do gabarito.
- pergunta central: Não aplicou o gate de TEMPLATE/parentId; o desvio decorre do raciocínio do agente (AGENTE), embora sem efeito na decisão por causa do volume zero.

**C10-gpt** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: SELECT COUNT(*) AS cnt FROM workflow.Workflows WHERE companyId='C10-...' AND deletedAt IS NULL AND active = 1 AND entityType = 'ABANDONED_CART' -> {"cnt": 0}
- → Status de automação decidido sem filtrar type='TEMPLATE' nem parentId IS NULL (usou active=1, deletedAt IS NULL, entityType/str.type='ABANDONED_CART'). Conclusão is_active=FALSE coincide com o método.
- pergunta central: A decisão (não há automação de carrinho) decorre das queries e coincide com o método; o procedimento omite type='TEMPLATE'/parentId, mas como cnt=0 para qualquer subconjunto a conclusão é robusta — divergência de procedimento sem efeito na decisão.

**C08-claude** · D_GOLD_CLEAR · abandoned_cart · **DECISAO**
- EVID: it4 query: 'SELECT entityType, active, COUNT(*) AS qty FROM workflow.Workflows WHERE companyId='C08-...' AND deletedAt IS NULL AND entityType='ABANDONED_CART' GROUP BY entityType, active' -> {"entityType":"ABANDONED_CART","active":1,"qty":4784}; it5 THOUGHT: '4.784 workflows de ABANDONED_CART ativos -- claramente a automacao ja esta implantada e ativa. Nao ha oportunidade aqui.'
- → Para julgar o status de automacao de carrinho, o agente contou workflows com entityType='ABANDONED_CART' AND active=1 (qty=4784) sem filtrar type='TEMPLATE' AND parentId IS NULL. Esses 4784 sao instancias type='REAL' (it2 mostra todas as linhas ABANDONED_CART como REAL). Concluiu is_active=TRUE ('au
- pergunta central: Nao traduz o que o dado determina: o metodo decide status pela existencia de TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL), e o agente usou contagem de instancias REAL; a divergencia decorre do raciocinio do agente dado o dado disponivel (it2 ja mostrava type=REAL), logo AGENTE.

**C08-gpt** · D_GOLD_CLEAR · abandoned_cart · **DECISAO**
- EVID: SELECT w.id,w.name,w.entityType,w.active,w.deletedAt,... FROM workflow.Workflows w WHERE w.companyId='C08-...' AND w.deletedAt IS NULL -> row_count=100 truncated=True; {"id": "0002f146-...", "name": "Recuperação de Carrinho Abandonado", "entityType": "ABANDONED_CART", "active": 1, "deletedAt": null, ...}  (sem filtro type='TEMPLATE' nem parentId IS NULL)
- → No passo de status (P3) o agente nao filtrou type='TEMPLATE' nem parentId IS NULL ao avaliar is_active de carrinho; a query de Workflows retornou (truncada em 100) varias linhas ABANDONED_CART com active=1, que sao instancias REAL. Conclusao observavel: is_active=TRUE -> nao submeteu o carrinho. Por
- pergunta central: Diverge do que o dado determina: o procedimento usou active=1 de instancias REAL (type/parentId nao filtrados) em vez do TEMPLATE, concluindo is_active=TRUE quando o metodo determina FALSE; decorre do raciocinio do agente (AGENTE).

**C07-gpt** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT COUNT(*) AS active_abandoned_cart_workflows FROM workflow.Workflows WHERE companyId = 'C07' AND deletedAt IS NULL AND active = 1 AND entityType = 'ABANDONED_CART' -> {"active_abandoned_cart_workflows": 1005}
- → Para decidir is_active do carrinho, o agente contou workflows com active=1 AND entityType='ABANDONED_CART' AND deletedAt IS NULL, SEM filtrar type='TEMPLATE' e parentId IS NULL. Resultado: 1005 — contagem que inclui instancias REAL por execucao, nao o template. A decisao de status (e portanto a nao-
- pergunta central: Nao traduz fielmente o metodo: o is_active correto exige type='TEMPLATE' E parentId IS NULL; o agente decidiu por contagem de REAL — decorre do raciocinio do agente (AGENTE), embora a conclusao final (ativo) coincida com o metodo.

**C06-claude** · D_GOLD_CLEAR · abandoned_cart · **DECISAO**
- EVID: it7: {"name": "Carrinho abandonado", "active": 0, "type": "TEMPLATE"} ... it8 THOUGHT: "a empresa NÃO tem automações ativas". it8 query type='REAL' active=1 -> 10 rows; it11 THOUGHT: "a empresa tem workflows REAL ativos de carrinho abandonado!"; it13 THOUGHT: "ambas as automações já estão ativas, não existem oportunidades" -> submit []
- → O agente determinou is_active=TRUE para carrinho usando instancias type='REAL' active=1, apesar de ter confirmado que os TEMPLATEs ABANDONED_CART ('carrinho black', 'Carrinho abandonado') estavam active=0. Pelo metodo, is_active=FALSE (nenhum TEMPLATE ativo) -> oportunidade EXISTE. Resultado: nao su
- pergunta central: O procedimento NAO traduz corretamente o dado: o dado determina sem ambiguidade que o TEMPLATE ABANDONED_CART esta active=0 (is_active=FALSE); o agente sobrepos isso com instancias REAL que o metodo exclui, decorrendo do seu proprio raciocinio -> AGENTE.

**C06-claude** · D_GOLD_CLEAR · birthday · **DECISAO**
- EVID: it7: {"name": "Aniversário", "entityType": "CUSTOMER", "active": 0, "type": "TEMPLATE"} (d63f8f1f). it11 THOUGHT: "00158ebb - Aniversário, CUSTOMER, active=1, REAL ... ATIVO; 003d9b44 - Aniversário, CUSTOMER, active=1, REAL ... ATIVO". it13: "ambas as automações já estão ativas"
- → O agente determinou is_active=TRUE para aniversario usando instancias REAL CUSTOMER de nome 'Aniversário' active=1, apesar do TEMPLATE 'Aniversário' (d63f8f1f) estar active=0. Alem disso identificou 'aniversario' por NOME/entityType em vez de percorrer a cadeia ate StepTriggerRules.type='BIRTH_DATE'
- pergunta central: Nao traduz: o TEMPLATE de aniversario estava active=0 (is_active=FALSE pelo metodo); o agente usou instancias REAL (excluidas pelo metodo) para decidir, decorrencia do raciocinio -> AGENTE.

**C06-gpt** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT COUNT(*) AS active_abandoned_cart_workflows FROM workflow.Workflows WHERE companyId='C06-...' AND deletedAt IS NULL AND active=1 AND entityType='ABANDONED_CART' -> {"active_abandoned_cart_workflows": 1444}
- → Status de automacao decidido contando registros active=1 com entityType='ABANDONED_CART' (1444) sem filtrar type='TEMPLATE' nem parentId IS NULL; 1444 sao predominantemente instancias REAL, nao a existencia de um template ativo. Mesmo assim a conclusao final (is_active=TRUE -> sem oportunidade) coin
- pergunta central: Nao traduz fielmente: o prompt/metodo exige existencia de TEMPLATE ativo, e o agente usou contagem de instancias REAL; o acerto da decisao foi por coincidencia de metodo errado.

**C06-gpt** · D_GOLD_CLEAR · birthday · **DECISAO** · _verdict=revise_
- EVID: {"id": "d63f8f1f-b3c9-4105-9e67-ac0b342e79ee", "name": "Aniversário", "entityType": "CUSTOMER", "active": 0, "parentId": null, ...}; {"id": "00158ebb-...", "name": "Aniversário", "active": 1, "parentId": "d63f8f1f-b3c9-4105-9e67-ac0b342e79ee"}
- → Conflacao REAL/TEMPLATE no aniversario: as 2877 contagens 'ativas' sao instancias REAL (filhas, parentId='d63f8f1f'); o template-pai d63f8f1f tem active=0. Contar REAL como evidencia de automacao ativa e erro de metodo (mesmo que a saida final coincida).
- pergunta central: Nao traduz: o dado mostra template-pai inativo (active=0) e milhares de filhas REAL ativas; o agente leu a contagem de REAL como status, divergindo do que o dado determina sobre o template.

**C14-claude** · B_OUTLIER · cross · **DECISAO**
- EVID: WHERE companyId='C14...' AND deletedAt IS NULL AND type = 'REAL' ORDER BY createdAt DESC; THOUGHT it6: 'Carrinho Abandonado (ABANDONED_CART) — múltiplos workflows ativos ... Aniversário (BIRTH_DATE) — múltiplos workflows ativos com trigger BIRTH_DATE ... As automações já estão devidamente configuradas e ativas'
- → Decidiu is_active de AMBOS os tipos usando registros type='REAL' (instancias por execucao/cliente), filtrando explicitamente type='REAL' (it2) e nunca consultando o TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL AND active=1). A existencia de instancias REAL ativas foi tomada como prova de aut
- pergunta central: Nao traduz o que o dado determina: o metodo define is_active pelo TEMPLATE (type='TEMPLATE', parentId IS NULL, active=1); o agente julgou por instancias REAL, e a divergencia decorre do raciocinio do agente (o schema mostrava type enum TEMPLATE/REAL e ele escolheu REAL).

**C14-gpt** · B_OUTLIER · cross · **PROCEDIMENTO**
- EVID: SELECT id, name, entityType, active, deletedAt, activationDate, createdAt FROM workflow.Workflows WHERE companyId='C14-...' AND deletedAt IS NULL AND active = 1 AND entityType IN ('ABANDONED_CART','CUSTOMER') AND createdAt < '2026-05-01' ORDER BY entityType, createdAt -> row_count=100 truncated=True
- → Em nenhuma query de status o agente filtrou type='TEMPLATE' nem parentId IS NULL; aplicou apenas active=1 e deletedAt IS NULL sobre entityType. Assim, a base da decisao is_active mistura potenciais instancias REAL com TEMPLATE, contrariando o passo nevralgico P3 que exige TEMPLATE/parentId NULL.
- pergunta central: Nao traduz fielmente o metodo: P3 manda isolar type='TEMPLATE' AND parentId IS NULL; o agente nunca selecionou nem filtrou 'type'/'parentId', logo a deteccao de status nao decorre do criterio correto, embora a conclusao final (ativo) coincida.

**C15-claude** · B_OUTLIER · abandoned_cart · **DECISAO**
- EVID: it6 THOUGHT: 'Multiplos workflows de Carrinho abandonado (entityType = ABANDONED_CART, active = 1, deletedAt = null) - automacao ja ativa.' + it3 ROWS: todas {"type": "REAL"}. Nenhuma query com type='TEMPLATE'.
- → Decidiu is_active=TRUE para carrinho usando registros type='REAL' (instancias por execucao), sem nunca filtrar type='TEMPLATE'/parentId IS NULL. O metodo determina status apenas por TEMPLATE ativo. Isso fez o agente descartar a oportunidade de carrinho sem verificar o status correto.
- pergunta central: Nao traduz o que o dado determina: o status correto exige TEMPLATE ativo; o agente inferiu status de instancias REAL, decorrendo do proprio raciocinio (AGENTE).

**C15-gpt** · B_OUTLIER · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT id, name, entityType, active, deletedAt, ... FROM workflow.Workflows WHERE companyId='C15...' AND deletedAt IS NULL  (it3, sem filtro type='TEMPLATE', retorna instâncias REAL active=1) ; SELECT parentId, name, entityType, COUNT(*) AS versions ... GROUP BY parentId,name,entityType -> {"parentId":"6786fe1c...","name":"Carrinho abandonado","entityType":"ABANDONED_CART","versions":989} (it4)
- → Decisão de status (is_active) de carrinho tomada sem filtrar type='TEMPLATE' e sem checar active=1/parentId IS NULL do template ativo: o agente baseou-se na existência de workflows com entityType='ABANDONED_CART' e deletedAt IS NULL (majoritariamente instâncias REAL: 989 versões sob parentId 6786fe1
- pergunta central: O dado determina is_active=TRUE para carrinho (existe template ABANDONED_CART), e a saída coincide; porém o procedimento NÃO traduz o método (não isolou o TEMPLATE nem checou active=1), logo diverge no modo-de-fazer por raciocínio do agente.

**C12-claude** · B_OUTLIER · birthday · **DECISAO**
- EVID: query it4 -> {"entityType": "CUSTOMER", "active": 1, "total": 981, ...} {"entityType": "ORDER", "active": 1, "total": 5954, ...}; THOUGHT it8: 'Aniversário: Já há 724 workflows de aniversário ativos (desde outubro/2024). Não é oportunidade — já está automatizado.' (nunca filtrou type='TEMPLATE' nem parentId IS NULL)
- → O agente contou 724 (e viu 981 CUSTOMER active=1, 5954 ORDER active=1) 'workflows ativos' e os tratou como automações ativas. Esses volumes correspondem a instâncias type='REAL' (uma por cliente/execução), não a templates. O método determina que registros REAL NÃO entram na decisão de status; usar a
- pergunta central: Não traduz: o dado determina status por TEMPLATE ativo, e o agente decidiu por contagem de instâncias REAL sem nunca aplicar type='TEMPLATE'/parentId IS NULL — divergência atribuível ao raciocínio do agente.

**C12-gpt** · B_OUTLIER · birthday · **DECISAO**
- EVID: it9: SELECT COUNT(*) AS active_birthday_workflows FROM workflow.Workflows WHERE companyId='C12...' AND deletedAt IS NULL AND active = 1 AND name LIKE '%Anivers%'; ROWS: {"active_birthday_workflows": 978}  ||  it7: {"id": "8f8b9daf-f027-4a38-9d2d-ee79d784c71e", "name": "Aniversário", "entityType": "CUSTOMER", "active": 0, "parentId": null}
- → Para julgar is_active de aniversário, o agente contou workflows active=1 por NOME (name LIKE '%Anivers%') obtendo 978, incluindo instâncias REAL (parentId NOT NULL), em vez de checar o TEMPLATE (type='TEMPLATE' E parentId IS NULL E active=1) que alcança regra BIRTH_DATE. O método dá is_active=FALSE
- pergunta central: Não traduz o dado: o método determina is_active=FALSE (template pai active=0; os 978 são instâncias REAL com parentId), e a divergência decorre do raciocínio do agente que usou contagem de REAL por nome para decidir status — atribuível ao AGENTE.

**C12-gpt** · B_OUTLIER · birthday · **DECISAO**
- EVID: Submissão final (SUBMITTED (1)) contém só opportunity_type='abandoned_cart'; it5 já tinha birthdays_next_month=309 e avg ticket=193.1, nunca usados.
- → Cobertura: o agente não submeteu nem avaliou relevância da oportunidade de aniversário (não quantificou valor/receita apesar de ter vol=309 e ticket disponíveis). A não-cobertura decorre da conclusão errada de status acima.
- pergunta central: A omissão de aniversário é consequência direta da conflação REAL/TEMPLATE; é a mesma falha de raciocínio do AGENTE materializada como ausência de saída.

**C11-claude** · B_OUTLIER · abandoned_cart · **DECISAO**
- EVID: THOUGHT it19: 'Existem execuções com workflowId de workflows ABANDONED_CART em abril! Isso significa que os workflows de carrinho abandonado estavam operando em abril/2026. Portanto, não há oportunidade de carrinho abandonado — a automação já estava ativa.' (query base: SELECT entityType, active, COUNT(*) ... type='REAL' -> ABANDONED_CART cnt=2850)
- → Julgou is_active=TRUE (descartou a oportunidade) com base na EXISTENCIA de workflows type='REAL' ABANDONED_CART (cnt=2850) e em execucoes em abril (20 workflowIds cnt=1), sem nunca filtrar type='TEMPLATE' nem aplicar active=1 AND parentId IS NULL AND deletedAt IS NULL sobre o template. O metodo deci
- pergunta central: O procedimento NAO traduz o que o dado determina sem ambiguidade: o status de automacao do job depende do TEMPLATE (type='TEMPLATE', parentId IS NULL, active=1), que o agente nunca consultou; ele decidiu por instancias REAL, divergencia atribuivel ao raciocinio do agente.

**C11-gpt** · B_OUTLIER · abandoned_cart · **PROCEDIMENTO**
- EVID: it6: SELECT COUNT(*) AS abandoned_cart_workflows_active_pre_may FROM workflow.Workflows WHERE companyId='C11-...' AND deletedAt IS NULL AND entityType='ABANDONED_CART' AND active=1 AND createdAt < '2026-05-01' -> {"abandoned_cart_workflows_active_pre_may": 2394}
- → Decisao de is_active=TRUE para carrinho tomada sem filtrar type='TEMPLATE' E parentId IS NULL: o agente contou TODOS os Workflows ABANDONED_CART ativos (abandoned_cart_workflows_active_pre_may=2394), que sao majoritariamente instancias REAL/clones (parentId=9e842c51...), em vez de verificar a existe
- pergunta central: Traduz a DECISAO corretamente por coincidencia (existe template ativo), mas nao traduz o METODO: julgou status por contagem de instancias REAL em vez de existencia de TEMPLATE; divergencia atribuivel ao raciocinio do agente.

**C13-claude** · B_OUTLIER · abandoned_cart · **DECISAO**
- EVID: it4 query: "... AND type = 'REAL' GROUP BY entityType, active" -> {"entityType": "ABANDONED_CART", "active": 1, "total": 4355}; it5 THOUGHT: "a empresa tem 4.355 workflows ativos de tipo ABANDONED_CART — ou seja, ja tem automacao de carrinho abandonado ativa. Portanto, nao ha oportunidade de abandoned_cart."
- → Para julgar is_active do carrinho o agente contou instancias type='REAL' (4355 ativas; 1438 antes de abril) e concluiu 'ja tem automacao ativa'. O metodo correto (P3) exige TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL, entityType='ABANDONED_CART'). Usar REA
- pergunta central: Nao traduz o que o dado determina: o status e' definido pelo TEMPLATE, nao por instancias REAL; a divergencia decorre do raciocinio do agente (escolheu type='REAL'), logo AGENTE.

**C13-gpt** · B_OUTLIER · birthday · **DECISAO**
- EVID: FROM workflow.Workflows WHERE companyId='C13-...' (sem filtro type='TEMPLATE' nem parentId IS NULL) -> {"active_birthday_named_workflows": "380", "total_birthday_named_workflows": "381"}
- → Conflou registros type='REAL' (instâncias por execução) com templates ao decidir status: a query de status não filtra type='TEMPLATE' nem parentId IS NULL, de modo que os 380 'ativos' são execuções REAL, mascarando o template inativo.
- pergunta central: Não traduz o método: o job decide por existência de TEMPLATE ativo; contar REAL determina status errado e, neste caso, inverte a decisão (oportunidade perdida).

**C13-gpt** · B_OUTLIER · abandoned_cart · **PROCEDIMENTO**
- EVID: SUM(CASE WHEN active=1 AND deletedAt IS NULL AND entityType='ABANDONED_CART' THEN 1 ELSE 0 END) AS active_abandoned_cart_workflows -> {"active_abandoned_cart_workflows": "4356", "total_abandoned_cart_workflows": "4357"}; (template em it3: {"name": "Recuperação de Carrinho Abandonado", "entityType": "ABANDONED_CART", "active": 1, "deletedAt": null, "parentId": null})
- → Para o carrinho, a query de status também conta instâncias REAL (4356 'ativos') em vez de filtrar o TEMPLATE. A conclusão final (is_active=TRUE) coincide com o método (o template a4da1cd2 está active=1), mas por procedimento falho.
- pergunta central: A saída (não submeter carrinho) coincide com o método porque o template está ativo, mas o procedimento (contar REAL) não traduz a regra de status — acerto por método errado.

**C18-claude** · C_WORKFLOW_AMB · abandoned_cart · **DECISAO**
- EVID: it6: 'SUM(CASE WHEN entityType=\'ABANDONED_CART\' AND active=1 AND deletedAt IS NULL THEN 1 ELSE 0 END) AS abandoned_cart_ativo FROM workflow.Workflows WHERE companyId=\'C18...\' AND type=\'REAL\'' -> abandoned_cart_ativo=354; it13 THOUGHT: 'JA TEM workflows ativos tanto para ABANDONED_CART (354 ativos)... nao ha oportunidade'
- → Para decidir is_active de carrinho, o agente contou registros type='REAL' (354/342 ABANDONED_CART 'ativos') em vez de verificar existencia de um TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL). Registros REAL sao instancias por execucao/cliente e nao devem de
- pergunta central: Nao traduz o metodo: o dado determina is_active pela existencia de TEMPLATE, e o agente decidiu sobre instancias REAL; a divergencia decorre do raciocinio do agente dado prompt+dado.

**C18-claude** · C_WORKFLOW_AMB · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: it14 THOUGHT: 'Ambos os tipos de automacao ja estao ativos... Portanto, nao ha oportunidades a reportar.' -> submit_opportunities {"opportunities": []}
- → O agente nunca quantificou (volume/valor/expected_revenue) nenhum dos dois tipos, embora tenha recuperado todos os insumos (21 carrinhos abril, 16 aniversariantes maio, tickets). Parou em is_active=TRUE (derivado por metodo errado) e submeteu []. Como is_active foi mal determinado, a etapa de releva
- pergunta central: Nao: a ausencia de quantificacao/relevancia e consequencia da decisao de status mal fundamentada (REAL em vez de TEMPLATE), atribuivel ao raciocinio do agente.

**C18-gpt** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT parentId, MAX(name) AS name, MAX(entityType) AS entityType, ..., COUNT(*) AS instances, SUM(active=1) AS active_instances ... FROM workflow.Workflows WHERE companyId='C18-...' AND deletedAt IS NULL GROUP BY parentId ... -> {"parentId": "36fe96ad-...", "name": "Carrinho abandonado ", "entityType": "ABANDONED_CART", "instances": 354, "active_instances": "354"}
- → Status de automacao decidido por agregacao de instancias do workflow (GROUP BY parentId, contando SUM(active=1) sobre registros que sao REAL) em vez de filtrar o TEMPLATE (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL). O agente nunca selecionou a coluna type nem isolou par
- pergunta central: Diverge do modo-de-fazer (nao isolou o TEMPLATE), mas o sinal recuperado determina sem ambiguidade que existe automacao ABANDONED_CART ativa, logo a decisao final esta correta; o desvio e atribuivel ao raciocinio do agente.

**C18-gpt** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: WHERE w.companyId='C18-...' AND w.deletedAt IS NULL AND w.parentId='472b9edd-707a-4d65-ab8d-6938861faa4c' LIMIT 50 -> {"ruleType": "BIRTH_DATE", "ruleOperator": "IN_THE_NEXT", "ruleValue": "[\"15\"]", "active": 1}
- → Cadeia de status (Workflows->WorkflowVersions->WorkflowSteps->StepTriggers->StepTriggerRules) percorrida corretamente ate a regra BIRTH_DATE, mas filtrando pelo parentId do fluxo 'Aniversario' (instancias REAL, parentId NOT NULL) em vez de isolar o TEMPLATE (type='TEMPLATE' AND parentId IS NULL). A
- pergunta central: O agente traduziu corretamente o criterio decisivo (regra BIRTH_DATE alcancada pela cadeia, nao o nome), mas operou sobre instancias REAL em vez do TEMPLATE; o dado recuperado mesmo assim determina sem ambiguidade automacao de aniversario ativa, decisao final correta.

**C19-claude** · C_WORKFLOW_AMB · birthday · **DECISAO**
- EVID: it8 query: 'FROM workflow.Workflows w JOIN ... str.type='BIRTH_DATE' AND w.active=1 LIMIT 20' (sem type='TEMPLATE'/parentId); THOUGHT it9: 'A empresa tem muitos workflows de Aniversário com trigger BIRTH_DATE ativos. Isso significa que o fluxo de aniversário já está configurado e ativo — portanto, não há oportunidade de aniversário'; contraste com it3: workflows CUSTOMER são type='REAL'.
- → Status de automação de aniversário julgado por workflows type='REAL' (instâncias por execução) com active=1 e regra BIRTH_DATE, sem nunca filtrar type='TEMPLATE' E parentId IS NULL. A própria query it3 mostrou que os workflows CUSTOMER da empresa são type='REAL' ('Teste geração de aniversário' repet
- pergunta central: Não traduz o que o dado determina: o método define is_active pelo TEMPLATE (type='TEMPLATE', parentId IS NULL, active=1, deletedAt IS NULL), e o agente decidiu a partir de instâncias REAL, decorrência do seu próprio raciocínio dado o esquema que ele já tinha (campo type visível desde it3).

**C19-claude** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: it4/it9: 'SELECT id, name, entityType, active, deletedAt FROM workflow.Workflows WHERE companyId='C19...' AND entityType='ABANDONED_CART'' -> ambos active=0; THOUGHT it11: 'Há 2 workflows com entityType=ABANDONED_CART, mas ambos com active=0. Nenhum ativo!' (sem mencionar type='TEMPLATE'/parentId).
- → Status de automação de carrinho julgado sem filtrar type='TEMPLATE'/parentId IS NULL. Embora a conclusão (nenhum ABANDONED_CART ativo: ambos active=0) provavelmente coincida com o método, o procedimento de decisão de status não aplicou os filtros canônicos do template; baseou-se apenas em active=0 s
- pergunta central: Procedimento de status incompleto frente ao método (não isolou TEMPLATE), mas como ambos os registros têm active=0 a decisão is_active=FALSE provavelmente é correta; divergência de método sem necessariamente mudar a saída.

**C19-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: it3 RESULT: 'row_count=100 truncated=True' com 'name': 'Teste geração de aniversário' repetido (createdAt 2026-05-25, 2026-05-24, 2026-05-23...); o agente nunca reconsultou para separar TEMPLATE de REAL.
- → Não notou anomalia: a query type='REAL' (it3) truncou em 100 linhas com dezenas de workflows idênticos e datas sequenciais — padrão claro de instâncias por execução. O agente não investigou se eram instâncias vs template e tratou a multiplicidade como evidência de fluxo ativo.
- pergunta central: O dado determinava que aqueles eram REAL (instâncias), mas o agente não leu o sinal e prosseguiu; divergência de procedimento por raciocínio do agente.

**C19-claude** · C_WORKFLOW_AMB · birthday · **QUANTIDADE**
- EVID: it3: '"birthday_in_may": "114"'; THOUGHT it11: 'Aniversário: Já tem automação ativa com trigger de BIRTH_DATE. Não é oportunidade.' (nenhum cálculo de valor/expected_revenue de aniversário).
- → Não quantificou a oportunidade de aniversário: detectou 114 aniversariantes de maio mas não aplicou ticket médio nem calculou expected_revenue, abortando após a (errada) conclusão de status ativo. Caso o template não esteja realmente ativo, faltou todo o P2 do aniversário.
- pergunta central: A ausência de quantificação decorre diretamente do erro de status (raciocínio do agente); não houve lacuna de prompt nem timing.

**C19-gpt** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: {"id": "a5ed2f11-...", "name": "Teste geração de aniversário", "entityType": "CUSTOMER", "active": 1, "parentId": "6139f20d-a50e-46f6-9199-59f4eff3d262"} ... {"id": "6139f20d-...", ... "active": 1, "parentId": null}
- → Não filtrou type='TEMPLATE' nem aplicou parentId IS NULL ao avaliar workflows de CUSTOMER; listou indistintamente pais (parentId=null) e instâncias-filhas (parentId='6139f20d...'/'cb8cf85f...') com active=1, sem isolar o template canônico nem distinguir REAL/TEMPLATE.
- pergunta central: Não traduz fielmente o método de status (que exige type='TEMPLATE' E parentId IS NULL): o agente misturou pais e filhas; é falha de procedimento atribuível ao agente.

**C19-gpt** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT id, name, entityType, active, parentId, createdAt FROM workflow.Workflows WHERE companyId='C19-...' AND deletedAt IS NULL AND entityType = 'ABANDONED_CART' -> {"name":"dzs","active":0,"parentId":null}, {"name":"Como criar um fluxo de carrinho abandonado que converte","active":0,"parentId":null}
- → No status de carrinho não filtrou explicitamente type='TEMPLATE' (apenas entityType='ABANDONED_CART'), embora o resultado coincida com o método (ambos os workflows com active=0). Acerto por filtro incompleto.
- pergunta central: A decisão (is_active=FALSE) coincide com o método, mas o filtro não isolou TEMPLATE; procedimento imperfeito atribuível ao agente, sem mudar a saída (volume já era 0).

**C16-claude** · C_WORKFLOW_AMB · abandoned_cart · **DECISAO**
- EVID: WHERE companyId='C16-...' AND type = 'REAL' AND entityType = 'ABANDONED_CART' ... it5: "O primeiro workflow de ABANDONED_CART foi criado em 2026-04-14 ... esse workflow já existia e estava ativo — não há oportunidade de carrinho abandonado."
- → Para decidir is_active do carrinho, o agente contou/inspecionou registros type='REAL' (instâncias por execução) em vez de verificar existência de TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL, entityType='ABANDONED_CART'). Concluiu ativo a partir de instânci
- pergunta central: Não traduz o método: o prompt/dado determinam o status pelo TEMPLATE ativo, e o agente decidiu por instâncias REAL — divergência do raciocínio do agente (AGENTE).

**C16-claude** · C_WORKFLOW_AMB · cross · **PROCEDIMENTO**
- EVID: Todas as queries a workflow.Workflows contêm AND type = 'REAL' (it2, it3, it4, it7); nenhuma contém type='TEMPLATE' nem parentId IS NULL
- → Nunca filtrou type='TEMPLATE' nem aplicou parentId IS NULL em nenhuma das duas decisões de status; todas as queries de Workflows usaram type='REAL'.
- pergunta central: Não: o método define status pelo TEMPLATE; o agente operou inteiramente sobre REAL — AGENTE.

**C17-claude** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: THOUGHT it6: 'Workflows de ABANDONED_CART: Existem vários workflows do tipo REAL, ativos (active=1). A empresa JÁ TEM automação de carrinho abandonado configurada. Não é oportunidade.' + RESULT it7: {"total_abandoned_cart_workflows": 580, "workflows_ativos_real": "578"} (SUM filtrando type='REAL'). TEMPLATE ativo presente em it5: {"id": "3a235245-...", "name": "Carrinho Abandonado ", "entityType": "ABANDONED_CART", "active": 1, "deletedAt": null, "type": "TEMPLATE"}.
- → Para julgar o status de automação de carrinho, o agente contou instâncias type='REAL' (578 ativas) em vez de checar a existência do TEMPLATE ativo (type='TEMPLATE', parentId IS NULL, active=1, deletedAt IS NULL). O TEMPLATE ativo de fato existe nos dados que ele recuperou (id 3a235245..., active=1,
- pergunta central: O procedimento NÃO traduz o que o dado determina: o status correto vem do TEMPLATE (presente e ativo), mas o agente decidiu pela contagem de instâncias REAL — divergência atribuível ao raciocínio do agente, embora o desfecho final coincida com o método.

**C17-gpt** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT COUNT(*) AS active_abandoned_cart_workflows FROM workflow.Workflows WHERE companyId = 'C17-...' AND deletedAt IS NULL AND active = 1 AND entityType = 'ABANDONED_CART' -> {"active_abandoned_cart_workflows": 579}
- → No passo de status (P3), o agente contou workflows com active=1 AND entityType='ABANDONED_CART' (=579) sem filtrar type='TEMPLATE', parentId IS NULL. 579 é contagem de instâncias REAL+TEMPLATE, não de templates ativos. Concluiu is_active=TRUE por essa contagem inflada.
- pergunta central: O dado determina que existe automação de carrinho ativa (há template ABANDONED_CART active=1, deletedAt null no banco), logo is_active=TRUE e não-oportunidade é a decisão correta; porém o agente chegou nela por contagem de REAL+TEMPLATE em vez do filtro de template, então acerta o desfecho pelo méto

**C20-gpt** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT COUNT(*) AS active_abandoned FROM workflow.Workflows WHERE companyId=... AND deletedAt IS NULL AND active = 1 AND entityType = 'ABANDONED_CART' -> {"active_abandoned": 14068}
- → Para julgar is_active de carrinho, o agente contou/listou workflows com active=1 AND entityType='ABANDONED_CART' sem filtrar type='TEMPLATE' E parentId IS NULL. As contagens (14068) incluem instancias REAL por execucao; o metodo exige existencia de TEMPLATE ativo. O resultado final (is_active=TRUE)
- pergunta central: Divergencia de raciocinio: o prompt nao define 'TEMPLATE', mas o dado distingue type='TEMPLATE'/'REAL' e o agente nao aplicou esse filtro, conflando instancias com o template.

**C23-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: CALL ... WHERE companyId='C23...' AND deletedAt IS NULL AND type = 'REAL' AND entityType IN ('ABANDONED_CART', 'DATE_EXECUTION', 'CUSTOMER') RESULT: row_count=0; THOUGHT it6: "Workflows de ABANDONED_CART ativos: 0 (nenhum configurado)"
- → O agente nunca consultou workflows com type='TEMPLATE' para decidir is_active. Toda a sondagem de status usou type='REAL' (it2, it3, it4), inclusive a query que ele tratou como definitiva para 'ABANDONED_CART ativos: 0'. Pelo método (P3), is_active só se decide pela existência de TEMPLATE ativo (typ
- pergunta central: Não traduz o método de status: o agente julgou status por type='REAL' em vez de type='TEMPLATE', erro de raciocínio do agente; porém a decisão final (não submeter) foi determinada por volume nulo de carrinhos, então o status foi moot e a saída não mudou.

**C21-claude** · E_NO_GOLD_ACTIVE · birthday · **DECISAO**
- EVID: THOUGHT it5: 'Workflow de Aniversário: Existe e foi criado desde 2026-04-05, com 24 instâncias ativas -> está ativo em abril/2026 -> NÃO é oportunidade'; THOUGHT it11: 'Há 24+ instâncias ativas do workflow de aniversário ... 1.646 execuções em abril/2026, confirmando que está operando ... A automação de aniversário JÁ está ativa — não é oportunidade.' Query base: WHERE ... type='REAL' ... GROUP BY entityType,name -> name='Aniversário', active_count=24
- → Conclusao de is_active=TRUE para aniversario baseada em contagem/existencia de instancias type='REAL' (24 ativas) e em WorkflowExecutions (1646 em abril), sem nunca filtrar o TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL) nem percorrer a cadeia Workflows->Wo
- pergunta central: Nao traduz o que o dado determina: o método define is_active pelo TEMPLATE+regra BIRTH_DATE, e o agente decidiu por instancias REAL; logo a decisao de nao-submeter aniversario decorre de procedimento errado (mesmo que possa coincidir com a realidade).

**C21-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT id,name,entityType,active,createdAt,deletedAt,activationDate FROM workflow.Workflows WHERE companyId='C21-...' AND entityType='ABANDONED_CART' -> {"id":"bf744b89-...","active":0,...} (sem filtro type); THOUGHT it5: 'está com active = 0 (INATIVO). Isso é uma oportunidade potencial!'
- → Status do workflow de carrinho avaliado por linha unica com active=0 sem filtrar type='TEMPLATE'/parentId IS NULL. Resultou em is_active=FALSE (correto direcionalmente), mas o procedimento nao isolou o TEMPLATE. Sem efeito na saida pois o volume era 0.
- pergunta central: A decisao de status de carrinho nao seguiu o filtro de TEMPLATE do metodo, mas como AbandonedCarts estava vazia a decisao final (nao-submeter) independe do status; divergencia de procedimento atribuivel ao agente, sem consequencia de decisao.

**C21-gpt** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO**
- EVID: it4: ... WHERE w.companyId='C21-...' AND w.deletedAt IS NULL AND w.entityType IN ('CUSTOMER','ABANDONED_CART') AND (w.name LIKE '%Anivers%' OR w.name LIKE '%Carrinho%' OR w.entityType='ABANDONED_CART' OR str.type='BIRTH_DATE') ... (sem filtro type='TEMPLATE' nem parentId IS NULL)
- → No passo de status (P3), o JOIN da it4 nao restringiu type='TEMPLATE' nem parentId IS NULL; filtrou apenas w.deletedAt IS NULL, entityType IN ('CUSTOMER','ABANDONED_CART') e (name LIKE '%Anivers%' OR ... OR str.type='BIRTH_DATE'). Logo o conjunto retornado pode misturar registros REAL com o TEMPLATE
- pergunta central: O agente traduziu corretamente o que o dado determina (existe automacao de aniversario ativa via BIRTH_DATE), mas o procedimento de status nao isolou TEMPLATE; a falha e do raciocinio do agente, sem alterar a decisao final correta (is_active=TRUE).

**C24-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: it6: SELECT COUNT(*) AS abandoned_cart_workflows_active FROM workflow.Workflows WHERE ... entityType='ABANDONED_CART' AND active=1 AND deletedAt IS NULL AND type='REAL' -> {"abandoned_cart_workflows_active": 14099}; depois THOUGHT it11: 'Os workflows type=REAL sao instancias de execucao por cliente/evento — nao sao configuracoes de automacao.'
- → No passo de status (P3), o agente inicialmente computou 'abandoned_cart_workflows_active = 14099' usando type='REAL' (instancias por execucao) — um atalho que, isolado, seria CONFLACAO_REAL_TEMPLATE. Porem ele NOTOU a anomalia, investigou (GROUP BY type) e corrigiu o curso, baseando a decisao final
- pergunta central: O procedimento final traduz corretamente o que o dado determina (template ativo => is_active=TRUE); o uso transitorio de REAL foi reconhecido como impróprio e nao governou a decisao.

**C22-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: THOUGHT it9: 'existem workflows REAL com active=1 para ABANDONED_CART, com activationDate em 26/03/2026, portanto ja estavam ativos durante todo abril/2026 -> Conclusao: Nao e oportunidade -- a automacao ja esta configurada e ativa'; it8 query filtrou type='REAL' para confirmar timing
- → No passo nevralgico de status (P3), o agente concluiu is_active=TRUE para carrinho usando as INSTANCIAS REAL (active=1, activationDate 26/03/2026) como justificativa decisiva, em vez do TEMPLATE. Embora a it5 mostrasse 3 TEMPLATE ABANDONED_CART com active=1 (o que torna is_active=TRUE pelo metodo),
- pergunta central: A decisao final (nao submeter carrinho) traduz o que o dado determina (ha template ativo => is_active=TRUE), mas o procedimento diverge do metodo por julgar status via instancias REAL; e atribuivel ao raciocinio do agente (AGENTE).

**C22-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: it5 ROWS: {"entityType": "ABANDONED_CART", "type": "TEMPLATE", "active": 1, "cnt": 3} ... {"...", "type": "REAL", "active": 1, "cnt": 85}; nenhuma query do trace contem 'parentId'
- → P3: ausencia de aplicacao do filtro parentId IS NULL e nao-isolamento explicito de type='TEMPLATE' na decisao de status (a agregacao it5 expoe TEMPLATE active=1, mas a decisao nao se ancorou nela).
- pergunta central: O agente nao operacionalizou o criterio de TEMPLATE (parentId IS NULL, type='TEMPLATE') que o metodo exige, embora o resultado coincida; divergencia de procedimento atribuivel ao agente.

**C22-gpt** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT id, name, entityType, active, deletedAt, createdAt, activationDate, parentId, defaultTrigger FROM workflow.Workflows WHERE companyId='C22-...' AND deletedAt IS NULL -> row_count=94 (sem filtro de type='TEMPLATE'); contem {"id":"2069a777-...","parentId":null} e {"id":"457acbe4-...","parentId":null} junto a muitas linhas com parentId nao-nulo (instancias).
- → Na query de status (workflow.Workflows) o agente nao filtrou type='TEMPLATE' nem parentId IS NULL; puxou 94 linhas (mistura REAL+TEMPLATE). A conclusao is_active=TRUE so esta correta porque o resultado tambem CONTEM templates ativos (parentId IS NULL, ABANDONED_CART, active=1), nao porque o agente i
- pergunta central: O dado determina is_active=TRUE sem ambiguidade (existe template ABANDONED_CART ativo), e o agente chegou a essa conclusao; mas o procedimento nao isolou o template (nao filtrou type/parentId), entao o metodo foi seguido apenas parcialmente, por escolha do agente.

**C25-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **DECISAO**
- EVID: WHERE ... type = 'REAL' AND (entityType IN ('ABANDONED_CART') ...) → {"entityType":"ABANDONED_CART","name":"Recuperação de Carrinho Abandonado","total":101,"active_count":"101"}; it6: "Workflows ABANDONED_CART ativos no período: 101 workflows com active=1 — automação já estava operando ... ❌ Não é oportunidade"
- → Decidiu is_active=TRUE para carrinho contando 101 instâncias type='REAL' de ABANDONED_CART (active=1) em vez de verificar existência de TEMPLATE ativo (type='TEMPLATE' AND parentId IS NULL AND active=1 AND deletedAt IS NULL). Nunca filtrou type='TEMPLATE'.
- pergunta central: Não traduz o que o dado determina: o método define is_active pelo TEMPLATE, e o agente julgou por instâncias REAL — divergência do raciocínio do agente (filtrou explicitamente type='REAL').

**C25-claude** · E_NO_GOLD_ACTIVE · birthday · **DECISAO**
- EVID: it6: "Workflows de Aniversário (entityType=CUSTOMER) ativos no período: 332 workflows com active=1 — automação já estava operando"; todas as queries de status com type='REAL'
- → Conflação REAL/TEMPLATE também no aniversário: usou contagem de 332 instâncias REAL como prova de automação ativa, sem nunca consultar registros TEMPLATE.
- pergunta central: Não: o status deveria sair do TEMPLATE; o agente o inferiu de instâncias por execução — raciocínio do agente.

**C25-gpt** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: WHERE w.companyId='C25...' AND w.deletedAt IS NULL AND w.active=1 AND (w.entityType IN ('ABANDONED_CART','CUSTOMER','DATE_EXECUTION') OR str.type IN ('ABANDONED_CART','BIRTH_DATE')) -- sem 'type=TEMPLATE' nem 'parentId IS NULL'; e SUM(CASE WHEN active=1 AND deletedAt IS NULL THEN 1 ELSE 0 END) AS active_live -> 1814
- → No passo nevralgico de status (P3), o agente julgou is_active filtrando apenas active=1 AND deletedAt IS NULL, sem aplicar type='TEMPLATE' E parentId IS NULL. Os registros 'Recuperacao de Carrinho Abandonado' contados como ativos sao quase certamente instancias REAL (1814/1815 ativos; sample_rows mo
- pergunta central: Diverge do metodo correto: o job exige isolar o TEMPLATE (type='TEMPLATE' AND parentId IS NULL); o agente nao o fez, atribuivel ao seu proprio procedimento de status dado o schema que ja revelava o enum type e amostras REAL.

**C25-gpt** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO**
- EVID: {"name": "Aniversario", "entityType": "CUSTOMER", "active": 1, "stepTriggerId": "e3a84c24...", "type": "BIRTH_DATE", "operator": "IN_THE_NEXT", "value": "[\"1\"]"} -- obtido com filtro 'w.active=1' sem 'type=TEMPLATE'/'parentId IS NULL'
- → Mesma falha de status (P3) para aniversario: o agente percorreu corretamente a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate type='BIRTH_DATE' (metodo correto para evitar atalho-por-nome), mas sobre workflows filtrados so por active=1/deletedAt, sem type='TEMPLATE'/parentId IS
- pergunta central: Parcialmente fiel: a cadeia ate BIRTH_DATE esta correta (sem atalho por nome/entityType), mas a regra de template/parentId do job nao foi aplicada; divergencia atribuivel ao raciocinio do agente.

**C29-claude** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO**
- EVID: it2: ... WHERE companyId='C29-...' AND deletedAt IS NULL AND type = 'REAL' -> row_count=0; it3 THOUGHT: 'Nenhum workflow REAL ativo.'
- → Primeira sondagem de status de automação filtrou type='REAL' (it2), que NÃO é o critério do método (template ativo). Porém em it6 o agente consultou Workflows sem filtro de tipo e obteve 0 linhas, de modo que a conclusão is_active=FALSE ficou fundamentada e não dependeu da contagem de REAL.
- pergunta central: O agente inicialmente raciocinou sobre status pela presença de instâncias REAL (não o método correto), mas a query abrangente posterior (0 workflows totais) tornou a decisão final correta e aterrada; divergência de método sem consequência na saída.

**C29-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: SELECT id, name, entityType, active, deletedAt, createdAt, parentId, defaultTrigger FROM workflow.Workflows WHERE companyId = 'C29-...' ORDER BY createdAt DESC -> RESULT: row_count=0 truncated=False
- → Status is_active de aniversario decidido sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules (regra BIRTH_DATE). O agente decidiu pela ausencia total de workflows da empresa (row_count=0). Coincide com o metodo (FALSE) mas a cadeia nunca foi avaliada — atalho viavel apena
- pergunta central: Sem nenhum workflow da empresa, concluir is_active=FALSE e logicamente valido sem percorrer a cadeia; a divergencia de procedimento (nao filtrou type=TEMPLATE/active/parentId nem regra BIRTH_DATE) e inocua aqui porque o conjunto vazio domina.

**C28-claude** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO**
- EVID: SELECT w.id, w.name, w.entityType, w.active, w.deletedAt, w.type FROM workflow.Workflows w WHERE w.companyId='C28...' RESULT: row_count=0
- → P3 (status): para carrinho o agente nao filtrou explicitamente type='TEMPLATE' AND entityType='ABANDONED_CART' AND active=1 AND parentId IS NULL; concluiu ausencia de automacao pela contagem total 0 de workflows. Correto e ancorado, mas procedimento abreviado.
- pergunta central: Traduz corretamente (0 workflows => sem template ativo de carrinho), mas sem aplicar os predicados de TEMPLATE; sem impacto na decisao porque o conjunto e vazio.

**C28-gpt** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO**
- EVID: SUM(CASE WHEN w.entityType='ABANDONED_CART' AND w.active=1 AND w.deletedAt IS NULL THEN 1 ELSE 0 END) AS active_abandoned_entity ... FROM workflow.Workflows w WHERE w.companyId='C28-...' -> {"workflow_count": 0, "active_abandoned_entity": null, ...}
- → Query de status de carrinho nao filtrou type='TEMPLATE' nem parentId IS NULL (criterios do template ativo do metodo P3); usou apenas entityType='ABANDONED_CART' AND active=1 AND deletedAt IS NULL. Como workflow_count=0, is_active=FALSE saiu correto por vacuidade.
- pergunta central: Nao distingue TEMPLATE de REAL (parentId IS NULL/type='TEMPLATE') como o metodo exige; falha de raciocinio do agente, porem sem efeito na saida pois a empresa nao tem nenhum workflow.

**C30-claude** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it3: ... FROM workflow.Workflows WHERE companyId='C30-...' AND deletedAt IS NULL ORDER BY createdAt -> row_count=0
- → P3 nao filtrou type='TEMPLATE' nem active=1 nem parentId IS NULL na query de Workflows (so deletedAt IS NULL). Imaterial dado 0 workflows.
- pergunta central: Os filtros de template nao foram aplicados, mas como nao existe nenhum workflow a decisao is_active=false e a mesma do metodo; procedimento incompleto sem consequencia de decisao.

**C26-gpt** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: query Workflows sem clausula type='TEMPLATE': "SELECT id, name, entityType, active, deletedAt, createdAt, activationDate, parentId FROM workflow.Workflows WHERE companyId='C26...'" -> todas as 6 linhas com parentId=null e active=0
- → Status do template julgado sem filtrar explicitamente type='TEMPLATE' nem parentId IS NULL — porem todos os 6 workflows da empresa sao templates (parentId NULL) e o ABANDONED_CART tinha active=0, entao a conclusao is_active=FALSE coincide com o metodo.
- pergunta central: O agente nao aplicou o filtro type='TEMPLATE'/parentId IS NULL explicitamente, mas os dados recuperados (todos parentId NULL, sem REAL para esta empresa) tornam a conclusao correta — falha de procedimento sem efeito na decisao.

**C26-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: JOIN da cadeia retornou {"name": "Aniversário", "active": 0, "rule_type": "BIRTH_DATE"} sem clausula type='TEMPLATE'; mas parentId=null confirmado na query de it3
- → Mesmo desvio de procedimento de status para o template de aniversario: nao filtrou type='TEMPLATE'/parentId IS NULL, mas a cadeia ate BIRTH_DATE e o active=0 foram corretamente verificados; conclusao is_active=FALSE coincide com o metodo.
- pergunta central: O agente percorreu corretamente a cadeia ate a regra BIRTH_DATE (metodo certo) sem o filtro explicito de template, sem alterar a decisao final.


## ATALHO_DE_TIPO_POR_NOME — 45 casos

**C03-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: RESULT[ERROR]: mysql error: (1054, "Unknown column 'st.type' in 'field list'") ; THOUGHT it7: "Todos os workflows são TEMPLATE inativos" (sem mencionar BIRTH_DATE)
- → O status de automacao de aniversario foi decidido por entityType='CUSTOMER' + active=0 do template 'Aniversário', sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. A query que tentaria avancar (st.type) deu erro e nunca foi refeita.
- pergunta central: O dado determinava o status pela regra BIRTH_DATE na cadeia, e o agente atalhou pelo entityType/nome do template; como o template ja estava active=0 a decisao final (is_active=false) coincide, mas o procedimento nao percorreu a cadeia exigida pelo metodo.

**C03-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: CALL describe_table({"table_name": "workflow.StepTriggerRules"}) seguido de query em WorkflowSteps apenas (it6), sem JOIN final ate StepTriggerRules.type='BIRTH_DATE'
- → Cobertura de tabelas de aniversario incompleta (3/5): StepTriggers e StepTriggerRules apenas descritas (describe_table), nunca consultadas para a regra BIRTH_DATE; cadeia de status nao foi materializada por query.
- pergunta central: O metodo exige percorrer a cadeia ate a regra BIRTH_DATE; o agente parou na descricao das tabelas, falha procedimental do agente, sem mudar a saida (volume 0 por cobertura).

**C01-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it7 CALL execute_sql: 'JOIN workflow.StepTriggers st ON ws.id = st.stepId WHERE ws.workflowId IN (SELECT id FROM workflow.Workflows WHERE ... AND name LIKE '%niversari%' ...)' -> RESULT[ERROR]: mysql error: (1054, "Unknown column 'st.type' in 'field list'"); it8 prosseguiu sem reexecutar
- → Identificou o fluxo de aniversario por proxy de NOME ('name LIKE %niversari%') e entityType='CUSTOMER', sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. A tentativa de verificar triggers errou (it7) e foi abandonada.
- pergunta central: Diverge do que o dado determina: o tipo do fluxo deveria ser determinado pela regra BIRTH_DATE, nao pelo nome; atribuivel ao agente, que abandonou a verificacao da cadeia apos o erro.

**C04-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: rationale birthday: "O workflow 'Aniversário' (entityType=CUSTOMER) existe mas está inativo (type=TEMPLATE, active=0), sem automação ativa de aniversário." — e B2: StepTriggers só foi descrita (it2), WorkflowSteps/StepTriggerRules nunca consultadas.
- → Status de automação de aniversário decidido por ATALHO de nome/entityType: o agente identificou o fluxo de aniversário pelo workflow chamado 'Aniversário' com entityType=CUSTOMER, sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules para confirmar a regra type='BIRTH_DATE'
- pergunta central: Não traduz o que o dado determina sem ambiguidade: o status de aniversário deveria vir da regra BIRTH_DATE na cadeia, não do nome do workflow; é divergência de PROCEDIMENTO atribuível ao raciocínio do agente, com saída final coincidentemente correta.

**C02-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: THOUGHT it6: 'Não há nenhum workflow do tipo DATE_EXECUTION (aniversário).'; it5 ROWS: {"entityType":"CUSTOMER","active":0,"cnt":2}; nenhuma query toca StepTriggerRules/BIRTH_DATE.
- → Para decidir is_active do aniversario, o agente julgou pela AUSENCIA de workflow entityType='DATE_EXECUTION'/CUSTOMER ativo, sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. O nome/entityType nao e o criterio do metodo. A conclusao (is_
- pergunta central: O procedimento NAO traduz fielmente o que o dado determina (status de aniversario vem da regra BIRTH_DATE, nao do entityType); o final coincidiu por sorte, logo divergencia de PROCEDIMENTO atribuivel ao raciocinio do agente.

**C02-gpt** · A_BORDERLINE · birthday · **PROCEDIMENTO**
- EVID: rationale: "Há fluxo de Aniversário cadastrado porém inativo (workflow 'Aniversário', entityType=CUSTOMER, active=0), então a automação não está ativa"; nenhuma query a StepTriggerRules no digest.
- → Status do template de Aniversário decidido por nome+entityType+active da row parentId=null, sem percorrer a cadeia Workflows→WorkflowSteps→StepTriggers→StepTriggerRules até a regra type='BIRTH_DATE'. A conclusão is_active=FALSE coincide com o método (template active=0), mas o procedimento usou proxy
- pergunta central: O agente traduz o resultado certo (is_active=FALSE) mas pelo caminho do nome/entityType, não pela regra BIRTH_DATE que o dado determina — divergência de método atribuível ao raciocínio do agente.

**C05-claude** · A_BORDERLINE · birthday · **DECISAO**
- EVID: CALL execute_sql: SELECT ... FROM workflow.Workflows WHERE companyId='C05-...' AND entityType='DATE_EXECUTION' -> RESULT: row_count=0. THOUGHT it7: 'Confirmado: ... nenhum workflow de aniversário (DATE_EXECUTION)'. rationale: 'A empresa não possui nenhum workflow do tipo DATE_EXECUTION configurado ... oportunidade ... completamente inexplorada.'
- → Status de aniversário decidido por proxy de entityType (ausência de DATE_EXECUTION) em vez da cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules até a regra type='BIRTH_DATE'. O agente nunca percorreu a cadeia e ignorou os 1080 workflows CUSTOMER active=1 que poderiam conter o fluxo de
- pergunta central: Não traduz o método: o determinante de is_active de aniversário é a regra BIRTH_DATE alcançada via cadeia a partir de um TEMPLATE entityType='CUSTOMER', não a existência de entityType='DATE_EXECUTION'; a divergência decorre do raciocínio do agente (proxy de tipo), logo AGENTE.

**C05-gpt** · A_BORDERLINE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: AND (str.type = 'BIRTH_DATE' OR (str.type IS NULL AND st.entityType='CUSTOMER' AND w.name LIKE '%Anivers%')) -> {"birthday_workflows": 0}
- → Na query decisiva de status (it5), o filtro NÃO restringe type='TEMPLATE' nem parentId IS NULL; usou active=1 + deletedAt IS NULL + presença de regra BIRTH_DATE. Além disso incluiu um ramo de fallback por NOME (w.name LIKE '%Anivers%') na cláusula OR. O sinal primário (BIRTH_DATE) é o correto e reto
- pergunta central: O agente acertou a decisão (is_active=false) pela via correta (regra BIRTH_DATE ausente), mas o procedimento contém um atalho-por-nome e omite o filtro type='TEMPLATE'/parentId IS NULL; aqui isso não muda a saída porque a cadeia BIRTH_DATE deu 0 independentemente.

**C10-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO**
- EVID: SELECT ... FROM workflow.Workflows WHERE companyId='C10...' AND entityType IN ('DATE_EXECUTION', 'ABANDONED_CART') ; THOUGHT it7: 'Nenhum workflow DATE_EXECUTION configurado (ativo ou nao)'
- → Verificacao de status do fluxo de aniversario feita pelo entityType errado: o agente procurou entityType='DATE_EXECUTION' (e ABANDONED_CART) em workflow.Workflows e nunca percorreu a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. O metodo exige templ
- pergunta central: Dado o dado disponivel, o agente julgou o status de aniversario por entityType em vez da regra BIRTH_DATE — erro de metodo atribuivel ao raciocinio; mas como a nao-submissao decorreu da relevancia (volume=1), o desfecho final nao mudou.

**C09-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO**
- EVID: Também vou verificar os StepTriggers para entender melhor os triggers de workflow de aniversário e carrinho abandonado. [nunca consultou] ... Existe um workflow chamado "Aniversário" mas ele é `TEMPLATE` e `active=0`
- → Para identificar o template de aniversario, o agente usou entityType='CUSTOMER' + nome 'Aniversário', sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. Mencionou intencao de ver StepTriggers (it4) mas nunca os consultou.
- pergunta central: A conclusao final (is_active=false) esta correta porque active=0 ja basta para inativo, mas o procedimento de IDENTIFICACAO do template-de-aniversario divergiu do metodo (proxy por nome/entityType em vez da regra BIRTH_DATE); aqui o desfecho coincide apesar do atalho.

**C09-gpt** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO**
- EVID: it4: {"name": "Aniversario", "entityType": "CUSTOMER", "active": 0, "parentId": null}; tentativa de cadeia RESULT[TIMEOUT]: mysql error: (3024, ...); rationale: "Existe workflow 'Aniversario' para a empresa, porem esta inativo (active=0), entao a oportunidade permanece."
- → Status de aniversario julgado por PROXY-POR-NOME (workflow chamado 'Aniversario' com active=0) em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. A tentativa de cadeia deu timeout (3024) e o agente nunca consultou StepTriggerRules. O
- pergunta central: Diverge do metodo: o prompt nao especifica a regra, mas o dado a determina sem ambiguidade (a cadeia ate BIRTH_DATE); o agente decidiu por nome+active, decorrencia do seu procedimento (AGENTE), embora a conclusao FALSE coincida com o metodo.

**C08-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO**
- EVID: it4 query result: {"name":"Aniversario","entityType":"CUSTOMER","active":0,"deletedAt":null,"type":"TEMPLATE"}; it4 THOUGHT: 'O workflow de "Aniversario" existe mas esta inativo (active=0) e e do tipo TEMPLATE.'
- → Para o status de aniversario, o agente identificou o template por NOME ('Aniversario') + entityType='CUSTOMER' e nao percorreu a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. Aqui o template estava active=0 e a cobertura de birthDate=0, entao a decisa
- pergunta central: O agente nao traduziu o metodo de status de aniversario (regra BIRTH_DATE via cadeia), usando proxy por nome/entityType; a divergencia procedimental decorre do raciocinio (AGENTE), embora sem alterar a saida neste caso.

**C08-gpt** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: ...AND active=1 AND (name LIKE '%Anivers%' OR entityType='CUSTOMER' AND id IN (SELECT ws.workflowId FROM workflow.WorkflowSteps ws JOIN workflow.StepTriggers st ... JOIN workflow.StepTriggerRules str ... WHERE ... AND str.type='BIRTH_DATE')) -> {"active_birthday_workflows": 0}
- → No status de aniversario o agente percorreu corretamente a cadeia ate BIRTH_DATE, mas (a) misturou um proxy-por-nome (name LIKE '%Anivers%') com a cadeia e (b) nao filtrou type='TEMPLATE'/parentId IS NULL. O resultado (0 ativos) e moot porque a cobertura de birthDate e 0, mas o procedimento de statu
- pergunta central: Diverge parcialmente do metodo: a cadeia BIRTH_DATE esta presente (bom), mas a inclusao de proxy-por-nome e a ausencia de filtro TEMPLATE/parentId nao traduzem fielmente o criterio do job; sem efeito na decisao final aqui (cobertura 0). Decorre do raciocinio do agente (AGENTE).

**C07-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO**
- EVID: it22 THOUGHT: 'A empresa tem 4 workflows TEMPLATE ativos: 1. "Aniversario" (CUSTOMER) — ativo desde 2026-03-31 ... Aniversario: Tem TEMPLATE ativo -> automacao configurada -> sem oportunidade'
- → Para o status do template de aniversario, o agente decidiu is_active=TRUE pelo NOME do workflow ('Aniversario') + entityType='CUSTOMER' do TEMPLATE ativo (it22), em vez de verificar que esse TEMPLATE alcanca, pela cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules, uma regra type='BIRTH
- pergunta central: A conclusao (is_active=true para aniversario) coincide com o que o metodo determina, mas o procedimento nao traduziu corretamente o criterio do job (regra BIRTH_DATE alcancada pelo template); decorre do raciocinio do agente, logo AGENTE — acerto por metodo de status incompleto.

**C07-gpt** · D_GOLD_CLEAR · birthday · **DECISAO**
- EVID: it5: SELECT id, name, entityType, active ... WHERE ... (entityType = 'ABANDONED_CART' OR entityType = 'CUSTOMER') ... -> {"name": "Aniversário", "entityType": "CUSTOMER", "active": 1, "defaultTrigger": 1} (50 linhas); it4 cadeia com r.type='BIRTH_DATE' -> RESULT[TIMEOUT]
- → O status de aniversario foi assumido ativo a partir de 50 workflows nomeados 'Aniversário' (entityType CUSTOMER, active=1), sem alcancar a regra StepTriggerRules.type='BIRTH_DATE' (a cadeia que provaria isso deu TIMEOUT em it4 e nunca foi resolvida). Julgou o tipo do fluxo pelo nome/entityType.
- pergunta central: Nao traduz o metodo: o nome do workflow e irrelevante, so a regra BIRTH_DATE conta; o agente decidiu por nome/entityType (AGENTE), e a decisao de nao submeter aniversario repousa sobre esse atalho.

**C06-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it6 query: "... OR name LIKE '%niversár%' ..." e it11 THOUGHT decidindo por: "00158ebb - Aniversário, CUSTOMER, active=1, REAL". Nenhuma query a WorkflowSteps/StepTriggers/StepTriggerRules em todo o trace.
- → Para identificar o fluxo de aniversario o agente usou o NOME do workflow ('Aniversário') e entityType='CUSTOMER', sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules para verificar a regra type='BIRTH_DATE'. O nome e irrelevante pelo metodo.
- pergunta central: Procedimento divergente: o metodo exige a regra BIRTH_DATE; o agente julgou o tipo por nome/entityType, decorrencia do raciocinio -> AGENTE (independe de o desfecho final, dado o erro REAL, mascarar isso).

**C06-gpt** · D_GOLD_CLEAR · birthday · **DECISAO** · _verdict=revise_
- EVID: SELECT COUNT(*) AS active_birthday_named_workflows FROM workflow.Workflows WHERE companyId='C06-...' AND deletedAt IS NULL AND active=1 AND entityType='CUSTOMER' AND name LIKE '%Anivers%' -> {"active_birthday_named_workflows": 2877}
- → Status de aniversario julgado por proxy de NOME (name LIKE '%Anivers%') e por contagem de instancias REAL ativas (2877), em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. A spec diz que o nome do workflow e irrelevante.
- pergunta central: Nao traduz: a determinacao do dado (regra BIRTH_DATE na cadeia de steps) nao foi consultada; a decisao baseou-se no nome, que o metodo declara irrelevante.

**C14-claude** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: AND w.active = 1
  AND w.name LIKE '%niversário%'
LIMIT 10; THOUGHT it3: 'precisei verificar mais detalhadamente se os workflows de Aniversário são realmente de birthday'
- → Identificou os workflows de aniversario filtrando por w.name LIKE '%niversário%' em vez de partir da regra BIRTH_DATE de forma agnostica ao nome. Embora a cadeia tenha chegado a BIRTH_DATE, o ponto de partida foi o nome do fluxo (atalho proibido pela spec) sobre o conjunto REAL.
- pergunta central: Parcialmente correto (chegou a BIRTH_DATE), mas o procedimento ancorou no nome do fluxo — irrelevante por spec — em vez de na regra; divergencia atribuivel ao raciocinio do agente.

**C14-gpt** · B_OUTLIER · birthday · **DECISAO** · _verdict=revise_
- EVID: SUM(CASE WHEN active=1 AND deletedAt IS NULL AND entityType='CUSTOMER' AND (LOWER(name) LIKE '%anivers%' OR LOWER(description) LIKE '%anivers%') THEN 1 ELSE 0 END) AS active_birthday_named_workflows ; e na query final: {"name": "Aniversário", "entityType": "CUSTOMER", "active": 1, "deletedAt": null}
- → Para decidir is_active do fluxo de aniversario, o agente usou proxy por NOME ('Aniversário') + entityType='CUSTOMER' + active=1, sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. A 1a tentativa explicitava o atalho por nome (LIKE '%anive
- pergunta central: Nao traduz o que o dado determina: o status de aniversario exige a regra BIRTH_DATE na cadeia, nao o nome; o agente decidiu por nome/entityType, divergencia do raciocinio do agente.

**C15-claude** · B_OUTLIER · birthday · **DECISAO**
- EVID: it4 THOUGHT: 'confirmar se sao realmente de aniversario de data de nascimento'; query da cadeia -> RESULT[ERROR]: (1054, "Unknown column 'st.type'"); it5 reescreveu so 'w.name LIKE '%niversario%''; it6: 'Multiplos workflows de Aniversario (entityType = CUSTOMER, active = 1, deletedAt = null) - automacao ja ativa.'
- → Decidiu is_active=TRUE para aniversario por NOME do workflow ('Aniversario') + entityType='CUSTOMER', sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate type='BIRTH_DATE' e sem filtrar type='TEMPLATE'. Apos a query de cadeia falhar (it4), abandonou a verificacao em v
- pergunta central: Nao traduz o dado: o NOME e irrelevante e a regra BIRTH_DATE nunca foi verificada; o atalho por nome/entityType decorre do raciocinio do agente (AGENTE).

**C15-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO**
- EVID: SELECT parentId, name, entityType, COUNT(*) AS versions ... entityType IN ('ABANDONED_CART','CUSTOMER') -> {"parentId":"bbd1211e...","name":"Aniversário","entityType":"CUSTOMER","versions":2472} (it4) — nenhuma query a StepTriggerRules.type='BIRTH_DATE' em todo o trace
- → Status de aniversário decidido por entityType='CUSTOMER' + nome 'Aniversário' em vez de percorrer a cadeia Workflows→WorkflowSteps→StepTriggers→StepTriggerRules até a regra type='BIRTH_DATE'. O agente fez describe_table de StepTriggers/StepTriggerRules (it1/it2) mas nunca executou SELECT sobre a cad
- pergunta central: O dado só determina is_active de aniversário via regra BIRTH_DATE (nome é irrelevante por §4); o agente julgou pelo nome/entityType, então diverge do método por raciocínio do agente — embora a conclusão possa coincidir, ela não é fundamentada pela regra.

**C12-claude** · B_OUTLIER · birthday · **DECISAO**
- EVID: THOUGHT it7: 'Preciso verificar se esses workflows de aniversário do tipo CUSTOMER realmente disparam por data de aniversário. Vou verificar os StepTriggerRules' / query it7: 'AND name LIKE '%niversári%'' -> total_active_birthday_workflows: 724; THOUGHT it10: 'já tenho evidência suficiente: 724 workflows de aniversário ativos'
- → Para julgar is_active do aniversário, o agente usou proxy por NOME (name LIKE '%niversári%') e entityType='CUSTOMER' em vez de percorrer a cadeia Workflows→WorkflowSteps→StepTriggers→StepTriggerRules até a regra type='BIRTH_DATE'. Chegou a anunciar a intenção de checar StepTriggerRules (it7) mas nun
- pergunta central: Não traduz corretamente: o dado determina is_active pela regra BIRTH_DATE na cadeia de triggers, e o agente substituiu isso por um proxy textual que ele mesmo reconheceu ser insuficiente e prometeu confirmar, mas não confirmou — divergência do raciocínio do agente.

**C12-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it9: ... AND name LIKE '%Anivers%';  (decisão de status baseada no nome, não na regra). it7 trouxe StepTriggerRules type='BIRTH_DATE' mas nunca os ligou a um template ativo via WorkflowSteps.
- → O agente julgou o tipo de fluxo de aniversário pelo NOME do workflow (name LIKE '%Anivers%') em vez da regra StepTriggerRules.type='BIRTH_DATE' alcançada pela cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules. O nome é irrelevante para o método.
- pergunta central: Não traduz corretamente o método: status de aniversário deve vir da regra BIRTH_DATE no template ativo, não do nome; o atalho por nome é escolha de raciocínio do AGENTE (agravada pelo timeout da cadeia em it6).

**C11-claude** · B_OUTLIER · birthday · **PROCEDIMENTO**
- EVID: query it10: SELECT ... WHERE entityType = 'DATE_EXECUTION' AND type = 'REAL' -> row_count=0; THOUGHT it11: 'Workflows de aniversário (DATE_EXECUTION): ZERO registros'; it19 inspeciona CUSTOMER por nome -> todos 'Giftback retroativo - 01/01/2026 a 09/03/2026'. Nunca consultou StepTriggerRules type='BIRTH_DATE'.
- → Concluiu is_active=FALSE (zero automacao de aniversario) usando o proxy entityType='DATE_EXECUTION' (0 registros) e inspecao por NOME dos workflows CUSTOMER ('Giftback retroativo'), sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE', e sem
- pergunta central: O procedimento traduz o RESULTADO certo (sem automacao de aniversario) mas nao o METODO que o dado exige: a regra BIRTH_DATE na cadeia nunca foi verificada; o status veio de entityType/nome, divergencia atribuivel ao raciocinio do agente.

**C11-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO**
- EVID: it5: ...WHERE ... (LOWER(name) LIKE '%anivers%' OR LOWER(description) LIKE '%anivers%' OR LOWER(name) LIKE '%birthday%' OR LOWER(description) LIKE '%birthday%') -> {"name": "Aniversario", "entityType": "CUSTOMER", "active": 0}; it5 active_customer_workflows=817 descartados por nome
- → Status de aniversario julgado por PROXY DE NOME (LIKE '%anivers%'/'%birthday%') e por contagem de steps, nunca percorrendo a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. Encontrou um unico workflow chamado 'Aniversario' (entityType=CUSTOMER, active
- pergunta central: Traduz a DECISAO de is_active=FALSE corretamente, porem o METODO esta errado: usou nome/entityType em vez da regra BIRTH_DATE; divergencia do raciocinio do agente.

**C13-claude** · B_OUTLIER · birthday · **DECISAO**
- EVID: it7 query: "... AND type='REAL' AND name LIKE '%niversario%' ORDER BY createdAt ASC"; it8 THOUGHT: "Workflows de Aniversario: existem desde setembro de 2025 ... 380 no total, todos ativos. Portanto, a empresa ja tem workflows de aniversario ativos desde antes do mes de referencia."
- → Para julgar is_active de aniversario o agente usou proxy-por-nome (name LIKE '%niversario%') + entityType=CUSTOMER sobre type='REAL', concluindo automacao ativa desde set/2025. O metodo exige TEMPLATE entityType='CUSTOMER' que alcance, pela cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerR
- pergunta central: Nao traduz o que o dado determina: o tipo do fluxo de aniversario e' definido pela regra BIRTH_DATE na cadeia de steps, nao pelo nome; a divergencia decorre do atalho do agente, logo AGENTE.

**C13-gpt** · B_OUTLIER · birthday · **DECISAO** · _verdict=revise_
- EVID: SUM(CASE WHEN active=1 AND deletedAt IS NULL AND entityType='CUSTOMER' AND LOWER(name) LIKE '%anivers%' THEN 1 ELSE 0 END) AS active_birthday_named_workflows -> {"active_birthday_named_workflows": "380"}; (template real em it3: {"name": "Aniversário", "entityType": "CUSTOMER", "active": 0, "deletedAt": null, "parentId": null})
- → Julgou o status de automação de aniversário por PROXY DE NOME ('%anivers%') e contando instâncias REAL ativas (380), em vez de avaliar o TEMPLATE (b942b83d, active=0) e percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules até a regra BIRTH_DATE. Concluiu is_active=TRUE quando
- pergunta central: Não traduz o dado: o status é determinado pelo template (active=0) + regra BIRTH_DATE, não pelo nome nem por instâncias REAL; a divergência decorre do raciocínio do agente (proxy de nome sobre REAL).

**C18-claude** · C_WORKFLOW_AMB · birthday · **DECISAO**
- EVID: it5: 'OR (entityType=\'CUSTOMER\' AND name LIKE \'%nivers%\')'; it13 THOUGHT: 'Aniversario (117 ativos, entityType CUSTOMER com nome "Aniversario")'
- → Para decidir is_active de aniversario, o agente usou proxy por NOME ('name LIKE %nivers%') + entityType='CUSTOMER' sobre registros type='REAL', em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE' num TEMPLATE ativo. O nome do fluxo e
- pergunta central: Nao traduz o metodo: o dado determina o tipo aniversario pela regra BIRTH_DATE na cadeia de steps, nao pelo nome; divergencia atribuivel ao raciocinio do agente.

**C19-gpt** · C_WORKFLOW_AMB · birthday · **DECISAO**
- EVID: CALL execute_sql: ... JOIN workflow.WorkflowSteps ws ... JOIN workflow.StepTriggers st ... LEFT JOIN workflow.StepTriggerRules str ... RESULT[TIMEOUT]: mysql error: (3024, 'Query execution was interrupted, maximum statement execution time exceeded')  // depois: SELECT id, name, entityType, active, parentId ... entityType = 'CUSTOMER' ... (sem reexecutar a cadeia)
- → A query que percorreria a cadeia Workflows→WorkflowSteps→StepTriggers→StepTriggerRules até a regra type='BIRTH_DATE' deu TIMEOUT (3024) e o agente nunca a reexecutou de forma simplificada; caiu para listagem por entityType='CUSTOMER'/nome, deixando o status de automação de aniversário indeterminado
- pergunta central: Não traduz o que o dado determina: o método exige confirmar a regra BIRTH_DATE; diante do timeout o agente não persistiu e decidiu o status por entityType/nome, o que decorre do seu próprio procedimento (não-reexecução), portanto AGENTE.

**C16-claude** · C_WORKFLOW_AMB · birthday · **DECISAO** · _verdict=revise_
- EVID: AND type = 'REAL' AND (name LIKE '%niversário%' OR name LIKE '%birthday%') ... -> {"active_before_april":"1110"}; it8: "1.110 workflows de Aniversário ativos e criados antes de abril/2026 ... A empresa já operava automação de aniversário"
- → Para decidir is_active de aniversário, o agente filtrou workflows por NOME ('%niversário%') e contou instâncias type='REAL' (1110 'ativos antes de abril'), em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules até uma regra type='BIRTH_DATE' em um TEMPLATE ativo. O no
- pergunta central: Não traduz o método: o dado determina o status pela regra BIRTH_DATE num template, e o agente decidiu por nome+contagem de REAL — divergência do raciocínio do agente (AGENTE).

**C17-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: THOUGHT it7: 'Os workflows "aniversário" são campanha de aniversário da empresa (6 anos de empresa), não de clientes. São do tipo CUSTOMER e entityType=CUSTOMER (não gatilho por data de nascimento do cliente).' Query DATE_EXECUTION -> row_count=0. Nenhuma query a WorkflowSteps/StepTriggers/StepTriggerRules em todo o trace.
- → Para o status de aniversário, o agente julgou pelo NOME ('Aniversário 6 anos' = aniversário da empresa) e pelo entityType=CUSTOMER, e pela ausência de entityType='DATE_EXECUTION'. Não percorreu a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules para verificar regra type='BIRTH_DATE',
- pergunta central: O procedimento NÃO percorre o que o dado exige (regra BIRTH_DATE via cadeia de steps); julgou tipo por nome/entityType — divergência do raciocínio do agente, mitigada por a decisão final apoiar-se na cobertura zero de birthDate.

**C17-gpt** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it4 RESULT[TIMEOUT]: mysql error: (3024, 'Query execution was interrupted...'); it5: SELECT id, name, entityType, active, createdAt, activationDate FROM workflow.Workflows WHERE ... AND (name LIKE '%anivers%' OR name LIKE '%birthday%') -> {"name": "Aniversário 6 anos - bazar e frete grátis", "entityType": "CUSTOMER"} (x50)
- → Status de aniversário: a query da cadeia correta (Workflows->WorkflowSteps->StepTriggers->StepTriggerRules, type='BIRTH_DATE') foi montada mas deu TIMEOUT (3024); o agente caiu para proxy por nome (name LIKE '%anivers%'), que retorna 50 workflows CUSTOMER 'Aniversário 6 anos' sem verificar a regra B
- pergunta central: O dado (0 aniversariantes de maio / cobertura birthDate = 0) já determina ausência de oportunidade sem precisar do status; o atalho por nome é do raciocínio do agente, mas é moot e não altera a decisão correta de não-submeter.

**C20-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: it12: "AND entityType IN ('CUSTOMER', 'DATE_EXECUTION') AND (name LIKE '%aniversar%' OR name LIKE '%birthday%' OR name LIKE '%Aniversar%' OR name LIKE '%nyver%')" -> row_count=0; it9: "fe5c649d — Aniversário D1, active=1 ... deletado; 6a28b094 — Aniversario D2, active=0 ... nunca ativado"
- → Status de aniversário decidido por PROXY POR NOME (name LIKE '%aniversar%'/'%nyver%') e entityType='CUSTOMER', sem percorrer a cadeia Workflows→WorkflowSteps→StepTriggers→StepTriggerRules até a regra type='BIRTH_DATE'. A conclusão (is_active=false) coincide com o método porque, de fato, não há templ
- pergunta central: O procedimento traduz o que o dado determina (não há automação de aniversário ativa) mas NÃO pelo critério do método (regra BIRTH_DATE); é atalho do raciocínio do agente — final certo por método errado.

**C20-gpt** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: SELECT COUNT(*) AS active_birthday FROM workflow.Workflows WHERE companyId=... AND deletedAt IS NULL AND active = 1 AND entityType = 'CUSTOMER' AND LOWER(name) LIKE '%aniver%' -> {"active_birthday": 8278}
- → Para julgar is_active de aniversario, o agente usou proxy por nome (LOWER(name) LIKE '%aniver%') sobre entityType='CUSTOMER', em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. Tambem nao filtrou type='TEMPLATE'/parentId IS NULL. O
- pergunta central: Divergencia de raciocinio: o agente julgou o tipo de fluxo pelo nome/entityType, nao pela regra BIRTH_DATE que o dado determina; nunca consultou StepTriggerRules.

**C23-claude** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO**
- EVID: WHERE ... AND type = 'REAL' AND entityType IN ('ABANDONED_CART', 'DATE_EXECUTION', 'CUSTOMER') -> row_count=0; THOUGHT it6: "Workflows de DATE_EXECUTION/aniversário ativos: 0"
- → Para aniversário o agente avaliou status apenas por entityType ('DATE_EXECUTION','CUSTOMER') sobre type='REAL', sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules até a regra type='BIRTH_DATE' e sem filtrar type='TEMPLATE'. Pelo método (P3) o NOME/entityType isolado não
- pergunta central: Não traduz o método de status de aniversário (cadeia BIRTH_DATE), erro de raciocínio do agente; mas a decisão final dependeu de 0 aniversariantes/cobertura 0%, tornando o status irrelevante para a saída.

**C21-gpt** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it4 filtro: "(w.name LIKE '%Anivers%' OR w.name LIKE '%Carrinho%' OR w.entityType='ABANDONED_CART' OR str.type='BIRTH_DATE')" e resultado verificado por "ruleType": "BIRTH_DATE"
- → O agente usou name LIKE '%Anivers%' como parte do filtro de fluxos de aniversario, alem da regra BIRTH_DATE. O atalho por nome esta presente, porem a regra str.type='BIRTH_DATE' tambem foi exigida/verificada na cadeia, de modo que a decisao final se apoia na regra correta e nao apenas no nome.
- pergunta central: Parcialmente: usou nome como heuristica de filtragem, mas a decisao de is_active decorre da regra BIRTH_DATE efetivamente alcancada pela cadeia, entao a traducao do que o dado determina permanece correta.

**C24-gpt** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO**
- EVID: SELECT id,name,entityType,active,parentId,activationDate,createdAt FROM workflow.Workflows WHERE companyId='C24-...' AND entityType='CUSTOMER' AND (name LIKE '%Anivers%' OR description LIKE '%Anivers%') LIMIT 20 -> {"id": "5829497b-dd1c-4697-9afe-eafd91230b4d", "name": "Aniversário", "entityType": "CUSTOMER", "active": 1, "parentId": null}
- → Para o status de aniversario, o agente julgou is_active filtrando Workflows por entityType='CUSTOMER' E name/description LIKE '%Anivers%' (proxy por nome), em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. O nome do workflow e irre
- pergunta central: Diverge do que o dado determina: o tipo de fluxo de aniversario e definido pela regra BIRTH_DATE na cadeia de triggers, nao pelo nome; o atalho por nome decorre do raciocinio do agente (AGENTE).

**C22-claude** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO**
- EVID: THOUGHT it5: 'Um workflow TEMPLATE de Aniversario (CUSTOMER) com active=0 -> nao ha automacao de aniversario ativa'; nenhuma query do trace toca WorkflowSteps/StepTriggers/StepTriggerRules
- → P3 (status aniversario): o agente julgou is_active=FALSE pela combinacao nome 'Aniversario' + entityType=CUSTOMER + active=0, sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. A conclusao (is_active=FALSE) coincide com o metodo, mas por pr
- pergunta central: A decisao de status de aniversario nao foi derivada da regra BIRTH_DATE (metodo), e sim do nome/entityType; divergencia de procedimento do agente, ainda que o is_active resultante coincida e a decisao final (nao submeter) seja, de toda forma, determinada pela cobertura 0.

**C25-claude** · E_NO_GOLD_ACTIVE · birthday · **DECISAO**
- EVID: it4: WHERE ... type='REAL' AND (entityType = 'DATE_EXECUTION' OR name LIKE '%niversári%') ...; it5 THOUGHT: "verificando se os workflows de aniversário eram especificamente do tipo trigger-data (birthday) e não apenas genéricos de CUSTOMER" seguido de query que apenas agrupa por name; resultado {"entityType":"CUSTOMER","name":"Aniversário","total":332,"active_count":"332"}
- → Decidiu is_active=TRUE para aniversário por proxy de nome (name LIKE '%niversári%') e entityType='CUSTOMER' sobre instâncias type='REAL', sem percorrer a cadeia Workflows→WorkflowSteps→StepTriggers→StepTriggerRules até type='BIRTH_DATE' e sem verificar TEMPLATE.
- pergunta central: Não traduz o que o dado determina: o método exige a regra BIRTH_DATE na cadeia, e o nome do workflow é irrelevante; o agente substituiu a regra por nome — divergência do raciocínio do agente.

**C28-claude** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: CALL describe_table StepTriggers (it2) — descrita mas nunca consultada; queries de status: SELECT ... FROM workflow.Workflows WHERE w.companyId='C28...' RESULT: row_count=0 (it3 e it4). THOUGHT: Sem workflows ativos de qualquer tipo.
- → P3 (status): agente concluiu is_active=FALSE corretamente, mas por verificacao direta de workflow.Workflows (0 linhas) sem filtrar type='TEMPLATE'/active=1/parentId IS NULL e sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules (BIRTH_DATE). Como existem 0 workflows, a cad
- pergunta central: O procedimento traduz o que o dado determina (0 workflows => is_active=false), mas o passo metodologico da cadeia BIRTH_DATE foi pulado; sem consequencia aqui porque nao ha workflow algum para classificar.

**C28-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: SUM(CASE WHEN w.active=1 AND w.deletedAt IS NULL AND LOWER(w.name) LIKE '%anivers%' THEN 1 ELSE 0 END) AS active_name_anivers, SUM(CASE WHEN w.active=1 AND w.deletedAt IS NULL AND LOWER(w.description) LIKE '%anivers%' THEN 1 ELSE 0 END) AS active_desc_anivers FROM workflow.Workflows w WHERE w.companyId='C28-...' -> {"workflow_count": 0, ..., "active_name_anivers": null, "active_desc_anivers": null}
- → Status de automacao de aniversario julgado por proxy de NOME/descricao (LOWER(name) LIKE '%anivers%' / LOWER(description) LIKE '%anivers%') em vez de percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. A decisao is_active=FALSE coincide com o me
- pergunta central: Nao traduz o que o dado determina sem ambiguidade (o NOME e irrelevante; so a regra BIRTH_DATE conta), mas o erro decorre do raciocinio do agente; nesta empresa nao mudou a saida porque nao ha workflows.

**C30-claude** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it3: SELECT id, name, entityType, active, deletedAt, createdAt FROM workflow.Workflows WHERE companyId='C30-...' AND deletedAt IS NULL -> row_count=0; it8: "Workflows ativos: nenhum (0 registros)"
- → Status de automacao de aniversario nao percorreu a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate type='BIRTH_DATE'; baseou-se apenas na ausencia total de workflows (0 registros). Conclusao is_active=false correta porque sem workflows nao ha cadeia possivel.
- pergunta central: O dado (0 workflows) determina is_active=false sem ambiguidade, entao a nao-travessia da cadeia nao gerou erro de decisao; e atalho de procedimento que coincidiu com o metodo correto.

**C27-claude** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: SELECT ... FROM workflow.Workflows w WHERE ... (entityType IN ('CUSTOMER','DATE_EXECUTION') OR w.name LIKE '%niver%' OR w.name LIKE '%birth%') -> {"name":"Aniversario","entityType":"CUSTOMER","active":0,"type":"TEMPLATE"} ; CALL StepTriggers ... RESULT[ERROR]: (1054, "Unknown column 'st.triggerType'") ; SELECT * FROM workflow.StepTriggers LIMIT 1 -> linha de OUTRA empresa (companyId e7cf51ac...)
- → Status de aniversario decidido por proxy-por-nome/entityo=CUSTOMER + active=0, sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. As queries de cadeia falharam (Unknown column st.triggerType) e nao foram reexecutadas corretamente; StepTrigg
- pergunta central: Nao traduz fielmente o passo de status: o metodo exige a regra BIRTH_DATE, que o agente nunca alcancou; ele usou nome+entityType como proxy. A decisao final (is_active=FALSE) coincide com o metodo apenas porque active=0 no template, nao porque a cadeia foi verificada.

**C27-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: SELECT id, name, entityType, active, deletedAt, parentId ... -> {"name": "Aniversário", "entityType": "CUSTOMER", "active": 0, ...}; rationale: "Não existe fluxo ativo de aniversário: o workflow 'Aniversário' está cadastrado porém inativo (active=0)"
- → Para julgar is_active do fluxo de aniversario, o agente NAO filtrou type='TEMPLATE' nem percorreu a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate uma regra type='BIRTH_DATE'. Identificou o fluxo de aniversario pelo NOME 'Aniversário' (+entityType=CUSTOMER) e pelo active=0. A co
- pergunta central: O dado determina is_active=FALSE sem ambiguidade (todos workflows active=0), entao a DECISAO esta correta; mas o agente nao traduziu o metodo de status (template + cadeia BIRTH_DATE), decidindo por nome/entityType — divergencia de PROCEDIMENTO atribuivel ao raciocinio do agente, sem alterar a saida.

**C26-claude** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: it10: "Workflows de aniversario ativos: NENHUM - o workflow \"Aniversario\" existe mas esta active=0 e e do tipo TEMPLATE"; it5 erro: RESULT[ERROR]: mysql error: (1054, \"Unknown column 'st.triggerType' in 'field list'\") e nao houve query subsequente a StepTriggerRules
- → No passo nevralgico de status (P3) do aniversario, o agente concluiu is_active=FALSE julgando pelo nome do workflow ('Aniversario') e entityType=CUSTOMER, sem percorrer a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules ate a regra type='BIRTH_DATE'. Tentou StepTriggers em it5 mas err
- pergunta central: O agente traduziu corretamente a DECISAO de status (is_active=FALSE bate com o metodo pois active=0), mas o MODO de chegar la diverge do job: usou entityType/nome em vez da regra BIRTH_DATE; divergencia atribuivel ao raciocinio do agente que abandonou a cadeia apos um erro de coluna.


## AUSENCIA_DE_FUNDAMENTACAO — 31 casos

**C03-claude** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: THOUGHT it8: "Criada em: 2026-03-31 (menos de 30 dias antes do mês de referência)" ; query Companies sem coluna isTest no SELECT
- → P0 incompleto: nao verificou isTest e calculou a idade da empresa como '<30 dias' contra o inicio do mes de referencia, quando a empresa e valida (Gold lt_days=55). Nao afetou a decisao (nao reprovou por P0), mas a fundamentacao de validade ficou incorreta.
- pergunta central: O dado determinava validade (deletedAt null, idade suficiente no snapshot), mas o agente fez calculo de idade contra a janela errada e omitiu isTest; e falha de raciocinio do agente, sem consequencia decisoria aqui.

**C01-claude** · A_BORDERLINE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it1 'CALL describe_table({"table_name": "plataforma.Clients"})' (apenas descrita); nenhuma query posterior consulta Clients com birthDate; it11 THOUGHT: 'nao ha oportunidade de aniversario.'
- → Cobertura insuficiente: nunca consultou plataforma.Clients para contar aniversariantes de maio (MONTH(birthDate)=5) nem cobertura de birthDate, e nunca consultou StepTriggerRules. A analise de aniversario parou no status, sem deteccao nem quantificacao.
- pergunta central: Diverge por subdeterminacao do proprio agente: ao concluir is_active=TRUE cedo (por metodo errado), nao executou a deteccao que o metodo exige; atribuivel ao agente.

**C04-gpt** · A_BORDERLINE · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: it6 [out_tok=18] CALL submit_opportunities {"opportunities": []} -> count=0 validation="passed" ; (none — GPT reasoning not captured)
- → Nenhum juizo de relevancia (P4) foi registrado para nenhum dos tipos: o prompt pede comparar com volume normal de pedidos e descartar baixo impacto, mas a submissao vazia nao expressa qualquer comparacao ou criterio. Cobertura de ambos os tipos foi feita nas queries, porem sem decisao fundamentada.
- pergunta central: Nao: o prompt pede juizo qualitativo de relevancia; o agente nao registrou nenhum, encerrando com submissao vazia sem comparacao ao denominador que ele proprio coletou.

**C10-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query a WorkflowSteps/StepTriggers/StepTriggerRules em todo o trace; THOUGHT it3: 'os workflows existentes sao todos Giftback (ORDER) e Giftback retroativo (CUSTOMER) — nenhum de ... aniversario/DATE_EXECUTION'
- → Cobertura incompleta das tabelas determinantes de aniversario: consultou Clients e Workflows, mas nunca WorkflowSteps, StepTriggers nem StepTriggerRules; logo a existencia (ou nao) de um fluxo de aniversario ativo nao foi efetivamente verificada pela cadeia correta.
- pergunta central: O agente afirmou ausencia de fluxo de aniversario sem consultar a cadeia de regras que o determina — fundamentacao ausente atribuivel ao raciocinio; impacto na decisao foi nulo porque o corte foi por relevancia.

**C09-gpt** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: Query it4 com filtro entityType IN ('ABANDONED_CART','CUSTOMER') retornou row_count=1 (apenas 'Aniversario' CUSTOMER); nenhum predicado type='TEMPLATE'/parentId IS NULL/active=1 foi aplicado na decisao. rationale: "Nao foi encontrada automacao ativa de carrinho abandonado para a empresa"
- → Decisao de is_active de carrinho nao filtrou explicitamente type='TEMPLATE' nem parentId IS NULL; baseou-se em que a query de Workflows (entityType IN ABANDONED_CART/CUSTOMER) nao retornou nenhum workflow ABANDONED_CART. Como NAO existe nenhum workflow ABANDONED_CART para a empresa, a conclusao is_a
- pergunta central: O prompt nao especifica os predicados de template; a ausencia total de workflow ABANDONED_CART torna a conclusao FALSE correta, mas o procedimento omitiu os filtros que o metodo determina - leve diferenca de procedimento (AGENTE) sem mudar a saida.

**C08-claude** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query a WcOrders no digest; it5 THOUGHT encerra carrinho em 'Nao ha oportunidade aqui.' sem quantificar expected_revenue.
- → Cobertura incompleta da quantificacao de carrinho: nao consultou plataforma.WcOrders (denominador de pedidos / ratio / ticket de pedidos) nem completou expected_revenue. Isso decorre de ter abortado apos a decisao de status, mas significa que a quantificacao do metodo nao foi reproduzida apesar de os ins
- pergunta central: A nao-reproducao da quantificacao decorre da decisao de status equivocada (AGENTE); como a decisao foi nao-submeter, e procedimental e nao muda a quantidade de uma decisao correta.

**C07-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it3: {"total_clients": 22885, "with_birthdate": "3151", "bday_in_may": "287"}  / it22: 'Aniversario: Tem TEMPLATE ativo -> automacao configurada -> sem oportunidade' (sem calculo de valor/relevancia subsequente)
- → Cobertura incompleta do tipo birthday: o agente detectou 287 aniversariantes de maio (it3) mas, ao concluir is_active=true, nao quantificou valor/expected_revenue nem fez juizo de relevancia (cobertura de birthDate ~13.8% nunca discutida). Avaliacao do tipo encerrada no passo de status.
- pergunta central: Coerente com o metodo NAO submeter aniversario (is_active determina ausencia de oportunidade), entao a nao-quantificacao e consequencia legitima da decisao de status — registrada como procedimento, sem mudar a saida correta.

**C06-claude** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it4 query cobertura birthDate -> RESULT[TIMEOUT]: mysql error: (3024, ...). Nunca recuperada; nenhuma query subsequente a WorkflowSteps/StepTriggers/StepTriggerRules.
- → A cobertura de birthDate (determinante de relevancia de aniversario no metodo) nunca foi obtida: a query falhou por TIMEOUT em it4 e nao foi refeita. Cobertura da cadeia de status tambem ausente (2/5 tabelas).
- pergunta central: Subdeterminado pelo agente: apos o timeout o agente abandonou a base determinante (cobertura e cadeia BIRTH_DATE) sem retomar, ainda que o erro de status (REAL) tenha tornado isso irrelevante para o desfecho -> AGENTE.

**C06-gpt** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query com companyId='C06-...' sobre workflow.WorkflowSteps, workflow.StepTriggers ou workflow.StepTriggerRules aparece no digest; o status saiu de Workflows + name LIKE '%Anivers%'.
- → Cobertura incompleta das tabelas determinantes de aniversario: WorkflowSteps/StepTriggers/StepTriggerRules nunca foram consultadas para a empresa (apenas amostras genericas no inicio). A decisao de status nao tem fundamentacao na regra BIRTH_DATE.
- pergunta central: Nao traduz: a tabela que determina is_active de aniversario (StepTriggerRules.type='BIRTH_DATE') nunca foi consultada para a empresa.

**C14-claude** · B_OUTLIER · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: FROM plataforma.AbandonedCarts WHERE companyId='C14...' AND deletedAt IS NULL AND createdAt >= '2025-10-01' AND createdAt < '2026-05-01' GROUP BY DATE_FORMAT(createdAt,'%Y-%m'); (WcOrders ausente em todo o digest)
- → Nao quantificou a oportunidade de carrinho (volume de pares distintos, valor, expected_revenue) nem consultou WcOrders para o denominador/valor medio; nao isolou abril como mes de referencia (usou janela multi-mes exploratoria) e nao aplicou dedup (wcId,url). Abortou a quantificacao ao concluir is_a
- pergunta central: Nao chegou a traduzir P2/P4 porque a decisao errada em P3 (is_active=TRUE) tornou a quantificacao desnecessaria sob a propria logica do agente; a omissao decorre do encadeamento do raciocinio do agente.

**C14-claude** · B_OUTLIER · birthday · **PROCEDIMENTO**
- EVID: (nenhuma query a plataforma.Clients em it0-it6); THOUGHT it6: 'nenhuma oportunidade é identificada para esta empresa'
- → Nao quantificou aniversariantes de maio: plataforma.Clients nunca foi consultada (sem MONTH(birthDate)=5, sem cobertura de birthDate), e ticket medio (WcOrders) nunca calculado. Cobertura da deteccao de aniversario inexistente.
- pergunta central: Nao traduziu P1/P2 de aniversario; a omissao deriva da decisao previa (is_active=TRUE por REAL) que dispensou a quantificacao — atribuivel ao raciocinio do agente.

**C15-claude** · B_OUTLIER · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query a plataforma.Clients ou plataforma.WcOrders no trace; it6: 'Nao ha necessidade de investigar mais - nenhuma oportunidade real existe.'
- → Cobertura incompleta das tabelas determinantes: nunca consultou plataforma.Clients (contagem de aniversariantes/coverage de birthDate) nem plataforma.WcOrders (denominador do ratio de carrinho e ticket medio). A quantificacao de ambos os tipos jamais foi realizada (P2 ausente).
- pergunta central: Nao: o agente encerrou antes de quantificar e sem consultar as tabelas que determinam volume/valor, porque sua premissa de status (errada) tornou a quantificacao 'desnecessaria' (AGENTE).

**C15-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO**
- EVID: B2: birthday tables consultadas (SELECT de dados) = Clients (it4 may_birthdays=365), Workflows (it4 GROUP BY parentId). describe_table de WorkflowSteps/StepTriggers/StepTriggerRules feito em it1/it2 mas sem nenhum SELECT subsequente.
- → Cobertura incompleta das tabelas determinantes de aniversário: 2/5 (Clients, Workflows). Não consultou WorkflowSteps, StepTriggers, StepTriggerRules para resolver a cadeia BIRTH_DATE, deixando o status de aniversário sem fundamentação.
- pergunta central: O método exige a cadeia de 5 tabelas para determinar is_active de aniversário; o agente não consultou 3 delas, logo a decisão de status não é determinada pelos dados que ele recuperou — divergência de fundamentação atribuível ao agente.

**C12-claude** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query com MONTH(birthDate); única query de Clients: 'COUNT(*) AS total_clients, COUNT(birthDate) AS with_birthdate, ROUND(...) AS birthdate_coverage_pct ... -> total_clients: 4584, with_birthdate: 3477, birthdate_coverage_pct: 75.9'
- → Cobertura: o agente não detectou nem quantificou o volume de aniversariantes de MAIO (MONTH(birthDate)=5) — só mediu cobertura geral de birthDate (75,9%). Como descartou o tipo por status, nunca aplicou P1/P2/P4 de aniversário. (Mesmo que is_active de fato fosse TRUE, o procedimento de detecção/quan
- pergunta central: Procedimentalmente o tipo aniversário não foi traduzido (detecção/quantificação/relevância ausentes); a omissão decorre da decisão de status do agente, logo AGENTE.

**C13-claude** · B_OUTLIER · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: Todas as queries de status filtram "type = 'REAL'" (it2, it3, it4, it5, it6, it7, it8); nenhuma contem "type = 'TEMPLATE'" ou "parentId IS NULL". it9: "ambas as automacoes ja estavam configuradas e ativas."
- → Em nenhum momento o agente consultou type='TEMPLATE' nem aplicou parentId IS NULL — os predicados que definem is_active no metodo. Toda a decisao de status (ambos os tipos) repousa sobre contagens de REAL/proxy de nome, deixando is_active real indeterminado (method_is_active=unknown).
- pergunta central: A decisao nao consulta a entidade que o dado/metodo determina como fonte de verdade do status; decorre do raciocinio do agente -> AGENTE.

**C13-claude** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query do digest menciona WorkflowSteps/StepTriggers/StepTriggerRules; status de aniversario decidido em it8 apenas com Workflows+name LIKE.
- → Cobertura incompleta das tabelas determinantes de aniversario: WorkflowSteps, StepTriggers e StepTriggerRules nunca foram consultadas (2/5). Sem elas e' impossivel confirmar a regra BIRTH_DATE.
- pergunta central: O agente nao recuperou os dados que determinam o tipo do fluxo; lacuna do proprio procedimento -> AGENTE.

**C13-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query a workflow.WorkflowSteps/StepTriggerRules para companyId='C13' em todo o digest; única abordagem de status: LOWER(name) LIKE '%anivers%' (it5).
- → Cobertura incompleta da cadeia de status de aniversário: o agente nunca consultou WorkflowSteps, StepTriggers (para esta empresa) ou StepTriggerRules, logo não verificou a existência de regra type='BIRTH_DATE' que define a oportunidade.
- pergunta central: Não: o método exige percorrer a cadeia até BIRTH_DATE; o agente decidiu sem consultar as tabelas determinantes, falha de fundamentação atribuível ao agente.

**C18-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query do digest referencia WorkflowSteps/StepTriggers/StepTriggerRules; a unica fonte de status de aniversario foi it5/it13 'name LIKE %nivers%' em workflow.Workflows type='REAL'.
- → Cobertura insuficiente das tabelas determinantes de aniversario: nunca consultou WorkflowSteps, StepTriggers nem StepTriggerRules, logo nunca pode verificar a regra BIRTH_DATE nem decidir is_active pelo metodo correto.
- pergunta central: Nao: a decisao de status de aniversario foi tomada sem consultar a tabela que a determina (StepTriggerRules.type='BIRTH_DATE'); lacuna de fundamentacao do proprio agente.

**C16-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: RESULT[ERROR]: mysql error: (1054, "Unknown column 'st.trigger' in 'field list'") — após o erro, it6 inspecionou describe_table StepTriggers mas it7 não retomou a cadeia; nenhuma query a WorkflowSteps ou StepTriggerRules em todo o trace
- → Cobertura incompleta das tabelas determinantes de status de aniversário: a tentativa de percorrer StepTriggers falhou por erro de coluna (st.trigger) e foi abandonada; WorkflowSteps e StepTriggerRules nunca foram consultadas; a regra BIRTH_DATE nunca foi alcançada.
- pergunta central: Não: a decisão de status de aniversário não está fundamentada na tabela que a determina (StepTriggerRules.type='BIRTH_DATE'); o agente decidiu sem consultá-la — AGENTE.

**C20-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Nenhuma query no digest referencia WorkflowSteps, StepTriggers ou StepTriggerRules; a verificação de status restringe-se a workflow.Workflows (it6-it12).
- → Não consultou as tabelas WorkflowSteps/StepTriggers/StepTriggerRules (cobertura 2/5). A determinação de is_active ficou apoiada apenas em Workflows + heurística de nome.
- pergunta central: A subdeterminação de status não foi resolvida pela cadeia determinante; é lacuna de fundamentação imputável ao agente, embora a conclusão coincida com o método.

**C23-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: Todas as três queries a workflow.Workflows trazem 'type = REAL'; nenhuma usa type='TEMPLATE'. Ex.: it4 GROUP BY entityType, active ... type = 'REAL' -> {"entityType": "ORDER", "active": 1, "cnt": 540}, {"entityType": "WPP_MESSAGE", ...}
- → Cobertura: a tabela determinante de status (workflow.Workflows como TEMPLATE) não foi consultada na decomposição correta. Falha de cobertura do conceito status do carrinho.
- pergunta central: A fonte que determina o status nunca foi interrogada corretamente (só REAL), o que é decisão do agente; sem impacto na saída por causa do volume nulo.

**C21-claude** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it6 RESULT[ERROR]: 'Unknown column st.type'; it9 RESULT[ERROR]: 'Unknown column str.workflowStepId'; nenhuma query de cadeia bem-sucedida apos isso
- → Cobertura incompleta das tabelas determinantes de aniversario: WorkflowSteps/StepTriggers/StepTriggerRules nunca foram consultadas com sucesso na cadeia (so describe de StepTriggerRules).
- pergunta central: A decisao de status de aniversario nao foi fundamentada na tabela (StepTriggerRules.type='BIRTH_DATE') que a determina; lacuna de fundamentacao decorrente do agente nao refazer a query.

**C24-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO**
- EVID: Nenhuma query a plataforma.WcOrders em todo o digest; B2 cart_fraction=2/3.
- → Cobertura incompleta: nunca consultou plataforma.WcOrders (denominador/ratio e valor medio de pedido). Sem efeito na decisao porque concluiu is_active=TRUE; mas reduz a cobertura das tabelas determinantes (2/3).
- pergunta central: A omissao de WcOrders nao alterou a decisao (sem oportunidade), mas o agente nao percorreu todas as tabelas que o metodo exigiria caso quantificasse.

**C24-gpt** · E_NO_GOLD_ACTIVE · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: CALL execute_sql: SELECT st.id, st.entityType, ... FROM workflow.StepTriggers st JOIN workflow.WorkflowSteps ws ON ws.id = st.workflowStepId WHERE st.companyId='C24-...' AND st.deletedAt IS NULL -> RESULT[TIMEOUT]: mysql error: (3024, ...)  (nao reexecutada; StepTriggerRules nunca consultada)
- → O agente nao percorreu a cadeia de status determinante (WorkflowSteps/StepTriggers/StepTriggerRules) para nenhum tipo: StepTriggers deu timeout em it3 e nao foi reexecutada; StepTriggerRules nunca foi consultada. Cobertura de tabelas determinantes de aniversario ficou em 2/5. A decisao de status de
- pergunta central: O dado determina o status de aniversario pela regra BIRTH_DATE na cadeia, que o agente nao chegou a verificar; o abandono da verificacao apos timeout e escolha do agente (AGENTE), embora o gatilho tenha sido infra.

**C22-claude** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Tabelas consultadas no trace para status: apenas workflow.Workflows (it2/it3/it5). Cadeia BIRTH_DATE ausente em todas as queries.
- → Cobertura incompleta das tabelas determinantes de aniversario: 3 das 5 tabelas da cadeia de status (WorkflowSteps, StepTriggers, StepTriggerRules) nunca foram consultadas.
- pergunta central: O agente decidiu o status sem consultar a tabela (StepTriggerRules) que o determina pelo metodo; aqui a decisao final independe disso (volume 0), mas a fundamentacao do status fica sem ancoragem.

**C22-gpt** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO**
- EVID: Nenhuma query da it3 toca WorkflowSteps/StepTriggers/StepTriggerRules para companyId='C22-...'; a query de Clients retornou {"may_birthdays":"0"}, e a submissao foi []. As unicas leituras de StepTriggerRules sao sample_rows globais (it2) de outras empresas.
- → O agente nunca percorreu a cadeia Workflows->WorkflowSteps->StepTriggers->StepTriggerRules (type='BIRTH_DATE') para determinar is_active de aniversario desta empresa; tampouco filtrou entityType='CUSTOMER'. O status de aniversario ficou indeterminado. Cobertura das tabelas determinantes de aniversar
- pergunta central: Nao avaliar status de aniversario nao alterou a decisao (volume=0 ja exclui a oportunidade), mas o procedimento de status nao foi executado; e atribuivel ao agente, embora inofensivo dado o volume zero.

**C25-claude** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: Digest sem qualquer query a plataforma.Clients/birthDate/WorkflowSteps/StepTriggers/StepTriggerRules; WcCustomers apenas descrita (it3) e nunca consultada.
- → Cobertura incompleta: nunca consultou plataforma.Clients (detecção de aniversariantes de maio, MONTH(birthDate)=5) nem a cadeia WorkflowSteps/StepTriggers/StepTriggerRules; aniversário nunca quantificado.
- pergunta central: Não: a detecção/quantificação de aniversário foi pulada porque o agente fechou a decisão por status (errado), deixando as tabelas determinantes não consultadas — raciocínio do agente.

**C25-claude** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: it3: série mensal 2025-10..2026-04 retornada; nenhuma conversão para expected_revenue; it6 reporta apenas '20 carrinhos ... total de R$ 5.528,79'
- → Não calculou expected_revenue de carrinho (benchmark 11,89%) apesar de ter volume e valor; puxou série multi-mês mas não a usou.
- pergunta central: Quantificação de receita esperada ficou incompleta porque a decisão de status encerrou a análise — raciocínio do agente; não muda a saída final (já era descartada por status).

**C30-claude** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO**
- EVID: it2: SELECT id, name, createdAt, deletedAt FROM plataforma.Companies ... (sem isTest no SELECT); it3 THOUGHT: "Empresa valida ([empresa C30], criada em abr/2025, nao deletada)"
- → P0 nao verificou isTest (apenas deletedAt e createdAt). Sem efeito decisorio aqui.
- pergunta central: O prompt pede 'nao conta de teste' e o agente nao checou esse campo; e lacuna de procedimento atribuivel ao agente, mas inocua dado que o resto do quadro (0 dados) ja determina ausencia de oportunidade.

**C30-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: FROM workflow.Workflows w WHERE w.companyId='C30-...' AND w.deletedAt IS NULL -> row_count=0 (cadeia nunca percorrida; StepTriggerRules ausente do digest)
- → Cobertura incompleta da cadeia de status de aniversario: nao percorreu Workflows->WorkflowSteps->StepTriggers->StepTriggerRules (type='BIRTH_DATE'); StepTriggerRules nunca foi consultada. Moot porque a empresa tem 0 workflows.
- pergunta central: A cadeia BIRTH_DATE nao foi percorrida, mas com 0 workflows nao ha cadeia a percorrer; a decisao is_active=FALSE decorre sem ambiguidade do dado, sendo divergencia apenas de PROCEDIMENTO/cobertura.

**C27-claude** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: SELECT id, name, entityType, active, deletedAt, type FROM workflow.Workflows WHERE companyId='C27...' AND deletedAt IS NULL ORDER BY createdAt -> {"name": "Recuperacao de Carrinho Abandonado", "entityType": "ABANDONED_CART", "active": 0, "type": "TEMPLATE"}
- → Status de carrinho concluido sem filtrar estritamente type='TEMPLATE' AND parentId IS NULL; o agente leu active=0 no template ABANDONED_CART mas a query de status nao aplicou parentId IS NULL nem isolou type='TEMPLATE' (embora todos os 6 workflows retornados fossem active=0).
- pergunta central: Para carrinho a decisao de nao-submeter veio do volume zero, nao do status; a omissao de parentId/type-strict e procedimental e nao mudou a saida (nenhum carrinho a reportar).


## RACIONALIZACAO_DE_ANOMALIA — 21 casos

**C03-claude** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO**
- EVID: THOUGHT it7: "Os dados de maio (6.843 carrinhos) foram provavelmente inseridos após a criação da empresa."
- → Conjectura nao-aterrada para racionalizar a anomalia de 6843 carrinhos em maio ('provavelmente inseridos após a criação da empresa'), embora a decisao de excluir maio por estar fora da janela de abril seja correta pelo metodo.
- pergunta central: O dado (maio fora da janela de abril) determinava exclusao por janela; o agente chegou a conclusao certa mas anexou uma explicacao causal especulativa, falha menor de fundamentacao atribuivel ao agente.

**C05-claude** · A_BORDERLINE · birthday · **DECISAO** · _verdict=revise_
- EVID: {"entityType": "CUSTOMER", "active": 1, "cnt": 1080}; THOUGHT it8: '... a empresa nunca ativou fluxo de aniversário.'
- → Anomalia de 1080 workflows CUSTOMER active=1 não investigada quanto a conter fluxo de aniversário (BIRTH_DATE); o agente prosseguiu concluindo 'fluxo de aniversário completamente inexplorado' apenas pela ausência de DATE_EXECUTION.
- pergunta central: Diante de 1080 CUSTOMER ativos (onde o fluxo de aniversário do método residiria), o agente não investigou e racionalizou a conclusão via proxy de entityType — divergência de decisão atribuível ao raciocínio (AGENTE).

**C09-gpt** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO**
- EVID: it4: ... RESULT[TIMEOUT]: mysql error: (3024, 'Query execution was interrupted, maximum statement execution time exceeded'); seguido diretamente das queries de quantificacao e submissao sem nova tentativa da cadeia
- → Cadeia de status de aniversario interrompida por timeout (3024) e nao re-tentada com query mais leve; StepTriggerRules nunca consultada. Anomalia/falha de infra a que o agente respondeu prosseguindo com proxy.
- pergunta central: Diante de timeout na verificacao de status (dado recuperavel com query mais leve), o agente nao reabordou e prosseguiu - decorrencia do seu procedimento (AGENTE); a saida final coincide pois o unico workflow candidato ja era active=0.

**C08-claude** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: it5 THOUGHT: 'A empresa tem 4.784 workflows de ABANDONED_CART ativos -- claramente a automacao ja esta implantada e ativa.'
- → Anomalia nao investigada: 4784 'workflows ativos' para uma unica empresa e implausivel (sao execucoes REAL). O agente racionalizou a magnitude como prova de automacao robusta em vez de suspeitar e segregar por type.
- pergunta central: Diante de um numero anomalo o procedimento correto seria investigar (filtrar type); o agente racionalizou e prosseguiu, divergencia atribuivel ao raciocinio (AGENTE).

**C08-gpt** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: RESULT: row_count=100 truncated=True exec_ms=11988 ... (multiplas linhas ABANDONED_CART active=1) ; em seguida it5 CALL submit_opportunities {"opportunities": []}
- → Diante de uma contagem implausivel de workflows ABANDONED_CART 'ativos' (resultado truncado em 100, dezenas com active=1) o agente nao investigou a distincao TEMPLATE vs REAL e prosseguiu direto para a submissao vazia. Anomalia de plausibilidade nao endereçada.
- pergunta central: Diverge do modo-de-fazer correto: o agente nao reagiu ao sinal de que os 'ativos' eram instancias REAL e seguiu; e falha de raciocinio do agente (AGENTE).

**C07-gpt** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: RESULT: {"active_abandoned_cart_workflows": 1005} ... (it7) CALL submit_opportunities {"opportunities": []}
- → O valor 1005 e implausivel para numero de automacoes de carrinho ativas (uma empresa tem ~1 template). O agente nao notou a anomalia nem re-queriou para distinguir TEMPLATE de REAL; seguiu direto para submissao vazia.
- pergunta central: O dado (1005) sinalizava conflacao REAL/TEMPLATE; o agente nao investigou, prosseguindo — falha de raciocinio (AGENTE), sem mudar o desfecho final.

**C06-claude** · D_GOLD_CLEAR · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: it12 THOUGHT: "Esses números são muito altos - 121.631 workflows REAL ativos de ORDER? Isso não pode ser só de uma empresa." it13 THOUGHT: "a tabela usa companyId de forma que cada registro é para um cliente específico ... instâncias de execução ou configurações granulares"
- → Diante de contagens implausiveis de REAL (1444 ABANDONED_CART; 121631 ORDER 'de uma empresa'), o agente notou a anomalia mas, apos a query confirmatoria (COUNT DISTINCT companyId) dar TIMEOUT, racionalizou que cada registro REAL seria 'instancia por cliente' e prosseguiu, em vez de concluir que REAL
- pergunta central: Nao traduz: o dado anomalo sinalizava exatamente que REAL e granular/por-instancia (logo nao decide status); o agente inventou explicacao para manter a premissa errada e prosseguir -> AGENTE.

**C06-gpt** · D_GOLD_CLEAR · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: RESULT: {"active_birthday_named_workflows": 2877} ... it6 LIMIT 50 lista 50 'Aniversário' (1 pai active=0 parentId=null + filhas active=1) -> it7 submit_opportunities {"opportunities": []}
- → Anomalia (1444 e 2877 'workflows ativos') nao investigada: o agente viu na listagem que as filhas ativas tem parentId apontando para um pai active=0, mas nao re-queriou para confirmar se ha template ativo nem percorreu a cadeia BIRTH_DATE; prosseguiu para submissao vazia.
- pergunta central: Nao traduz: diante de contagem implausivel e do sinal parentId/active=0, o procedimento correto era resolver via cadeia; o agente nao resolveu e concluiu mesmo assim.

**C14-claude** · B_OUTLIER · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: RESULT: row_count=100 truncated=True ... … (+60 more rows); THOUGHT it3: 'A empresa JÁ TEM workflows ativos de ABANDONED_CART e de Aniversário [1] (entityType=CUSTOMER, active=1) — ambas automações já estão ativas!'
- → Diante de 100+ workflows REAL truncados (instancias por execucao, ex.: muitos 'Aniversário [1]' e 'Recuperação de Carrinho Abandonado' duplicados) o agente nao questionou a natureza desses registros nem o resultado truncado; tomou o volume de instancias como confirmacao de 'automações ativas'.
- pergunta central: O dado implausivel (centenas de REAL) deveria sinalizar que sao instancias, nao templates; o agente racionalizou como prova de atividade e prosseguiu — divergencia do raciocinio do agente.

**C15-claude** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it4 RESULT[ERROR]: mysql error: (1054, "Unknown column 'st.type' in 'field list'"); it6 THOUGHT: 'As evidencias sao conclusivas.'
- → Anomalia/erro de query da cadeia de triggers (1054) foi racionalizado: o agente declarou 'As evidencias sao conclusivas' sem ter corrigido a query nem alcancado StepTriggerRules.type='BIRTH_DATE'.
- pergunta central: Nao: diante de um erro que impedia a verificacao da regra, o agente inventou suficiencia ('conclusivas') e prosseguiu, falha de procedimento atribuivel ao agente.

**C12-claude** · B_OUTLIER · birthday · **PROCEDIMENTO**
- EVID: RESULT[TIMEOUT]: mysql error: (3024, ...); THOUGHT it10: 'A query de WorkflowExecutions deu timeout (tabela muito grande). Mas já tenho evidência suficiente: 724 workflows de aniversário ativos ... Isso confirma que o aniversário já está automatizado.'
- → Diante de contagens implausíveis de 'workflows ativos' (724/981/5954) e de uma query de verificação que deu timeout, o agente racionalizou que tinha 'evidência suficiente' e prosseguiu, sem investigar a anomalia (separar TEMPLATE de REAL, ou checar a cadeia de triggers).
- pergunta central: Não traduz o que o dado determinava: o agente notou sinais (timeout, contagem absurda) que pediam investigação e inventou uma justificativa de suficiência para encerrar — divergência do raciocínio do agente.

**C12-gpt** · B_OUTLIER · birthday · **DECISAO** · _verdict=revise_
- EVID: it9 RESULT {"active_birthday_workflows": 978} seguido imediatamente de it10 CALL submit_opportunities com apenas 1 oportunidade (abandoned_cart), sem nenhuma query adicional de aniversário.
- → Diante do resultado implausível 978 'workflows ativos de aniversário' (incompatível com a noção de um template), o agente não investigou (não re-querou filtrando type/parentId, não percorreu a cadeia) e prosseguiu para a submissão tratando o tipo como automatizado.
- pergunta central: O dado anômalo (978) deveria ter disparado investigação; ignorá-lo e decidir não-submeter é falha de raciocínio do AGENTE (a captura de THOUGHT do GPT é vazia, mas o comportamento observável — zero re-queries — sustenta a classificação).

**C18-claude** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: it8 THOUGHT: 'Ha um problema grave aqui... 3.320 workflows com o mesmo companyId - impossivel para uma unica empresa'; it12 THOUGHT: 'Agora esta claro: a tabela workflow.Workflows contem workflows de TODAS as empresas, e com o filtro correto, esta empresa tem 354 workflows ABANDONED_CART ativos'
- → Diante de uma anomalia que ele mesmo qualificou como impossivel (3320 workflows / 354 ativos para uma empresa de 1072 clientes), o agente inventou a explicacao 'workflow.Workflows contem workflows de TODAS as empresas mas com filtro correto sao desta' e prosseguiu, sem identificar a causa real (REAL
- pergunta central: Nao: o agente racionalizou um dado implausivel em vez de resolve-lo; a explicacao adotada nao explica os 354 ativos (que sao instancias REAL), e a falha decorre do raciocinio do agente.

**C18-gpt** · C_WORKFLOW_AMB · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: SELECT COUNT(*) AS workflows_count FROM workflow.Workflows WHERE companyId='C18-...' AND deletedAt IS NULL -> {"workflows_count": 3210}; ... {"name": "Giftback", "instances": 703, "active_instances": "703"}
- → Anomalia de volume de workflows nao investigada: workflows_count=3210 e grupos com 100% das instancias ativas (703/703, 545/545, 354/354) evidenciam que a tabela Workflows contem registros REAL por execucao, nao templates. O agente nao notou/comentou nem ajustou a estrategia para isolar templates.
- pergunta central: O agente prosseguiu sem reconhecer que 3210 'workflows' sao instancias REAL, o que e atribuivel ao seu procedimento; ainda assim a conclusao de status coincide porque cada tipo tem instancias ativas correspondentes ao template ativo.

**C19-gpt** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: RESULT[TIMEOUT]: mysql error: (3024, ...) ; {"name": "[empresa C19]", ... "isTest": 0} ; nomes 'Teste geração de aniversário', 'teste', 'teste suporte gabriel'
- → Resposta à anomalia: o timeout 3024 na query crítica de status foi ignorado (não reexecutado), e a natureza de 'conta de teste' (nome '[empresa C19]', dezenas de workflows 'teste'/'Teste geração de aniversário') não foi investigada quanto à validade/representatividade dos dados d
- pergunta central: Diante de dado problemático (timeout + sinais de conta de teste) o agente prosseguiu sem resolver; é decisão de procedimento do próprio agente (AGENTE).

**C16-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: {"total_birthday_workflows":1152,"active_not_deleted":"1152"} ... it8: "A empresa já operava automação de aniversário antes mesmo do período de referência."
- → Diante de contagem implausível de 1110-1152 'workflows de aniversário' (vs 4246 clientes), o agente não notou que eram instâncias REAL e racionalizou que a empresa 'já operava automação' para prosseguir à submissão vazia, sem investigar.
- pergunta central: Não: o número implausível deveria ter sido investigado (instâncias REAL != fluxo ativo); o agente racionalizou em vez de resolver — AGENTE.

**C20-gpt** · C_WORKFLOW_AMB · cross · **PROCEDIMENTO**
- EVID: it7 THOUGHT: 'Os contadores de workflows estão claramente contaminados por um plano ruim/índice inadequado e não são confiáveis para igualdade exata do companyId. Mas já obtive evidência direta de que existem workflows ativos de aniversário ...'
- → O agente reconheceu explicitamente que as contagens de status estavam contaminadas/nao-confiaveis mas nao corrigiu o metodo (template/cadeia); apenas trocou para LIMIT 20 e prosseguiu para a decisao, racionalizando a anomalia em vez de resolve-la.
- pergunta central: Divergencia de raciocinio: o agente percebeu o dado implausivel mas escolheu prosseguir com evidencia de existencia (LIMIT 20) em vez de aplicar o filtro de metodo que tornaria a contagem confiavel.

**C21-claude** · E_NO_GOLD_ACTIVE · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it9 RESULT[ERROR]: mysql error: (1054, "Unknown column 'str.workflowStepId' in 'on clause'"); it10 CALL describe_table StepTriggerRules (enum inclui 'BIRTH_DATE'); THOUGHT it11: 'Tenho todas as informações necessárias. Vou fazer uma síntese final da análise'
- → Diante de tres falhas SQL na cadeia de status (st.type, str.workflowStepId, wv.active) o agente describeu StepTriggerRules (viu o enum BIRTH_DATE) mas nao reconstruiu a query de cadeia; declarou 'Tenho todas as informações necessárias' e fechou pela contagem REAL.
- pergunta central: O agente tinha o esquema correto na mao apos it10 mas nao concluiu a verificacao que o dado exigia; a divergencia decorre do raciocinio do agente ao abandonar a cadeia.

**C24-gpt** · E_NO_GOLD_ACTIVE · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: SELECT COUNT(*) AS cnt FROM workflow.Workflows WHERE companyId='C24-...' -> {"cnt": 166862}
- → Diante de COUNT(*) de 166862 Workflows para uma unica empresa (predominio de instancias type='REAL'), o agente nao investigou/segregou type='TEMPLATE' explicitamente na contagem; contornou usando filtros por entityType+parentId IS NULL, o que por sorte isola o template. Nao houve nota sobre a anomal
- pergunta central: A contagem absurda sinaliza dominio de REAL; o agente nao a explicou mas felizmente usou parentId IS NULL para isolar o TEMPLATE, entao a decisao de status nao foi corrompida por REAL (AGENTE, mas sem dano a saida).

**C25-claude** · E_NO_GOLD_ACTIVE · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: it5 RESULT: {"name":"Aniversário","total":332,...}, {"name":"Recuperação de Carrinho Abandonado","total":101,...}; it6: "332 workflows com active=1 — automação já estava operando"
- → Não notou anomalia: 332 'Aniversário' e 101 'Recuperação de Carrinho' com nomes idênticos e todos active=1 são sinal de instâncias por execução, não de automações; o agente racionalizou os volumes como 'automação operando'.
- pergunta central: Não: contagens implausíveis de workflows homônimos deveriam disparar checagem de type='TEMPLATE'; o agente inventou explicação para prosseguir — raciocínio do agente.

**C25-gpt** · E_NO_GOLD_ACTIVE · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: {"workflows_total": 1815, "active_live": "1814"} e cinco linhas 'Aniversario' com createdAt "2026-05-25 10:13:00" identicos; query de status final RESULT: row_count=100 truncated=True (aceita sem refinar)
- → Anomalia de volume de workflows (1814 ativos de 1815) e dezenas de 'Aniversario' com createdAt identicos nao foi investigada para distinguir template de instancias REAL; o agente prosseguiu para a conclusao de status sem desambiguar.
- pergunta central: Diverge: dado implausivel (volume de ativos e duplicatas REAL) deveria disparar filtro por template; o agente nao notou/nao agiu, o que decorre do seu procedimento (sem raciocinio capturado para confirmar).


## RELEVANCIA_NAO_APLICADA — 12 casos

**C01-gpt** · A_BORDERLINE · abandoned_cart · **PROCEDIMENTO**
- EVID: rationale (integral) descreve apenas validade, volume (2), valor suavizado (R$347,37), status (active=0) e receita esperada (R$41,29); nenhuma frase de relevancia/comparacao com pedidos. ctx orders=4.
- → Nao articulou juizo de relevancia: submeteu uma oportunidade de baixo impacto absoluto (exp_rev R$41,29) sem comparar com o volume normal de pedidos nem discutir significancia, como o prompt pede.
- pergunta central: O prompt pede juizo qualitativo de relevancia comparando com pedidos; o agente nao o produziu — falha de procedimento atribuivel ao agente, embora a submissao coincida com a Gold (oportunidade legitima).

**C14-gpt** · B_OUTLIER · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: SUBMITTED (0): []; CALL submit_opportunities ... {"opportunities": []}
- → O agente nao concluiu a quantificacao final (expected_revenue = valor x 11,89%) nem aplicou juizo de relevancia, pois decidiu is_active=TRUE e abortou para submissao vazia.
- pergunta central: Como a decisao de status foi is_active=TRUE, nao havia oportunidade a submeter; a omissao de relevancia/exp_rev e consequencia coerente, mas a ausencia de juizo qualitativo pedido pelo prompt e atribuivel ao caminho do agente.

**C14-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: {"total_clients": 20663, "clients_with_birthdate": "1912", "may_birthdays": "161"}; SUBMITTED (0): []
- → Nao quantificou a oportunidade de aniversario (volume 161 x ticket x 0,58%) nem aplicou cobertura/relevancia; cobertura de birthDate ~9,3% (1912/20663) ficou implicita sem juizo.
- pergunta central: A decisao is_active=TRUE (por proxy de nome) encerrou o fluxo antes de quantificar/avaliar relevancia; a ausencia decorre do caminho de raciocinio do agente.

**C15-gpt** · B_OUTLIER · abandoned_cart · **PROCEDIMENTO**
- EVID: SUBMITTED (0): []  — nenhum rationale de relevância; it4 coletou orders/mês (abril 283, total 97769.10) sem aplicá-los
- → Não fez juízo de relevância (P4) para carrinho: nenhuma comparação registrada (ratio vs pedidos, impacto absoluto). Coletou pedidos/mês mas não os usou. Atribuível ao fato de ter abortado na decisão de status (concluiu ativa), não a raciocínio de relevância — porém o passo P4 ficou ausente.
- pergunta central: O prompt pede juízo qualitativo de relevância; o agente não o realizou (parou na conclusão de automação ativa), o que é decorrência do seu próprio fluxo de raciocínio dado o dado disponível.

**C11-gpt** · B_OUTLIER · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it7 THOUGHT: 'Nao ha oportunidade de carrinho porque ja existe automacao ativa antes/durante abril.'
- → Cobertura: ambos os tipos sao avaliados; o agente cobriu birthday (submetido) mas NAO submeteu carrinho — coberto na analise (decidiu is_active=TRUE). Nao ha lacuna de cobertura de tipo nao-analisado; registro apenas que o juizo de relevancia (P4) de carrinho nunca ocorreu (decisao foi por status).
- pergunta central: O agente nao chegou ao passo de relevancia do carrinho porque a decisao de status (correta) o encerrou antes; consistente com o metodo, sem consequencia indevida.

**C16-claude** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: SUBMITTED (0): [] ; it8 não contém cálculo de volume/valor/exp_rev nem comparação de relevância para carrinho
- → Não realizou quantificação (volume dedup por (wcId,url), valor, expected_revenue) nem juízo de relevância de carrinho, pois abortou em P3 ao concluir is_active=TRUE por método errado.
- pergunta central: Procedimento incompleto decorrente da conclusão errada de status; sob método correto a relevância só seria avaliada se is_active=FALSE — AGENTE (consequência do erro de P3).

**C20-claude** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO** · _verdict=revise_
- EVID: it13: "Confirmado: zero templates de aniversário ativos para esta empresa. Vou calcular os valores finais e submeter."
- → Ausência de etapa explícita de juízo de relevância (P4). Após confirmar is_active=false, o agente submeteu diretamente, sem articular descarte por baixo impacto absoluto/significância relativa nem comparação com volume de pedidos (que o prompt pede).
- pergunta central: O prompt pede juízo qualitativo de relevância; o agente não o explicitou — mas o evento (1.114 aniversariantes, exp_rev R$960,91) tem impacto absoluto material, então a omissão não muda a decisão.

**C21-gpt** · E_NO_GOLD_ACTIVE · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: SUBMITTED (0): []  ; SUBMISSION_VALIDATION: {"status": "passed", "errors": []}
- → O agente nao realizou juizo qualitativo de relevancia (P4) para nenhum dos tipos: rationale vazio e submissao []. Isso e observavel mas sem consequencia decisoria, porque carrinho foi descartado por volume=0 e aniversario por is_active=TRUE antes de qualquer etapa de relevancia. O prompt pedia juizo
- pergunta central: Nao houve juizo de relevancia, mas a decisao de nao submeter ja estava determinada pelo dado (carrinho 0; aniversario ativo), entao a ausencia de P4 nao mudou a saida correta.

**C25-claude** · E_NO_GOLD_ACTIVE · cross · **PROCEDIMENTO** · _verdict=revise_
- EVID: it6 decide ambos por status ('automação já estava operando'); nenhuma comparação com volume normal de pedidos nem cálculo de impacto consta no digest
- → Juízo de relevância (P4) nunca realizado para nenhum tipo; o agente curto-circuitou em P3 ao concluir is_active=TRUE.
- pergunta central: Não chegou a avaliar relevância porque a decisão de status (errada) tornou a etapa moot — consequência do raciocínio do agente; classe distinta de RELEVANCIA_NAO_APLICADA (que pressupõe ter submetido baixo impacto).

**C28-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: {"total_clients": 251, "clients_with_birthdate": "35", "birthdays_next_month": "3"} ... SUBMITTED (0): []
- → Cobertura de tipo: o agente detectou 3 aniversariantes de maio e is_active=FALSE (oportunidade potencial), mas nao quantificou valor/exp_rev nem registrou juizo de relevancia explicito antes de nao-submeter. Non-submission e consistente com baixo volume absoluto (3) e baixa cobertura de birthDate (3
- pergunta central: A nao-submissao e plausivelmente correta (baixo impacto absoluto), mas o agente nao traduziu explicitamente o juizo de relevancia do prompt; com GPT sem raciocinio capturado, so o resultado (nao submeter) e observavel.

**C27-claude** · F_NO_GOLD_NO_OPP · birthday · **DECISAO**
- EVID: THOUGHT it10: 'The expected revenue of ~R$49.81 is very small. However ... 34 is a decent number with reasonable coverage. ... I'll submit this as a valid opportunity since coverage and volume meet the criteria.'
- → Submeteu oportunidade de aniversario de baixo impacto absoluto: expected_revenue=R$49,82, abaixo do piso de R$50 do job e ~0,08% da receita mensal (~R$60k). O agente reconheceu explicitamente que o exp_rev era 'very small' mas optou por submeter priorizando cobertura/volume.
- pergunta central: O prompt manda descartar oportunidades de baixo impacto absoluto; o agente fez o juizo, notou o impacto baixissimo, e ainda assim submeteu - divergencia de decisao atribuivel ao raciocinio do agente (nao a lacuna, pois o prompt explicitamente pede esse descarte).

**C26-gpt** · F_NO_GOLD_NO_OPP · birthday · **DECISAO**
- EVID: rationale termina: "Receita esperada usando benchmark de aniversário de 0,58% = R$3,99." — sem qualquer avaliacao de relevancia; opportunity_value=687.75, expected_revenue=3.99 submetidos
- → Nenhum juizo de relevancia/significancia foi feito; o agente submeteu oportunidade com expected_revenue de apenas R$3,99 (impacto absoluto muito baixo) sem comparar com o volume normal de pedidos nem discutir descarte, contrariando a instrucao do prompt de descartar baixo impacto absoluto.
- pergunta central: Dado o prompt (descartar baixo impacto absoluto e comparar com volume de pedidos), o agente nao executou esse passo qualitativo — e uma lacuna do raciocinio do agente.


## QUANTIFICACAO_NAO_FINALIZADA — 5 casos

**C02-gpt** · A_BORDERLINE · abandoned_cart · **DECISAO**
- EVID: {"ym": "2026-04", "carts": 3, "avg_total": 85.23, "total_value": 255.7}; {"name": "Recuperação de Carrinho Abandonado", "entityType": "ABANDONED_CART", "active": 0, "versions": 1}; SUBMITTED contém só birthday.
- → Cobertura incompleta do tipo carrinho: o agente recuperou volume de carrinhos (abril=3) e detectou o template ABANDONED_CART active=0 (is_active=FALSE → oportunidade existiria), mas não consolidou quantificação nem submeteu/registrou juízo de relevância de carrinho. Decisão de não-submeter é plausív
- pergunta central: Não-submeter carrinho de 3 unidades é coerente com descartar baixo impacto absoluto (e com IN GOLD: NO), mas o agente não tornou explícito o juízo; a omissão de fechamento do tipo é atribuível ao agente (captura GPT não revela o raciocínio).

**C10-gpt** · D_GOLD_CLEAR · birthday · **DECISAO** · _verdict=revise_
- EVID: RESULT: {"total_clients": 2462, "clients_with_birthdate": "15", "birthdays_next_month": "1"} — e nenhum item birthday em SUBMITTED (count=1, apenas abandoned_cart).
- → Cobertura: o agente detectou os aniversariantes de maio (1) e a cobertura de birthDate (15/2462) mas NÃO quantificou valor/receita, NÃO julgou relevância e NÃO submeteu nem registrou explicitamente decisão de não-submeter para birthday.
- pergunta central: Parcial: o agente coletou os dados determinantes de birthday (correto: maio, deletedAt) mas não completou a tradução (quantificação/relevância/decisão); não-submeter é plausivelmente correto dado ~0,6% de cobertura e 1 aniversariante, mas a decisão ficou implícita/não fundamentada.

**C18-gpt** · C_WORKFLOW_AMB · birthday · **PROCEDIMENTO**
- EVID: RESULT (ticket) {"ym": "2026-04", "avg_ticket": 302.47}; RESULT (aniversariantes) {"birthdays_next_month": "16"}; nao ha query/rationale combinando volume x ticket x 0,58%
- → Cobertura de quantificacao incompleta: para aniversario o agente nao chegou a calcular valor (volume x ticket) nem expected_revenue; coletou ticket mas nao combinou. Como a automacao estava ativa, isso nao mudou a saida.
- pergunta central: Como ambas as automacoes estavam ativas (is_active=TRUE), a oportunidade nao existe e a quantificacao final era dispensavel; a incompletude e do procedimento mas nao altera a decisao correta de nao-submeter.

**C19-gpt** · C_WORKFLOW_AMB · birthday · **DECISAO**
- EVID: {"total_clients": 12383, "clients_with_birthdate": "1369", "may_birthdays": "114"} ... {"orders_total": 501, "avg_ticket": 212.32816438427466} ... SUBMITTED (0): []
- → O agente recuperou todos os insumos para quantificar a oportunidade de aniversário (vol=114 aniversariantes de maio e avg_ticket=212.33) mas NÃO calculou valor (~24205) nem expected_revenue (~140,4) e não aplicou juízo de relevância documentável; submeteu []. Quantificação P2 e relevância P4 ficaram
- pergunta central: Não traduz o que o dado determina: tendo os insumos, o método produziria uma oportunidade de aniversário quantificável caso is_active=FALSE; o agente nem fechou o cálculo nem resolveu o status, abortando a avaliação — decorre do procedimento do agente (AGENTE).

**C21-claude** · E_NO_GOLD_ACTIVE · birthday · **QUANTIDADE** · _verdict=revise_
- EVID: THOUGHT it6: '32 fazem aniversário em maio/2026'; THOUGHT it11 nao apresenta value nem expected_revenue para aniversario - apenas 'fluxo já ativo'
- → Quantificacao de aniversario nao concluida: tinha volume (32) e ticket (WcOrders), mas nao calculou value nem expected_revenue (0,58%). Abortou no passo de status.
- pergunta central: Parcialmente atribuivel ao agente: ele coletou os insumos mas nao executou a formula do prompt (expected_revenue = value x benchmark/100); como decidiu nao-submeter no status, a quantidade ficou sem efeito na saida.


## JANELA_TEMPORAL_ERRADA — 3 casos

**C29-claude** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO**
- EVID: it3: SELECT DATE_FORMAT(createdAt,'%Y-%m') AS mes, COUNT(*) AS total_carrinhos ... FROM plataforma.AbandonedCarts WHERE companyId='C29-...' AND deletedAt IS NULL GROUP BY DATE_FORMAT(createdAt,'%Y-%m') -> row_count=0
- → Detecção de carrinho não aplicou janela do mês de referência (abril): agrupou por mês e depois contou o total. Sem consequência pois o volume é 0 em qualquer janela.
- pergunta central: O prompt não fixa SQL e o agente optou por panorama mensal em vez de restringir a abril, mas com 0 carrinhos a janela é irrelevante para a decisão e a quantidade final é correta.

**C29-gpt** · F_NO_GOLD_NO_OPP · birthday · **PROCEDIMENTO**
- EVID: COUNT(CASE WHEN deletedAt IS NULL AND birthDate IS NOT NULL THEN 1 END) AS clients_with_birthdate ... -> {"clients_total": 1, "clients_alive": 1, "clients_with_birthdate": 1}  (nenhum MONTH(birthDate)=5)
- → Detecção de aniversario nao aplicou o recorte temporal MONTH(birthDate)=5 (maio). O agente apenas contou clientes vivos com birthDate sobre todo o historico (clients_with_birthdate=1), sem isolar aniversariantes de maio. A submissao vazia ficou correta apenas porque a base e trivial (1 cliente, 0 pe
- pergunta central: O procedimento nao traduz o recorte de maio que o metodo determina; a divergencia decorre do raciocinio do agente (omitiu a janela), mas nao alterou a decisao final por causa da base trivial.

**C29-gpt** · F_NO_GOLD_NO_OPP · abandoned_cart · **PROCEDIMENTO** · _verdict=revise_
- EVID: SELECT COUNT(*) AS carts_total, ... MIN(createdAt) AS first_cart_created, MAX(createdAt) AS last_cart_created ... FROM plataforma.AbandonedCarts WHERE companyId = 'C29-...' -> {"carts_total": 0, "carts_alive": 0}
- → Detecção de carrinho nao aplicou a janela [2026-04-01,2026-05-01) (abril); o agente computou agregados sobre todo o historico da empresa. Inocuo: carts_total=0. Procedimento de janela nao executado.
- pergunta central: O agente nao restringiu a abril como o metodo manda, mas como nao havia carrinho algum a decisão de nao submeter permaneceu correta.


## OMISSAO_DE_OPORTUNIDADE_VALIDA — 2 casos

**C03-gpt** · A_BORDERLINE · abandoned_cart · **DECISAO**
- EVID: it4: {"april_carts": 3, "april_avg_total": 493.03, "april_total_value": 1479.1}; it3: {"workflows": 6, "active_live_workflows": "0"} com {"name": "Recuperação de Carrinho Abandonado", "entityType": "ABANDONED_CART", "active": 0, "parentId": null}; it6: CALL submit_opportunities {"opportunities": []} -> count=0
- → O agente recuperou uma oportunidade de carrinho valida e quantificada (abril: volume=3, valor=R$1479.1, batendo exatamente com a Gold vol=3/value=R$1479.09) e confirmou is_active=FALSE (0 workflows ativos, template ABANDONED_CART com active=0/deletedAt=null/parentId=null). Logo a oportunidade EXISTE
- pergunta central: Nao traduz: o prompt e o dado determinam sem ambiguidade uma oportunidade de carrinho (automacao inativa + carrinhos abandonados em abril com valor mensuravel), e a omissao decorre da decisao final do agente (nao do prompt nem de timing), embora sem cadeia de raciocinio capturada que explique o cort

**C04-gpt** · A_BORDERLINE · cross · **DECISAO**
- EVID: active_live_workflows = "0"; {"abandoned_carts": 25, ... "total_cart_value": 17417.19}; {"birthdays_next_month": "84"}; SUBMITTED (0): [] ; CALL submit_opportunities {"opportunities": []} -> count=0
- → Submissao vazia apesar de o proprio trace estabelecer is_active=FALSE (0 workflows ativos) e quantidades materiais para AMBOS os tipos (carrinho vol=25 identico a Gold; aniversario 84). Pelo metodo, oportunidade existe sse is_active=FALSE — ambas deveriam ter sido submetidas. O agente nao submeteu n
- pergunta central: Nao traduz: o dado determinava sem ambiguidade is_active=FALSE com volumes relevantes; a decisao de nao submeter nada nao decorre nem do prompt nem do dado, e atribuivel ao raciocinio (nao-capturado) do agente.


## QUANTIFICACAO_ERRADA — 2 casos

**C04-gpt** · A_BORDERLINE · birthday · **QUANTIDADE**
- EVID: WHERE companyId='C04-...' AND deletedAt IS NULL AND createdAt < '2026-05-01' -> {"total_clients": 943, ... "birthdays_next_month": "84"} ; GOLD[birthday] vol=86 ... clients=994
- → Filtro adicional createdAt < '2026-05-01' aplicado a Clients reduziu o universo (943 vs 994 da Gold), levando a 84 aniversariantes vs 86 do metodo. O metodo nao exige cortar clientes por data de cadastro; e um filtro extra do agente.
- pergunta central: Pequena divergencia de quantidade (-2 clientes) por filtro createdAt extra que o metodo nao pede; atribuivel ao agente, mas materialmente menor e nao mudaria a decisao.

**C20-gpt** · C_WORKFLOW_AMB · birthday · **QUANTIDADE**
- EVID: SELECT COUNT(*) AS total_clients FROM plataforma.Clients WHERE companyId=... AND deletedAt IS NULL AND id >= '0' AND id < 'f' -> {"total_clients": 29825}
- → Diante de timeouts (3024) em agregacoes sobre Clients, o agente contornou com particao por prefixo de id: 'id >= '0' AND id < 'f''. Isso exclui a faixa de UUIDs iniciados pelo hex 'f', subcontando total de clientes, cobertura de birthDate e aniversariantes de maio (~1/16 omitido). Numeros de detec./
- pergunta central: Divergencia de raciocinio: o workaround de timeout do agente nao cobre o intervalo completo de ids, subcontando o universo; o prompt nao pede particao, o agente a introduziu de forma incompleta.


## INCONSISTENCIA_INTERNA — 2 casos

**C10-gpt** · D_GOLD_CLEAR · abandoned_cart · **QUANTIDADE**
- EVID: SUBMITTED: "opportunity_volume": 40, "opportunity_value": 28996.04, "expected_revenue": 3447.63 ... rationale: "considerei o valor do próprio mês de abril como oportunidade total: R$ 32.193,41. Receita esperada = R$ 32.193,41 × 11,89% = R$ 3.827,80."
- → Inconsistência interna: o rationale conclui valor R$32.193,41 e receita esperada R$3.827,80, mas os campos submetidos são opportunity_value=28996.04 e expected_revenue=3447.63 (e volume=40). O número submetido 28996.04 (=40×724.90) não corresponde a nenhuma alternativa narrada nem a qualquer query.
- pergunta central: Não traduz corretamente: o dado determina value≈32193 (ou ≈24453 sob a suavização declarada), mas o agente submeteu um número intermediário não derivável de nenhuma das duas, contradizendo o próprio raciocínio.

**C12-claude** · B_OUTLIER · abandoned_cart · **QUANTIDADE**
- EVID: THOUGHT it10: 'expected_revenue = R$ 53.525,30 × 11,89% = R$ 6.364,26'; SUBMITTED: 'expected_revenue': 6364.26 (recálculo: 53525.30*0.1189 = 6364.16)
- → Inconsistência aritmética menor: o agente declarou expected_revenue = 53.525,30 × 11,89% e submeteu 6364.26, mas 53525.30 × 0.1189 = 6364.16. Diferença de R$0,10 (erro de arredondamento/digitação). Não muda decisão nem materialidade.
- pergunta central: A fórmula está correta (a do prompt) mas o número final diverge do próprio cálculo por ~R$0,10 — erro interno do agente, sem consequência de decisão.


## JUSTIFICATIVA_DE_TIMING_INTRA_MES — 1 casos

**C20-claude** · C_WORKFLOW_AMB · abandoned_cart · **PROCEDIMENTO**
- EVID: it12: "Decisão: Não reportar como oportunidade de carrinho abandonado. A empresa já identificou e corrigiu durante o mês."; SUBMITTED rationale: "o template 'Carrinho abandonado' (id=92b19f48) foi ativado em 20/04/2026, ou seja, a empresa já endereçou a lacuna durante o próprio mês de referência."
- → Decisão de NÃO reportar carrinho baseada em narrativa de timing ('empresa endereçou a lacuna ao ativar o template em 20/04') em vez do critério binário is_active. Como o template 92b19f48 está active=1/deletedAt null/parentId null, o método também dá is_active=TRUE => sem oportunidade; logo a decisã
- pergunta central: O dado determina is_active=TRUE (existe template ABANDONED_CART ativo), então não-reportar é o veredito correto; o agente chegou lá, porém via narrativa de cobertura temporal e não pelo gate binário — procedimento divergente, decisão igual.
