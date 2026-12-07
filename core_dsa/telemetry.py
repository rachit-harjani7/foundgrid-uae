"""Live telemetry and instrumentation dataclasses for FoundGrid core DSA operations.

Every core data structure and algorithm returns an OperationResult pairing
its domain value with an OperationTelemetry record (exact comparison count,
shift/swap/pointer mutation count, measured wall-clock time via perf_counter,
step-by-step trace, and theoretical Big-O labels).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import time
from typing import Any


@dataclass
class OperationTelemetry:
    """Structured academic instrumentation returned by every core DSA operation."""

    operation_name: str
    clo_tag: str
    dsa_module: str
    data_structure: str
    time_complexity: str
    space_complexity: str
    comparisons: int = 0
    mutations: int = 0
    mutation_label: str = "pointer ops"
    elapsed_ms: float = 0.0
    elapsed_us: float = 0.0
    trace: list[Any] = field(default_factory=list)
    notes: str = ""


@dataclass
class OperationResult:
    """Standard return wrapper pairing an operation's output with its telemetry."""

    value: Any
    telemetry: OperationTelemetry


class Stopwatch:
    """Simple high-resolution wall-clock timer using time.perf_counter()."""

    def __init__(self) -> None:
        self._start: float = 0.0
        self.elapsed_ms: float = 0.0
        self.elapsed_us: float = 0.0

    def __enter__(self) -> Stopwatch:
        self._start = time.perf_counter()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        elapsed_sec = time.perf_counter() - self._start
        self.elapsed_ms = elapsed_sec * 1000.0
        self.elapsed_us = elapsed_sec * 1_000_000.0
