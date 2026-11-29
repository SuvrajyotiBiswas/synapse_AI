"""
SYNAPSE centralized multi-provider AI router.

Phase 1: Gemini model fallback.
"""

import os
import json
import time
import logging

from google import genai
from google.genai import types


logger = logging.getLogger("synapse.ai_router")


DEFAULT_GEMINI_MODELS = [
    "gemini-3.6-flash",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
]


class AIProviderUnavailable(RuntimeError):
    def __init__(self, attempts):
        super().__init__("All configured AI models failed.")
        self.attempts = attempts


def get_gemini_models():
    primary = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.6-flash"
    ).strip()

    fallback = os.getenv("GEMINI_FALLBACK_MODELS", "")

    configured = [
        model.strip()
        for model in fallback.split(",")
        if model.strip()
    ]

    candidates = [
        primary,
        *(configured or DEFAULT_GEMINI_MODELS)
    ]

    allowed = set(DEFAULT_GEMINI_MODELS)

    return list(dict.fromkeys(
        model for model in candidates
        if model in allowed
    ))


def _generate_gemini_json(
    prompt,
    required_fields=None,
    response_schema=None,
    validator=None,
    total_timeout=90,
    model_timeout=30
):
    attempts = []
    started = time.monotonic()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise AIProviderUnavailable([
            {
                "provider": "google",
                "status": "missing_api_key"
            }
        ])

    for model in get_gemini_models():

        if not can_attempt("google", model):
            _progress_event("google", model, "skipped_cooldown")
            attempts.append({
                "provider": "google",
                "model": model,
                "status": "skipped_cooldown"
            })
            continue

        remaining = total_timeout - (
            time.monotonic() - started
        )

        if remaining <= 0:
            break

        timeout = min(model_timeout, remaining)
        attempt_start = time.monotonic()
        _progress_event("google", model, "running")
        client = None

        try:
            client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(
                    timeout=max(1, int(timeout * 1000)),
                    retry_options=types.HttpRetryOptions(
                        attempts=1
                    )
                )
            )

            config = {
                "response_mime_type": "application/json",
                "temperature": 0.4,
            }

            if response_schema is not None:
                config["response_schema"] = response_schema

            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    **config
                )
            )

            data = json.loads(response.text or "")

            if not isinstance(data, dict):
                raise ValueError("Expected JSON object")

            if required_fields:
                missing = [
                    field for field in required_fields
                    if field not in data
                ]

                if missing:
                    raise ValueError("Missing required fields")

            if response_schema is not None:
                if hasattr(response_schema, "model_validate"):
                    response_schema.model_validate(data)

            if validator is not None:
                if validator(data) is False:
                    raise ValueError("Response validation failed")

            elapsed = round(
                time.monotonic() - attempt_start, 2
            )

            record_success("google", model)
            _progress_event("google", model, "success")
            attempts.append({
                "provider": "google",
                "model": model,
                "status": "success",
                "elapsed_seconds": elapsed
            })

            return {
                "data": data,
                "provider": "google",
                "model": model,
                "attempts": attempts,
                "fallback_used": len(attempts) > 1
            }

        except Exception as exc:
            code = getattr(exc, "code", None)

            record_failure(
                "google",
                model,
                status_code=getattr(exc, "code", None),
                error_type=type(exc).__name__
            )
            _progress_event("google", model, "failed")
            attempts.append({
                "provider": "google",
                "model": model,
                "status": "failed",
                "error_type": type(exc).__name__,
                "status_code": str(code) if code else None,
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start, 2
                )
            })

            logger.warning(
                "Gemini attempt failed: %s (%s)",
                model,
                code or type(exc).__name__
            )

            if str(code) in {"401", "403"}:
                break

        finally:
            if client is not None:
                try:
                    client.close()
                except Exception:
                    pass

    raise AIProviderUnavailable(attempts)


# ---------------------------------------------------------
# SYNAPSE MULTI-PROVIDER ROUTING
# ---------------------------------------------------------

from api.groq_provider import (
    get_groq_models,
    groq_is_enabled,
    generate_groq_json
)


def _generate_google_groq_json(
    prompt,
    required_fields=None,
    response_schema=None,
    validator=None,
    total_timeout=90,
    model_timeout=30
):
    attempts = []
    started = time.monotonic()

    groq_models = (
        get_groq_models()
        if groq_is_enabled()
        else []
    )

    gemini_budget = (
        total_timeout * 0.60
        if groq_models
        else total_timeout
    )

    # Phase 1: Existing Gemini fallback system

    if gemini_budget > 0:
        try:
            result = _generate_gemini_json(
                prompt=prompt,
                required_fields=required_fields,
                response_schema=response_schema,
                validator=validator,
                total_timeout=gemini_budget,
                model_timeout=model_timeout
            )

            return result

        except AIProviderUnavailable as exc:
            attempts.extend(exc.attempts)

            logger.warning(
                "Gemini unavailable. Checking Groq fallback."
            )

    # Phase 2: Independent Groq fallback system

    for index, model in enumerate(groq_models):

        if not can_attempt("groq", model):
            _progress_event("groq", model, "skipped_cooldown")
            attempts.append({
                "provider": "groq",
                "model": model,
                "status": "skipped_cooldown"
            })
            continue

        remaining = total_timeout - (
            time.monotonic() - started
        )

        if remaining <= 0:
            break

        models_left = len(groq_models) - index

        timeout = min(
            model_timeout,
            remaining / models_left
        )

        attempt_start = time.monotonic()
        _progress_event("groq", model, "running")

        try:
            data = generate_groq_json(
                prompt=prompt,
                model=model,
                timeout=timeout,
                response_schema=response_schema
            )

            if not isinstance(data, dict):
                raise ValueError("Expected JSON object.")

            if required_fields:
                missing = [
                    field for field in required_fields
                    if field not in data
                ]

                if missing:
                    raise ValueError(
                        "Missing required fields."
                    )

            if response_schema is not None:
                if hasattr(
                    response_schema,
                    "model_validate"
                ):
                    response_schema.model_validate(data)

            if validator is not None:
                if validator(data) is False:
                    raise ValueError(
                        "Response validation failed."
                    )

            record_success("groq", model)
            _progress_event("groq", model, "success")
            attempts.append({
                "provider": "groq",
                "model": model,
                "status": "success",
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start,
                    2
                )
            })

            return {
                "data": data,
                "provider": "groq",
                "model": model,
                "attempts": attempts,
                "fallback_used": True
            }

        except Exception as exc:

            code = getattr(exc, "code", None)

            record_failure(
                "groq",
                model,
                status_code=getattr(exc, "code", None),
                error_type=type(exc).__name__
            )
            _progress_event("groq", model, "failed")
            attempts.append({
                "provider": "groq",
                "model": model,
                "status": "failed",
                "error_type": type(exc).__name__,
                "status_code": str(code) if code else None,
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start,
                    2
                )
            })

            logger.warning(
                "Groq attempt failed: %s (%s)",
                model,
                code or type(exc).__name__
            )

            if str(code) in {"401", "403"}:
                break

    raise AIProviderUnavailable(attempts)


# ---------------------------------------------------------
# SYNAPSE OPENROUTER FALLBACK
# ---------------------------------------------------------

from api.openrouter_provider import (
    get_openrouter_models,
    openrouter_is_enabled,
    generate_openrouter_json
)


def _generate_cloud_json(
    prompt,
    required_fields=None,
    response_schema=None,
    validator=None,
    total_timeout=120,
    model_timeout=30
):
    attempts = []
    started = time.monotonic()

    openrouter_models = (
        get_openrouter_models()
        if openrouter_is_enabled()
        else []
    )

    cloud_budget = (
        total_timeout * 0.65
        if openrouter_models
        else total_timeout
    )

    # Phase 1: Google Gemini and Groq

    if cloud_budget > 0:
        try:
            return _generate_google_groq_json(
                prompt=prompt,
                required_fields=required_fields,
                response_schema=response_schema,
                validator=validator,
                total_timeout=cloud_budget,
                model_timeout=model_timeout
            )

        except AIProviderUnavailable as exc:
            attempts.extend(exc.attempts)

            logger.warning(
                "Gemini and Groq unavailable. "
                "Checking OpenRouter fallback."
            )

    # Phase 2: OpenRouter free models

    for index, model in enumerate(openrouter_models):

        if not can_attempt("openrouter", model):
            _progress_event("openrouter", model, "skipped_cooldown")
            attempts.append({
                "provider": "openrouter",
                "model": model,
                "status": "skipped_cooldown"
            })
            continue

        remaining = total_timeout - (
            time.monotonic() - started
        )

        if remaining <= 0:
            break

        models_left = len(openrouter_models) - index

        timeout = min(
            model_timeout,
            remaining / models_left
        )

        attempt_start = time.monotonic()
        _progress_event("openrouter", model, "running")

        try:
            data = generate_openrouter_json(
                prompt=prompt,
                model=model,
                timeout=timeout,
                response_schema=response_schema
            )

            if not isinstance(data, dict):
                raise ValueError("Expected JSON object.")

            if required_fields:
                missing = [
                    field for field in required_fields
                    if field not in data
                ]

                if missing:
                    raise ValueError(
                        "Missing required fields."
                    )

            if response_schema is not None:
                if hasattr(
                    response_schema,
                    "model_validate"
                ):
                    response_schema.model_validate(data)

            if validator is not None:
                if validator(data) is False:
                    raise ValueError(
                        "Response validation failed."
                    )

            record_success("openrouter", model)
            _progress_event("openrouter", model, "success")
            attempts.append({
                "provider": "openrouter",
                "model": model,
                "status": "success",
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start,
                    2
                )
            })

            return {
                "data": data,
                "provider": "openrouter",
                "model": model,
                "attempts": attempts,
                "fallback_used": True
            }

        except Exception as exc:

            code = getattr(exc, "code", None)

            record_failure(
                "openrouter",
                model,
                status_code=getattr(exc, "code", None),
                error_type=type(exc).__name__
            )
            _progress_event("openrouter", model, "failed")
            attempts.append({
                "provider": "openrouter",
                "model": model,
                "status": "failed",
                "error_type": type(exc).__name__,
                "status_code": str(code) if code else None,
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start,
                    2
                )
            })

            logger.warning(
                "OpenRouter attempt failed: %s (%s)",
                model,
                code or type(exc).__name__
            )

            if str(code) in {"401", "402", "403"}:
                break

    raise AIProviderUnavailable(attempts)


# ---------------------------------------------------------
# SYNAPSE LOCAL OLLAMA FALLBACK
# ---------------------------------------------------------

from api.ollama_provider import (
    get_ollama_models,
    ollama_is_enabled,
    generate_ollama_json
)


def generate_json(
    prompt,
    required_fields=None,
    response_schema=None,
    validator=None,
    total_timeout=120,
    model_timeout=30,
    local_timeout=180
):

    attempts = []

    # Phase 1: All configured cloud providers

    try:
        return _generate_cloud_json(
            prompt=prompt,
            required_fields=required_fields,
            response_schema=response_schema,
            validator=validator,
            total_timeout=total_timeout,
            model_timeout=model_timeout
        )

    except AIProviderUnavailable as exc:

        attempts.extend(exc.attempts)

        logger.warning(
            "All cloud providers unavailable. "
            "Checking local Ollama fallback."
        )

    # Phase 2: Local Ollama generation

    local_models = (
        get_ollama_models()
        if ollama_is_enabled()
        else []
    )

    started = time.monotonic()

    for model in local_models:

        if not can_attempt("ollama", model):
            _progress_event("ollama", model, "skipped_cooldown")
            attempts.append({
                "provider": "ollama",
                "model": model,
                "status": "skipped_cooldown"
            })
            continue

        remaining = local_timeout - (
            time.monotonic() - started
        )

        if remaining <= 0:
            break

        attempt_start = time.monotonic()
        _progress_event("ollama", model, "running")

        try:

            data = generate_ollama_json(
                prompt=prompt,
                model=model,
                timeout=remaining,
                response_schema=response_schema
            )

            if not isinstance(data, dict):
                raise ValueError("Expected JSON object.")

            if required_fields:

                missing = [
                    field for field in required_fields
                    if field not in data
                ]

                if missing:
                    raise ValueError(
                        "Missing required fields."
                    )

            if response_schema is not None:
                if hasattr(
                    response_schema,
                    "model_validate"
                ):
                    response_schema.model_validate(data)

            if validator is not None:
                if validator(data) is False:
                    raise ValueError(
                        "Response validation failed."
                    )

            record_success("ollama", model)
            _progress_event("ollama", model, "success")
            attempts.append({
                "provider": "ollama",
                "model": model,
                "status": "success",
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start,
                    2
                )
            })

            return {
                "data": data,
                "provider": "ollama",
                "model": model,
                "attempts": attempts,
                "fallback_used": True
            }

        except Exception as exc:

            code = getattr(exc, "code", None)

            record_failure(
                "ollama",
                model,
                status_code=getattr(exc, "code", None),
                error_type=type(exc).__name__
            )
            _progress_event("ollama", model, "failed")
            attempts.append({
                "provider": "ollama",
                "model": model,
                "status": "failed",
                "error_type": type(exc).__name__,
                "status_code": str(code) if code else None,
                "elapsed_seconds": round(
                    time.monotonic() - attempt_start,
                    2
                )
            })

            logger.warning(
                "Ollama attempt failed: %s (%s)",
                model,
                code or type(exc).__name__
            )

    raise AIProviderUnavailable(attempts)



# Shared provider cooldown protection
from api.circuit_breaker import (
    can_attempt,
    record_failure,
    record_success,
    get_circuit_status
)


def _progress_event(provider, model, status):

    from .progress_service import emit_progress

    messages = {
        "running": "Starting AI provider attempt",
        "success": "AI response received and validated",
        "failed": "AI provider attempt failed",
        "skipped_cooldown": "Provider skipped during cooldown"
    }

    emit_progress(
        "ai_generation",
        status,
        messages.get(status, status),
        provider=provider,
        model=model
    )
