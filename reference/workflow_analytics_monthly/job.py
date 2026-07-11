"""
Glue Job: workflow_analytics_monthly (Bronze → Prata)

Descrição:
    Gera a tabela prata workflow_analytics_monthly com métricas de performance
    e oportunidade por empresa/mês/tipo de workflow.

Granularidade:
    Uma linha por company_id + reference_month + flow_type

Flow Types (MVP):
    - abandoned_cart
    - birthday

Métricas Derivadas (percentuais):
    - conversion_rate: taxa de conversão do workflow (%)
    - contact_rate: taxa de conversão de execuções em contatos (%)
    - abandoned_cart_ratio: proporção de carrinhos abandonados vs pedidos (%)
    - birthdate_coverage_ratio: cobertura de aniversários na base de clientes (%)
    - avg_abandoned_cart_value: valor médio por carrinho abandonado (R$)

Execução:
    - Frequência: Mensal (dia 1 de cada mês)
    - Calcula: Mês anterior (reference_month)

Autor: Daniel Lacerda
Versão: 4.0
Glue Version: 5.1 (Spark 3.5.6, Python 3.11)
"""

import sys
import logging
from datetime import date
from dateutil.relativedelta import relativedelta
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, IntegerType, BooleanType, DateType, DoubleType, TimestampType

# Logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
logger.addHandler(handler)

# =============================================================================
# CONFIGURAÇÕES
# =============================================================================

CONFIG = {
    # Catálogos e databases (Glue Catalog)
    # - source: Iceberg via catálogo explícito "glue_catalog" (SparkCatalog + GlueCatalog impl)
    # - target: Hive/Parquet via catálogo padrão (spark_catalog)
    "source_catalog": "glue_catalog",
    "source_db": "plataforma_silver",
    "source_warehouse": "s3://<lake-warehouse-bucket>/silver/",
    "target_db": "metrics-db",
    
    # Tabela de saída
    "output_table": "workflow_analytics_monthly",
    
    # S3 paths
    "output_path": "s3://<data-warehouse-bucket>/data-in/metrics/csm-agent/silver/workflow_analytics_monthly/",
    
    # Flow types suportados (MVP)
    "flow_types": ["ABANDONED_CART", "BIRTH_DATE"],
    
    # Mapeamento para nome final
    "flow_type_mapping": {
        "ABANDONED_CART": "abandoned_cart",
        "BIRTH_DATE": "birthday"
    },

    # Data-quality guards
    # mom_anomaly_ratio: emite warning quando uma métrica mensal salta > K× ou < 1/K× vs o mês
    #   anterior. Apenas observabilidade — não filtra.
    "mom_anomaly_ratio": 5.0
}

# =============================================================================
# INICIALIZAÇÃO
# =============================================================================

def init_glue_context() -> tuple[SparkSession, GlueContext, Job, date]:
    """Inicializa o contexto do Glue e Spark. Reference_month hardcoded para o
    experimento de avaliação do agente CSM — manter fixo durante a fase de
    coleta de dados para garantir comparabilidade entre execuções repetidas.
    """
    args = getResolvedOptions(sys.argv, ['JOB_NAME'])
    reference_month = date.fromisoformat('2026-04-01')

    catalog = CONFIG['source_catalog']

    spark = (
        SparkSession.builder
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
        .config("spark.sql.parquet.compression.codec", "snappy")
        .config("spark.sql.parquet.datetimeRebaseModeInRead", "LEGACY")
        .config("spark.sql.parquet.datetimeRebaseModeInWrite", "LEGACY")
        # Registra catálogo Iceberg "glue_catalog" apontando para o Glue Data Catalog + S3.
        # JARs e extensões são providos pelo job arg --datalake-formats iceberg.
        .config(f"spark.sql.catalog.{catalog}", "org.apache.iceberg.spark.SparkCatalog")
        .config(f"spark.sql.catalog.{catalog}.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog")
        .config(f"spark.sql.catalog.{catalog}.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
        .config(f"spark.sql.catalog.{catalog}.warehouse", CONFIG['source_warehouse'])
        # HTTP pool do S3FileIO (AWS SDK v2) — NÃO é afetado por spark.hadoop.fs.s3a.*.
        # Default do SDK é ~50, insuficiente para scans paralelos de Iceberg.
        .config(f"spark.sql.catalog.{catalog}.http-client.apache.max-connections", "1000")
        .config(f"spark.sql.catalog.{catalog}.http-client.apache.connection-timeout-ms", "120000")
        .config(f"spark.sql.catalog.{catalog}.http-client.apache.socket-timeout-ms", "120000")
        .getOrCreate()
    )

    glue_context = GlueContext(spark.sparkContext)
    job = Job(glue_context)
    job.init(args['JOB_NAME'], args)

    return spark, glue_context, job, reference_month

def get_date_boundaries(reference_month: date) -> dict:
    """Calcula os limites de data para os filtros."""
    next_month = reference_month + relativedelta(months=1)
    birthdays_target_month = next_month.month
    
    return {
        "reference_month": reference_month,
        "month_start": reference_month,
        "month_end": next_month,
        "birthdays_target_month": birthdays_target_month
    }

# =============================================================================
# FASE 1: FUNDAÇÕES (Tabelas pequenas, broadcast)
# =============================================================================

def load_active_companies(spark: SparkSession) -> DataFrame:
    """
    1.1 - Carrega empresas ativas.
    
    Critérios:
        - deletedat IS NULL (não deletada)
        - istest = 0 (não é teste)
    """
    df = spark.sql(f"""
        SELECT id AS company_id
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_companies
        WHERE deletedat IS NULL
          AND istest = 0
    """)
    
    return F.broadcast(df)

def load_workflow_type_mapping(spark: SparkSession) -> DataFrame:
    """
    1.2 - Cria mapeamento template_id → (company_id, flow_type).

    Estratégia por entityType:
        - ABANDONED_CART: direto da tabela db_workflows (entityType = 'ABANDONED_CART')
        - BIRTH_DATE: cadeia completa workflows → steps → triggers → rules
          (entityType = 'CUSTOMER', rule type = 'BIRTH_DATE')

    Inclui company_id para derivar is_active sem query adicional.
    """
    db = f"{CONFIG['source_catalog']}.{CONFIG['source_db']}"

    df = spark.sql(f"""
        SELECT DISTINCT
            w.id AS template_id,
            w.companyid AS company_id,
            'ABANDONED_CART' AS flow_type
        FROM {db}.db_workflows w
        WHERE w.type = 'TEMPLATE'
          AND w.parentid IS NULL
          AND COALESCE(w.active, 0) = 1
          AND w.deletedat IS NULL
          AND w.entityType = 'ABANDONED_CART'

        UNION ALL

        SELECT DISTINCT
            w.id AS template_id,
            w.companyid AS company_id,
            str.type AS flow_type
        FROM {db}.db_workflows w
        INNER JOIN {db}.db_workflowsteps ws
            ON w.id = ws.workflowid
        INNER JOIN {db}.db_steptriggers st
            ON ws.id = st.workflowstepid
        INNER JOIN {db}.db_steptriggerrules str
            ON st.id = str.steptriggerid
            AND str.type = 'BIRTH_DATE'
        WHERE w.type = 'TEMPLATE'
          AND w.parentid IS NULL
          AND COALESCE(w.active, 0) = 1
          AND w.deletedat IS NULL
          AND w.entityType = 'CUSTOMER'
    """)

    return F.broadcast(df)

def create_base_companies_x_flowtypes(
    spark: SparkSession, 
    active_companies: DataFrame
) -> DataFrame:
    """
    1.3 - Cria produto cartesiano: empresas × flow_types.
    
    Garante que toda empresa ativa tenha uma linha para cada flow_type,
    mesmo que não tenha atividade naquele tipo.
    """
    flow_types_df = spark.createDataFrame(
        [(ft,) for ft in CONFIG['flow_types']], 
        ["flow_type"]
    )
    
    base_df = active_companies.crossJoin(F.broadcast(flow_types_df))
    
    return base_df

# =============================================================================
# FASE 2: MÉTRICAS DE CONTEXTO (Não dependem de flow_type)
# =============================================================================

def calculate_company_clients_metrics(
    spark: SparkSession, 
    active_companies: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    2.1 - Métricas de clientes (snapshot).
    
    Métricas:
        - company_total_clients: total de clientes (INTERMEDIÁRIO para birthdate_coverage_ratio)
        - clients_with_birthdate: clientes com data de aniversário preenchida
        - birthdays_next_month: clientes com aniversário no mês seguinte
    """
    birthdays_month = date_bounds['birthdays_target_month']
    
    clients_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            id AS client_id,
            birthdate
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_clients
        WHERE deletedat IS NULL
    """)
    
    # Join com empresas ativas e agregação
    metrics_df = (
        active_companies
        .join(clients_df, on="company_id", how="left")
        .groupBy("company_id")
        .agg(
            F.count("client_id").alias("company_total_clients"),
            F.count("birthdate").alias("clients_with_birthdate"),
            F.count(
                F.when(F.month("birthdate") == birthdays_month, 1)
            ).alias("birthdays_next_month")
        )
    )
    
    return metrics_df

def calculate_company_orders_count(
    spark: SparkSession, 
    active_companies: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    2.2 - Total de pedidos completados da empresa no mês.
    
    Métrica intermediária: company_total_orders é usado como denominador
    para o cálculo de abandoned_cart_ratio.
    Não aparece no output final da tabela Silver.
    """
    month_start = date_bounds['month_start']
    month_end = date_bounds['month_end']
    
    orders_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            id AS order_id
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_wcorders
        WHERE deletedat IS NULL
          AND status = 'completed'
          AND createdat >= timestamp '{month_start} 00:00:00'
          AND createdat < timestamp '{month_end} 00:00:00'
    """)
    
    metrics_df = (
        active_companies
        .join(orders_df, on="company_id", how="left")
        .groupBy("company_id")
        .agg(
            F.count("order_id").alias("company_total_orders")
        )
    )
    
    return metrics_df

def calculate_abandoned_carts_metrics(
    spark: SparkSession,
    active_companies: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    2.3 - Métricas de carrinhos abandonados (mensal).

    Contagem por pares distintos de (wcid, url). Filtra deletedat IS NULL.
    Valor do carrinho: total mais recente por (wcid, url) via createdat DESC, com
    desempate determinístico por id ASC (A4 — evita drift de output entre re-execuções
    quando há rows com createdat idênticos).

    Métricas:
        - abandoned_cart_count: total de carrinhos abandonados (distinct wcid + url pairs)
        - abandoned_cart_value: valor total dos carrinhos (baseado nos pares distintos)
    """
    month_start = date_bounds['month_start']
    month_end = date_bounds['month_end']

    carts_df = spark.sql(f"""
        SELECT company_id, wcid, url, total
        FROM (
            SELECT
                companyid AS company_id,
                wcid,
                url,
                total,
                ROW_NUMBER() OVER (
                    PARTITION BY companyid, wcid, url
                    ORDER BY createdat DESC, id ASC
                ) AS rn
            FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_abandonedcarts
            WHERE deletedat IS NULL
              AND createdat >= timestamp '{month_start} 00:00:00'
              AND createdat < timestamp '{month_end} 00:00:00'
        ) t
        WHERE rn = 1
    """)

    metrics_df = (
        active_companies
        .join(carts_df, on="company_id", how="left")
        .groupBy("company_id")
        .agg(
            F.count("wcid").alias("abandoned_cart_count"),
            F.coalesce(F.round(F.sum("total"), 2), F.lit(0.0)).alias("abandoned_cart_value")
        )
    )

    return metrics_df

# =============================================================================
# FASE 3: MÉTRICAS POR FLOW_TYPE (Padrão A - top-down)
# =============================================================================

def build_workflow_chain(
    spark: SparkSession,
    workflow_type_mapping: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    3.0 - Constrói a cadeia de workflows executados no mês.

    Intermediário usado para contagem de executions.
    Deriva flow_type via join com template mapping (parentid → template_id).

    Retorna:
        workflow_id, company_id, parent_id, flow_type
    """
    month_start = date_bounds['month_start']
    month_end = date_bounds['month_end']

    real_workflows = spark.sql(f"""
        SELECT
            w.id AS workflow_id,
            w.companyid AS company_id,
            w.parentid AS parent_id
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_workflows w
        WHERE w.type = 'REAL'
          AND w.parentid IS NOT NULL
          AND w.createdat >= timestamp '{month_start} 00:00:00'
          AND w.createdat < timestamp '{month_end} 00:00:00'
    """)

    # company_id já vem de real_workflows; drop do mapping mantém consistência de padrão
    mapping = workflow_type_mapping.drop("company_id")

    df = (
        real_workflows
        .join(
            mapping,
            real_workflows.parent_id == mapping.template_id,
            how="inner"
        )
        .select("workflow_id", "company_id", "parent_id", "flow_type")
    )

    return df

def calculate_executions_metrics(
    workflow_chain: DataFrame
) -> DataFrame:
    """
    3.1 - Métricas de execuções por flow_type.
    
    Métricas:
        - executions: contagem distinta de workflows executados
    """
    executions_df = (
        workflow_chain
        .groupBy("company_id", "flow_type")
        .agg(
            F.countDistinct("workflow_id").alias("executions")
        )
    )
    
    return executions_df

def calculate_is_active_metrics(
    workflow_type_mapping: DataFrame
) -> DataFrame:
    """
    3.2 - Marca is_active por empresa/flow_type.

    Como workflow_type_mapping já contém apenas templates ativos com company_id,
    basta agrupar por (company_id, flow_type) e marcar como ativo.

    Métricas:
        - is_active: TRUE se pelo menos um template do flow_type está ativo na empresa
    """
    return (
        workflow_type_mapping
        .select("company_id", "flow_type")
        .distinct()
        .withColumn("is_active", F.lit(True))
    )

# =============================================================================
# FASE 4: MÉTRICAS POR FLOW_TYPE (Padrão B - bottom-up)
# =============================================================================

def calculate_messages_metrics(
    spark: SparkSession,
    active_companies: DataFrame,
    workflow_type_mapping: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    4.1 - Mensagens enviadas por flow_type (distinct por phone).

    Métricas:
        - messages_sent: clientes distintos (phone) contactados via coupon alerts
    """
    month_start = date_bounds['month_start']
    month_end = date_bounds['month_end']
    
    messages_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            id AS message_id,
            phone,
            workflowid
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_wccouponalerts
        WHERE deletedat IS NULL
          AND completed = 1
          AND workflowid IS NOT NULL
          AND createdat >= timestamp '{month_start} 00:00:00'
          AND createdat < timestamp '{month_end} 00:00:00'
    """)

    # company_id já vem de messages_df; drop do mapping evita ambiguidade na agregação
    mapping = workflow_type_mapping.drop("company_id")

    metrics_df = (
        messages_df
        .join(active_companies, on="company_id", how="inner")
        .join(
            mapping,
            messages_df.workflowid == mapping.template_id,
            how="inner"
        )
        .groupBy("company_id", "flow_type")
        .agg(
            F.countDistinct("phone").alias("messages_sent")
        )
    )
    
    return metrics_df

def calculate_tasks_metrics(
    spark: SparkSession,
    active_companies: DataFrame,
    workflow_type_mapping: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    4.2 - Tasks concluídas por flow_type (distinct por phone).

    Métricas:
        - tasks_concluded: clientes distintos (phone) contactados via tasks
    """
    month_start = date_bounds['month_start']
    month_end = date_bounds['month_end']
    
    tasks_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            id AS task_id,
            phone,
            workflowid
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_tasks
        WHERE deletedat IS NULL
          AND (concluded = 1 OR concludedat IS NOT NULL)
          AND workflowid IS NOT NULL
          AND createdat >= timestamp '{month_start} 00:00:00'
          AND createdat < timestamp '{month_end} 00:00:00'
    """)

    # company_id já vem de tasks_df; drop do mapping evita ambiguidade na agregação
    mapping = workflow_type_mapping.drop("company_id")

    metrics_df = (
        tasks_df
        .join(active_companies, on="company_id", how="inner")
        .join(
            mapping,
            tasks_df.workflowid == mapping.template_id,
            how="inner"
        )
        .groupBy("company_id", "flow_type")
        .agg(
            F.countDistinct("phone").alias("tasks_concluded")
        )
    )
    
    return metrics_df

def calculate_conversions_metrics(
    spark: SparkSession,
    active_companies: DataFrame,
    workflow_type_mapping: DataFrame,
    date_bounds: dict
) -> DataFrame:
    """
    4.3 - Conversões (orders e revenue) por flow_type.
    
    Métricas:
        - converted_orders: pedidos atribuídos ao workflow
        - converted_revenue: receita atribuída ao workflow
    """
    month_start = date_bounds['month_start']
    month_end = date_bounds['month_end']
    
    orders_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            id AS order_id,
            total,
            workflowid
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_wcorders
        WHERE deletedat IS NULL
          AND status = 'completed'
          AND incomerevenuetype = 'MESSAGE'
          AND workflowid IS NOT NULL
          AND createdat >= timestamp '{month_start} 00:00:00'
          AND createdat < timestamp '{month_end} 00:00:00'
    """)

    # company_id já vem de orders_df; drop do mapping evita ambiguidade na agregação
    mapping = workflow_type_mapping.drop("company_id")

    metrics_df = (
        orders_df
        .join(active_companies, on="company_id", how="inner")
        .join(
            mapping,
            orders_df.workflowid == mapping.template_id,
            how="inner"
        )
        .groupBy("company_id", "flow_type")
        .agg(
            F.count("order_id").alias("converted_orders"),
            F.coalesce(F.round(F.sum("total"), 2), F.lit(0.0)).alias("converted_revenue")
        )
    )
    
    return metrics_df

# =============================================================================
# FASE 5: CONSOLIDAÇÃO
# =============================================================================

def consolidate_metrics(
    base_df: DataFrame,
    executions_df: DataFrame,
    is_active_df: DataFrame,
    messages_df: DataFrame,
    tasks_df: DataFrame,
    conversions_df: DataFrame,
    clients_df: DataFrame,
    orders_count_df: DataFrame,
    carts_df: DataFrame
) -> DataFrame:
    """
    5.1 e 5.2 - Consolida todas as métricas via LEFT JOINs.
    
    Base: empresas × flow_types (garante todas as combinações)
    """
    # JOINs de métricas por flow_type
    result = (
        base_df
        .join(
            executions_df, 
            on=["company_id", "flow_type"], 
            how="left"
        )
        .join(
            is_active_df, 
            on=["company_id", "flow_type"], 
            how="left"
        )
        .join(
            messages_df, 
            on=["company_id", "flow_type"], 
            how="left"
        )
        .join(
            tasks_df, 
            on=["company_id", "flow_type"], 
            how="left"
        )
        .join(
            conversions_df, 
            on=["company_id", "flow_type"], 
            how="left"
        )
    )
    
    # JOINs de métricas de contexto (company-level)
    result = (
        result
        .join(clients_df, on="company_id", how="left")
        .join(orders_count_df, on="company_id", how="left")
        .join(carts_df, on="company_id", how="left")
    )
    
    return result

# =============================================================================
# FASE 6: TRANSFORMAÇÕES FINAIS
# =============================================================================

def apply_null_zero_rules(df: DataFrame) -> DataFrame:
    """
    6.1 - Aplica regras de NULL vs 0.
    
    - Métricas de volume: COALESCE → 0
    - Métricas de valor: COALESCE → 0.00
    - Flags: COALESCE → FALSE
    - Métricas calculadas: mantém NULL se divisor = 0
    """
    return df.select(
        # PKs
        F.col("company_id"),
        F.col("flow_type"),
        
        # Performance do Workflow (volume)
        F.coalesce(F.col("is_active").cast(BooleanType()), F.lit(False)).alias("is_active"),
        F.coalesce(F.col("executions"), F.lit(0)).alias("executions"),
        F.coalesce(F.col("messages_sent"), F.lit(0)).alias("messages_sent"),
        F.coalesce(F.col("tasks_concluded"), F.lit(0)).alias("tasks_concluded"),
        F.coalesce(F.col("converted_orders"), F.lit(0)).alias("converted_orders"),
        F.coalesce(F.col("converted_revenue"), F.lit(0.0)).alias("converted_revenue"),
        
        # Intermediários para cálculo de ratios (não aparecem no output final)
        F.coalesce(F.col("company_total_orders"), F.lit(0)).alias("company_total_orders"),
        F.coalesce(F.col("company_total_clients"), F.lit(0)).alias("company_total_clients"),
        
        # Métricas Específicas - Abandoned Cart
        F.coalesce(F.col("abandoned_cart_count"), F.lit(0)).alias("abandoned_cart_count"),
        F.coalesce(F.col("abandoned_cart_value"), F.lit(0.0)).alias("abandoned_cart_value"),
        
        # Métricas Específicas - Birthday
        F.coalesce(F.col("clients_with_birthdate"), F.lit(0)).alias("clients_with_birthdate"),
        F.coalesce(F.col("birthdays_next_month"), F.lit(0)).alias("birthdays_next_month")
    )

def calculate_derived_metrics(df: DataFrame) -> DataFrame:
    """
    6.2 - Calcula métricas derivadas (todas em formato percentual).
    
    - conversion_rate: (converted_orders / (messages_sent + tasks_concluded)) × 100
      → ratio contato→pedido; pode superar 100% (1 contato pode gerar N pedidos)
    - contact_rate: ((messages_sent + tasks_concluded) / executions) × 100
      → ratio execução→contato; pode superar 100% (1 execução pode gerar N contatos)
    - abandoned_cart_ratio: (abandoned_cart_count / company_total_orders) × 100
    - birthdate_coverage_ratio: (clients_with_birthdate / company_total_clients) × 100
    - avg_abandoned_cart_value: abandoned_cart_value / abandoned_cart_count
    
    Regras:
        - conversion_rate: NULL se (messages_sent + tasks_concluded) = 0
        - contact_rate: NULL se executions = 0
        - Demais: NULL se divisor = 0
        - ROUND(..., 2) para todas
    """
    return (
        df
        # conversion_rate (percentual)
        # NULL quando não há contatos (sem denominador para conversão)
        # contact_rate é quem rastreia a relação executions → contatos
        .withColumn(
            "conversion_rate",
            F.when(
                (F.col("messages_sent") + F.col("tasks_concluded")) == 0,
                F.lit(None)
            ).otherwise(
                F.round(
                    F.col("converted_orders") /
                    (F.col("messages_sent") + F.col("tasks_concluded")) * 100,
                    2
                )
            )
        )
        # contact_rate (percentual): que fração das executions virou contato (mensagem ou task)
        .withColumn(
            "contact_rate",
            F.when(
                F.col("executions") == 0,
                F.lit(None)  # Sem execuções → sem taxa
            ).otherwise(
                F.round(
                    (F.col("messages_sent") + F.col("tasks_concluded")) /
                    F.col("executions") * 100,
                    2
                )
            )
        )
        # abandoned_cart_ratio (percentual)
        .withColumn(
            "abandoned_cart_ratio",
            F.when(
                F.col("company_total_orders") == 0,
                F.lit(None)
            ).otherwise(
                F.round(
                    F.col("abandoned_cart_count") /
                    F.col("company_total_orders") * 100,
                    2
                )
            )
        )
        # birthdate_coverage_ratio (percentual)
        .withColumn(
            "birthdate_coverage_ratio",
            F.when(
                F.col("company_total_clients") == 0,
                F.lit(None)
            ).otherwise(
                F.round(
                    F.col("clients_with_birthdate") /
                    F.col("company_total_clients") * 100,
                    2
                )
            )
        )
        # avg_abandoned_cart_value
        .withColumn(
            "avg_abandoned_cart_value",
            F.when(
                F.col("abandoned_cart_count") == 0,
                F.lit(None)
            ).otherwise(
                F.round(
                    F.col("abandoned_cart_value") /
                    F.col("abandoned_cart_count"),
                    2
                )
            )
        )
    )

def transform_flow_type(df: DataFrame) -> DataFrame:
    """
    6.3 - Transforma flow_type para formato final.
    
    - ABANDONED_CART → abandoned_cart
    - BIRTH_DATE → birthday
    """
    mapping_expr = F.when(F.col("flow_type") == "ABANDONED_CART", "abandoned_cart") \
                    .when(F.col("flow_type") == "BIRTH_DATE", "birthday") \
                    .otherwise(F.lower(F.col("flow_type")))
    
    return df.withColumn("flow_type", mapping_expr)

def add_control_columns(df: DataFrame, date_bounds: dict) -> DataFrame:
    """
    6.4 - Adiciona colunas de controle.
    
    - reference_month: mês de referência (partição)
    - created_at: timestamp de geração do registro (auditoria)
    """
    reference_month = date_bounds['reference_month']
    
    return (
        df
        .withColumn(
            "reference_month", 
            F.lit(reference_month).cast(DateType())
        )
        .withColumn(
            "created_at",
            F.current_timestamp()
        )
    )

def apply_final_schema(df: DataFrame) -> DataFrame:
    """
    6.5 - Aplica schema final com tipos corretos e ordem de colunas.
    """
    return df.select(
        # Identificação (PKs)
        F.col("company_id").cast(StringType()),
        F.col("reference_month").cast(DateType()),
        F.col("flow_type").cast(StringType()),
        
        # Performance do Workflow
        F.col("is_active").cast(BooleanType()),
        F.col("executions").cast(IntegerType()),
        F.col("messages_sent").cast(IntegerType()),
        F.col("tasks_concluded").cast(IntegerType()),
        F.col("converted_orders").cast(IntegerType()),
        F.col("converted_revenue").cast(DoubleType()),
        F.col("conversion_rate").cast(DoubleType()),
        F.col("contact_rate").cast(DoubleType()),
        
        # Métricas Específicas - Abandoned Cart (NULL para outros flow_types)
        F.when(F.col("flow_type") == "abandoned_cart", F.col("abandoned_cart_count"))
         .otherwise(F.lit(None)).cast(IntegerType()).alias("abandoned_cart_count"),
        F.when(F.col("flow_type") == "abandoned_cart", F.col("abandoned_cart_value"))
         .otherwise(F.lit(None)).cast(DoubleType()).alias("abandoned_cart_value"),
        F.when(F.col("flow_type") == "abandoned_cart", F.col("abandoned_cart_ratio"))
         .otherwise(F.lit(None)).cast(DoubleType()).alias("abandoned_cart_ratio"),
        F.when(F.col("flow_type") == "abandoned_cart", F.col("avg_abandoned_cart_value"))
         .otherwise(F.lit(None)).cast(DoubleType()).alias("avg_abandoned_cart_value"),
        
        # Métricas Específicas - Birthday (NULL para outros flow_types)
        F.when(F.col("flow_type") == "birthday", F.col("clients_with_birthdate"))
         .otherwise(F.lit(None)).cast(IntegerType()).alias("clients_with_birthdate"),
        F.when(F.col("flow_type") == "birthday", F.col("birthdays_next_month"))
         .otherwise(F.lit(None)).cast(IntegerType()).alias("birthdays_next_month"),
        F.when(F.col("flow_type") == "birthday", F.col("birthdate_coverage_ratio"))
         .otherwise(F.lit(None)).cast(DoubleType()).alias("birthdate_coverage_ratio"),
        
        # Auditoria
        F.col("created_at").cast(TimestampType())
    )

# =============================================================================
# A2: MoM ANOMALY DETECTION (observabilidade — não filtra)
# =============================================================================

def check_mom_anomalies(spark: SparkSession, df: DataFrame, reference_month: date) -> None:
    """
    A2 (2026-04-15) - Detecção de anomalias mês a mês.

    Compara abandoned_cart_value e avg_abandoned_cart_value da partição corrente contra
    a partição do mês anterior. Emite [DATA-QUALITY-MOM] warning para cada empresa cujo
    ratio (curr/prev) esteja > mom_anomaly_ratio ou < 1/mom_anomaly_ratio.

    Apenas observabilidade — não filtra nem altera o DF de saída. Se a partição anterior
    não existir (cold start ou tabela ainda não materializada), loga info e pula.

    Histórico: este é o teto de detecção que teria capturado o salto Feb→Mar de 86×
    em company `6647f613-...f12943` antes de A1 ser implementado.
    """
    threshold = CONFIG['mom_anomaly_ratio']
    prev_month = reference_month - relativedelta(months=1)
    database = CONFIG['target_db']
    table = CONFIG['output_table']

    try:
        prev_df = spark.sql(f"""
            SELECT
                company_id,
                flow_type,
                abandoned_cart_value AS prev_abandoned_cart_value,
                avg_abandoned_cart_value AS prev_avg_abandoned_cart_value
            FROM `{database}`.`{table}`
            WHERE reference_month = DATE '{prev_month}'
              AND flow_type = 'abandoned_cart'
        """)
    except Exception as exc:
        logger.info(
            f"[DATA-QUALITY-MOM] prior partition unavailable for {prev_month}: {exc}; "
            "skipping MoM check"
        )
        return

    if prev_df.rdd.isEmpty():
        logger.info(
            f"[DATA-QUALITY-MOM] no rows in prior partition {prev_month}; skipping MoM check"
        )
        return

    current_metrics = (
        df
        .filter(F.col("flow_type") == "abandoned_cart")
        .select(
            "company_id",
            "flow_type",
            F.col("abandoned_cart_value").alias("curr_abandoned_cart_value"),
            F.col("avg_abandoned_cart_value").alias("curr_avg_abandoned_cart_value")
        )
    )

    joined = current_metrics.join(prev_df, on=["company_id", "flow_type"], how="inner").persist()

    for metric in ("abandoned_cart_value", "avg_abandoned_cart_value"):
        curr_col = f"curr_{metric}"
        prev_col = f"prev_{metric}"
        anomalies = (
            joined
            .filter(
                F.col(prev_col).isNotNull() & (F.col(prev_col) > 0) &
                F.col(curr_col).isNotNull() & (F.col(curr_col) > 0) &
                (
                    (F.col(curr_col) / F.col(prev_col) > threshold) |
                    (F.col(curr_col) / F.col(prev_col) < 1.0 / threshold)
                )
            )
            .select("company_id", "flow_type", curr_col, prev_col)
            .limit(1000)
            .collect()
        )
        for row in anomalies:
            ratio = row[curr_col] / row[prev_col]
            logger.warning(
                f"[DATA-QUALITY-MOM] metric={metric} company={row['company_id']} "
                f"flow_type={row['flow_type']} prev={row[prev_col]} curr={row[curr_col]} "
                f"ratio={ratio:.2f}"
            )

    joined.unpersist()

# =============================================================================
# FASE 7: PERSISTÊNCIA
# =============================================================================

def write_to_s3_and_catalog(spark: SparkSession, df: DataFrame, reference_month: date) -> None:
    """
    7.1 e 7.2 - Escreve no S3 e atualiza Glue Catalog.
    
    Escreve diretamente no diretório da partição para que reference_month
    seja preservado como coluna nos arquivos Parquet (necessário para
    leitura direta do Parquet pelo serviço de agentes).
    
    - Formato: Parquet
    - Compressão: Snappy
    - Particionamento: reference_month (diretório Hive-style)
    - Overwrite: substitui apenas a partição do mês processado
    """
    output_path = CONFIG['output_path']
    database = CONFIG['target_db']
    table = CONFIG['output_table']

    # Backticks necessários porque database tem hífen
    full_table_name = f"`{database}`.`{table}`"
    
    ref_month_str = str(reference_month)
    partition_path = f"{output_path}reference_month={ref_month_str}/"
    
    # Coalesce para 1 arquivo por partição
    df_to_write = df.coalesce(1)
    
    # Escreve no diretório da partição — reference_month permanece como coluna no Parquet
    (
        df_to_write
        .write
        .mode("overwrite")
        .format("parquet")
        .option("compression", "snappy")
        .save(partition_path)
    )
    
    # Sincroniza partições no Glue Catalog
    spark.sql(f"MSCK REPAIR TABLE {full_table_name}")
    
    logger.info(f"Data written to {partition_path}")

# =============================================================================
# MAIN
# =============================================================================

def main() -> None:
    """Execução principal do job."""
    spark, _, job, reference_month = init_glue_context()

    date_bounds = get_date_boundaries(reference_month)
    logger.info(f"reference_month={reference_month}")
    
    # FASE 1: FUNDAÇÕES
    active_companies = load_active_companies(spark)
    workflow_type_mapping = load_workflow_type_mapping(spark)
    base_df = create_base_companies_x_flowtypes(spark, active_companies)
    
    # FASE 2: MÉTRICAS DE CONTEXTO
    clients_metrics = calculate_company_clients_metrics(spark, active_companies, date_bounds)
    orders_count_metrics = calculate_company_orders_count(spark, active_companies, date_bounds)
    carts_metrics = calculate_abandoned_carts_metrics(spark, active_companies, date_bounds)
    
    # FASE 3: MÉTRICAS POR FLOW_TYPE (Padrão A)
    workflow_chain = build_workflow_chain(spark, workflow_type_mapping, date_bounds)
    executions_metrics = calculate_executions_metrics(workflow_chain)
    is_active_metrics = calculate_is_active_metrics(workflow_type_mapping)
    
    # FASE 4: MÉTRICAS POR FLOW_TYPE (Padrão B)
    messages_metrics = calculate_messages_metrics(spark, active_companies, workflow_type_mapping, date_bounds)
    tasks_metrics = calculate_tasks_metrics(spark, active_companies, workflow_type_mapping, date_bounds)
    conversions_metrics = calculate_conversions_metrics(spark, active_companies, workflow_type_mapping, date_bounds)

    # FASE 5: CONSOLIDAÇÃO
    consolidated_df = consolidate_metrics(
        base_df,
        executions_metrics,
        is_active_metrics,
        messages_metrics,
        tasks_metrics,
        conversions_metrics,
        clients_metrics,
        orders_count_metrics,
        carts_metrics
    )
    
    # FASE 6: TRANSFORMAÇÕES FINAIS
    df = apply_null_zero_rules(consolidated_df)
    df = calculate_derived_metrics(df)
    df = transform_flow_type(df)
    df = add_control_columns(df, date_bounds)
    df = apply_final_schema(df)

    # A2 (2026-04-15): MoM check antes da escrita — observabilidade apenas, não muda o DF
    check_mom_anomalies(spark, df, reference_month)

    # FASE 7: PERSISTÊNCIA
    write_to_s3_and_catalog(spark, df, reference_month)
    
    # Finaliza o job
    job.commit()
    logger.info("Job completed successfully")

if __name__ == "__main__":
    main()
