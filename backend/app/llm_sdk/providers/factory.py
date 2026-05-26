from .base import LLMProvider
from .openrouter import OpenRouterProvider

_REGISTRY: dict[str, type[LLMProvider]] = {
    "openrouter": OpenRouterProvider,
}


def register_provider(name: str, cls: type[LLMProvider]) -> None:
    _REGISTRY[name] = cls


def get_provider(name: str = "openrouter", **kwargs) -> LLMProvider:
    cls = _REGISTRY.get(name)
    if not cls:
        available = ", ".join(_REGISTRY)
        raise ValueError(f"Unknown provider '{name}'. Available: {available}")
    return cls(**kwargs)


def list_providers() -> list[str]:
    return list(_REGISTRY)
