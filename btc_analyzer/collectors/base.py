"""Abstract base class for all data collectors."""
from abc import ABC, abstractmethod
from datetime import datetime, timezone


class BaseCollector(ABC):
    name: str = "base"
    category: str = "unknown"

    @abstractmethod
    def collect(self) -> dict:
        """Collect data and return structured dict.

        Must never raise. Returns:
        {
            "status": "ok" | "error" | "partial" | "skipped",
            "timestamp": ISO string,
            "data": { ... },
            "error": None | error string,
        }
        """
        ...

    def _ok(self, data: dict) -> dict:
        return {
            "status": "ok",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": data,
            "error": None,
        }

    def _error(self, msg: str) -> dict:
        return {
            "status": "error",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": {},
            "error": msg,
        }

    def _skipped(self, reason: str) -> dict:
        return {
            "status": "skipped",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": {},
            "error": reason,
        }
