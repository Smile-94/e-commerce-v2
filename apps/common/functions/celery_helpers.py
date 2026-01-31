import logging

from kombu.exceptions import OperationalError

logger = logging.getLogger(__name__)


def safe_delay(task, *args, **kwargs):
    """
    Safely enqueue a Celery task.
    If broker is down, log the error but do not crash the API.
    """
    try:
        task.delay(*args, **kwargs)
    except OperationalError as e:
        logger.exception(f"ERROR:------------>> safe_delay Error {e}")
