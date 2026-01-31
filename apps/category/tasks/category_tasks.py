import logging

from celery import shared_task
from django.core.cache import cache

from _library.functions.cache_key_generator import build_cache_key
from apps.category.models.category_model import Category
from apps.category.serializers.category_serializer import CategorySerializer

logger = logging.getLogger(__name__)


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=5, retry_kwargs={"max_retries": 3})
def create_category_cache(self, pk: int, timeout: int = 360):
    """
    Create a cache entry for a single Category instance.

    Args:
        pk: Primary key of the Category instance.
        timeout: Cache timeout in seconds.
    """
    try:
        # Validate input early
        if not pk:
            raise ValueError("Object ID (pk) cannot be empty")

        cache_key = build_cache_key(model=Category, pk=pk)

        # Fetch object
        try:
            instance = Category.objects.prefetch_related("category_children").get(pk=pk)
        except Category.DoesNotExist:
            logger.warning(f"RBACPermission with pk={pk} does not exist. Skipping cache creation.")
            return None  # ❗ Do NOT retry (object truly missing)

        # Serialize
        data = CategorySerializer(instance).data

        # Cache
        cache.set(cache_key, data, timeout=timeout)
        logger.info(f"INFO:--------->>Category cache created: {cache_key}")

        return data

    except ValueError as exc:
        # Bad input → no retry
        logger.error(f"Cache task input error: {exc}")
        raise exc

    except Exception as exc:
        # Unexpected errors → retry
        logger.exception(f"Failed to cache RBACPermission (pk={pk}). Retrying...")
        raise exc
