from threading import Lock

_locks = {}
_global_lock = Lock()


def get_lock(key: str) -> Lock:
    """
    Thread-safe lock creation
    """

    with _global_lock:
        if key not in _locks:
            _locks[key] = Lock()

        return _locks[key]


def release_lock(key: str):
    """
    Safely remove lock to prevent memory leak
    """

    with _global_lock:
        if key in _locks:
            del _locks[key]