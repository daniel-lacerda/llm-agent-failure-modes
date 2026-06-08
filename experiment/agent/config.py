"""Carregamento da configuração do experimento.

Centraliza leitura dos YAMLs/JSONs versionados e das variáveis de ambiente.
Falha cedo (no startup) se algum campo TODO_DANIEL ainda estiver presente nos
arquivos críticos — isso impede uma rodada acidentalmente metodologicamente inválida.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator

# Carrega experiment/.env automaticamente quando este módulo é importado.
# Idempotente — chamadas repetidas são no-op. Usar python-dotenv aqui (em vez
# de `source .env` no shell) porque o parsing do shell quebra com caracteres
# especiais comuns em senhas (parênteses, etc.).
_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
if _ENV_PATH.exists():
    load_dotenv(_ENV_PATH, override=False)


class ModelSpec(BaseModel):
    provider: str  # "openai" | "anthropic"
    name: str
    id: str


class PathsConfig(BaseModel):
    domains_mapping: str
    opportunity_schema: str
    system_prompt_template: str
    domain_overview: str
    platform_description: str
    opportunities_spec: str
    benchmark: str
    traces_dir: str
    results_dir: str
    pilot_company_list: str


class ExperimentConfig(BaseModel):
    reference_month: str
    opportunity_types: list[str]
    models: list[ModelSpec]
    tool_call_budget: int = Field(gt=0)
    max_concurrent_per_model: int = Field(gt=0)
    sample_rows_max_n: int = Field(gt=0)
    execute_sql_max_rows: int = Field(gt=0)
    sql_query_timeout_seconds: int = Field(gt=0)
    paths: PathsConfig

    @field_validator("reference_month")
    @classmethod
    def _valid_reference_month(cls, v: str) -> str:
        if v == "TODO_DANIEL":
            raise ValueError(
                "experiment_config.yaml: reference_month ainda está com placeholder "
                "TODO_DANIEL. Preencher antes de rodar (seção 7 do handoff)."
            )
        # Formato YYYY-MM.
        parts = v.split("-")
        if len(parts) != 2 or len(parts[0]) != 4 or len(parts[1]) != 2:
            raise ValueError(f"reference_month deve ser YYYY-MM, recebi: {v!r}")
        return v


class DomainSpec(BaseModel):
    description: str
    tables: list[str]


class DomainsMapping(BaseModel):
    domains: dict[str, DomainSpec]


class MySQLConfig(BaseModel):
    host: str
    port: int
    user: str
    password: str
    database: str


class LLMCredentials(BaseModel):
    openai_api_key: str | None = None
    # Anthropic via AWS Bedrock — `AWS_BEARER_TOKEN_BEDROCK` é lido diretamente
    # pelo botocore (não precisa ser passado ao client). Aqui guardamos só a
    # presença para `has_provider()`.
    aws_bedrock_bearer_token: str | None = None

    def has_provider(self, provider: str) -> bool:
        if provider == "openai":
            return bool(self.openai_api_key)
        if provider == "anthropic":
            return bool(self.aws_bedrock_bearer_token)
        return False


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"variável de ambiente {name} ausente")
    return value


def load_mysql_config() -> MySQLConfig:
    return MySQLConfig(
        host=_require_env("MYSQL_HOST"),
        port=int(os.environ.get("MYSQL_PORT", "3306")),
        user=_require_env("MYSQL_USER"),
        password=_require_env("MYSQL_PASSWORD"),
        database=_require_env("MYSQL_DATABASE"),
    )


def load_llm_credentials() -> LLMCredentials:
    """Carrega credenciais LLM. Ausente para um provedor → modelos daquele
    provedor serão pulados pelo runner com aviso explícito (útil para rodar
    com apenas um lado antes de ter as duas chaves em mãos).
    """
    creds = LLMCredentials(
        openai_api_key=os.environ.get("OPENAI_API_KEY") or None,
        aws_bedrock_bearer_token=os.environ.get("AWS_BEARER_TOKEN_BEDROCK") or None,
    )
    if not (creds.openai_api_key or creds.aws_bedrock_bearer_token):
        raise RuntimeError(
            "nenhuma chave LLM disponível — defina OPENAI_API_KEY e/ou AWS_BEARER_TOKEN_BEDROCK"
        )
    return creds


def load_experiment_config(experiment_root: Path) -> ExperimentConfig:
    path = experiment_root / "config" / "experiment_config.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return ExperimentConfig.model_validate(raw)


def load_domains_mapping(experiment_root: Path, relative_path: str) -> DomainsMapping:
    path = experiment_root / relative_path
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return DomainsMapping.model_validate(raw)


def load_opportunity_schema(experiment_root: Path, relative_path: str) -> dict[str, Any]:
    """Schema JSON puro. Validado via jsonschema na ferramenta submit_opportunities."""
    path = experiment_root / relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def load_text_artifact(experiment_root: Path, relative_path: str) -> str:
    """Lê um arquivo de texto (prompt fragment, spec, etc.) verificando TODO_DANIEL.

    Vetar TODO_DANIEL aqui impede que rodadas acidentalmente sejam disparadas com
    prompts incompletos. A análise toda depende desses textos.
    """
    path = experiment_root / relative_path
    content = path.read_text(encoding="utf-8")
    if "TODO_DANIEL" in content:
        raise RuntimeError(
            f"{relative_path} ainda contém TODO_DANIEL. Preencher antes de rodar."
        )
    return content


def experiment_root() -> Path:
    """Raiz do projeto experiment/ (diretório que contém este pacote agent/)."""
    return Path(__file__).resolve().parent.parent
