"""Read-only MiniMax Coding Plan quota API for the desktop plugin."""

from __future__ import annotations

import time
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request

from hermes_cli.auth import get_provider_auth_state

router = APIRouter()
_ENDPOINTS = {
    "global": "https://api.minimax.io/v1/api/openplatform/coding_plan/remains",
    "cn": "https://api.minimaxi.com/v1/api/openplatform/coding_plan/remains",
}


def _number(value: Any, default: float = 0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _window(entry: dict[str, Any], weekly: bool, checked_at: int) -> dict[str, Any]:
    if weekly:
        total_key = "current_weekly_total_count"
        remaining_key = "current_weekly_usage_count"
        percent_key = "current_weekly_remaining_percent"
        reset_key = "weekly_remains_time"
        label = "weekly"
    else:
        total_key = "current_interval_total_count"
        remaining_key = "current_interval_usage_count"
        percent_key = "current_interval_remaining_percent"
        reset_key = "remains_time"
        label = "5h"

    total = max(0, int(_number(entry.get(total_key))))
    remaining = max(0, int(_number(entry.get(remaining_key))))
    percent = max(0, min(100, int(_number(entry.get(percent_key)))))
    reset_ms = max(0, int(_number(entry.get(reset_key))))
    return {
        "id": label,
        "label": label,
        "limit": total or None,
        "used": max(0, total - remaining) if total else None,
        "remaining": remaining,
        "remaining_percent": percent,
        "used_percent": 100 - percent,
        "reset_at": checked_at + reset_ms,
    }


@router.get("/quota")
async def quota(request: Request) -> dict[str, Any]:
    expected = request.headers.get("x-hermes-session-token")
    supplied = request.query_params.get("plugin_token")
    if expected and supplied and expected != supplied:
        raise HTTPException(status_code=403, detail="Invalid desktop plugin token")
    state = get_provider_auth_state("minimax-oauth") or {}
    token = state.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="MiniMax OAuth is not configured")

    region = str(state.get("region") or "global").lower()
    endpoint = _ENDPOINTS.get(region, _ENDPOINTS["global"])
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            response = await client.get(
                endpoint,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/json",
                    "User-Agent": "Hermes-MiniMax-Quota/1.0",
                },
            )
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"MiniMax request failed: {type(exc).__name__}") from exc

    if response.status_code in (401, 403):
        raise HTTPException(status_code=401, detail="MiniMax OAuth was rejected; re-authenticate")
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail=f"MiniMax returned HTTP {response.status_code}")

    try:
        payload = response.json()
    except ValueError as exc:
        raise HTTPException(status_code=502, detail="MiniMax returned invalid JSON") from exc

    base = payload.get("base_resp") or {}
    if base.get("status_code") != 0:
        raise HTTPException(status_code=502, detail=f"MiniMax: {base.get('status_msg') or 'unknown API error'}")

    entries = payload.get("model_remains") or []
    if not entries:
        raise HTTPException(status_code=502, detail="MiniMax returned no quota windows")
    entry = next((item for item in entries if item.get("model_name") == "general"), entries[0])
    checked_at = int(time.time() * 1000)
    return {
        "provider": "MiniMax",
        "region": region,
        "model": entry.get("model_name") or "general",
        "checked_at": checked_at,
        "windows": [_window(entry, False, checked_at), _window(entry, True, checked_at)],
    }
