"""
Glue Job: revenue_engine_events (Prata → Ouro)

Descrição:
    Gera a tabela ouro revenue_engine_events com eventos de oportunidade
    para consumo pelo serviço de agentes do Agente CSM.

Granularidade:
    Um evento por company_id + reference_month + engine_subtype + opportunity_type
    (apenas eventos válidos para empresas elegíveis)

Opportunity Types (MVP):
    - activation: Empresa sem fluxo ativo + oportunidade identificada

Flow Engine Subtypes (MVP):
    - abandoned_cart
    - birthday

Benchmark:
    - Média ponderada com proteção contra outliers (hard caps + P95)
    - Janela dinâmica de até 3 meses
    - Abandoned cart usa médias da janela para projeções estáveis

Contexto de Empresa:
    Métricas de contexto geral (company_total_orders, company_total_revenue,
    company_avg_ticket, company_total_clients) são calculadas NESTE job a partir
    do Bronze, com tratativa robusta de média temporal na janela de benchmark.
    Isso evita duplicação quando novos motores de receita forem adicionados.

Execução:
    - Frequência: Mensal (dia 1 de cada mês, após Job 1)
    - Calcula: Mês anterior (reference_month)

Autor: Daniel Lacerda
Versão: 5.0
Glue Version: 5.1 (Spark 3.5.6, Python 3.11)
"""

import sys
import uuid
import logging
from typing import Any
import pandas as pd
from datetime import date
from dateutil.relativedelta import relativedelta  # type: ignore[import-untyped]
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DateType, DoubleType, TimestampType
from pyspark.storagelevel import StorageLevel

# Logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
logger.addHandler(handler)

# =============================================================================
# CONFIGURAÇÕES
# =============================================================================

CONFIG: dict[str, Any] = {
    # Catálogos e databases (Glue Catalog)
    # - source: Iceberg via catálogo explícito "glue_catalog" (SparkCatalog + GlueCatalog impl)
    # - silver/gold: Hive/Parquet via catálogo padrão (spark_catalog)
    "source_catalog": "glue_catalog",
    "source_db": "plataforma_silver",
    "source_warehouse": "s3://<lake-warehouse-bucket>/silver/",
    "silver_db": "metrics-db",
    "gold_db": "metrics-db",

    # Tabelas
    "workflow_silver_table": "workflow_analytics_monthly",
    "gold_table": "revenue_engine_events",

    # S3 paths
    "output_path": "s3://<data-warehouse-bucket>/data-in/metrics/csm-agent/gold/revenue_engine_events/",

    # Benchmark
    # Janela reduzida para 1 mês (apenas o mês anterior ao reference_month) durante o
    # experimento de avaliação do agente CSM — manter simples para que a métrica de
    # comparação reflita exatamente o que está no Silver mais recente, sem composição
    # de janelas.
    "benchmark_window_months": 1,
    "benchmark_min_contacts": 5,          # min (messages+tasks) para participar do benchmark
    "benchmark_max_conversion_pct": 50.0,  # hard cap em conversion_rate (%) para benchmark

    # Elegibilidade
    # 30 dias: empresa precisa ter pelo menos 1 mês completo de histórico antes de
    # entrar na avaliação. Elimina necessidade de projeção simétrica (que tratava
    # empresas <30 dias) — agora simplesmente excluímos esses casos.
    "min_company_lt_days": 30,

    # Significância (filtros pós-cálculo de expected_revenue)
    # min_significance_pct é por flow_type (em ELIGIBILITY_RULES). Os caps abaixo são globais.
    "max_expected_relative_revenue_pct": 30.0, # descarta eventos cuja expected_revenue excede
                                                # 30% da receita mensal (admitir casos legítimos
                                                # de alto potencial; ainda captura anomalias de
                                                # ordem de grandeza).
    "min_expected_revenue_abs": 50.0,           # piso absoluto (R$): defesa contra eventos
                                                # triviais admitidos pelo gate relativo.

    # Engines
    "engine_types": ["workflow"],
    "workflow_subtypes": ["abandoned_cart", "birthday"],

    # Data-quality guards
    # mom_anomaly_ratio: warning observacional quando company_total_revenue ou company_avg_ticket
    #   varia > K× ou < 1/K× vs o mês anterior. Não filtra.
    "mom_anomaly_ratio": 5.0
}

# Regras de elegibilidade parametrizáveis (valores em percentual)
# min_significance_pct é por flow_type porque benchmark_conversion difere em ordem de grandeza
# (cart ~5%, birthday ~0.2%); um threshold global de 1% é incompatível com birthday e o filtra silenciosamente.
ELIGIBILITY_RULES = {
    "abandoned_cart": {
        "min_volume": 1,              # abandoned_cart_count >= 1
        "min_ratio": 5.0,             # abandoned_cart_ratio >= 5.0% (pré-calculado na Silver)
        "min_significance_pct": 1.0,  # expected_revenue >= 1.0% da receita mensal
    },
    "birthday": {
        "min_volume": 1,              # birthdays_next_month >= 1
        "min_coverage": 20.0,         # birthdate_coverage_ratio >= 20.0% (pré-calculado na Silver)
        "min_significance_pct": 0.3,  # expected_revenue >= 0.3% da receita mensal (proporcional ao benchmark ~30× menor)
    }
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

def get_benchmark_window(reference_month: date, window_months: int) -> dict:
    """Calcula a janela de meses para o benchmark."""
    oldest_month = reference_month - relativedelta(months=window_months - 1)
    
    return {
        "reference_month": reference_month,
        "window_start": oldest_month,
        "window_months": window_months
    }

# =============================================================================
# FASE 2: CÁLCULO DO BENCHMARK (WORKFLOW ENGINE)
# =============================================================================

def load_workflow_silver_data(
    spark: SparkSession,
    benchmark_window: dict
) -> DataFrame:
    """
    2.1 - Carrega dados da tabela Prata do Workflow para a janela do benchmark.

    Específico para engine_type='workflow'.
    Carrega todos os meses dentro da janela de benchmark da tabela workflow_analytics_monthly.

    Comportamento adaptativo: o SQL retorna apenas os reference_months que existem na Silver.
    Quando o número de meses disponíveis é menor que o configurado (e.g., Silver ainda em
    bootstrap), emite warning para tornar essa diferença explícita nos logs operacionais.
    """
    window_start = benchmark_window['window_start']
    reference_month = benchmark_window['reference_month']
    configured_months = benchmark_window['window_months']

    df = spark.sql(f"""
        SELECT *
        FROM `{CONFIG['silver_db']}`.`{CONFIG['workflow_silver_table']}`
        WHERE reference_month >= '{window_start}'
          AND reference_month <= '{reference_month}'
    """)

    # Cache para reutilização (também necessário antes de contar reference_months distintos
    # para evitar dupla execução do scan).
    df.persist(StorageLevel.MEMORY_AND_DISK)

    actual_months = df.select("reference_month").distinct().count()
    if actual_months < configured_months:
        logger.warning(
            f"[ADAPTIVE-WINDOW] Configured benchmark_window_months={configured_months} but only "
            f"{actual_months} month(s) available in Silver "
            f"({window_start} to {reference_month}). Benchmarks will be computed on a shorter window."
        )
    else:
        logger.info(
            f"[ADAPTIVE-WINDOW] Loaded {actual_months} month(s) of Silver data "
            f"({window_start} to {reference_month})"
        )

    return df

def calculate_workflow_benchmarks(
    workflow_silver_df: DataFrame,
    company_context_df: DataFrame
) -> DataFrame:
    """
    2.2 - Calcula benchmark global por flow_type usando média ponderada.

    Decisão (2026-04-15): segmentação por quartil foi removida temporariamente. Com 2 meses
    de Silver e ~625 empresas elegíveis no pool, o sinal por quartil era dominado por ruído
    (Q2≈Q3 indistinguíveis em cart; Q1 birthday=0.02% artefato de amostra pequena).
    Reintroduzir quando ≥6 meses de Silver E ≥500 empresas elegíveis por quartil.

    Fórmula:
        benchmark_conversion = (SUM(converted_orders) / SUM(messages_sent + tasks_concluded)) × 100

    Proteção contra outliers:
        Layer 1: Hard caps (min_contacts >= 5, conversion_rate <= max_conversion).
                 Empresas com zero conversões SÃO incluídas para evitar survivorship bias.
        Layer 2: P95 global por flow_type (remove cauda de outliers do pool).

    Retorna DataFrame com (uma linha por flow_type):
        - flow_type
        - size_quartile (constante: "global" — campo mantido para retrocompatibilidade do
          schema downstream `BenchmarkMetadata.segment`)
        - benchmark_conversion (percentual)
        - window_months (quantos meses foram usados)
        - sample_size (quantas empresas no pool)
    """
    min_contacts = CONFIG["benchmark_min_contacts"]
    max_conversion = CONFIG["benchmark_max_conversion_pct"]

    # Layer 1: Hard caps. company_context join não é mais estritamente necessário (sem quartis),
    # mas mantemos o inner join para garantir consistência com o universo de empresas válidas
    # (empresas filtradas em calculate_company_context_windowed por istest, deletedat etc.).
    filtered_df = (
        workflow_silver_df
        .join(
            company_context_df.select("company_id"),
            on="company_id",
            how="inner"
        )
        .filter(
            (F.col("conversion_rate").isNotNull()) &
            ((F.col("messages_sent") + F.col("tasks_concluded")) >= min_contacts) &
            (F.col("conversion_rate") <= max_conversion)
        )
    )

    # Layer 2: P95 exclusion global por flow_type
    p95_df = (
        filtered_df
        .groupBy("flow_type")
        .agg(F.percentile_approx("conversion_rate", 0.95).alias("p95_conversion"))
    )
    filtered_df = (
        filtered_df
        .join(F.broadcast(p95_df), on="flow_type", how="left")
        .filter(F.col("conversion_rate") <= F.col("p95_conversion"))
        .drop("p95_conversion")
    )

    # Benchmark global por flow_type (média ponderada → percentual)
    benchmark_df = (
        filtered_df
        .groupBy("flow_type")
        .agg(
            F.sum("converted_orders").alias("total_converted_orders"),
            F.sum(F.col("messages_sent") + F.col("tasks_concluded")).alias("total_contacts"),
            F.countDistinct("company_id").alias("sample_size"),
            F.countDistinct("reference_month").alias("window_months")
        )
        .withColumn(
            "benchmark_conversion",
            F.round(
                F.col("total_converted_orders") / F.col("total_contacts") * 100,
                2
            )
        )
        .withColumn("size_quartile", F.lit("global"))
        .select("flow_type", "size_quartile", "benchmark_conversion", "window_months", "sample_size")
    )

    return F.broadcast(benchmark_df)

def calculate_window_cart_metrics(
    workflow_silver_df: DataFrame
) -> DataFrame:
    """
    2.3 - Calcula métricas de carrinho abandonado com média ponderada da janela.
    
    Usa todos os meses da janela como denominador — incluindo meses com zero carrinhos.
    Isso evita inflação do volume médio para empresas com dados esparsos.
    
    window_avg_cart_value usa média ponderada (valor total / quantidade total)
    para evitar distorção de meses com volumes muito diferentes.
    
    O denominador é o número real de meses que a empresa aparece na Silver dentro
    da janela (observed_months). Isso é automático:
        - Empresa estabelecida (3 meses na janela): denomina por 3
        - Empresa com 2 meses de dados: denomina por 2
        - Empresa nova com 1 mês de dados: denomina por 1
    A projeção proporcional para empresas com <30 dias de vida é aplicada em
    calculate_company_context_windowed (company_total_orders).
    
    Retorna DataFrame com:
        - company_id
        - window_avg_cart_count (média mensal de carrinhos incluindo meses zero)
        - window_avg_cart_value (valor médio ponderado por carrinho na janela)
        - cart_months_with_data (quantos meses tiveram carrinhos > 0)
    """
    # Filtra apenas linhas de abandoned_cart da janela (todas, incluindo zeros)
    cart_all_months = workflow_silver_df.filter(
        F.col("flow_type") == "abandoned_cart"
    )

    # Linhas com valores positivos: usadas para o valor médio ponderado
    cart_with_value = cart_all_months.filter(
        (F.col("abandoned_cart_count") > 0) &
        (F.col("abandoned_cart_value") > 0)
    )

    # Soma total de carrinhos e valor na janela (para médias corretas)
    totals = cart_all_months.groupBy("company_id").agg(
        F.sum("abandoned_cart_count").alias("total_cart_count"),
        F.count("*").alias("observed_months")
    )

    # Soma de valor apenas nos meses com dados positivos (denominador = total_cart_count)
    value_totals = cart_with_value.groupBy("company_id").agg(
        F.sum("abandoned_cart_value").alias("total_cart_value"),
        F.sum("abandoned_cart_count").alias("value_cart_count"),
        F.count("*").alias("cart_months_with_data")
    )

    return (
        totals
        .join(value_totals, on="company_id", how="left")
        # Só empresas que tiveram pelo menos 1 mês com carrinhos válidos
        .filter(F.col("cart_months_with_data").isNotNull())
        .withColumn(
            # Denominador dinâmico: meses reais que a empresa apareceu na Silver na janela.
            # Inclui meses com zero carrinhos (presentes na Silver via product cartesiano
            # empresas × flow_types). Assim novas empresas com 1 mês não são deflacionadas.
            "window_avg_cart_count",
            F.round(
                F.col("total_cart_count") / F.col("observed_months"),
                0
            ).cast(IntegerType())
        )
        .withColumn(
            # Valor médio ponderado: valor total / carrinhos totais com valor
            "window_avg_cart_value",
            F.round(F.col("total_cart_value") / F.col("value_cart_count"), 2)
        )
        .select(
            "company_id",
            "window_avg_cart_count",
            "window_avg_cart_value",
            "cart_months_with_data"
        )
    )

# =============================================================================
# FASE 2B: CONTEXTO DE EMPRESA (Calculado do Bronze com média temporal)
# =============================================================================

def calculate_company_context_windowed(
    spark: SparkSession,
    benchmark_window: dict
) -> DataFrame:
    """
    2B - Calcula métricas de contexto geral da empresa.

    Calculado diretamente do Bronze (não depende da Silver). Janela definida por
    benchmark_window_months (atualmente 1 — apenas o mês anterior ao reference_month).

    Métricas:
        - company_total_orders: média mensal de pedidos na janela (INTEGER)
        - company_total_revenue: média mensal de receita na janela
        - company_avg_ticket: receita total / pedidos totais da janela (média ponderada)
        - company_total_clients: snapshot corrente (não faz sentido média temporal)
    """
    window_start = benchmark_window['window_start']
    # month_end é o primeiro dia do mês seguinte ao reference_month
    month_end = benchmark_window['reference_month'] + relativedelta(months=1)
    
    # --- Pedidos: média temporal na janela ---
    orders_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            id AS order_id,
            total,
            DATE_TRUNC('month', createdat) AS order_month
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_wcorders
        WHERE deletedat IS NULL
          AND status = 'completed'
          AND createdat >= timestamp '{window_start} 00:00:00'
          AND createdat < timestamp '{month_end} 00:00:00'
    """)

    # Agregação por empresa/mês para depois calcular médias
    monthly_orders = (
        orders_df
        .groupBy("company_id", "order_month")
        .agg(
            F.count("order_id").alias("month_orders"),
            F.coalesce(F.sum("total"), F.lit(0.0)).alias("month_revenue")
        )
    )
    
    # Média temporal: avg mensal + ticket médio ponderado
    # Guarda contra divisão por zero em company_avg_ticket: se uma empresa tem zero pedidos
    # totais na janela (cenário possível com upstream futuro mais permissivo), retorna 0.0
    # em vez de propagar null/inf para os filtros de elegibilidade.
    orders_context = (
        monthly_orders
        .groupBy("company_id")
        .agg(
            F.round(F.avg("month_orders"), 0).cast(IntegerType()).alias("company_total_orders"),
            F.round(F.avg("month_revenue"), 2).alias("company_total_revenue"),
            F.sum("month_revenue").alias("_total_revenue_window"),
            F.sum("month_orders").alias("_total_orders_window")
        )
        .withColumn(
            "company_avg_ticket",
            F.when(
                F.col("_total_orders_window") > 0,
                F.round(F.col("_total_revenue_window") / F.col("_total_orders_window"), 2)
            ).otherwise(F.lit(0.0))
        )
        .drop("_total_revenue_window", "_total_orders_window")
    )
    
    # --- Clientes: snapshot corrente (não faz sentido média temporal) ---
    clients_df = spark.sql(f"""
        SELECT
            companyid AS company_id,
            COUNT(id) AS company_total_clients
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_clients
        WHERE deletedat IS NULL
        GROUP BY companyid
    """)
    
    # --- Idade da empresa ---
    companies_df = spark.sql(f"""
        SELECT
            id AS company_id,
            DATEDIFF(CURRENT_DATE(), createdat) AS company_lt_days
        FROM {CONFIG['source_catalog']}.{CONFIG['source_db']}.db_companies
        WHERE deletedat IS NULL
          AND istest = 0
    """)

    # Join: orders context + clients snapshot + age.
    # Sem projeção simétrica: empresas com lt_days < 30 são filtradas adiante pelo
    # gate min_company_lt_days=30, portanto não chegam aqui com dados parciais.
    company_context = (
        orders_context
        .join(clients_df, on="company_id", how="full_outer")
        .join(companies_df, on="company_id", how="left")
        .fillna(0, subset=["company_total_orders", "company_total_clients"])
        .fillna(0.0, subset=["company_total_revenue"])
    )

    return company_context

# =============================================================================
# FASE 3: IDENTIFICAÇÃO DE OPORTUNIDADES - WORKFLOW ACTIVATION
# =============================================================================

def get_workflow_current_month_data(
    workflow_silver_df: DataFrame,
    reference_month: date
) -> DataFrame:
    """
    3.0a - Filtra dados do Workflow apenas do mês de referência atual.
    """
    return workflow_silver_df.filter(F.col("reference_month") == F.lit(reference_month))

def enrich_current_month_with_company_context(
    current_month_df: DataFrame,
    company_context_df: DataFrame
) -> DataFrame:
    """
    3.0b - Enriquece dados do mês corrente com contexto de empresa windowed.
    
    O JOIN é feito ANTES dos filtros de elegibilidade porque:
    - birthday precisa de company_avg_ticket para elegibilidade
    - Todas as métricas de contexto são necessárias no evento final
    """
    return current_month_df.join(company_context_df, on="company_id", how="left")

def filter_workflow_eligible_abandoned_cart(
    current_month_df: DataFrame,
    rules: dict
) -> DataFrame:
    """
    3.1a - Filtra empresas elegíveis para workflow abandoned_cart activation.
    
    Específico para engine_type='workflow', engine_subtype='abandoned_cart'.
    Usa métricas pré-calculadas na tabela Silver (abandoned_cart_ratio).
    
    Critérios:
        - is_active = false (fluxo inativo)
        - company_lt_days >= min_company_lt_days (empresa suficientemente madura)
        - abandoned_cart_count >= min_volume
        - abandoned_cart_ratio >= min_ratio (percentual, pré-calculado na Silver)
        - avg_abandoned_cart_value > 0 (valor monetário real para projeção)
    """
    min_volume = rules['abandoned_cart']['min_volume']
    min_ratio = rules['abandoned_cart']['min_ratio']
    min_lt_days = CONFIG['min_company_lt_days']
    
    return (
        current_month_df
        .filter(F.col("flow_type") == "abandoned_cart")
        .filter(~F.col("is_active"))
        .filter(F.col("company_lt_days") >= min_lt_days)
        .filter(F.col("abandoned_cart_count") >= min_volume)
        .filter(F.col("abandoned_cart_ratio") >= min_ratio)
        .filter(F.col("avg_abandoned_cart_value") > 0)
        .filter(F.col("company_avg_ticket")> 0)
        .filter(F.col("company_total_revenue") > 0)
    )

def filter_workflow_eligible_birthday(
    current_month_df: DataFrame,
    rules: dict
) -> DataFrame:
    """
    3.1b - Filtra empresas elegíveis para workflow birthday activation.
    
    Específico para engine_type='workflow', engine_subtype='birthday'.
    Usa métricas pré-calculadas na tabela Silver (birthdate_coverage_ratio).
    
    Critérios:
        - is_active = false (fluxo inativo)
        - company_lt_days >= min_company_lt_days (empresa suficientemente madura)
        - birthdays_next_month >= min_volume
        - birthdate_coverage_ratio >= min_coverage (percentual, pré-calculado na Silver)
        - company_avg_ticket > 0 (ticket médio positivo para projeção)
    """
    min_volume = rules['birthday']['min_volume']
    min_coverage = rules['birthday']['min_coverage']
    min_lt_days = CONFIG['min_company_lt_days']
    
    return (
        current_month_df
        .filter(F.col("flow_type") == "birthday")
        .filter(~F.col("is_active"))
        .filter(F.col("company_lt_days") >= min_lt_days)
        .filter(F.col("birthdays_next_month") >= min_volume)
        .filter(F.col("birthdate_coverage_ratio") >= min_coverage)
        .filter(F.col("company_avg_ticket") > 0)
        .filter(F.col("company_total_revenue") > 0)
    )

def _apply_benchmark(df: DataFrame, benchmark_df: DataFrame) -> DataFrame:
    """
    Aplica o benchmark global por flow_type ao DataFrame de candidatos.

    Com a remoção da segmentação por quartil (decisão de 2026-04-15), há um único
    benchmark por flow_type. Empresas sem benchmark disponível (flow_type sem dados
    na janela) são descartadas — o `BENCHMARK MISSING` warning é emitido em main().
    """
    return (
        df
        .join(F.broadcast(benchmark_df), on="flow_type", how="left")
        # Descarta empresas sem benchmark (flow_type sem dados na janela de Silver)
        .filter(F.col("benchmark_conversion").isNotNull())
    )


def calculate_workflow_activation_metrics_abandoned_cart(
    eligible_df: DataFrame,
    benchmark_df: DataFrame,
    window_cart_metrics: DataFrame
) -> DataFrame:
    """
    3.2a - Calcula métricas de oportunidade para workflow abandoned_cart.

    Específico para engine_type='workflow', engine_subtype='abandoned_cart'.

    - opportunity_volume = window_avg_cart_count (média mensal da janela; fallback: mês corrente)
    - opportunity_value = volume × valor médio do carrinho na janela
    - expected_revenue = opportunity_value × benchmark_conversion / 100

    Benchmark global por flow_type.
    """
    eligible_with_benchmark = _apply_benchmark(eligible_df, benchmark_df)

    events_df = (
        eligible_with_benchmark
        .join(
            window_cart_metrics,
            on="company_id",
            how="left"
        )
        .withColumn("engine_type", F.lit(CONFIG['engine_types'][0]))
        .withColumn("engine_subtype", F.lit("abandoned_cart"))
        .withColumn("opportunity_type", F.lit("activation"))
        .withColumn(
            "_cart_count",
            F.coalesce(F.col("window_avg_cart_count"), F.col("abandoned_cart_count"))
        )
        .withColumn(
            "_unit_value",
            F.coalesce(F.col("window_avg_cart_value"), F.col("avg_abandoned_cart_value"))
        )
        .withColumn("opportunity_volume", F.col("_cart_count").cast(IntegerType()))
        .withColumn(
            "opportunity_value",
            F.round(
                F.col("_cart_count").cast(DoubleType()) * F.col("_unit_value"),
                2
            )
        )
        .withColumn(
            "expected_revenue",
            F.round(
                F.col("opportunity_value") *
                F.col("benchmark_conversion") / 100,
                2
            )
        )
        .withColumn(
            "opportunity_value_metadata",
            F.to_json(
                F.struct(
                    F.round(F.col("_unit_value"), 2).alias("unit_value"),
                    F.lit("avg_abandoned_cart_value").alias("unit_label"),
                    F.when(
                        F.col("window_avg_cart_value").isNotNull(),
                        F.lit("benchmark_window")
                    ).otherwise(F.lit("current_month")).alias("source")
                )
            )
        )
        .drop("_unit_value", "_cart_count")
        # Campos NULL para activation
        .withColumn("current_conversion", F.lit(None).cast(DoubleType()))
        .withColumn("current_revenue", F.lit(None).cast(DoubleType()))
    )

    return events_df

def calculate_workflow_activation_metrics_birthday(
    eligible_df: DataFrame,
    benchmark_df: DataFrame
) -> DataFrame:
    """
    3.2b - Calcula métricas de oportunidade para workflow birthday.

    Específico para engine_type='workflow', engine_subtype='birthday'.

    - opportunity_volume = birthdays_next_month
    - opportunity_value = birthdays_next_month × company_avg_ticket (valor monetário potencial)
    - expected_revenue = opportunity_value × benchmark_conversion / 100

    Benchmark global por flow_type (segmentação por quartil removida em 2026-04-15).
    """
    events_df = (
        _apply_benchmark(eligible_df, benchmark_df)
        .withColumn("engine_type", F.lit(CONFIG['engine_types'][0]))
        .withColumn("engine_subtype", F.lit("birthday"))
        .withColumn("opportunity_type", F.lit("activation"))
        .withColumn("opportunity_volume", F.col("birthdays_next_month").cast(IntegerType()))
        .withColumn(
            "opportunity_value",
            F.round(
                F.col("birthdays_next_month") * 
                F.col("company_avg_ticket"),
                2
            )
        )
        .withColumn(
            "expected_revenue",
            F.round(
                F.col("opportunity_value") * 
                F.col("benchmark_conversion") / 100,
                2
            )
        )
        .withColumn(
            "opportunity_value_metadata",
            F.to_json(
                F.struct(
                    F.round(F.col("company_avg_ticket"), 2).alias("unit_value"),
                    F.lit("company_avg_ticket").alias("unit_label"),
                    F.lit("benchmark_window").alias("source")
                )
            )
        )
        # Campos NULL para activation
        .withColumn("current_conversion", F.lit(None).cast(DoubleType()))
        .withColumn("current_revenue", F.lit(None).cast(DoubleType()))
    )
    
    return events_df

# =============================================================================
# FASE 4: IDENTIFICAÇÃO DE OPORTUNIDADES - WORKFLOW OPTIMIZATION
# =============================================================================

def generate_workflow_optimization_events(
    current_month_df: DataFrame,
    benchmark_df: DataFrame,  # Não usado no MVP — necessário na implementação futura
    rules: dict,              # Não usado no MVP — necessário na implementação futura
) -> DataFrame:
    """
    4.1-4.3 - Placeholder para eventos de workflow optimization.
    
    Específico para engine_type='workflow'.
    [SKIP no MVP - estrutura para extensão futura]
    
    Nota: benchmark_df e rules são mantidos na assinatura para compatibilidade
    futura — serão utilizados quando a lógica de optimization for implementada.
    
    Quando implementado:
        - Filtrar empresas com is_active = true
        - Filtrar empresas com conversion_rate < benchmark_conversion
        - Calcular performance_gap = (benchmark - current) / benchmark
        - Aplicar threshold mínimo de gap (a definir pelo Produto)
    """
    _ = benchmark_df, rules  # Placeholder — silencia avisos de parâmetros não utilizados
    # Retorna DataFrame vazio com schema esperado para union
    spark = current_month_df.sparkSession
    
    schema = StructType([
        StructField("company_id", StringType(), True),
        StructField("flow_type", StringType(), True),
        StructField("engine_type", StringType(), True),
        StructField("engine_subtype", StringType(), True),
        StructField("opportunity_type", StringType(), True),
        StructField("opportunity_volume", IntegerType(), True),
        StructField("opportunity_value", DoubleType(), True),
        StructField("opportunity_value_metadata", StringType(), True),
        StructField("benchmark_conversion", DoubleType(), True),
        StructField("expected_revenue", DoubleType(), True),
        StructField("current_conversion", DoubleType(), True),
        StructField("current_revenue", DoubleType(), True),
        StructField("company_avg_ticket", DoubleType(), True),
        StructField("company_total_orders", IntegerType(), True),
        StructField("company_total_revenue", DoubleType(), True),
        StructField("company_total_clients", IntegerType(), True),
        StructField("company_lt_days", IntegerType(), True),
        StructField("size_quartile", StringType(), True),
        StructField("window_months", IntegerType(), True),
        StructField("sample_size", IntegerType(), True),
        StructField("reference_month", DateType(), True),
    ])
    
    return spark.createDataFrame([], schema)

# =============================================================================
# FASE 5: CONSOLIDAÇÃO
# =============================================================================

def union_workflow_events(
    activation_abandoned_cart: DataFrame,
    activation_birthday: DataFrame,
    optimization_events: DataFrame
) -> DataFrame:
    """
    5.1 - Une todos os eventos do engine Workflow em um único DataFrame.
    
    Específico para engine_type='workflow'. Consolida activation (abandoned_cart + birthday)
    e optimization events do motor de workflows.
    """
    common_cols = [
        "company_id",
        "flow_type",
        "engine_type",
        "engine_subtype",
        "opportunity_type",
        "opportunity_volume",
        "opportunity_value",
        "opportunity_value_metadata",
        "benchmark_conversion",
        "expected_revenue",
        "current_conversion",
        "current_revenue",
        "company_avg_ticket",
        "company_total_orders",
        "company_total_revenue",
        "company_total_clients",
        "company_lt_days",
        "size_quartile",
        "window_months",
        "sample_size",
        "reference_month",
    ]
    
    # União dos eventos de activation
    all_events = (
        activation_abandoned_cart.select(common_cols)
        .union(activation_birthday.select(common_cols))
    )
    
    # Adiciona optimization (vazio no MVP, mas estrutura pronta)
    # Nota: union com DataFrame vazio é no-op no Spark catalyst — sem custo
    all_events = all_events.union(optimization_events.select(common_cols))
    
    return all_events

@pandas_udf(StringType())
def generate_event_id(
    company_id: pd.Series,
    reference_month: pd.Series,
    engine_subtype: pd.Series,
    opportunity_type: pd.Series
) -> pd.Series:
    """
    5.2 - Gera event_id determinístico (UUID5) usando pandas_udf vetorizado.
    
    ~10x mais rápido que UDF row-level por usar Apache Arrow.
    
    Componentes do ID: company_id | reference_month | engine_subtype | opportunity_type
    """
    namespace = uuid.UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890")
    return pd.Series([
        str(uuid.uuid5(namespace, f"{c}|{r}|{s}|{t}"))
        for c, r, s, t in zip(company_id, reference_month, engine_subtype, opportunity_type, strict=True)
    ])

def add_event_id(events_df: DataFrame) -> DataFrame:
    """
    5.2 - Adiciona event_id determinístico aos eventos.
    """
    return events_df.withColumn(
        "event_id",
        generate_event_id(
            F.col("company_id"),
            F.col("reference_month").cast(StringType()),
            F.col("engine_subtype"),
            F.col("opportunity_type")
        )
    )

def add_benchmark_metadata(events_df: DataFrame) -> DataFrame:
    """
    5.3 - Adiciona benchmark_metadata JSON usando funções nativas do Spark.

    Inclui o segmento (size_quartile) usado no benchmark para rastreabilidade.
    """
    return events_df.withColumn(
        "benchmark_metadata",
        F.to_json(
            F.struct(
                F.col("size_quartile").alias("segment"),
                F.col("window_months"),
                F.col("sample_size")
            )
        )
    )

def add_control_columns(events_df: DataFrame) -> DataFrame:
    """
    5.4 - Adiciona colunas de controle.
    """
    return events_df.withColumn(
        "created_at",
        F.current_timestamp()
    )

def apply_final_schema(df: DataFrame) -> DataFrame:
    """
    5.5 - Aplica schema final com tipos corretos e ordem de colunas.
    """
    return df.select(
        # Identificação (PKs)
        F.col("event_id").cast(StringType()).alias("id"),
        F.col("company_id").cast(StringType()),
        F.col("engine_type").cast(StringType()),
        F.col("engine_subtype").cast(StringType()),
        F.col("opportunity_type").cast(StringType()),
        
        # Oportunidade
        F.col("opportunity_volume").cast(IntegerType()),
        F.col("opportunity_value").cast(DoubleType()),
        F.col("opportunity_value_metadata").cast(StringType()),
        F.col("benchmark_conversion").cast(DoubleType()),
        F.col("expected_revenue").cast(DoubleType()),
        F.col("benchmark_metadata").cast(StringType()),
        
        # Performance Atual (NULL para activation)
        F.col("current_conversion").cast(DoubleType()),
        F.col("current_revenue").cast(DoubleType()),

        # Contexto Empresa
        F.col("company_avg_ticket").cast(DoubleType()),
        F.col("company_total_orders").cast(IntegerType()),
        F.col("company_total_revenue").cast(DoubleType()),
        F.col("company_total_clients").cast(IntegerType()),
        F.col("company_lt_days").cast(IntegerType()),
        
        # Controle
        F.col("reference_month").cast(DateType()),
        F.col("created_at").cast(TimestampType())
    )

# =============================================================================
# FASE 5.6: FILTRO DE SIGNIFICÂNCIA E VALIDAÇÃO
# =============================================================================

def filter_low_significance_events(df: DataFrame) -> DataFrame:
    """
    5.6a - Filtra oportunidades por significância (gates relativos + absolutos).

    Três gates aplicados em conjunto (AND):

    1) MIN RELATIVO POR FLOW_TYPE: expected_revenue >= min_significance_pct[flow] da receita
       mensal. Lido de ELIGIBILITY_RULES porque benchmark_conversion difere por ordem de
       grandeza entre flow types (cart ~5%, birthday ~0.2%); um threshold global é
       incompatível e filtra silenciosamente um flow inteiro.

    2) MAX RELATIVO (guarda de qualidade de dados): expected_revenue <= max_relative da
       receita mensal. Eventos acima desse cap sinalizam anomalia upstream (e.g., cart_value
       inflado na Silver) e não devem propagar ao orquestrador. Cada drop é logado.

    3) MIN ABSOLUTO: expected_revenue >= min_expected_revenue_abs (R$). Defesa em profundidade
       contra eventos triviais — relevante especialmente para birthday em micro-empresas,
       onde mesmo passando o gate relativo o valor absoluto é insignificante.

    Também exclui empresas sem receita histórica (company_total_revenue <= 0).
    """
    max_relative = CONFIG['max_expected_relative_revenue_pct']
    min_abs = CONFIG['min_expected_revenue_abs']

    # Mapeia engine_subtype → min_significance_pct via chained when() (broadcast natural pelo Catalyst)
    min_sig_expr = F.lit(None).cast(DoubleType())
    for subtype, rules in ELIGIBILITY_RULES.items():
        if 'min_significance_pct' in rules:
            min_sig_expr = F.when(
                F.col('engine_subtype') == subtype,
                F.lit(rules['min_significance_pct'])
            ).otherwise(min_sig_expr)

    # Anota cada linha com sig_ratio e a razão de drop (ou None se sobrevive)
    df_tagged = (
        df
        .withColumn(
            "_sig_ratio",
            F.when(
                F.col("company_total_revenue") > 0,
                F.col("expected_revenue") / F.col("company_total_revenue") * 100
            ).otherwise(F.lit(None).cast(DoubleType()))
        )
        .withColumn("_min_sig_pct", min_sig_expr)
        .withColumn(
            "_drop_reason",
            F.when(F.col("company_total_revenue") <= 0, F.lit("zero_revenue"))
             .when(F.col("expected_revenue") < F.lit(min_abs), F.lit("low_abs_expected"))
             .when(F.col("_sig_ratio") > F.lit(max_relative), F.lit("high_sig_ratio"))
             .when(F.col("_sig_ratio") < F.col("_min_sig_pct"), F.lit("low_sig_ratio"))
             .otherwise(F.lit(None))
        )
        .cache()  # multiple actions follow (drops + survivors)
    )

    # P9 instrumentação: log agregado por subtype × razão de drop
    drop_counts = (
        df_tagged
        .filter(F.col("_drop_reason").isNotNull())
        .groupBy("engine_subtype", "_drop_reason")
        .count()
        .collect()
    )
    survivor_counts = (
        df_tagged
        .filter(F.col("_drop_reason").isNull())
        .groupBy("engine_subtype")
        .count()
        .collect()
    )
    pre_total = df_tagged.count()
    post_total = sum(row["count"] for row in survivor_counts)

    logger.info(
        f"[INSTRUMENTATION] Significance filter: in={pre_total} out={post_total} "
        f"max_relative={max_relative}% min_abs=R${min_abs}"
    )
    for row in survivor_counts:
        logger.info(f"[INSTRUMENTATION]   survivors[{row['engine_subtype']}]={row['count']}")
    for row in drop_counts:
        logger.info(
            f"[INSTRUMENTATION]   dropped[{row['engine_subtype']}/{row['_drop_reason']}]={row['count']}"
        )

    # Audit trail: cada linha cortada pelo upper cap é logada com identificadores
    # (são poucas e cada uma indica potencial anomalia upstream que merece investigação).
    high_sig_drops = (
        df_tagged
        .filter(F.col("_drop_reason") == F.lit("high_sig_ratio"))
        .select("company_id", "engine_subtype", "expected_revenue", "company_total_revenue", "_sig_ratio")
        .collect()
    )
    for row in high_sig_drops:
        logger.warning(
            f"[DATA-QUALITY-DROP] high_sig_ratio: company={row['company_id']} "
            f"subtype={row['engine_subtype']} expected_revenue={row['expected_revenue']} "
            f"company_total_revenue={row['company_total_revenue']} sig_ratio={row['_sig_ratio']:.2f}%"
        )

    survivors = (
        df_tagged
        .filter(F.col("_drop_reason").isNull())
        .drop("_sig_ratio", "_min_sig_pct", "_drop_reason")
    )
    return survivors

def validate_event_id_uniqueness(df: DataFrame) -> None:
    """
    5.6b - Verifica unicidade de event_id.
    
    Asserção de sanidade: se falhar, há bug na lógica de geração de IDs.
    """
    row_count = df.count()
    logger.info(f"Final output rows: {row_count}")
    
    if row_count == 0:
        return
    
    event_id_count = df.select("id").distinct().count()
    duplicate_count = row_count - event_id_count
    if duplicate_count > 0:
        raise ValueError(f"Data quality check failed: {duplicate_count} duplicate event ids found")

# =============================================================================
# A2: MoM ANOMALY DETECTION (observabilidade — não filtra)
# =============================================================================

def check_company_context_mom_anomalies(
    spark: SparkSession,
    company_context_df: DataFrame,
    reference_month: date
) -> None:
    """
    A2 (2026-04-15) - Detecção de anomalias mês a mês em company_context.

    Compara company_total_revenue e company_avg_ticket do mês corrente contra a partição
    Gold do mês anterior. Emite [DATA-QUALITY-MOM] warning para cada empresa cujo ratio
    (curr/prev) esteja > mom_anomaly_ratio ou < 1/mom_anomaly_ratio.

    Apenas observabilidade — não filtra. Se a partição Gold anterior não existir
    (cold start), pula com info.

    Importante: a Gold tem múltiplas rows por (company, month) (uma por engine_subtype +
    opportunity_type), todas com o mesmo company_total_revenue/avg_ticket. Usamos DISTINCT
    para reduzir a granularidade ao nível de empresa antes do join.
    """
    threshold = CONFIG['mom_anomaly_ratio']
    prev_month = reference_month - relativedelta(months=1)
    database = CONFIG['gold_db']
    table = CONFIG['gold_table']

    try:
        prev_df = spark.sql(f"""
            SELECT DISTINCT
                company_id,
                company_total_revenue AS prev_company_total_revenue,
                company_avg_ticket AS prev_company_avg_ticket
            FROM `{database}`.`{table}`
            WHERE reference_month = DATE '{prev_month}'
        """)
    except Exception as exc:
        logger.info(
            f"[DATA-QUALITY-MOM] prior Gold partition unavailable for {prev_month}: {exc}; "
            "skipping MoM check"
        )
        return

    if prev_df.rdd.isEmpty():
        logger.info(
            f"[DATA-QUALITY-MOM] no rows in prior Gold partition {prev_month}; skipping MoM check"
        )
        return

    current_metrics = company_context_df.select(
        "company_id",
        F.col("company_total_revenue").alias("curr_company_total_revenue"),
        F.col("company_avg_ticket").alias("curr_company_avg_ticket")
    )

    joined = current_metrics.join(prev_df, on="company_id", how="inner").persist()

    for metric in ("company_total_revenue", "company_avg_ticket"):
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
            .select("company_id", curr_col, prev_col)
            .limit(1000)
            .collect()
        )
        for row in anomalies:
            ratio = row[curr_col] / row[prev_col]
            logger.warning(
                f"[DATA-QUALITY-MOM] metric={metric} company={row['company_id']} "
                f"prev={row[prev_col]} curr={row[curr_col]} ratio={ratio:.2f}"
            )

    joined.unpersist()

# =============================================================================
# FASE 6: PERSISTÊNCIA
# =============================================================================

def write_to_s3_and_catalog(spark: SparkSession, df: DataFrame, reference_month: date) -> None:
    """
    6.1 e 6.2 - Escreve no S3 e atualiza Glue Catalog.
    
    Escreve diretamente no diretório da partição para que reference_month
    seja preservado como coluna nos arquivos Parquet (necessário para
    leitura direta do Parquet pelo serviço de agentes).
    
    - Formato: Parquet
    - Compressão: Snappy
    - Particionamento: reference_month (diretório Hive-style)
    - Overwrite: substitui apenas a partição do mês processado
    """
    output_path = CONFIG['output_path']
    database = CONFIG['gold_db']
    table = CONFIG['gold_table']
    # Backticks necessários porque database tem hífen
    full_table_name = f"`{database}`.`{table}`"
    
    ref_month_str = str(reference_month)
    partition_path = f"{output_path}reference_month={ref_month_str}/"
    
    # Coalesce para 1 arquivo por partição (eventos são relativamente poucos)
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

    benchmark_window = get_benchmark_window(
        reference_month, 
        CONFIG['benchmark_window_months']
    )
    logger.info(f"reference_month={reference_month}")
    logger.info(f"benchmark_window={benchmark_window['window_start']} to {reference_month}")

    # FASE 2B: CONTEXTO DE EMPRESA (do Bronze, com média temporal)
    # Calculado antes do benchmark pois os quartis dependem de company_total_orders
    # Persist obrigatório: é consumido tanto pelo benchmark (calculate_workflow_benchmarks)
    # quanto pelo enriquecimento de eventos (enrich_current_month_with_company_context).
    # Sem persist, o scan pesado do Iceberg (db_wcorders na janela) seria executado 2x.
    company_context_df = calculate_company_context_windowed(spark, benchmark_window)
    company_context_df.persist(StorageLevel.MEMORY_AND_DISK)

    # A2 (2026-04-15): MoM anomaly check on company_total_revenue / company_avg_ticket
    # antes do uso downstream — observabilidade apenas, não altera o DF.
    check_company_context_mom_anomalies(spark, company_context_df, reference_month)

    # FASE 2: CÁLCULO DO BENCHMARK (WORKFLOW)
    workflow_silver_df = load_workflow_silver_data(spark, benchmark_window)

    workflow_benchmark_df = calculate_workflow_benchmarks(workflow_silver_df, company_context_df)
    window_cart_metrics = calculate_window_cart_metrics(workflow_silver_df)

    # Check preventivo: benchmark vazio para algum flow_type dispara warning explícito
    # (sem benchmark, todos os eventos daquele flow_type são silenciosamente descartados)
    benchmark_rows = workflow_benchmark_df.collect()
    benchmark_flow_types = {row['flow_type'] for row in benchmark_rows}
    for flow_type in CONFIG['workflow_subtypes']:
        if flow_type not in benchmark_flow_types:
            logger.warning(
                f"BENCHMARK MISSING for flow_type='{flow_type}': no eligible companies in window "
                f"({benchmark_window['window_start']} to {reference_month}). "
                f"All activation events for this flow_type will be dropped."
            )

    for row in benchmark_rows:
        logger.info(
            f"Benchmark {row['flow_type']} [global]: "
            f"conversion={row['benchmark_conversion']}%, "
            f"sample={row['sample_size']} companies, window={row['window_months']} months"
        )

    # FASE 3: IDENTIFICAÇÃO DE OPORTUNIDADES - WORKFLOW ACTIVATION
    workflow_current_month_df = get_workflow_current_month_data(workflow_silver_df, reference_month)
    current_month_with_context = enrich_current_month_with_company_context(
        workflow_current_month_df, company_context_df
    )

    # [COHORT-GAP] instrumentação (2026-04-17): mede o funil de empresas jovens para decidir
    # depois se vale a pena passar para cadência quinzenal. Três contadores formam a história:
    #   1. excluded_by_lt_days[subtype]: empresas com flow inativo cortadas SÓ pelo gate lt_days.
    #      Mede impacto direto do buffer operacional. Compare com young_cohort_baseline para
    #      saber se elevar/reduzir o gate moveria material.
    #   2. young_cohort_baseline: tamanho do universo de empresas ativas com lt_days<30. Denominador
    #      da pergunta "quão bem servimos empresas jovens?".
    #   3. young_cohort_in_events[subtype] (logado abaixo após filtro de significância): quantas
    #      empresas jovens sobrevivem a todos os filtros. Razão #3/#2 após a correção de projeção
    #      simétrica deve subir para abandoned_cart (antes deflacionava silenciosamente no sig_ratio).
    # Remover/rebaixar para DEBUG após 2 meses de dados quando a decisão monthly-vs-bi-weekly for tomada.
    min_lt_days = CONFIG['min_company_lt_days']
    excluded_by_lt_days = (
        current_month_with_context
        .filter(~F.col("is_active"))
        .filter(F.col("company_lt_days") < F.lit(min_lt_days))
        .groupBy("flow_type")
        .count()
        .collect()
    )
    for row in excluded_by_lt_days:
        logger.info(
            f"[COHORT-GAP] excluded_by_lt_days[{row['flow_type']}]={row['count']} "
            f"(flow_inactive AND lt_days<{min_lt_days})"
        )

    young_cohort_baseline = (
        company_context_df
        .filter(F.col("company_lt_days").isNotNull() & (F.col("company_lt_days") < 30))
        .count()
    )
    logger.info(
        f"[COHORT-GAP] young_cohort_baseline={young_cohort_baseline} "
        f"(active non-test companies with lt_days<30)"
    )

    eligible_abandoned_cart = filter_workflow_eligible_abandoned_cart(current_month_with_context, ELIGIBILITY_RULES)
    eligible_birthday = filter_workflow_eligible_birthday(current_month_with_context, ELIGIBILITY_RULES)

    # P9 instrumentação: contagens pós-elegibilidade (antes do cálculo de oportunidade e
    # do filtro de significância) — base para medir o impacto real do novo gate flow-aware.
    # cache() evita re-execução dos filtros downstream; pode ser removido junto com a
    # instrumentação quando a calibração estiver estável.
    eligible_abandoned_cart = eligible_abandoned_cart.cache()
    eligible_birthday = eligible_birthday.cache()
    logger.info(
        f"[INSTRUMENTATION] Eligible abandoned_cart: {eligible_abandoned_cart.count()} candidates"
    )
    logger.info(
        f"[INSTRUMENTATION] Eligible birthday: {eligible_birthday.count()} candidates"
    )

    activation_abandoned_cart = calculate_workflow_activation_metrics_abandoned_cart(
        eligible_abandoned_cart, workflow_benchmark_df, window_cart_metrics
    )
    activation_birthday = calculate_workflow_activation_metrics_birthday(
        eligible_birthday, workflow_benchmark_df
    )
    
    # FASE 4: IDENTIFICAÇÃO DE OPORTUNIDADES - WORKFLOW OPTIMIZATION
    workflow_optimization_events = generate_workflow_optimization_events(
        current_month_with_context, workflow_benchmark_df, ELIGIBILITY_RULES
    )
    
    # FASE 5: CONSOLIDAÇÃO
    all_events = union_workflow_events(
        activation_abandoned_cart,
        activation_birthday,
        workflow_optimization_events
    )
    
    all_events = add_event_id(all_events)
    all_events = add_benchmark_metadata(all_events)
    all_events = add_control_columns(all_events)
    
    # Filtra oportunidades de baixa significância
    all_events = filter_low_significance_events(all_events)

    # [COHORT-GAP] #3: empresas jovens (lt_days<30) que sobrevivem a todos os filtros por subtype.
    # Comparar com young_cohort_baseline logado acima: razão alta = servimos bem a coorte jovem;
    # razão baixa = ainda há perda no funil. Após a correção de projeção simétrica do dia
    # 2026-04-17, essa razão deve melhorar especificamente para abandoned_cart (birthday já era
    # simétrico). Se a razão continuar baixa após 2 meses, reabrir discussão bi-weekly/fortnight.
    young_in_events = (
        all_events
        .filter(F.col("company_lt_days").isNotNull() & (F.col("company_lt_days") < 30))
        .groupBy("engine_subtype")
        .count()
        .collect()
    )
    for row in young_in_events:
        logger.info(
            f"[COHORT-GAP] young_cohort_in_events[{row['engine_subtype']}]={row['count']} "
            f"(lt_days<30, post-significance filter)"
        )

    final_df = apply_final_schema(all_events)
    
    # VALIDAÇÃO: unicidade de event_id
    validate_event_id_uniqueness(final_df)
    
    # FASE 6: PERSISTÊNCIA
    write_to_s3_and_catalog(spark, final_df, reference_month)
    
    # CLEANUP
    workflow_silver_df.unpersist()
    company_context_df.unpersist()

    job.commit()
    logger.info("Job completed successfully")

if __name__ == "__main__":
    main()
