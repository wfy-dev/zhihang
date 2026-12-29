from __future__ import annotations

import json
import os
from pathlib import Path

from .models import ResumeProfile

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_STORE_PATH = BASE_DIR / "data" / "latest_profile.json"


def save_latest_profile(profile: ResumeProfile) -> None:
    path = _resolve_store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(profile.model_dump_json(indent=2, ensure_ascii=False), encoding="utf-8")


def load_latest_profile() -> ResumeProfile | None:
    path = _resolve_store_path()
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return ResumeProfile(**data)


def _resolve_store_path() -> Path:
    configured = os.getenv("PROFILE_STORE_PATH", "").strip()
    if not configured:
        return DEFAULT_STORE_PATH
    custom_path = Path(configured)
    if custom_path.is_absolute():
        return custom_path
    return BASE_DIR / custom_path
