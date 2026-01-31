from collections.abc import Iterable
from copy import deepcopy

from django.core.cache import cache
from django.db.models import Model

from _library.functions.cache_key_generator import build_cache_key


def get_cache_data(model: type[Model], instance_id: int, field_list: Iterable[str] | None = None) -> dict | None:
    """
    Retrieve cached data for a given model instance and
    optionally filter by allowed fields.

    Args:
        model: Django model class.
        instance_id: Model instance ID.
        field_list: Iterable of field names to include.

    Returns:
        dict | None: Filtered cached data or None if cache miss.
    """

    cache_key = build_cache_key(model=model, pk=instance_id)
    cached_data = cache.get(cache_key)

    if not cached_data:
        return None

    # Deep copy to prevent mutation of cached object
    data = deepcopy(cached_data)

    # -------------------------
    # Field filtering
    # -------------------------
    if field_list:
        allowed_fields = set(field_list)
        data = {field: value for field, value in data.items() if field in allowed_fields}

    return data
