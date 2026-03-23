import logging
from concurrent.futures import ThreadPoolExecutor, TimeoutError

from utils.retry import retry
from utils.circuit_breaker import CircuitBreaker
from services.mcp.client import request

logger = logging.getLogger("llm_safe")

breaker = CircuitBreaker()


def run_with_timeout(func, timeout, *args, **kwargs):
    """
    Cross-platform timeout (works on Windows)
    """
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(func, *args, **kwargs)
        return future.result(timeout=timeout)


@retry(max_attempts=3, delay=2)
def safe_llm_call(prompt: str, model: str = None):

    try:
        response = run_with_timeout(
            lambda: breaker.call(request, prompt, model),
            timeout=90
        )

        if not response.success:
            raise Exception(response.error)

        return response.content

    except TimeoutError:
        logger.error("⏱ LLM timeout exceeded")
        raise Exception("LLM timeout")