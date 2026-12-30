"""Pluggable multi-provider LLM HTTP clients using lightweight httpx calls.

Supports Google Gemini REST, OpenAI Chat Completions REST, Groq OpenAI-compatible
REST, and local Ollama /api/chat REST without vendor SDK lock-in.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any, Callable, Sequence
from urllib.parse import quote, urlparse

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

DEMO_PROVIDER = "demo"
DEMO_MODEL = "portfolio-demo-v1"
SUPPORTED_PROVIDERS = ("gemini", "openai", "groq", "ollama")

DEFAULT_TIMEOUT = httpx.Timeout(25.0, connect=6.0)
OLLAMA_TIMEOUT = httpx.Timeout(45.0, connect=5.0)


class AIProviderError(RuntimeError):
    """Raised when a live AI provider request fails or returns unusable output."""


@dataclass(frozen=True)
class ProviderResolution:
    """Resolved runtime provider configuration."""

    active_provider: str
    configured_providers: list[str]
    model: str
    demo_mode: bool


@dataclass(frozen=True)
class ProviderResponse:
    """Normalized text response from a live AI provider."""

    text: str
    provider: str
    model: str
    demo_mode: bool = False


def _get_setting(cfg: Any, name: str, default: str = "") -> str:
    value = getattr(cfg, name, default)
    return str(value).strip() if value is not None else default


def _has_api_key(cfg: Any, provider: str) -> bool:
    key_map = {
        "gemini": "GEMINI_API_KEY",
        "openai": "OPENAI_API_KEY",
        "groq": "GROQ_API_KEY",
    }
    key_name = key_map.get(provider)
    return bool(key_name and _get_setting(cfg, key_name))


def _model_for_provider(cfg: Any, provider: str) -> str:
    if provider == "gemini":
        return _get_setting(cfg, "GEMINI_MODEL", "gemini-2.5-flash") or "gemini-2.5-flash"
    if provider == "openai":
        return _get_setting(cfg, "OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini"
    if provider == "groq":
        return (
            _get_setting(cfg, "GROQ_MODEL", "llama-3.3-70b-versatile")
            or "llama-3.3-70b-versatile"
        )
    if provider == "ollama":
        return _get_setting(cfg, "OLLAMA_MODEL", "llama3.2") or "llama3.2"
    return DEMO_MODEL


def get_configured_providers(cfg: Any | None = None) -> list[str]:
    """Return providers that are configured with credentials (or explicitly ollama)."""
    config = cfg if cfg is not None else settings
    requested = _get_setting(config, "AI_PROVIDER", "auto").lower()

    configured: list[str] = []
    for provider in ("gemini", "openai", "groq"):
        if _has_api_key(config, provider):
            configured.append(provider)

    if requested == "ollama":
        configured.append("ollama")

    return configured


def resolve_provider(cfg: Any | None = None) -> ProviderResolution:
    """Resolve active provider using explicit preference or auto priority order.

    Rules:
    - If AI_PROVIDER == "demo" -> demo mode.
    - If specific provider is set and configured (API key present, or ollama chosen) -> use it.
    - If AI_PROVIDER == "auto" -> Gemini -> OpenAI -> Groq -> demo.
    """
    config = cfg if cfg is not None else settings
    requested = _get_setting(config, "AI_PROVIDER", "auto").lower() or "auto"
    configured = get_configured_providers(config)

    if requested == DEMO_PROVIDER:
        return ProviderResolution(
            active_provider=DEMO_PROVIDER,
            configured_providers=configured,
            model=DEMO_MODEL,
            demo_mode=True,
        )

    if requested == "ollama":
        return ProviderResolution(
            active_provider="ollama",
            configured_providers=configured,
            model=_model_for_provider(config, "ollama"),
            demo_mode=False,
        )

    if requested in ("gemini", "openai", "groq"):
        if _has_api_key(config, requested):
            return ProviderResolution(
                active_provider=requested,
                configured_providers=configured,
                model=_model_for_provider(config, requested),
                demo_mode=False,
            )
        logger.warning(
            "AI_PROVIDER=%s requested without an API key; falling back to demo mode.",
            requested,
        )
        return ProviderResolution(
            active_provider=DEMO_PROVIDER,
            configured_providers=configured,
            model=DEMO_MODEL,
            demo_mode=True,
        )

    # Auto mode (or unknown value falls back cleanly to auto priority).
    if requested != "auto":
        logger.warning(
            "Unknown AI_PROVIDER=%r; falling back to automatic provider selection.",
            requested,
        )

    for provider in ("gemini", "openai", "groq"):
        if _has_api_key(config, provider):
            return ProviderResolution(
                active_provider=provider,
                configured_providers=configured,
                model=_model_for_provider(config, provider),
                demo_mode=False,
            )

    return ProviderResolution(
        active_provider=DEMO_PROVIDER,
        configured_providers=configured,
        model=DEMO_MODEL,
        demo_mode=True,
    )


def _normalize_messages(messages: Sequence[dict[str, str]]) -> list[dict[str, str]]:
    normalized: list[dict[str, str]] = []
    for item in messages:
        role = str(item.get("role", "")).strip().lower()
        content = str(item.get("content", "")).strip()
        if role in ("user", "assistant") and content:
            normalized.append({"role": role, "content": content})
    return normalized


def _validate_http_url(raw_url: str, setting_name: str) -> str:
    cleaned = raw_url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise AIProviderError(f"{setting_name} must be a valid http(s) URL.")
    return cleaned


def _post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout: httpx.Timeout,
    provider: str,
    http_client: httpx.Client | None = None,
) -> dict[str, Any]:
    try:
        if http_client is not None:
            response = http_client.post(url, json=payload, headers=headers, timeout=timeout)
        else:
            with httpx.Client(timeout=timeout) as client:
                response = client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    except httpx.TimeoutException as exc:
        raise AIProviderError(f"{provider} request timed out.") from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        raise AIProviderError(f"{provider} returned HTTP {status}.") from exc
    except httpx.HTTPError as exc:
        raise AIProviderError(f"{provider} connection failed.") from exc
    except ValueError as exc:
        raise AIProviderError(f"{provider} returned invalid JSON.") from exc

    if not isinstance(data, dict):
        raise AIProviderError(f"{provider} returned an unexpected payload shape.")
    return data


def _call_gemini(
    messages: Sequence[dict[str, str]],
    system_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    cfg: Any,
    model: str,
    http_client: httpx.Client | None = None,
) -> str:
    api_key = _get_setting(cfg, "GEMINI_API_KEY")
    if not api_key:
        raise AIProviderError("GEMINI_API_KEY is not configured.")

    contents = [
        {
            "role": "model" if msg["role"] == "assistant" else "user",
            "parts": [{"text": msg["content"]}],
        }
        for msg in _normalize_messages(messages)
    ]
    if not contents:
        raise AIProviderError("No valid prompt messages were provided.")

    generation_config: dict[str, Any] = {
        "temperature": temperature,
        "maxOutputTokens": max_tokens,
    }
    if json_mode:
        generation_config["responseMimeType"] = "application/json"

    payload: dict[str, Any] = {
        "contents": contents,
        "generationConfig": generation_config,
    }
    if system_prompt.strip():
        payload["systemInstruction"] = {"parts": [{"text": system_prompt.strip()}]}

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{quote(model, safe='.-_')}:generateContent"
    )
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    data = _post_json(url, payload, headers, DEFAULT_TIMEOUT, "gemini", http_client)

    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise AIProviderError("gemini returned no candidates.")

    content = candidates[0].get("content") if isinstance(candidates[0], dict) else None
    parts = content.get("parts") if isinstance(content, dict) else None
    if not isinstance(parts, list):
        raise AIProviderError("gemini returned no text parts.")

    text = "".join(
        str(part.get("text", "")) for part in parts if isinstance(part, dict)
    ).strip()
    if not text:
        raise AIProviderError("gemini returned an empty response.")
    return text


def _call_openai_compatible(
    provider: str,
    endpoint_url: str,
    api_key: str,
    messages: Sequence[dict[str, str]],
    system_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    model: str,
    http_client: httpx.Client | None = None,
) -> str:
    if not api_key:
        raise AIProviderError(f"{provider.upper()}_API_KEY is not configured.")

    chat_messages: list[dict[str, str]] = []
    if system_prompt.strip():
        chat_messages.append({"role": "system", "content": system_prompt.strip()})
    chat_messages.extend(_normalize_messages(messages))
    if not any(msg["role"] == "user" for msg in chat_messages):
        raise AIProviderError("No valid user message was provided.")

    payload: dict[str, Any] = {
        "model": model,
        "messages": chat_messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    data = _post_json(endpoint_url, payload, headers, DEFAULT_TIMEOUT, provider, http_client)

    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise AIProviderError(f"{provider} returned no choices.")

    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list):
        text = "".join(
            str(part.get("text", ""))
            for part in content
            if isinstance(part, dict)
        ).strip()
    else:
        text = str(content or "").strip()

    if not text:
        raise AIProviderError(f"{provider} returned an empty response.")
    return text


def _call_openai(
    messages: Sequence[dict[str, str]],
    system_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    cfg: Any,
    model: str,
    http_client: httpx.Client | None = None,
) -> str:
    return _call_openai_compatible(
        provider="openai",
        endpoint_url="https://api.openai.com/v1/chat/completions",
        api_key=_get_setting(cfg, "OPENAI_API_KEY"),
        messages=messages,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=json_mode,
        model=model,
        http_client=http_client,
    )


def _call_groq(
    messages: Sequence[dict[str, str]],
    system_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    cfg: Any,
    model: str,
    http_client: httpx.Client | None = None,
) -> str:
    return _call_openai_compatible(
        provider="groq",
        endpoint_url="https://api.groq.com/openai/v1/chat/completions",
        api_key=_get_setting(cfg, "GROQ_API_KEY"),
        messages=messages,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=json_mode,
        model=model,
        http_client=http_client,
    )


def _call_ollama(
    messages: Sequence[dict[str, str]],
    system_prompt: str,
    temperature: float,
    max_tokens: int,
    json_mode: bool,
    cfg: Any,
    model: str,
    http_client: httpx.Client | None = None,
) -> str:
    base_url = _validate_http_url(
        _get_setting(cfg, "OLLAMA_BASE_URL", "http://localhost:11434"),
        "OLLAMA_BASE_URL",
    )

    chat_messages: list[dict[str, str]] = []
    if system_prompt.strip():
        chat_messages.append({"role": "system", "content": system_prompt.strip()})
    chat_messages.extend(_normalize_messages(messages))
    if not any(msg["role"] == "user" for msg in chat_messages):
        raise AIProviderError("No valid user message was provided.")

    payload: dict[str, Any] = {
        "model": model,
        "messages": chat_messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
        },
    }
    if json_mode:
        payload["format"] = "json"

    headers = {"Content-Type": "application/json"}
    data = _post_json(
        f"{base_url}/api/chat",
        payload,
        headers,
        OLLAMA_TIMEOUT,
        "ollama",
        http_client,
    )

    message = data.get("message")
    text = str(message.get("content", "")).strip() if isinstance(message, dict) else ""
    if not text:
        raise AIProviderError("ollama returned an empty response.")
    return text


_PROVIDER_DISPATCH: dict[str, Callable[..., str]] = {
    "gemini": _call_gemini,
    "openai": _call_openai,
    "groq": _call_groq,
    "ollama": _call_ollama,
}


def generate_text(
    messages: Sequence[dict[str, str]],
    *,
    system_prompt: str = "",
    temperature: float = 0.4,
    max_tokens: int = 1200,
    json_mode: bool = False,
    resolution: ProviderResolution | None = None,
    cfg: Any | None = None,
    http_client: httpx.Client | None = None,
) -> ProviderResponse:
    """Invoke the resolved live provider and return normalized output text."""
    config = cfg if cfg is not None else settings
    active = resolution if resolution is not None else resolve_provider(config)

    if active.demo_mode or active.active_provider == DEMO_PROVIDER:
        raise AIProviderError("Live generation requested while running in demo mode.")

    caller = _PROVIDER_DISPATCH.get(active.active_provider)
    if caller is None:
        raise AIProviderError(f"Unsupported provider: {active.active_provider}")

    text = caller(
        messages=messages,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=json_mode,
        cfg=config,
        model=active.model,
        http_client=http_client,
    )
    return ProviderResponse(
        text=text,
        provider=active.active_provider,
        model=active.model,
        demo_mode=False,
    )
