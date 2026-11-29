"""
SYNAPSE Groq generation provider.

Supports allowlisted GPT-OSS models with JSON validation.
Live requests require explicit free-tier confirmation.
"""

import os
import json
import httpx


GROQ_ENDPOINT = (
    "https://api.groq.com/openai/v1/chat/completions"
)

ALLOWED_MODELS = (
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
)


class GroqProviderError(RuntimeError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def get_groq_models():
    primary = os.getenv(
        "GROQ_MODEL",
        ALLOWED_MODELS[0]
    ).strip()

    fallback = os.getenv(
        "GROQ_FALLBACK_MODELS",
        ALLOWED_MODELS[1]
    )

    candidates = [
        primary,
        *[
            model.strip()
            for model in fallback.split(",")
            if model.strip()
        ]
    ]

    return list(dict.fromkeys(
        model for model in candidates
        if model in ALLOWED_MODELS
    ))


def groq_is_enabled():
    return (
        os.getenv(
            "GROQ_FREE_TIER_CONFIRMED", ""
        ).strip().lower() == "true"
        and bool(
            os.getenv("GROQ_API_KEY", "").strip()
        )
    )


def generate_groq_json(
    prompt,
    model,
    timeout=30,
    response_schema=None
):
    if not groq_is_enabled():
        raise GroqProviderError(
            403,
            "Groq free-tier configuration not confirmed."
        )

    if model not in ALLOWED_MODELS:
        raise GroqProviderError(
            400,
            "Groq model is not allowlisted."
        )

    api_key = os.getenv("GROQ_API_KEY").strip()

    system_prompt = (
        "You are SYNAPSE, a scientific research assistant. "
        "Return only a valid JSON object. "
        "Do not include Markdown code fences. "
        "Do not invent scientific evidence or citations."
    )

    if response_schema is not None:
        if hasattr(response_schema, "model_json_schema"):
            schema = response_schema.model_json_schema()

            system_prompt += (
                "\nFollow this JSON schema:\n"
                + json.dumps(schema)
            )

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.4,
        "max_completion_tokens": 4096,
        "response_format": {
            "type": "json_object"
        }
    }

    response = httpx.post(
        GROQ_ENDPOINT,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=timeout
    )

    if response.status_code != 200:
        raise GroqProviderError(
            response.status_code,
            f"Groq HTTP {response.status_code}"
        )

    body = response.json()
    choices = body.get("choices", [])

    if not choices:
        raise ValueError("Groq returned no choices.")

    if choices[0].get("finish_reason") == "length":
        raise ValueError("Groq response was truncated.")

    content = choices[0].get(
        "message", {}
    ).get("content")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Groq returned empty content.")

    data = json.loads(content)

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")

    if response_schema is not None:
        if hasattr(response_schema, "model_validate"):
            response_schema.model_validate(data)

    return data
