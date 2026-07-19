"""Common exceptions used by workers."""


class WorkerError(RuntimeError):
    """Base exception for worker-related failures."""


class TaskDispatchError(WorkerError):
    """Raised when a task cannot be dispatched to a worker queue."""
