"""Phase 1 unit tests: FixedCapacityArray & Singly/Doubly/Circular Linked Lists."""

from __future__ import annotations

import pytest

from core_dsa.circular_linked_list import PriorityAlertTicker
from core_dsa.doubly_linked_list import ClaimVerificationTimeline
from core_dsa.fixed_array import CapacityOverflowError, FixedCapacityArray
from core_dsa.models import FoundItemReport, VerificationStage
from core_dsa.singly_linked_list import UnclaimedInventoryList


def _make_report(
    report_id: int,
    title: str = "Item",
    category: str = "Wallet / Purse",
    venue_id: str = "V01",
    priority_score: int = 80,
    is_high_priority: bool = True,
) -> FoundItemReport:
    return FoundItemReport(
        report_id=report_id,
        title=f"{title} #{report_id}",
        category=category,
        venue_id=venue_id,
        venue_name="Campus Gate",
        date_found="2026-12-06 10:00",
        priority_score=priority_score,
        is_high_priority=is_high_priority,
    )


# ---------------------------------------------------------------------------
# CLO1 & CLO2: FixedCapacityArray tests
# ---------------------------------------------------------------------------
def test_fixed_array_overflow_and_memory_stats() -> None:
    arr = FixedCapacityArray(capacity=3)
    assert arr.is_empty()
    assert arr.memory_stats()["wasted_slots"] == 3

    arr.append(_make_report(101))
    arr.append(_make_report(102))
    assert arr.memory_stats()["wasted_slots"] == 1
    assert arr.memory_stats()["utilization_pct"] == pytest.approx(66.67, rel=1e-2)

    arr.append(_make_report(103))
    assert arr.is_full()

    with pytest.raises(CapacityOverflowError):
        arr.append(_make_report(104))


def test_fixed_array_manual_shifts_on_insert_and_delete() -> None:
    arr = FixedCapacityArray(capacity=5)
    arr.append(_make_report(10))
    arr.append(_make_report(20))
    arr.append(_make_report(30))

    # Insert at head should shift all 3 existing items right.
    res_insert = arr.insert_at(0, _make_report(5))
    assert res_insert.telemetry.mutations == 3
    assert [r.report_id for r in arr.to_list()] == [5, 10, 20, 30]

    # Delete index 1 (ID 10) should shift 2 elements (20, 30) left.
    res_delete = arr.delete_at(1)
    assert res_delete.value.report_id == 10
    assert res_delete.telemetry.mutations == 2
    assert [r.report_id for r in arr.to_list()] == [5, 20, 30]

    # Delete by ID not found.
    res_miss = arr.delete_by_id(999)
    assert res_miss.value is None
    assert res_miss.telemetry.mutations == 0


def test_fixed_array_insert_sorted_by_id() -> None:
    arr = FixedCapacityArray(capacity=5)
    for rid in (300, 100, 200, 150):
        arr.insert_sorted_by_id(_make_report(rid))
    assert [r.report_id for r in arr.to_list()] == [100, 150, 200, 300]


# ---------------------------------------------------------------------------
# CLO4 Variant 1: Singly Linked List (UnclaimedInventoryList)
# ---------------------------------------------------------------------------
def test_singly_linked_list_operations_and_edge_cases() -> None:
    inv = UnclaimedInventoryList()
    assert inv.is_empty()
    assert inv.remove_by_id(1001).value is None

    res1 = inv.insert_head(_make_report(1001, category="Electronics", venue_id="V01"))
    assert res1.telemetry.time_complexity == "O(1)"
    inv.insert_head(_make_report(1002, category="Wallet / Purse", venue_id="V02"))
    inv.insert_head(_make_report(1003, category="Passport / ID", venue_id="V01"))

    assert [r.report_id for r in inv.to_list()] == [1003, 1002, 1001]

    # Filter by venue V01
    filtered = inv.filter_items(venue_id="V01")
    assert [r.report_id for r in filtered.value] == [1003, 1001]

    # Remove middle (1002)
    rem_mid = inv.remove_by_id(1002)
    assert rem_mid.value.report_id == 1002
    assert rem_mid.telemetry.mutations == 1
    assert [r.report_id for r in inv.to_list()] == [1003, 1001]

    # Remove head (1003)
    rem_head = inv.remove_by_id(1003)
    assert rem_head.value.report_id == 1003
    assert [r.report_id for r in inv.to_list()] == [1001]

    # Remove tail / sole remaining node (1001)
    rem_tail = inv.remove_by_id(1001)
    assert rem_tail.value.report_id == 1001
    assert inv.is_empty()


# ---------------------------------------------------------------------------
# CLO4 Variant 2: Doubly Linked List (ClaimVerificationTimeline)
# ---------------------------------------------------------------------------
def test_doubly_linked_list_bidirectional_navigation_and_revert() -> None:
    tl = ClaimVerificationTimeline("CLM-01", 1050, "MacBook Pro")
    assert tl.is_empty()
    assert tl.step_forward().value is None
    assert tl.step_backward().value is None

    stages = [
        VerificationStage("Reported Lost", "2026-12-06 09:00", "Desk A"),
        VerificationStage("Potential Match Flagged", "2026-12-06 10:00", "Desk A"),
        VerificationStage("Security Desk Holding", "2026-12-06 11:00", "Desk B"),
        VerificationStage("Owner ID Verified", "2026-12-06 12:00", "Desk B"),
    ]
    for st in stages:
        tl.append_stage(st)

    assert len(tl) == 4
    assert tl.get_current_stage().stage_name == "Owner ID Verified"

    # Step forward at tail stays at tail.
    tl.step_forward()
    assert tl.get_current_stage().stage_name == "Owner ID Verified"

    # Step backward twice for dispute audit.
    tl.step_backward()
    assert tl.get_current_stage().stage_name == "Security Desk Holding"
    tl.step_backward()
    assert tl.get_current_stage().stage_name == "Potential Match Flagged"

    # Revert stages after cursor.
    rev = tl.revert_after_cursor("Serial number mismatch during audit")
    assert rev.value == 2
    assert len(tl) == 2
    assert tl.tail is tl.current_cursor
    assert tl.tail.next is None


# ---------------------------------------------------------------------------
# CLO4 Variant 3: Circular Linked List (PriorityAlertTicker)
# ---------------------------------------------------------------------------
def test_circular_linked_list_rotation_and_all_removal_edge_cases() -> None:
    ticker = PriorityAlertTicker()
    assert ticker.verify_circular_invariant()
    assert ticker.next_alert().value is None
    assert ticker.remove_alert(999).value is None

    # Add 1 node & test sole-node removal.
    ticker.add_alert(_make_report(2001, title="Passport"))
    assert ticker.verify_circular_invariant()
    assert ticker.head.next is ticker.head
    assert ticker.next_alert().value.report_id == 2001

    removed_sole = ticker.remove_alert(2001)
    assert removed_sole.value.report_id == 2001
    assert ticker.is_empty()
    assert ticker.verify_circular_invariant()

    # Add 3 nodes: 3001 (HEAD), 3002 (MID), 3003 (TAIL).
    for rid in (3001, 3002, 3003):
        ticker.add_alert(_make_report(rid, title="Urgent"))
    assert ticker.verify_circular_invariant()
    assert ticker.get_current_alert().report_id == 3001

    # Rotate full cycle and verify seamless wrap-around tail -> head.
    assert ticker.next_alert().value.report_id == 3002
    assert ticker.next_alert().value.report_id == 3003
    assert ticker.next_alert().value.report_id == 3001  # wrapped!

    # Remove HEAD (3001) while current_pointer is on HEAD.
    assert ticker.remove_alert(3001).value.report_id == 3001
    assert len(ticker) == 2
    assert ticker.head.report.report_id == 3002
    assert ticker.tail.next is ticker.head
    assert ticker.verify_circular_invariant()

    # Remove TAIL (3003).
    assert ticker.remove_alert(3003).value.report_id == 3003
    assert len(ticker) == 1
    assert ticker.head is ticker.tail
    assert ticker.tail.next is ticker.head
    assert ticker.verify_circular_invariant()

    # Remove remaining node (3002).
    assert ticker.remove_alert(3002).value.report_id == 3002
    assert ticker.is_empty()
    assert ticker.verify_circular_invariant()
