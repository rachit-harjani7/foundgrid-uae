"""[CLO4 — Variant 2] Doubly Linked List for Claim Verification Timeline.

Models a claim's bidirectional audit history:
    Reported Lost <-> Potential Match Flagged <-> Security Desk Holding
    <-> Owner ID Verified <-> Claimed & Closed

Officers can append new verification stages in O(1) via `tail`, step forward
(`next`) to advance review, step backward (`prev`) to audit a disputed claim,
or revert invalidated stages after the current cursor in O(1) pointer truncation.
"""

from __future__ import annotations

from typing import Optional

from core_dsa.models import VerificationStage
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


class DoublyNode:
    """Bidirectional node holding a VerificationStage with `prev` and `next` links."""

    def __init__(
        self,
        stage: VerificationStage,
        prev_node: Optional[DoublyNode] = None,
        next_node: Optional[DoublyNode] = None,
    ) -> None:
        self.stage: VerificationStage = stage
        self.prev: Optional[DoublyNode] = prev_node
        self.next: Optional[DoublyNode] = next_node


class ClaimVerificationTimeline:
    """Doubly Linked List tracking bidirectional claim verification stages."""

    def __init__(self, claim_id: str, report_id: int, item_title: str) -> None:
        self.claim_id: str = claim_id
        self.report_id: int = report_id
        self.item_title: str = item_title
        self.head: Optional[DoublyNode] = None
        self.tail: Optional[DoublyNode] = None
        self.current_cursor: Optional[DoublyNode] = None
        self.size: int = 0

    def __len__(self) -> int:
        return self.size

    def is_empty(self) -> bool:
        return self.head is None

    def get_current_stage(self) -> Optional[VerificationStage]:
        return self.current_cursor.stage if self.current_cursor is not None else None

    def append_stage(self, stage: VerificationStage) -> OperationResult:
        """Append a new verification stage to the tail in O(1) and move cursor to it."""
        with Stopwatch() as timer:
            new_node = DoublyNode(stage=stage)
            if self.head is None:
                self.head = new_node
                self.tail = new_node
                self.current_cursor = new_node
                pointer_ops = 3  # head, tail, current_cursor
            else:
                assert self.tail is not None
                new_node.prev = self.tail
                self.tail.next = new_node
                self.tail = new_node
                self.current_cursor = new_node
                pointer_ops = 4  # new.prev, old_tail.next, tail, current_cursor
            self.size += 1

        telemetry = OperationTelemetry(
            operation_name="Doubly LL Append Stage",
            clo_tag="CLO4",
            dsa_module="core_dsa/doubly_linked_list.py",
            data_structure="Doubly Linked List (ClaimVerificationTimeline)",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[f"Appended stage '{stage.stage_name}' at tail (total stages={self.size})."],
        )
        return OperationResult(value=stage, telemetry=telemetry)

    def step_forward(self) -> OperationResult:
        """Advance `current_cursor` one node forward via `next` pointer in O(1)."""
        moved = False
        pointer_ops = 0
        with Stopwatch() as timer:
            if self.current_cursor is not None and self.current_cursor.next is not None:
                self.current_cursor = self.current_cursor.next
                moved = True
                pointer_ops = 1

        active_name = (
            self.current_cursor.stage.stage_name if self.current_cursor is not None else "None"
        )
        telemetry = OperationTelemetry(
            operation_name="Doubly LL Step Forward (next)",
            clo_tag="CLO4",
            dsa_module="core_dsa/doubly_linked_list.py",
            data_structure="Doubly Linked List (ClaimVerificationTimeline)",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=1,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Advanced cursor via `next` -> '{active_name}'"
                if moved
                else f"Already at tail stage '{active_name}' (`next` is NULL)."
            ],
        )
        return OperationResult(value=self.get_current_stage(), telemetry=telemetry)

    def step_backward(self) -> OperationResult:
        """Move `current_cursor` one node backward via `prev` pointer in O(1)."""
        moved = False
        pointer_ops = 0
        with Stopwatch() as timer:
            if self.current_cursor is not None and self.current_cursor.prev is not None:
                self.current_cursor = self.current_cursor.prev
                moved = True
                pointer_ops = 1

        active_name = (
            self.current_cursor.stage.stage_name if self.current_cursor is not None else "None"
        )
        telemetry = OperationTelemetry(
            operation_name="Doubly LL Step Backward (prev)",
            clo_tag="CLO4",
            dsa_module="core_dsa/doubly_linked_list.py",
            data_structure="Doubly Linked List (ClaimVerificationTimeline)",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=1,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Audited backward via `prev` -> '{active_name}'"
                if moved
                else f"Already at head stage '{active_name}' (`prev` is NULL)."
            ],
        )
        return OperationResult(value=self.get_current_stage(), telemetry=telemetry)

    def revert_after_cursor(self, audit_note: str = "") -> OperationResult:
        """Roll back any downstream stages after `current_cursor` during a dispute."""
        removed_count = 0
        pointer_ops = 0
        with Stopwatch() as timer:
            if self.current_cursor is not None and self.current_cursor.next is not None:
                # Count nodes being dropped for accurate logical size tracking.
                dropped = self.current_cursor.next
                while dropped is not None:
                    removed_count += 1
                    nxt = dropped.next
                    dropped.prev = None
                    dropped.next = None
                    dropped = nxt

                self.current_cursor.next = None
                self.tail = self.current_cursor
                self.size -= removed_count
                pointer_ops = 2  # current_cursor.next = None, tail = current_cursor

                if audit_note:
                    existing = self.current_cursor.stage.notes
                    sep = " | " if existing else ""
                    self.current_cursor.stage.notes = f"{existing}{sep}[REVERTED] {audit_note}"

        active_name = (
            self.current_cursor.stage.stage_name if self.current_cursor is not None else "None"
        )
        telemetry = OperationTelemetry(
            operation_name="Doubly LL Dispute Revert",
            clo_tag="CLO4",
            dsa_module="core_dsa/doubly_linked_list.py",
            data_structure="Doubly Linked List (ClaimVerificationTimeline)",
            time_complexity="O(1) pointer truncate",
            space_complexity="O(1)",
            comparisons=0,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Reverted {removed_count} downstream stage(s); active tail is now '{active_name}'."
            ],
        )
        return OperationResult(value=removed_count, telemetry=telemetry)

    def export_timeline_nodes(self) -> list[dict[str, object]]:
        """Export full bidirectional timeline metadata for SVG rendering."""
        nodes: list[dict[str, object]] = []
        curr = self.head
        idx = 0
        while curr is not None:
            nodes.append(
                {
                    "index": idx,
                    "stage_name": curr.stage.stage_name,
                    "timestamp": curr.stage.timestamp,
                    "officer_name": curr.stage.officer_name,
                    "notes": curr.stage.notes,
                    "is_active": curr is self.current_cursor,
                    "has_prev": curr.prev is not None,
                    "has_next": curr.next is not None,
                }
            )
            curr = curr.next
            idx += 1
        return nodes
