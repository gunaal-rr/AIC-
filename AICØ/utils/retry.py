import time
import logging

logger = logging.getLogger("retry")


def retry(max_attempts=3, delay=1):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except Exception as e:
                    logger.warning(f"[Retry {attempt}] Failed: {e}")

                    if attempt == max_attempts:
                        raise

                    time.sleep(delay * attempt)

        return wrapper
    return decorator