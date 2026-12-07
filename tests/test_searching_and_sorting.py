"""Phase 2 unit tests: Linear/Binary Search & Bubble/Insertion Sort (CLO3)."""

from __future__ import annotations

from core_dsa.models import FoundItemReport
from core_dsa.searching import binary_search_by_id, linear_search_by_id
from core_dsa.sorting import (
    bubble_sort_reports,
    insertion_sort_reports,
    prepare_dataset_order,
)


def _sample_reports() -> list[FoundItemReport]:
    specs = [
        (1042, "Leather Wallet", "Wallet / Purse", "2026-12-06 08:15", 85),
        (1015, "Student ID Card", "Passport / ID", "2026-12-06 09:30", 95),
        (1088, "MacBook Air", "Electronics", "2026-12-06 11:05", 70),
        (1004, "House Keys", "Keys & Access Cards", "2026-12-06 07:45", 50),
        (1063, "Insulin Pen", "Medical", "2026-12-06 10:20", 98),
        (1029, "Calculus Textbook", "Academic / Books", "2026-12-06 12:10", 30),
        (1099, "Canvas Backpack", "Bags & Apparel", "2026-12-06 13:00", 40),
        (1050, "UAE Passport", "Passport / ID", "2026-12-06 08:50", 100),
    ]
    return [
        FoundItemReport(
            report_id=rid,
            title=title,
            category=cat,
            venue_id="V01",
            venue_name="Campus Gate",
            date_found=dt,
            priority_score=prio,
            is_high_priority=prio >= 80,
        )
        for rid, title, cat, dt, prio in specs
    ]


def test_linear_and_binary_search_hits_and_misses() -> None:
    reports = _sample_reports()
    sorted_reports = insertion_sort_reports(reports, sort_by="report_id", descending=False).value

    # Hit on existing ID
    lin_hit = linear_search_by_id(reports, 1050)
    bin_hit = binary_search_by_id(sorted_reports, 1050)
    assert lin_hit.value is not None and lin_hit.value.report_id == 1050
    assert bin_hit.value is not None and bin_hit.value.report_id == 1050
    assert bin_hit.telemetry.comparisons <= lin_hit.telemetry.comparisons
    assert len(bin_hit.telemetry.trace) == bin_hit.telemetry.comparisons

    # Boundary IDs (min and max)
    assert binary_search_by_id(sorted_reports, 1004).value.report_id == 1004
    assert binary_search_by_id(sorted_reports, 1099).value.report_id == 1099

    # Search miss
    lin_miss = linear_search_by_id(reports, 9999)
    bin_miss = binary_search_by_id(sorted_reports, 9999)
    assert lin_miss.value is None
    assert bin_miss.value is None
    assert lin_miss.telemetry.comparisons == len(reports)
    assert bin_miss.telemetry.comparisons <= 4

    # Empty list edge case
    assert linear_search_by_id([], 1001).value is None
    assert binary_search_by_id([], 1001).value is None


def test_bubble_and_insertion_sort_parity_across_keys() -> None:
    reports = _sample_reports()
    for sort_by in ("date_found", "category", "priority_score"):
        for descending in (True, False):
            b_res = bubble_sort_reports(reports, sort_by=sort_by, descending=descending)
            i_res = insertion_sort_reports(reports, sort_by=sort_by, descending=descending)
            b_ids = [r.report_id for r in b_res.value]
            i_ids = [r.report_id for r in i_res.value]
            assert b_ids == i_ids, f"Mismatch for {sort_by} (desc={descending})"


def test_insertion_sort_beats_bubble_on_nearly_sorted_log() -> None:
    reports = _sample_reports()
    nearly = prepare_dataset_order(reports, "nearly_sorted", sort_by="date_found", descending=False)
    b_res = bubble_sort_reports(nearly, sort_by="date_found", descending=False)
    i_res = insertion_sort_reports(nearly, sort_by="date_found", descending=False)
    assert [r.report_id for r in b_res.value] == [r.report_id for r in i_res.value]
    assert i_res.telemetry.comparisons < b_res.telemetry.comparisons

    # Already sorted input triggers Bubble Sort early exit in 1 pass.
    already_sorted = i_res.value
    b_early = bubble_sort_reports(already_sorted, sort_by="date_found", descending=False)
    assert b_early.telemetry.mutations == 0
    assert any("Early exit" in line for line in b_early.telemetry.trace)
