"""
Redis cache layer with graceful fallback.
All functions are safe to call even when Redis is not configured — they simply
return None / do nothing, so the rest of the app works without caching.
"""
import json
from typing import Any, Optional

from loguru import logger

from core.config import settings

_client = None


def _get_client():
    global _client
    if _client is not None:
        return _client
    if not settings.REDIS_URL:
        return None
    try:
        import redis
        c = redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=2)
        c.ping()
        _client = c
        logger.info("Redis connected.")
    except Exception as exc:
        logger.warning(f"Redis unavailable — caching disabled. ({exc})")
        _client = None
    return _client


def cache_get(key: str) -> Optional[Any]:
    r = _get_client()
    if not r:
        return None
    try:
        val = r.get(key)
        return json.loads(val) if val is not None else None
    except Exception:
        return None


def cache_set(key: str, value: Any, ttl: int = None):
    r = _get_client()
    if not r:
        return
    ttl = ttl if ttl is not None else settings.REDIS_TTL_SECONDS
    try:
        r.setex(key, ttl, json.dumps(value, default=str))
    except Exception:
        pass


def cache_delete(key: str):
    r = _get_client()
    if not r:
        return
    try:
        r.delete(key)
    except Exception:
        pass


def cache_delete_pattern(pattern: str):
    """Delete all keys matching a pattern (e.g. 'number:*')."""
    r = _get_client()
    if not r:
        return
    try:
        keys = r.keys(pattern)
        if keys:
            r.delete(*keys)
    except Exception:
        pass


def is_redis_healthy() -> bool:
    r = _get_client()
    if not r:
        return False
    try:
        r.ping()
        return True
    except Exception:
        return False
