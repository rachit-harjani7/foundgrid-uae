"""[CLO3 — Searching] Linear Search and Binary Search by unique integer Report ID.

Both algorithms are implemented from scratch without `bisect`, returning exact
comparison counts, wall-clock execution time, and step-by-step traces (including
`low`, `mid`, and `high` index boundaries for every Binary Search iteration).
"""

from __future__ import annotations

from typing import Optional

from core_dsa.models import FoundItemReport
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


def linear_search_by_id(
    items: list[FoundItemReport],
    target_id: int,
) -> OperationResult:
    """Scan `items` sequentially from index 0 to n-1 for `target_id` in O(n) time."""
    comparisons = 0
    found: Optional[FoundItemReport] = None
    found_index = -1
    trace: list[dict[str, object]] = []

    with Stopwatch() as timer:
        for idx in range(len(items)):
            current = items[idx]
            comparisons += 1
            matched = current.report_id == target_id
            # Record trace steps (cap full detail cleanly for very large arrays).
            if idx < 40 or matched or idx == len(items) - 1:
                trace.append(
                    {
                        "step": comparisons,
                        "index": idx,
                        "checked_id": current.report_id,
                        "result": "MATCH" if matched else "continue",
                    }
                )
            if matched:
                found = current
                found_index = idx
                break

    telemetry = OperationTelemetry(
        operation_name=f"Linear Search (ID #{target_id})",
        clo_tag="CLO3",
        dsa_module="core_dsa/searching.py",
        data_structure="Unsorted Array Snapshot",
        time_complexity="O(n)",
        space_complexity="O(1)",
        comparisons=comparisons,
        mutations=0,
        mutation_label="swaps/shifts",
        elapsed_ms=timer.elapsed_ms,
        elapsed_us=timer.elapsed_us,
        trace=trace,
        notes=(
            f"Found at index {found_index} after {comparisons} comparison(s)."
            if found is not None
            else f"Not found after scanning all {comparisons} item(s)."
        ),
    )
    return OperationResult(value=found, telemetry=telemetry)


def binary_search_by_id(
    sorted_items: list[FoundItemReport],
    target_id: int,
) -> OperationResult:
    """Iterative Binary Search on a report list sorted ascending by `report_id` in O(log n)."""
    comparisons = 0
    found: Optional[FoundItemReport] = None
    found_index = -1
    trace: list[dict[str, object]] = []

    with Stopwatch() as timer:
        low = 0
        high = len(sorted_items) - 1
        iteration = 0

        while low <= high:
            iteration += 1
            mid = (low + high) // 2
            mid_item = sorted_items[mid]
            mid_id = mid_item.report_id
            comparisons += 1

            if mid_id == target_id:
                found = mid_item
                found_index = mid
                trace.append(
                    {
                        "iteration": iteration,
                        "low": low,
                        "mid": mid,
                        "high": high,
                        "mid_id": mid_id,
                        "decision": f"MATCH (#{mid_id} == #{target_id})",
                    }
                )
                break
            elif target_id < mid_id:
                trace.append(
                    {
                        "iteration": iteration,
                        "low": low,
                        "mid": mid,
                        "high": high,
                        "mid_id": mid_id,
                        "decision": f"Go LEFT (#{target_id} < #{mid_id}) -> high = {mid - 1}",
                    }
                )
                high = mid - 1
            else:
                trace.append(
                    {
                        "iteration": iteration,
                        "low": low,
                        "mid": mid,
                        "high": high,
                        "mid_id": mid_id,
                        "decision": f"Go RIGHT (#{target_id} > #{mid_id}) -> low = {mid + 1}",
                    }
                )
                low = mid + 1

    telemetry = OperationTelemetry(
        operation_name=f"Binary Search (ID #{target_id})",
        clo_tag="CLO3",
        dsa_module="core_dsa/searching.py",
        data_structure="Sorted Array Snapshot",
        time_complexity="O(log n)",
        space_complexity="O(1)",
        comparisons=comparisons,
        mutations=0,
        mutation_label="swaps/shifts",
        elapsed_ms=timer.elapsed_ms,
        elapsed_us=timer.elapsed_us,
        trace=trace,
        notes=(
            f"Found at sorted index {found_index} in {comparisons} comparison(s)."
            if found is not None
            else f"Not found after {comparisons} halving step(s)."
        ),
    )
    return OperationResult(value=found, telemetry=telemetry)
