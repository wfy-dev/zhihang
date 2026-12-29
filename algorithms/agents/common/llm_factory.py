from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMRuntimeConfig:
    provider: str = 'openai'
    model: str = 'gpt-4o-mini'
    temperature: float = 0.2
    base_url: str | None = None
    api_key: str | None = None
    max_tokens: int | None = None

    @classmethod
    def from_env(cls, *, provider_default: str = 'openai', model_default: str = 'gpt-4o-mini') -> 'LLMRuntimeConfig':
        provider = os.getenv('LLM_PROVIDER', provider_default).strip().lower()
        model = os.getenv('LLM_MODEL', 'qwen-plus').strip()
        base_url = os.getenv('LLM_BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1').strip() or None
        api_key = os.getenv('LLM_API_KEY', '').strip() or None
        temperature = float(os.getenv('LLM_TEMPERATURE', '0.2'))
        max_tokens_raw = os.getenv('LLM_MAX_TOKENS', '').strip()
        max_tokens = int(max_tokens_raw) if max_tokens_raw else None
        return cls(
            provider=provider,
            model=model,
            temperature=temperature,
            base_url=base_url,
            api_key=api_key,
            max_tokens=max_tokens,
        )


def create_chat_model(config: LLMRuntimeConfig):
    if config.provider != 'openai':
        raise ValueError(f'暂不支持的 LLM_PROVIDER: {config.provider}')

    from langchain_openai import ChatOpenAI

    kwargs: dict[str, object] = {
        'model': config.model,
        'temperature': config.temperature,
    }
    if config.base_url:
        kwargs['base_url'] = config.base_url
    if config.api_key:
        kwargs['api_key'] = config.api_key
    if config.max_tokens is not None:
        kwargs['max_tokens'] = config.max_tokens
    return ChatOpenAI(**kwargs)

