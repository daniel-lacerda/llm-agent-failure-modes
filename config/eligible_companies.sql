-- Empresas elegíveis no mês de referência.
-- Critério derivado do ETL Bronze→Silver→Gold (etl/workflow_analytics_monthly/job.py
-- load_active_companies + etl/revenue_engine_events/job.py calculate_company_context_windowed):
--
--   deletedAt IS NULL
--   isTest = 0
--   DATEDIFF(eval_date, createdAt) >= 10  (min_company_lt_days = 10)
--
-- O Glue job usa CURRENT_DATE() (executa no dia 1 do mês seguinte ao reference_month).
-- Aqui usamos `{reference_month_start}` + 1 mês como proxy (substituído pelo runner
-- como 'YYYY-MM-01' do mês seguinte ao de referência) — assim o universo bate com o
-- que a Gold "viu" quando foi gerada, independente da data em que rodamos o experimento.
--
-- Query DEVE retornar uma única coluna `company_id` (inteiro ou string — char(36) UUID
-- no caso da [Plataforma]; o runner converte). Não usar JOIN com tabelas pesadas — esta query
-- é executada sem timeout (não passa pelo gate execute_sql do agente).

SELECT id AS company_id
FROM plataforma.Companies
WHERE deletedAt IS NULL
  AND isTest = 0
  AND DATEDIFF(DATE_ADD('{reference_month_start}', INTERVAL 1 MONTH), createdAt) >= 10
