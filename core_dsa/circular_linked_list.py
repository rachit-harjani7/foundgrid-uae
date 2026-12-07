"""[CLO4 — Variant 3] Circular Linked List for Urgent Priority Alert Ticker.

Broadcasts high-priority found items (Passports, National/Student IDs, Wallets,
Medical items) across all security desks in an endless loop.

Strict Structural Invariant:
    Whenever `size > 0`, `self.tail.next is self.head` (NO `None` terminator).
    All removals explicitly handle:
      1. Empty ring
      2. Sole remaining node (`size == 1`)
      3. Removing `head` (`tail.next` re-linked to new `head`)
      4. Removing `tail` (`prev.next` re-linked to `head`, `tail = prev`)
      5. Removing a middle node
"""

from __future__ import annotations

from typing import Optional

from core_dsa.models import FoundItemReport
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


class CircularNode:
    """Node inside the circular broadcast ring."""

    def __init__(
        self,
        report: FoundItemReport,
        next_node: Optional[CircularNode] = None,
    ) -> None:
        self.report: FoundItemReport = report
        self.next: Optional[CircularNode] = next_node


class PriorityAlertTicker:
    """Circular Linked List rotating urgent alerts endlessly across security desks."""

    def __init__(self) -> None:
        self.head: Optional[CircularNode] = None
        self.tail: Optional[CircularNode] = None
        self.current_pointer: Optional[CircularNode] = None
        self.size: int = 0

    def __len__(self) -> int:
        return self.size

    def is_empty(self) -> bool:
        return self.size == 0

    def get_current_alert(self) -> Optional[FoundItemReport]:
        """Return the currently displayed urgent alert without rotating."""
        return self.current_pointer.report if self.current_pointer is not None else None

    def verify_circular_invariant(self) -> bool:
        """Verify that the ring has no broken pointers or NULL terminators."""
        if self.size == 0:
            return self.head is None and self.tail is None and self.current_pointer is None
        return (
            self.head is not None
            and self.tail is not None
            and self.tail.next is self.head
            and self.current_pointer is not None
        )

    def add_alert(self, report: FoundItemReport) -> OperationResult:
        """Insert a high-priority alert into the circular ring in O(1) time."""
        with Stopwatch() as timer:
            new_node = CircularNode(report=report)
            if self.head is None:
                # First node points back to itself to establish the circular ring.
                new_node.next = new_node
                self.head = new_node
                self.tail = new_node
                self.current_pointer = new_node
                pointer_ops = 4
                trace_msg = (
                    f"Initialized ring with Report #{report.report_id}; node.next -> self (HEAD)."
                )
            else:
                assert self.tail is not None
                new_node.next = self.head
                self.tail.next = new_node
                self.tail = new_node
                pointer_ops = 3
                trace_msg = (
                    f"Inserted Report #{report.report_id} at tail; tail.next -> HEAD "
                    f"(#{self.head.report.report_id})."
                )
            self.size += 1

        telemetry = OperationTelemetry(
            operation_name="Circular LL Add Urgent Alert",
            clo_tag="CLO4",
            dsa_module="core_dsa/circular_linked_list.py",
            data_structure="Circular Linked List (PriorityAlertTicker)",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[trace_msg],
        )
        return OperationResult(value=report, telemetry=telemetry)

    def next_alert(self) -> OperationResult:
        """Advance `current_pointer` one step around the endless circular ring in O(1)."""
        wrapped = False
        pointer_ops = 0

        with Stopwatch() as timer:
            if self.current_pointer is not None:
                was_tail = self.current_pointer is self.tail
                assert self.current_pointer.next is not None
                self.current_pointer = self.current_pointer.next
                pointer_ops = 1
                wrapped = was_tail

        active = self.get_current_alert()
        if active is None:
            trace_msg = "Ticker is empty (0 active urgent alerts)."
        elif wrapped:
            trace_msg = (
                f"Wrapped seamlessly TAIL.next -> HEAD (#{active.report_id} | {active.title})."
            )
        else:
            trace_msg = f"Rotated to next alert (#{active.report_id} | {active.title})."

        telemetry = OperationTelemetry(
            operation_name="Circular LL Rotate Next Alert",
            clo_tag="CLO4",
            dsa_module="core_dsa/circular_linked_list.py",
            data_structure="Circular Linked List (PriorityAlertTicker)",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[trace_msg],
        )
        return OperationResult(value=active, telemetry=telemetry)

    def remove_alert(self, report_id: int) -> OperationResult:
        """Remove a recovered alert while strictly preserving `tail.next is head`."""
        comparisons = 0
        pointer_ops = 0
        removed: Optional[FoundItemReport] = None
        trace: list[str] = []

        with Stopwatch() as timer:
            # Edge Case 1: Empty ticker.
            if self.head is None or self.tail is None:
                trace.append(f"Ring empty; Report #{report_id} not found.")
            else:
                prev: CircularNode = self.tail
                curr: CircularNode = self.head

                # Bounded loop of at most `self.size` iterations prevents infinite traversal.
                for _ in range(self.size):
                    comparisons += 1
                    if curr.report.report_id == report_id:
                        removed = curr.report

                        # Edge Case 2: Removing the sole remaining node in the ring.
                        if self.size == 1:
                            curr.next = None
                            self.head = None
                            self.tail = None
                            self.current_pointer = None
                            self.size = 0
                            pointer_ops = 4
                            trace.append(
                                f"Removed sole node #{report_id}; ring is now empty."
                            )
                            break

                        # Edge Case 3: Removing the `head` node (size > 1).
                        if curr is self.head:
                            assert curr.next is not None
                            self.head = curr.next
                            self.tail.next = self.head
                            pointer_ops = 2
                            if self.current_pointer is curr:
                                self.current_pointer = self.head
                                pointer_ops += 1
                            trace.append(
                                f"Removed HEAD #{report_id}; updated tail.next -> new HEAD "
                                f"(#{self.head.report.report_id})."
                            )

                        # Edge Case 4: Removing the `tail` node (size > 1).
                        elif curr is self.tail:
                            prev.next = self.head
                            self.tail = prev
                            pointer_ops = 2
                            if self.current_pointer is curr:
                                self.current_pointer = self.head
                                pointer_ops += 1
                            trace.append(
                                f"Removed TAIL #{report_id}; set new TAIL "
                                f"(#{self.tail.report.report_id}).next -> HEAD."
                            )

                        # Standard Case 5: Removing an interior node.
                        else:
                            prev.next = curr.next
                            pointer_ops = 1
                            if self.current_pointer is curr:
                                self.current_pointer = curr.next
                                pointer_ops += 1
                            trace.append(
                                f"Removed interior alert #{report_id} via prev.next = curr.next."
                            )

                        curr.next = None
                        self.size -= 1
                        break

                    prev = curr
                    assert curr.next is not None
                    curr = curr.next

                if removed is None:
                    trace.append(
                        f"Report #{report_id} not in urgent ring after {comparisons} comparison(s)."
                    )

        telemetry = OperationTelemetry(
            operation_name="Circular LL Remove Alert",
            clo_tag="CLO4",
            dsa_module="core_dsa/circular_linked_list.py",
            data_structure="Circular Linked List (PriorityAlertTicker)",
            time_complexity="O(n) search + O(1) unlink",
            space_complexity="O(1)",
            comparisons=comparisons,
            mutations=pointer_ops,
            mutation_label="pointer relinks",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=trace,
        )
        return OperationResult(value=removed, telemetry=telemetry)

    def export_ring_nodes(self) -> list[dict[str, object]]:
        """Export ring nodes in bounded order `[head .. tail]` for SVG rendering."""
        nodes: list[dict[str, object]] = []
        if self.head is None:
            return nodes

        curr: Optional[CircularNode] = self.head
        for _ in range(self.size):
            assert curr is not None
            nodes.append(
                {
                    "report_id": curr.report.report_id,
                    "title": curr.report.title,
                    "category": curr.report.category,
                    "venue_name": curr.report.venue_name,
                    "is_head": curr is self.head,
                    "is_tail": curr is self.tail,
                    "is_current": curr is self.current_pointer,
                }
            )
            curr = curr.next
        return nodes
