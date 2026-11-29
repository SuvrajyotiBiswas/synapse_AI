import time
import threading
from uuid import UUID
from copy import deepcopy
from contextvars import ContextVar


_lock = threading.RLock()
_jobs = {}

_current_request = ContextVar(
    "synapse_progress_request",
    default=None
)

TTL_SECONDS = 900
MAX_JOBS = 100
MAX_EVENTS = 200


def valid_request_id(request_id):

    try:
        return str(UUID(request_id)) == request_id

    except (ValueError, TypeError, AttributeError):
        return False


def cleanup():

    now = time.monotonic()

    expired = [
        key
        for key, job in _jobs.items()
        if job["status"] != "running"
        and now - job["updated_at"] > TTL_SECONDS
    ]

    for key in expired:
        del _jobs[key]


def start_progress(request_id, mode):

    if not valid_request_id(request_id):
        raise ValueError("Invalid request ID")

    with _lock:

        cleanup()

        if request_id in _jobs:
            raise ValueError("Request ID already exists")

        if len(_jobs) >= MAX_JOBS:
            raise RuntimeError("Progress capacity reached")

        now = time.monotonic()

        _jobs[request_id] = {
            "request_id": request_id,
            "mode": mode,
            "status": "running",
            "started_at": now,
            "updated_at": now,
            "current_stage": "request_received",
            "provider": None,
            "model": None,
            "events": [
                {
                    "stage": "request_received",
                    "status": "completed",
                    "elapsed_seconds": 0.0,
                    "message": "Request received by SYNAPSE"
                }
            ]
        }


def bind_progress(request_id):

    return _current_request.set(request_id)


def reset_progress(token):

    _current_request.reset(token)


def emit_progress(
    stage,
    status="running",
    message="",
    provider=None,
    model=None
):

    request_id = _current_request.get()

    if request_id is None:
        return

    with _lock:

        job = _jobs.get(request_id)

        if not job or job["status"] != "running":
            return

        now = time.monotonic()

        event = {
            "stage": stage,
            "status": status,
            "message": message,
            "elapsed_seconds": round(
                now - job["started_at"], 3
            )
        }

        if provider is not None:

            event["provider"] = provider
            job["provider"] = provider

        if model is not None:

            event["model"] = model
            job["model"] = model

        job["current_stage"] = stage
        job["updated_at"] = now

        job["events"].append(event)

        job["events"] = job["events"][-MAX_EVENTS:]


def finish_progress(request_id, success):

    with _lock:

        job = _jobs.get(request_id)

        if not job or job["status"] != "running":
            return

        now = time.monotonic()

        job["status"] = (
            "completed" if success else "failed"
        )

        job["current_stage"] = job["status"]
        job["updated_at"] = now

        job["events"].append({
            "stage": job["status"],
            "status": job["status"],
            "message": (
                "Request completed"
                if success
                else "Request failed"
            ),
            "elapsed_seconds": round(
                now - job["started_at"], 3
            )
        })

        job["events"] = job["events"][-MAX_EVENTS:]


def get_progress(request_id):

    with _lock:

        cleanup()

        job = _jobs.get(request_id)

        if job is None:
            return None

        result = deepcopy(job)

        end = (
            time.monotonic()
            if job["status"] == "running"
            else job["updated_at"]
        )

        result["elapsed_seconds"] = round(
            end - job["started_at"], 3
        )

        result.pop("started_at", None)
        result.pop("updated_at", None)

        return result
