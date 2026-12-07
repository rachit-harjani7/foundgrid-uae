"""[CLO1 & CLO2] Honest Fixed-Capacity Static Array implementation in pure Python.

Because Python's built-in `list` is already a dynamically resizing array, this
class simulates a true fixed-capacity static array backed by a pre-allocated
slot buffer (`[None] * capacity`). It enforces strict capacity overflow errors,
tracks allocated vs. logical size (wasted memory slots), and performs explicit
manual `for`-loop shifting on insertions and deletions.
"""

from __future__ import annotations

from typing import Optional

from core_dsa.models import FoundItemReport
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


class CapacityOverflowError(Exception):
    """Raised when attempting to insert into a full FixedCapacityArray."""


class FixedCapacityArray:
    """Static contiguous slot buffer with manual element shifting and capacity cap."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("FixedCapacityArray capacity must be a positive integer.")
        self._capacity: int = capacity
        # Pre-allocate exact fixed number of contiguous slots; never resize.
        self._buffer: list[Optional[FoundItemReport]] = [None] * capacity
        self._size: int = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def size(self) -> int:
        return self._size

    def __len__(self) -> int:
        return self._size

    def is_full(self) -> bool:
        return self._size >= self._capacity

    def is_empty(self) -> bool:
        return self._size == 0

    def get(self, index: int) -> FoundItemReport:
        """Return item at valid logical index in O(1) time."""
        if index < 0 or index >= self._size:
            raise IndexError(f"Index {index} out of bounds for logical size {self._size}.")
        item = self._buffer[index]
        assert item is not None
        return item

    def append(self, item: FoundItemReport) -> OperationResult:
        """Insert an item at the logical tail in O(1) time if capacity remains."""
        with Stopwatch() as timer:
            if self._size >= self._capacity:
                raise CapacityOverflowError(
                    f"FixedCapacityArray overflow: cannot insert Report #{item.report_id} "
                    f"(size {self._size} == capacity {self._capacity})."
                )
            self._buffer[self._size] = item
            self._size += 1

        telemetry = OperationTelemetry(
            operation_name="Fixed Array Append",
            clo_tag="CLO1 & CLO2",
            dsa_module="core_dsa/fixed_array.py",
            data_structure="FixedCapacityArray",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=1,
            mutation_label="slot writes",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[f"Wrote Report #{item.report_id} to slot[{self._size - 1}]"],
        )
        return OperationResult(value=item, telemetry=telemetry)

    def insert_at(self, index: int, item: FoundItemReport) -> OperationResult:
        """Insert an item at `index`, manually shifting trailing elements right in O(n)."""
        shifts = 0
        with Stopwatch() as timer:
            if self._size >= self._capacity:
                raise CapacityOverflowError(
                    f"FixedCapacityArray overflow: cannot insert Report #{item.report_id} "
                    f"at index {index} (capacity={self._capacity} full)."
                )
            if index < 0 or index > self._size:
                raise IndexError(f"Insert index {index} out of bounds [0, {self._size}].")

            # Shift elements right one by one starting from the tail down to `index`.
            for i in range(self._size, index, -1):
                self._buffer[i] = self._buffer[i - 1]
                shifts += 1

            self._buffer[index] = item
            self._size += 1

        telemetry = OperationTelemetry(
            operation_name=f"Fixed Array Insert at Index {index}",
            clo_tag="CLO1 & CLO2",
            dsa_module="core_dsa/fixed_array.py",
            data_structure="FixedCapacityArray",
            time_complexity="O(n)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=shifts,
            mutation_label="array shifts",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Shifted {shifts} slot(s) right to open index {index}",
                f"Stored Report #{item.report_id} at slot[{index}]",
            ],
        )
        return OperationResult(value=item, telemetry=telemetry)

    def insert_sorted_by_id(self, item: FoundItemReport) -> OperationResult:
        """Insert `item` keeping `report_id` ascending: O(log n) search + O(n) shifts.

        Used in CLO5 to contrast dynamic BST insertion against maintaining a sorted
        static array when new found-item reports arrive live.
        """
        comparisons = 0
        shifts = 0
        with Stopwatch() as timer:
            if self._size >= self._capacity:
                raise CapacityOverflowError(
                    f"FixedCapacityArray overflow: capacity {self._capacity} reached."
                )

            # Manual binary search to locate insertion position.
            low = 0
            high = self._size - 1
            insert_pos = self._size
            while low <= high:
                mid = (low + high) // 2
                mid_item = self._buffer[mid]
                assert mid_item is not None
                comparisons += 1
                if item.report_id < mid_item.report_id:
                    insert_pos = mid
                    high = mid - 1
                else:
                    low = mid + 1
                    insert_pos = low

            # Manual rightward shift to make room at insert_pos.
            for i in range(self._size, insert_pos, -1):
                self._buffer[i] = self._buffer[i - 1]
                shifts += 1

            self._buffer[insert_pos] = item
            self._size += 1

        telemetry = OperationTelemetry(
            operation_name="Sorted Fixed Array Insert",
            clo_tag="CLO5",
            dsa_module="core_dsa/fixed_array.py",
            data_structure="Sorted FixedCapacityArray",
            time_complexity="O(n)",
            space_complexity="O(1)",
            comparisons=comparisons,
            mutations=shifts,
            mutation_label="array shifts",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Binary search found sorted position {insert_pos} in {comparisons} comparisons",
                f"Shifted {shifts} element(s) right to insert Report #{item.report_id}",
            ],
        )
        return OperationResult(value=insert_pos, telemetry=telemetry)

    def delete_at(self, index: int) -> OperationResult:
        """Delete item at `index`, manually shifting elements left in O(n) time."""
        shifts = 0
        with Stopwatch() as timer:
            if index < 0 or index >= self._size:
                raise IndexError(f"Delete index {index} out of bounds for size {self._size}.")

            removed = self._buffer[index]
            # Shift elements left one by one to close the gap.
            for i in range(index, self._size - 1):
                self._buffer[i] = self._buffer[i + 1]
                shifts += 1

            # Explicitly clear trailing slot to avoid stale references.
            self._buffer[self._size - 1] = None
            self._size -= 1

        telemetry = OperationTelemetry(
            operation_name=f"Fixed Array Delete at Index {index}",
            clo_tag="CLO1 & CLO2",
            dsa_module="core_dsa/fixed_array.py",
            data_structure="FixedCapacityArray",
            time_complexity="O(n)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=shifts,
            mutation_label="array shifts",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[f"Deleted index {index} and shifted {shifts} element(s) left"],
        )
        return OperationResult(value=removed, telemetry=telemetry)

    def delete_by_id(self, report_id: int) -> OperationResult:
        """Locate `report_id` linearly and delete it via manual leftward shifting."""
        comparisons = 0
        shifts = 0
        removed: Optional[FoundItemReport] = None
        found_index = -1

        with Stopwatch() as timer:
            for i in range(self._size):
                comparisons += 1
                slot_item = self._buffer[i]
                if slot_item is not None and slot_item.report_id == report_id:
                    found_index = i
                    removed = slot_item
                    break

            if found_index != -1:
                for i in range(found_index, self._size - 1):
                    self._buffer[i] = self._buffer[i + 1]
                    shifts += 1
                self._buffer[self._size - 1] = None
                self._size -= 1

        trace_msg = (
            f"Found Report #{report_id} at slot[{found_index}]; shifted {shifts} element(s) left"
            if found_index != -1
            else f"Report #{report_id} not found after {comparisons} comparisons"
        )
        telemetry = OperationTelemetry(
            operation_name="Fixed Array Delete by ID",
            clo_tag="CLO1 & CLO2",
            dsa_module="core_dsa/fixed_array.py",
            data_structure="FixedCapacityArray",
            time_complexity="O(n)",
            space_complexity="O(1)",
            comparisons=comparisons,
            mutations=shifts,
            mutation_label="array shifts",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[trace_msg],
        )
        return OperationResult(value=removed, telemetry=telemetry)

    def find_by_id(self, report_id: int) -> OperationResult:
        """Linearly scan active slots `[0 .. _size - 1]` for `report_id`."""
        comparisons = 0
        found: Optional[FoundItemReport] = None
        found_index = -1

        with Stopwatch() as timer:
            for i in range(self._size):
                comparisons += 1
                slot_item = self._buffer[i]
                if slot_item is not None and slot_item.report_id == report_id:
                    found = slot_item
                    found_index = i
                    break

        telemetry = OperationTelemetry(
            operation_name="Fixed Array Linear Lookup",
            clo_tag="CLO1 & CLO2",
            dsa_module="core_dsa/fixed_array.py",
            data_structure="FixedCapacityArray",
            time_complexity="O(n)",
            space_complexity="O(1)",
            comparisons=comparisons,
            mutations=0,
            mutation_label="array shifts",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Matched at slot[{found_index}]"
                if found is not None
                else f"Not found after scanning {comparisons} slot(s)"
            ],
        )
        return OperationResult(value=found, telemetry=telemetry)

    def memory_stats(self) -> dict[str, float | int]:
        """Return pre-allocated capacity vs. logical occupancy metrics."""
        wasted = self._capacity - self._size
        utilization = (self._size / self._capacity) * 100.0 if self._capacity > 0 else 0.0
        return {
            "allocated_capacity": self._capacity,
            "logical_size": self._size,
            "wasted_slots": wasted,
            "utilization_pct": round(utilization, 2),
        }

    def slot_snapshot(self, limit: Optional[int] = None) -> list[Optional[int]]:
        """Return raw slot contents (report_id or None) for UI buffer inspection."""
        end = self._capacity if limit is None else min(limit, self._capacity)
        snapshot: list[Optional[int]] = []
        for i in range(end):
            item = self._buffer[i]
            snapshot.append(item.report_id if item is not None else None)
        return snapshot

    def to_list(self) -> list[FoundItemReport]:
        """Export active logical items `[0 .. _size - 1]` as a standard Python list."""
        result: list[FoundItemReport] = []
        for i in range(self._size):
            item = self._buffer[i]
            if item is not None:
                result.append(item)
        return result
