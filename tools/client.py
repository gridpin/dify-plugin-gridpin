"""Requests to the GridPin server the user runs. Only the configured server URL is contacted; nothing else."""
from __future__ import annotations

import math
from typing import Any
from urllib.parse import urlsplit

import requests

TIMEOUT = 15  # seconds; a local server answers in milliseconds, a stuck one must not hold the workflow


class GridPinError(Exception):
    """A request that did not give an answer: bad settings, a server that is down or answered with an error."""


def base_url(raw: Any) -> str:
    """The server's base address without a trailing slash; anything but http(s)://host is refused."""
    base = str(raw or "").strip().rstrip("/")
    parts = urlsplit(base)
    if parts.scheme not in ("http", "https") or not parts.netloc or parts.query or parts.fragment:
        raise GridPinError(f"The GridPin server URL must look like http://host:8080 (got {raw!r})")
    return base


def coordinate(value: Any, limit: float) -> float:
    """A latitude or longitude as a number within ±limit; None, "", True and NaN are refused."""
    if isinstance(value, bool) or value is None or (isinstance(value, str) and not value.strip()):
        raise GridPinError(f"Not a coordinate: {value!r}")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise GridPinError(f"Not a coordinate: {value!r}") from None
    if not math.isfinite(number) or abs(number) > limit:
        raise GridPinError(f"Coordinate out of range: {value!r}")
    return number


def first_hit(body: Any) -> dict | None:
    """The best answer of a /v1 response without the server's internal ranking fields, or None."""
    results = body.get("results") if isinstance(body, dict) else None
    if not isinstance(results, list) or not results or not isinstance(results[0], dict):
        return None
    hit = dict(results[0])
    if not isinstance(hit.get("lat"), (int, float)) or not isinstance(hit.get("lon"), (int, float)):
        return None
    hit.pop("score", None)
    hit.pop("flags", None)
    return hit


def label(hit: dict) -> str:
    """One line for a person or a model: the address, the point and what the point is."""
    street = " ".join(x for x in (hit.get("street"), hit.get("housenumber")) if x)
    place = ", ".join(x for x in (street, hit.get("postcode"), hit.get("commune"), hit.get("region")) if x)
    weak = "; weak match, check it" if hit.get("weak") else ""
    return f"{place or 'Address'}: {hit['lat']:.6f}, {hit['lon']:.6f} (precision: {hit.get('precision', '?')}{weak})"


def get(base: str, path: str, params: dict) -> Any:
    """GET a /v1 path of the server; every failure becomes a GridPinError that names the server, never a secret."""
    try:
        response = requests.get(f"{base}{path}", params=params, timeout=TIMEOUT)
    except requests.RequestException:
        raise GridPinError(
            f"GridPin server not reachable at {base}. Start it with: gridpin serve <country>.bin --host 0.0.0.0"
        ) from None
    if response.status_code != 200:
        raise GridPinError(f"GridPin server at {base} answered {response.status_code}: {response.text[:200]}")
    try:
        return response.json()
    except ValueError:
        raise GridPinError(f"GridPin server at {base} did not answer with JSON") from None
