from rq import Worker
from app.rq.queue import get_redis, get_queue

if __name__ == "__main__":
    redis_conn = get_redis()
    queue = get_queue()
    worker = Worker([queue], connection=redis_conn)
    worker.work()
