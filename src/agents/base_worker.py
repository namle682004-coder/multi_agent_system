"""BaseWorker — graceful start/stop async worker."""
from __future__ import annotations

import asyncio
from abc import abstractmethod
from typing import Any

from loguru import logger


class BaseWorker:
    """Base class for background workers with graceful shutdown support."""

    def __init__(self) -> None:
        self._running = False
        self._stop_event = asyncio.Event()
        self._task: asyncio.Task | None = None  # type: ignore[type-arg]

    @property
    def is_running(self) -> bool:
        return self._running

    async def start(self) -> None:
        """Start the worker loop."""
        if self._running:
            return
        self._stop_event.clear()
        self._running = True
        self._task = asyncio.create_task(self._run_loop())
        logger.info(f"Worker {self.__class__.__name__} started")

    async def stop(self) -> None:
        """Stop the worker gracefully."""
        self._running = False
        self._stop_event.set()
        if self._task and not self._task.done():
            try:
                await asyncio.wait_for(self._task, timeout=5.0)
            except asyncio.TimeoutError:
                self._task.cancel()
        logger.info(f"Worker {self.__class__.__name__} stopped")

    async def _run_loop(self) -> None:
        """Internal loop — calls process() until stopped."""
        while not self._stop_event.is_set():
            try:
                await self.process(None)
            except Exception as exc:
                logger.error(f"Worker {self.__class__.__name__} error: {exc}")
                await asyncio.sleep(1)

    @abstractmethod
    async def process(self, message: Any) -> None:
        """Process one unit of work. Override in subclasses."""
