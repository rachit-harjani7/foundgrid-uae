"""[CLO4 — Variant 1] Singly Linked List for active unclaimed inventory.

Stores all active unclaimed found items across venues with:
- O(1) head insertion when a new item is logged at any security desk
- O(n) filtered traversal by venue, category, or keyword
- O(1) pointer relinking upon removal once the target node is located
"""

from __future__ import annotations

from typing import Optional

from core_dsa.models import FoundItemReport
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


class SinglyNode:
    """Single node storing a FoundItemReport and a forward `next` pointer."""

    def __init__(
        self,
        report: FoundItemReport,
        next_node: Optional[SinglyNode] = None,
    ) -> None:
        self.report: FoundItemReport = report
        self.next: Optional[SinglyNode] = next_node


class UnclaimedInventoryList:
    """Singly Linked List managing FoundGrid's active unclaimed found items."""

    def __init__(self) -> None:
        self.head: Optional[SinglyNode] = None
        self.size: int = 0

    def __len__(self) -> int:
        return self.size

    def is_empty(self) -> bool:
        return self.head is None

    def insert_head(self, report: FoundItemReport) -> OperationResult:
        """Insert a newly reported item at the head of the list in strict O(1) time."""
        with Stopwatch() as timer:
            new_node = SinglyNode(report=report, next_node=self.head)
            self.head = new_node
            self.size += 1
            pointer_ops = 2  # 1: new_node.next = head, 2: head = new_node

        telemetry = OperationTelemetry(
            operation_name="Singly LL Insert Head",
            clo_tag="CLO4",
            dsa_module="core_dsa/singly_linked_list.py",
            data_structure="Singly Linked List (UnclaimedInventoryList)",
            time_complexity="O(1)",
            space_complexity="O(1)",
            comparisons=0,
            mutations=pointer_ops,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[f"HEAD -> [#{report.report_id} | {report.title}] (size={self.size})"],
        )
        return OperationResult(value=report, telemetry=telemetry)

    def remove_by_id(self, report_id: int) -> OperationResult:
        """Remove a claimed item by `report_id` via O(n) search + O(1) pointer relink."""
        comparisons = 0
        pointer_ops = 0
        removed: Optional[FoundItemReport] = None
        trace: list[str] = []

        with Stopwatch() as timer:
            prev: Optional[SinglyNode] = None
            curr: Optional[SinglyNode] = self.head

            while curr is not None:
                comparisons += 1
                if curr.report.report_id == report_id:
                    removed = curr.report
                    if prev is None:
                        # Removing the head node.
                        self.head = curr.next
                        pointer_ops = 1
                        trace.append(
                            f"Removed HEAD node #{report_id}; updated HEAD pointer directly."
                        )
                    else:
                        # Bypassing a middle or tail node in O(1) pointer relink.
                        prev.next = curr.next
                        pointer_ops = 1
                        trace.append(
                            f"Bypassed node #{report_id} via prev.next = curr.next (1 pointer relink)."
                        )
                    curr.next = None
                    self.size -= 1
                    break

                prev = curr
                curr = curr.next

            if removed is None:
                trace.append(
                    f"Report #{report_id} not found after traversing {comparisons} node(s)."
                )

        telemetry = OperationTelemetry(
            operation_name="Singly LL Remove by ID",
            clo_tag="CLO4",
            dsa_module="core_dsa/singly_linked_list.py",
            data_structure="Singly Linked List (UnclaimedInventoryList)",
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

    def find_by_id(self, report_id: int) -> OperationResult:
        """Traverse from `head` to locate a report by `report_id` in O(n) time."""
        comparisons = 0
        found: Optional[FoundItemReport] = None

        with Stopwatch() as timer:
            curr = self.head
            while curr is not None:
                comparisons += 1
                if curr.report.report_id == report_id:
                    found = curr.report
                    break
                curr = curr.next

        telemetry = OperationTelemetry(
            operation_name="Singly LL Traversal Lookup",
            clo_tag="CLO4",
            dsa_module="core_dsa/singly_linked_list.py",
            data_structure="Singly Linked List (UnclaimedInventoryList)",
            time_complexity="O(n)",
            space_complexity="O(1)",
            comparisons=comparisons,
            mutations=0,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[
                f"Found Report #{report_id} after {comparisons} node visit(s)"
                if found is not None
                else f"Report #{report_id} not present ({comparisons} node visits)"
            ],
        )
        return OperationResult(value=found, telemetry=telemetry)

    def filter_items(
        self,
        venue_id: Optional[str] = None,
        category: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> OperationResult:
        """Traverse the linked list and return reports matching optional filters."""
        comparisons = 0
        matches: list[FoundItemReport] = []
        clean_keyword = keyword.strip().lower() if keyword else ""

        with Stopwatch() as timer:
            curr = self.head
            while curr is not None:
                comparisons += 1
                item = curr.report
                venue_ok = (venue_id is None) or (venue_id == "ALL") or (item.venue_id == venue_id)
                cat_ok = (category is None) or (category == "ALL") or (item.category == category)
                kw_ok = (
                    (not clean_keyword)
                    or (clean_keyword in item.title.lower())
                    or (clean_keyword in item.description.lower())
                    or (clean_keyword in item.category.lower())
                )
                if venue_ok and cat_ok and kw_ok:
                    matches.append(item)
                curr = curr.next

        telemetry = OperationTelemetry(
            operation_name="Singly LL Filtered Traversal",
            clo_tag="CLO4",
            dsa_module="core_dsa/singly_linked_list.py",
            data_structure="Singly Linked List (UnclaimedInventoryList)",
            time_complexity="O(n)",
            space_complexity="O(k)",
            comparisons=comparisons,
            mutations=0,
            mutation_label="pointer ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=[f"Visited {comparisons} node(s); matched {len(matches)} item(s)."],
        )
        return OperationResult(value=matches, telemetry=telemetry)

    def to_list(self) -> list[FoundItemReport]:
        """Export all items in current linked order from `head` to `None`."""
        items: list[FoundItemReport] = []
        curr = self.head
        while curr is not None:
            items.append(curr.report)
            curr = curr.next
        return items

    def export_chain_preview(self, limit: int = 8) -> list[dict[str, object]]:
        """Export leading nodes for the `HEAD -> [...] -> NULL` visual preview."""
        nodes: list[dict[str, object]] = []
        curr = self.head
        count = 0
        while curr is not None and count < limit:
            nodes.append(
                {
                    "report_id": curr.report.report_id,
                    "title": curr.report.title,
                    "category": curr.report.category,
                    "venue_name": curr.report.venue_name,
                    "is_high_priority": curr.report.is_high_priority,
                    "has_next": curr.next is not None,
                }
            )
            curr = curr.next
            count += 1
        return nodes
