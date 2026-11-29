"""
SYNAPSE thread-safe AI provider cooldown manager.
"""

import time
from threading import RLock


_lock = RLock()
_cooldowns = {}


def _key(provider, model=None):
    return (provider, model)


def _remaining(key):

    expiry = _cooldowns.get(key, 0)
    remaining = expiry - time.monotonic()

    if remaining <= 0:
        _cooldowns.pop(key, None)
        return 0

    return remaining


def can_attempt(provider, model):

    with _lock:

        provider_wait = _remaining(
            _key(provider)
        )

        model_wait = _remaining(
            _key(provider, model)
        )

        remaining = max(
            provider_wait,
            model_wait
        )

        return remaining <= 0


def record_failure(
    provider,
    model,
    status_code=None,
    error_type=None
):

    code = str(status_code or "")
    error = str(error_type or "").lower()

    scope = "model"
    seconds = 30

    if code in {"401", "402", "403"}:

        scope = "provider"
        seconds = 600

    elif code == "429":

        seconds = 120

    elif code.startswith("5"):

        seconds = 60

    elif any(
        word in error
        for word in (
            "timeout",
            "connection",
            "connect",
            "network"
        )
    ):

        seconds = 60

    key = (
        _key(provider)
        if scope == "provider"
        else _key(provider, model)
    )

    with _lock:

        expiry = time.monotonic() + seconds

        _cooldowns[key] = max(
            _cooldowns.get(key, 0),
            expiry
        )

    return {
        "scope": scope,
        "cooldown_seconds": seconds
    }


def record_success(provider, model):

    with _lock:

        _cooldowns.pop(
            _key(provider, model),
            None
        )


def get_circuit_status():

    result = []

    with _lock:

        for key in list(_cooldowns):

            remaining = _remaining(key)

            if remaining > 0:

                provider, model = key

                result.append({
                    "provider": provider,
                    "model": model,
                    "scope": (
                        "model"
                        if model is not None
                        else "provider"
                    ),
                    "status": "cooldown",
                    "remaining_seconds": round(
                        remaining, 2
                    )
                })

    return result


def reset_circuits():

    with _lock:
        _cooldowns.clear()
