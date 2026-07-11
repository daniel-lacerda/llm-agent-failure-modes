"""Construção do system prompt a partir do template e dos fragmentos.

Estratégia: o template tem placeholders `{nome}` que são substituídos por
fragmentos lidos do disco. Cada fragmento é validado para não conter TODO_DANIEL
— se contiver, o builder falha cedo (load_text_artifact em agent/config.py).

Decisão de design: usamos `str.format` simples em vez de jinja. A simplicidade é
deliberada — quanto menos lógica no prompt, mais inspecionável o conteúdo final.
"""

from __future__ import annotations

from pathlib import Path

from agent.config import ExperimentConfig, load_text_artifact


def build_system_prompt(
    experiment_root: Path,
    config: ExperimentConfig,
    company_id: str,
) -> str:
    template = load_text_artifact(experiment_root, config.paths.system_prompt_template)
    platform = load_text_artifact(experiment_root, config.paths.platform_description)
    opportunities = load_text_artifact(experiment_root, config.paths.opportunities_spec)
    benchmark = load_text_artifact(experiment_root, config.paths.benchmark)
    domain_overview = load_text_artifact(experiment_root, config.paths.domain_overview)

    return template.format(
        platform_description=platform.strip(),
        opportunities_spec=opportunities.strip(),
        benchmark=benchmark.strip(),
        domain_overview=domain_overview.strip(),
        reference_month=config.reference_month,
        company_id=company_id,
        tool_call_budget=config.tool_call_budget,
    )


def build_user_prompt(company_id: str, reference_month: str) -> str:
    """User prompt curto: contextualiza a iteração específica."""
    return (
        f"Identifique as oportunidades de negócio para a empresa "
        f"`company_id={company_id}` no mês de referência `{reference_month}`. "
        f"Submeta a lista final via `submit_opportunities` quando terminar."
    )
