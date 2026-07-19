"""Parallel executor — run multiple agent coroutines concurrently."""
from __future__ import annotations

import asyncio
import time
from typing import Any, Coroutine, TypeVar

from loguru import logger

T = TypeVar("T")


class ParallelExecutor:
    """Execute multiple async tasks concurrently with concurrency limit and timeout.

    Usage:
        executor = ParallelExecutor(max_concurrency=5)
        results = await executor.run_all([coro1(), coro2(), coro3()])
    """

    def __init__(
        self,
        max_concurrency: int = 10,
        timeout_seconds: float = 300.0,
    ) -> None:
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self.timeout_seconds = timeout_seconds

    async def _run_with_semaphore(self, coro: Coroutine, label: str = "") -> Any:
        """Run a coroutine while respecting the concurrency semaphore."""
        async with self._semaphore:
            start = time.perf_counter()
            try:
                result = await coro
                ms = int((time.perf_counter() - start) * 1000)
                logger.debug(f"Parallel task done: {label} ({ms}ms)")
                return result
            except Exception as exc:
                ms = int((time.perf_counter() - start) * 1000)
                logger.warning(f"Parallel task failed: {label} ({ms}ms) — {exc}")
                raise

    async def run_all(
        self,
        tasks: list[Coroutine],
        labels: list[str] | None = None,
    ) -> list[Any | Exception]:
        """Run all coroutines concurrently.

        Returns:
            List of results in same order as input.
            Failed tasks contain the Exception instead of raising.
        """
        if not tasks:
            return []

        labels = labels or [f"task_{i}" for i in range(len(tasks))]
        wrapped = [
            self._run_with_semaphore(coro, label)
            for coro, label in zip(tasks, labels)
        ]

        try:
            results = await asyncio.wait_for(
                asyncio.gather(*wrapped, return_exceptions=True),
                timeout=self.timeout_seconds,
            )
        except asyncio.TimeoutError:
            logger.error(f"Parallel executor timeout after {self.timeout_seconds}s")
            return [TimeoutError(f"Task group timed out after {self.timeout_seconds}s")] * len(tasks)

        return list(results)

    async def run_first_success(self, tasks: list[Coroutine]) -> Any:
        """Return the first task that succeeds. Cancel the rest.

        Raises:
            Exception — if ALL tasks fail.
        """
        if not tasks:
            raise ValueError("No tasks provided")

        loop_tasks = [asyncio.ensure_future(coro) for coro in tasks]
        try:
            for coro in asyncio.as_completed(loop_tasks):
                try:
                    result = await coro
                    # Cancel remaining
                    for t in loop_tasks:
                        if not t.done():
                            t.cancel()
                    return result
                except Exception:
                    continue
            raise RuntimeError("All parallel tasks failed")
        except Exception:
            for t in loop_tasks:
                if not t.done():
                    t.cancel()
            raise

    async def run_with_timeout(
        self,
        coro: Coroutine,
        timeout: float,
        fallback: Any = None,
    ) -> Any:
        """Run a single coroutine with timeout. Returns fallback on timeout."""
        try:
            return await asyncio.wait_for(coro, timeout=timeout)
        except asyncio.TimeoutError:
            logger.warning(f"Task timed out after {timeout}s, returning fallback")
            return fallback


class AgentTaskPool:
    """Named agent task pool — run multiple agents and collect results by name."""

    def __init__(self, executor: ParallelExecutor | None = None) -> None:
        self._executor = executor or ParallelExecutor()
        self._stats = {"submitted": 0, "completed": 0, "failed": 0}

    async def run_agents(
        self,
        agent_coroutines: dict[str, Coroutine],
    ) -> dict[str, Any]:
        """Run named agent coroutines in parallel.

        Args:
            agent_coroutines: dict mapping agent_type -> coroutine

        Returns:
            dict mapping agent_type -> result or Exception
        """
        names = list(agent_coroutines.keys())
        coros = list(agent_coroutines.values())
        self._stats["submitted"] += len(names)

        results_list = await self._executor.run_all(coros, labels=names)

        output: dict[str, Any] = {}
        for name, result in zip(names, results_list):
            output[name] = result
            if isinstance(result, Exception):
                self._stats["failed"] += 1
            else:
                self._stats["completed"] += 1

        return output

    def get_stats(self) -> dict[str, int]:
        return dict(self._stats)
