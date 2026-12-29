from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

_REPO_ROOT = Path(__file__).resolve().parents[3]
_CONTRACT_DIR = _REPO_ROOT / 'shared' / 'contracts'

# Fallback for deployed environments (e.g. Docker) where algorithms is installed in site-packages
if not _CONTRACT_DIR.exists():
    _CONTRACT_DIR = Path.cwd() / 'shared' / 'contracts'
    if not _CONTRACT_DIR.exists():
        # Search upwards from cwd to find shared/contracts
        current_dir = Path.cwd()
        while current_dir.parent != current_dir:
            candidate = current_dir / 'shared' / 'contracts'
            if candidate.exists():
                _CONTRACT_DIR = candidate
                break
            current_dir = current_dir.parent

    if not _CONTRACT_DIR.exists() and 'CONTRACTS_DIR' in __import__('os').environ:
        _CONTRACT_DIR = Path(__import__('os').environ['CONTRACTS_DIR'])


@dataclass(frozen=True)
class JsonSchemaResource:
    schema_filename: str
    schema_path: Path
    validator: Draft202012Validator


class SchemaValidationError(ValueError):
    """Raised when payload does not pass JSON Schema validation."""


_SCHEMA_CACHE: dict[str, JsonSchemaResource] = {}


def load_schema_resource(schema_filename: str) -> JsonSchemaResource:
    cached = _SCHEMA_CACHE.get(schema_filename)
    if cached is not None:
        return cached

    schema_path = _CONTRACT_DIR / schema_filename
    if not schema_path.exists():
        raise FileNotFoundError(f'未找到 schema 文件: {schema_path}')

    payload = json.loads(schema_path.read_text(encoding='utf-8'))
    validator = Draft202012Validator(payload)
    resource = JsonSchemaResource(
        schema_filename=schema_filename,
        schema_path=schema_path,
        validator=validator,
    )
    _SCHEMA_CACHE[schema_filename] = resource
    return resource


def validate_with_schema(payload: Any, schema_filename: str) -> None:
    resource = load_schema_resource(schema_filename)
    errors = sorted(resource.validator.iter_errors(payload), key=lambda item: list(item.path))
    if errors:
        raise SchemaValidationError(_format_schema_errors(schema_filename, errors))


def _format_schema_errors(schema_filename: str, errors: list[Any]) -> str:
    snippets: list[str] = []
    for item in errors[:5]:
        path = '.'.join(str(part) for part in item.path) or '<root>'
        snippets.append(f'{path}: {item.message}')
    suffix = '' if len(errors) <= 5 else f'（另有 {len(errors) - 5} 条）'
    joined = '; '.join(snippets)
    return f'schema 校验失败({schema_filename}): {joined}{suffix}'

