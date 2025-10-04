from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, TypedDict

from redis import Redis
from rq import Queue
from rq.job import JobStatus as RQJobStatus

from .config import rq_settings


class Job(TypedDict):
    id: str
    status: RQJobStatus
    result: Any


class QueueServiceProtocol(ABC):
    @abstractmethod
    async def enqueue(self, task_name: str, *args, **kwargs) -> Job:
        """Enqueue a task for background processing"""
        pass

    @abstractmethod
    async def get_job_status(self, job_id: str) -> Job | None:
        """Get status of a background job"""
        pass

    @abstractmethod
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a pending job"""
        pass


class RQService:
    def __init__(self):
        self.redis = Redis.from_url(str(rq_settings.REDIS_DSN))
        self.queue = Queue(connection=self.redis)

    async def enqueue(self, task: Callable[[Any], Any], *args, **kwargs) -> Job:
        rq_job = self.queue.enqueue(task, *args, **kwargs)

        return Job(id=rq_job.id, status=RQJobStatus.QUEUED, result=None)

    async def get_job_status(self, job_id: str) -> Job | None:
        rq_job = self.queue.connection.get(f"rq:job:{job_id}")

        if not rq_job:
            return None

        # Convert RQ status to domain status
        status = (
            RQJobStatus(rq_job.get_status())
            if rq_job.get_status()
            else RQJobStatus.CREATED
        )

        return Job(id=job_id, status=status, result=rq_job.result)
