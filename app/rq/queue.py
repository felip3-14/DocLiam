from redis import Redis
from rq import Queue
from app.config import settings

_redis_connection = None
_queue = None


def get_redis() -> Redis:
    """Get Redis connection."""
    global _redis_connection
    if _redis_connection is None:
        _redis_connection = Redis.from_url(settings.redis_url)
    return _redis_connection


def get_queue() -> Queue:
    """Get RQ queue instance."""
    global _queue
    if _queue is None:
        redis_conn = get_redis()
        _queue = Queue(connection=redis_conn)
    return _queue
