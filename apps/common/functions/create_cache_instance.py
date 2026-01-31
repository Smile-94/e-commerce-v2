import logging

from django.core.cache import cache

logger = logging.getLogger(__name__)


def create_cache(self, key: str, data: dict | list, timeout: int = 3600):
    """
    Generic cache writer function.

    Args:
        key: Fully-qualified cache key
        data: Serialized data (dict / list)
        timeout: Cache TTL in seconds
    """
    if not key:
        raise ValueError("Cache key cannot be empty")

    cache.set(key, data, timeout=timeout)
    logger.info(f"INFO:------------>> Cached {key} for {timeout} seconds")
    return {"key": key, "timeout": timeout}
