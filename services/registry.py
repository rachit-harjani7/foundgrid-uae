"""Central stateful registry coordinating all FoundGrid core DSA structures.

Strictly pure Python (ZERO Streamlit imports) so every cross-structure workflow
can be verified deterministically via `pytest` as well as persisted inside
`st.session_state["registry"]` in the Streamlit UI.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from core_dsa.bst import ReportIDBST
from core_dsa.circular_linked_list import PriorityAlertTicker
from core_dsa.doubly_linked_list import ClaimVerificationTimeline
from core_dsa.fixed_array import CapacityOverflowError, FixedCapacityArray
from core_dsa.models import (
    HIGH_PRIORITY_CATEGORIES,
    FoundItemReport,
    VerificationStage,
)
from core_dsa.searching import binary_search_by_id, linear_search_by_id
from core_dsa.singly_linked_list import UnclaimedInventoryList
from core_dsa.sorting import (
    bubble_sort_reports,
    insertion_sort_reports,
    prepare_dataset_order,
)
from core_dsa.telemetry import OperationResult, OperationTelemetry
from core_dsa.venue_graph import CityVenueGraph
from services.seed_data import (
    build_seed_claim_timelines,
    build_seed_reports,
    build_seed_venue_graph,
)


class FoundGridRegistry:
    """Facade synchronizing Singly LL, Doubly LL, Circular LL, BST, Graph, and Fixed Array."""

    def __init__(self, demo_array_capacity: int = 32) -> None:
        self.venue_graph: CityVenueGraph = CityVenueGraph()
        self.unclaimed_list: UnclaimedInventoryList = UnclaimedInventoryList()
        self.priority_ticker: PriorityAlertTicker = PriorityAlertTicker()
        self.report_bst: ReportIDBST = ReportIDBST()
        self.claim_timelines: dict[str, ClaimVerificationTimeline] = {}
        self.claimed_history: list[FoundItemReport] = []
        self.fixed_array_demo: FixedCapacityArray = FixedCapacityArray(
            capacity=demo_array_capacity
        )
        self.last_telemetry: dict[str, OperationTelemetry] = {}
        self._next_claim_seq: int = 205

    @classmethod
    def from_seed_data(cls) -> FoundGridRegistry:
        """Build a fresh registry preloaded with the 11-venue, 28-item city dataset."""
        registry = cls(demo_array_capacity=32)
        registry.reset_to_seed_data()
        return registry

    def reset_to_seed_data(self) -> None:
        """Reset all structures cleanly back to the deterministic demo seed state."""
        self.venue_graph = build_seed_venue_graph()
        self.unclaimed_list = UnclaimedInventoryList()
        self.priority_ticker = PriorityAlertTicker()
        self.report_bst = ReportIDBST()
        self.claim_timelines = build_seed_claim_timelines()
        self.claimed_history = []
        self.fixed_array_demo = FixedCapacityArray(capacity=32)
        self.last_telemetry = {}
        self._next_claim_seq = 205

        seed_reports = build_seed_reports(self.venue_graph)
        for report in seed_reports:
            self.unclaimed_list.insert_head(report)
            self.report_bst.insert(report)
            if report.is_high_priority:
                self.priority_ticker.add_alert(report)
            if not self.fixed_array_demo.is_full():
                self.fixed_array_demo.append(report)

    def record_telemetry(self, page_key: str, telemetry: OperationTelemetry) -> None:
        """Store the latest executed operation telemetry for a given dashboard page."""
        self.last_telemetry[page_key] = telemetry

    def get_telemetry(self, page_key: str) -> Optional[OperationTelemetry]:
        return self.last_telemetry.get(page_key)

    def next_available_report_id(self) -> int:
        """Suggest the next unused 4-digit Report ID."""
        inorder = self.report_bst.inorder_traversal().value
        if not inorder:
            return 1001
        return inorder[-1].report_id + 1

    def compute_default_priority(self, category: str) -> int:
        """Map item category to an intuitive urgency / match priority score (1..100)."""
        defaults = {
            "Passport / ID": 95,
            "Medical": 97,
            "Wallet / Purse": 88,
            "Electronics": 70,
            "Keys & Access Cards": 55,
            "Bags & Apparel": 38,
            "Academic / Books": 35,
        }
        return defaults.get(category, 50)

    def submit_found_item(
        self,
        report_id: int,
        title: str,
        category: str,
        venue_id: str,
        finder_officer: str = "Desk Officer",
        storage_locker: str = "L-10",
        description: str = "",
        priority_score: Optional[int] = None,
        date_found: Optional[str] = None,
    ) -> dict[str, object]:
        """Atomically insert a newly found item into Singly LL, BST, and Circular Ticker."""
        if self.report_bst.search(report_id).value is not None:
            raise ValueError(f"Report ID #{report_id} already exists in the BST index.")

        venue = self.venue_graph.get_venue(venue_id)
        if venue is None:
            raise ValueError(f"Unknown venue ID: {venue_id}")

        is_urgent = category in HIGH_PRIORITY_CATEGORIES
        score = priority_score if priority_score is not None else self.compute_default_priority(category)
        timestamp = date_found or datetime.now().strftime("%Y-%m-%d %H:%M")

        report = FoundItemReport(
            report_id=report_id,
            title=title.strip(),
            category=category,
            venue_id=venue.venue_id,
            venue_name=venue.name,
            date_found=timestamp,
            priority_score=score,
            is_high_priority=is_urgent,
            status="Unclaimed",
            finder_officer=finder_officer.strip() or "Desk Officer",
            storage_locker=storage_locker.strip() or "L-10",
            description=description.strip(),
        )

        # 1. Insert at head of Singly Linked List inventory in O(1).
        sll_res = self.unclaimed_list.insert_head(report)
        # 2. Index in live Binary Search Tree in O(log n) avg.
        bst_res = self.report_bst.insert(report)
        # 3. If high priority, broadcast to Circular Linked List urgent ticker in O(1).
        cll_res: Optional[OperationResult] = None
        if report.is_high_priority:
            cll_res = self.priority_ticker.add_alert(report)

        # Mirror into FixedCapacityArray demo buffer (capture overflow gracefully).
        fixed_overflow = False
        try:
            self.fixed_array_demo.append(report)
        except CapacityOverflowError:
            fixed_overflow = True

        self.record_telemetry("command_center", cll_res.telemetry if cll_res else sll_res.telemetry)
        self.record_telemetry("inventory", sll_res.telemetry)
        self.record_telemetry("lookup_bst", bst_res.telemetry)

        return {
            "report": report,
            "sll_telemetry": sll_res.telemetry,
            "bst_telemetry": bst_res.telemetry,
            "cll_telemetry": cll_res.telemetry if cll_res else None,
            "fixed_array_overflowed": fixed_overflow,
        }

    def claim_and_close_item(
        self,
        report_id: int,
        officer_name: str = "Desk Officer",
        notes: str = "Verified owner ID and handed over item.",
    ) -> dict[str, object]:
        """Remove a claimed item across Singly LL, BST, and Circular Ticker (if urgent)."""
        sll_res = self.unclaimed_list.remove_by_id(report_id)
        bst_res = self.report_bst.delete(report_id)
        cll_res = self.priority_ticker.remove_alert(report_id)
        self.fixed_array_demo.delete_by_id(report_id)

        removed_report: Optional[FoundItemReport] = sll_res.value or bst_res.value
        if removed_report is not None:
            removed_report.status = "Claimed & Closed"
            self.claimed_history.append(removed_report)
            # Append final stage to any linked claim timeline.
            for timeline in self.claim_timelines.values():
                if timeline.report_id == report_id:
                    timeline.append_stage(
                        VerificationStage(
                            stage_name="Claimed & Closed",
                            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
                            officer_name=officer_name,
                            notes=notes,
                        )
                    )

        self.record_telemetry("inventory", sll_res.telemetry)
        self.record_telemetry("lookup_bst", bst_res.telemetry)
        if cll_res.value is not None:
            self.record_telemetry("command_center", cll_res.telemetry)

        return {
            "removed_report": removed_report,
            "sll_telemetry": sll_res.telemetry,
            "bst_telemetry": bst_res.telemetry,
            "cll_telemetry": cll_res.telemetry,
        }

    def open_claim_timeline(
        self,
        report_id: int,
        officer_name: str = "Desk Officer",
        initial_note: str = "Commuter opened ownership verification claim.",
    ) -> ClaimVerificationTimeline:
        """Create a new Doubly Linked List claim timeline for an existing unclaimed item."""
        report = self.report_bst.search(report_id).value
        if report is None:
            raise ValueError(f"Report #{report_id} does not exist in active inventory.")

        claim_id = f"CLM-{self._next_claim_seq}"
        self._next_claim_seq += 1
        timeline = ClaimVerificationTimeline(
            claim_id=claim_id,
            report_id=report.report_id,
            item_title=report.title,
        )
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        timeline.append_stage(
            VerificationStage("Reported Lost", now_str, officer_name, initial_note)
        )
        res = timeline.append_stage(
            VerificationStage(
                "Potential Match Flagged",
                now_str,
                officer_name,
                f"Linked to Report #{report.report_id} held at {report.venue_name} ({report.storage_locker}).",
            )
        )
        self.claim_timelines[claim_id] = timeline
        self.record_telemetry("claim_timeline", res.telemetry)
        return timeline

    def rotate_priority_alert(self) -> OperationResult:
        """Advance Circular Linked List ticker to the next urgent alert."""
        res = self.priority_ticker.next_alert()
        self.record_telemetry("command_center", res.telemetry)
        return res

    def compare_id_searches(self, target_id: int) -> dict[str, OperationResult]:
        """Run Linear Search, Binary Search, and BST Search side-by-side on `target_id`."""
        unsorted_snapshot = self.unclaimed_list.to_list()
        # Produce sorted array snapshot via BST inorder traversal (zero `.sort()`!).
        sorted_snapshot = self.report_bst.inorder_traversal().value

        lin_res = linear_search_by_id(unsorted_snapshot, target_id)
        bin_res = binary_search_by_id(sorted_snapshot, target_id)
        bst_res = self.report_bst.search(target_id)

        self.record_telemetry("lookup_bst", bst_res.telemetry)
        return {
            "linear": lin_res,
            "binary": bin_res,
            "bst": bst_res,
            "sorted_count": len(sorted_snapshot),
        }

    def compare_bst_vs_sorted_array_arrival(self, probe_id: int) -> dict[str, object]:
        """Contrast inserting a new live arrival into BST vs. a sorted FixedCapacityArray.

        Uses isolated copies so repeated comparisons do not mutate the live registry.
        """
        sorted_reports = self.report_bst.inorder_traversal().value
        probe_report = FoundItemReport(
            report_id=probe_id,
            title=f"Simulated Live Arrival #{probe_id}",
            category="Electronics",
            venue_id="V05",
            venue_name="Central Metro Interchange",
            date_found="2026-12-06 16:00",
            priority_score=70,
            is_high_priority=False,
        )

        # Build isolated sorted FixedCapacityArray copy.
        sorted_arr = FixedCapacityArray(capacity=len(sorted_reports) + 5)
        for rep in sorted_reports:
            sorted_arr.append(rep)
        arr_insert_res = sorted_arr.insert_sorted_by_id(probe_report)

        # Build isolated BST copy preserving exact current shape via level-order snapshot.
        bst_copy = ReportIDBST()
        if self.report_bst.root is not None:
            from core_dsa.custom_queue import CustomQueue

            q = CustomQueue()
            q.enqueue(self.report_bst.root)
            while not q.is_empty():
                node = q.dequeue()
                bst_copy.insert(node.report)
                if node.left is not None:
                    q.enqueue(node.left)
                if node.right is not None:
                    q.enqueue(node.right)
        bst_insert_res = bst_copy.insert(probe_report)

        return {
            "probe_id": probe_id,
            "sorted_array": arr_insert_res,
            "bst": bst_insert_res,
            "current_n": len(sorted_reports),
        }

    def run_sort_comparison(
        self,
        sort_by: str = "priority_score",
        preset_order: str = "nearly_sorted",
        descending: bool = True,
        items_override: Optional[list[FoundItemReport]] = None,
    ) -> dict[str, object]:
        """Run Bubble Sort and Insertion Sort side-by-side on the chosen order preset."""
        base_items = (
            list(items_override)
            if items_override is not None
            else self.unclaimed_list.to_list()
        )
        prepared = prepare_dataset_order(
            base_items,
            preset=preset_order,
            sort_by=sort_by,
            descending=descending,
        )
        bubble_res = bubble_sort_reports(prepared, sort_by=sort_by, descending=descending)
        insertion_res = insertion_sort_reports(prepared, sort_by=sort_by, descending=descending)

        self.record_telemetry("inventory", insertion_res.telemetry)
        return {
            "prepared_input": prepared,
            "bubble": bubble_res,
            "insertion": insertion_res,
        }

    def run_commute_bfs(
        self,
        start_venue_id: str,
        category_filter: Optional[str] = None,
        keyword_filter: Optional[str] = None,
        max_hops: Optional[int] = None,
    ) -> OperationResult:
        """Run outward Hop-Ring BFS across the CityVenueGraph on active unclaimed items."""
        unclaimed = self.unclaimed_list.to_list()
        res = self.venue_graph.bfs_commute_search(
            start_venue_id=start_venue_id,
            unclaimed_items=unclaimed,
            category_filter=category_filter,
            keyword_filter=keyword_filter,
            max_hops=max_hops,
        )
        self.record_telemetry("commute_search", res.telemetry)
        return res

    def venue_item_counts(self) -> dict[str, int]:
        """Count active unclaimed items currently held at each venue."""
        counts: dict[str, int] = {}
        for item in self.unclaimed_list.to_list():
            counts[item.venue_id] = counts.get(item.venue_id, 0) + 1
        return counts

    def dashboard_kpis(self) -> dict[str, int]:
        """Return live KPI counts for the Command Center & sidebar."""
        return {
            "active_unclaimed": len(self.unclaimed_list),
            "urgent_alerts": len(self.priority_ticker),
            "connected_venues": len(self.venue_graph.get_all_venues()),
            "active_claims": len(self.claim_timelines),
            "claimed_closed": len(self.claimed_history),
            "bst_height": self.report_bst.tree_height(),
        }
