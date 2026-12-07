"""[CLO3 — Sorting] From-scratch Bubble Sort and Insertion Sort for ranking items.

Supports ranking FoundItemReport collections by:
  - `date_found` (chronological / reverse chronological)
  - `category` (alphabetical)
  - `priority_score` (urgency / match priority score)

Zero usage of Python's `.sort()` or built-in `sorted()`. Includes a dataset
order preparer (`nearly_sorted` vs. `reversed_random`) to visually prove why
Insertion Sort outperforms Bubble Sort on nearly sorted daily security logs.
"""

from __future__ import annotations

from typing import Any, Callable

from core_dsa.models import FoundItemReport
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


def extract_sort_key(report: FoundItemReport, sort_by: str) -> tuple[Any, int]:
    """Return a deterministic comparison tuple for the requested ranking attribute."""
    if sort_by == "date_found":
        return (report.date_found, report.report_id)
    if sort_by == "category":
        return (report.category.lower(), report.report_id)
    if sort_by == "priority_score":
        return (report.priority_score, report.report_id)
    if sort_by == "report_id":
        return (report.report_id, report.report_id)
    raise ValueError(f"Unsupported sort_by key: {sort_by!r}")


def _should_come_before(
    left_key: tuple[Any, ...],
    right_key: tuple[Any, ...],
    descending: bool,
) -> bool:
    """Return True if `left_key` should be ordered strictly before `right_key`."""
    if descending:
        return left_key > right_key
    return left_key < right_key


def insertion_sort_generic(
    items: list[Any],
    key_fn: Callable[[Any], tuple[Any, ...]],
) -> list[Any]:
    """Pure-Python Insertion Sort helper for arbitrary tuples (zero `.sort()`)."""
    arr = list(items)
    n = len(arr)
    for i in range(1, n):
        current = arr[i]
        current_key = key_fn(current)
        j = i - 1
        while j >= 0 and key_fn(arr[j]) > current_key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = current
    return arr


def bubble_sort_reports(
    items: list[FoundItemReport],
    sort_by: str = "priority_score",
    descending: bool = True,
) -> OperationResult:
    """Sort a copy of `items` using Bubble Sort with early-exit `swapped` flag."""
    arr = list(items)
    n = len(arr)
    comparisons = 0
    swaps = 0
    passes = 0
    trace: list[str] = []

    with Stopwatch() as timer:
        for i in range(n):
            swapped = False
            passes += 1
            for j in range(0, n - i - 1):
                comparisons += 1
                left_key = extract_sort_key(arr[j], sort_by)
                right_key = extract_sort_key(arr[j + 1], sort_by)
                # Swap if right element should precede left element.
                if _should_come_before(right_key, left_key, descending):
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    swaps += 1
                    swapped = True

            if passes <= 6:
                trace.append(
                    f"Pass {passes}: total comparisons={comparisons}, swaps={swaps}, swapped={swapped}"
                )
            # Early exit: if no swaps happened during this pass, the list is sorted.
            if not swapped:
                trace.append(f"Early exit triggered on pass {passes} (array already ordered).")
                break

    telemetry = OperationTelemetry(
        operation_name=f"Bubble Sort by {sort_by}",
        clo_tag="CLO3",
        dsa_module="core_dsa/sorting.py",
        data_structure="Report Array Copy",
        time_complexity="O(n^2) avg/worst | O(n) best (early-exit)",
        space_complexity="O(1) auxiliary",
        comparisons=comparisons,
        mutations=swaps,
        mutation_label="swaps",
        elapsed_ms=timer.elapsed_ms,
        elapsed_us=timer.elapsed_us,
        trace=trace,
        notes=f"Completed in {passes} pass(es), {comparisons} comparisons, {swaps} swaps.",
    )
    return OperationResult(value=arr, telemetry=telemetry)


def insertion_sort_reports(
    items: list[FoundItemReport],
    sort_by: str = "priority_score",
    descending: bool = True,
) -> OperationResult:
    """Sort a copy of `items` using adaptive Insertion Sort (beats Bubble on nearly sorted logs)."""
    arr = list(items)
    n = len(arr)
    comparisons = 0
    shifts = 0
    passes = 0
    trace: list[str] = []

    with Stopwatch() as timer:
        for i in range(1, n):
            passes += 1
            current = arr[i]
            current_key = extract_sort_key(current, sort_by)
            j = i - 1

            while j >= 0:
                comparisons += 1
                prev_key = extract_sort_key(arr[j], sort_by)
                if _should_come_before(current_key, prev_key, descending):
                    arr[j + 1] = arr[j]
                    shifts += 1
                    j -= 1
                else:
                    break

            arr[j + 1] = current
            if passes <= 6:
                trace.append(
                    f"Insert index {i} (#{current.report_id}): placed at index {j + 1} "
                    f"(cumulative comparisons={comparisons}, shifts={shifts})"
                )

    telemetry = OperationTelemetry(
        operation_name=f"Insertion Sort by {sort_by}",
        clo_tag="CLO3",
        dsa_module="core_dsa/sorting.py",
        data_structure="Report Array Copy",
        time_complexity="O(n^2) worst | O(n) nearly-sorted best",
        space_complexity="O(1) auxiliary",
        comparisons=comparisons,
        mutations=shifts,
        mutation_label="shifts",
        elapsed_ms=timer.elapsed_ms,
        elapsed_us=timer.elapsed_us,
        trace=trace,
        notes=f"Completed in {passes} pass(es), {comparisons} comparisons, {shifts} shifts.",
    )
    return OperationResult(value=arr, telemetry=telemetry)


def prepare_dataset_order(
    items: list[FoundItemReport],
    preset: str,
    sort_by: str,
    descending: bool = True,
) -> list[FoundItemReport]:
    """Arrange items into a controlled input order for fair Bubble vs. Insertion comparison.

    Presets:
      - `nearly_sorted`: Already ordered by `sort_by` with 2 realistic late-entry swaps.
      - `reversed_random`: Reversed order (worst-case quadratic stress test).
    """
    if len(items) <= 1:
        return list(items)

    # First produce an ordered baseline using our own custom insertion sort.
    ordered = insertion_sort_reports(items, sort_by=sort_by, descending=descending).value

    if preset == "nearly_sorted":
        nearly = list(ordered)
        n = len(nearly)
        # Simulate two late-logged security desk entries slightly out of order.
        if n >= 4:
            nearly[1], nearly[2] = nearly[2], nearly[1]
            nearly[n - 2], nearly[n - 3] = nearly[n - 3], nearly[n - 2]
        elif n >= 2:
            nearly[0], nearly[1] = nearly[1], nearly[0]
        return nearly

    if preset == "reversed_random":
        # Full reverse order represents the classic worst-case O(n^2) input.
        reversed_list: list[FoundItemReport] = []
        for idx in range(len(ordered) - 1, -1, -1):
            reversed_list.append(ordered[idx])
        return reversed_list

    return list(items)
