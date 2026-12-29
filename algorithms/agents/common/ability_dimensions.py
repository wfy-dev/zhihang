from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

ABILITY_DIMENSIONS_CANONICAL = (
    'professional_skill',
    'project_experience',
    'communication',
    'learning_ability',
    'pressure_resistance',
    'career_fit',
)

_ABILITY_DIMENSION_ALIASES = {
    'professional_skill': 'professional_skill',
    'project_experience': 'project_experience',
    'communication': 'communication',
    'learning_ability': 'learning_ability',
    'pressure_resistance': 'pressure_resistance',
    'pressure_resilience': 'pressure_resistance',
    'career_fit': 'career_fit',
}


class AbilityDimensionError(ValueError):
    """Raised when an unknown ability dimension is supplied."""


def canonicalize_dimension(value: str) -> str:
    key = value.strip().lower()
    canonical = _ABILITY_DIMENSION_ALIASES.get(key)
    if canonical is None:
        raise AbilityDimensionError(
            f'未知能力维度: {value}. 支持维度: {", ".join(ABILITY_DIMENSIONS_CANONICAL)}'
        )
    return canonical


def normalize_dimension_list(values: Iterable[str], *, deduplicate: bool = True) -> list[str]:
    normalized: list[str] = []
    for value in values:
        canonical = canonicalize_dimension(value)
        if deduplicate and canonical in normalized:
            continue
        normalized.append(canonical)
    return normalized


def normalize_dimension_scores(
    value: Mapping[str, Any],
    *,
    fill_missing: bool = False,
    default_value: float = 0.0,
) -> dict[str, float]:
    normalized: dict[str, float] = {}
    for key, score in value.items():
        canonical = canonicalize_dimension(key)
        try:
            normalized[canonical] = float(score)
        except (TypeError, ValueError) as exc:
            raise AbilityDimensionError(f'维度分数必须是数字: {key}={score}') from exc

    if fill_missing:
        for dimension in ABILITY_DIMENSIONS_CANONICAL:
            normalized.setdefault(dimension, float(default_value))
    return normalized

