"""Metrics collector - Prometheus metrics wrapper"""

from typing import Dict, Any, Optional
from collections import defaultdict
import time


class MetricsCollector:
    """Collect and record metrics"""
    
    def __init__(self, name: str = "app"):
        self.name = name
        self._counters: Dict[str, int] = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, list] = defaultdict(list)
    
    def increment(self, key: str, value: int = 1, tags: Optional[Dict[str, str]] = None) -> None:
        self._counters[key] += value
    
    def record(self, key: str, value: float, tags: Optional[Dict[str, str]] = None) -> None:
        self._gauges[key] = value
    
    def observe(self, key: str, value: float, tags: Optional[Dict[str, str]] = None) -> None:
        self._histograms[key].append(value)
    
    def get_metrics(self) -> Dict[str, Any]:
        return {
            "counters": dict(self._counters),
            "gauges": self._gauges,
            "histograms": {
                k: {
                    "count": len(v),
                    "sum": sum(v),
                    "avg": sum(v) / len(v) if v else 0,
                    "min": min(v) if v else 0,
                    "max": max(v) if v else 0,
                }
                for k, v in self._histograms.items()
            }
        }
    
    def reset(self) -> None:
        self._counters.clear()
        self._gauges.clear()
        self._histograms.clear()


# Singleton
_metrics = MetricsCollector()


def get_metrics() -> MetricsCollector:
    return _metrics
