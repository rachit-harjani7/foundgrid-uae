"""Phase 3 integration tests: FoundGridRegistry cross-structure workflows & seed reset."""

from __future__ import annotations

import pytest

from services.registry import FoundGridRegistry


def test_seed_data_initializes_balanced_bst_and_all_structures() -> None:
    reg = FoundGridRegistry.from_seed_data()
    kpis = reg.dashboard_kpis()

    assert kpis["connected_venues"] == 11
    assert kpis["active_unclaimed"] == 28
    assert kpis["urgent_alerts"] == 7
    assert kpis["active_claims"] == 4
    assert kpis["bst_height"] == 5
    assert reg.report_bst.root.report.report_id == 1050
    assert reg.priority_ticker.verify_circular_invariant()

    # Verify all 3 BST deletion case examples exist immediately on startup.
    examples = reg.report_bst.find_deletion_case_examples()
    assert examples["leaf"] is not None
    assert examples["one_child"] is not None
    assert examples["two_children"] is not None


def test_submit_found_item_updates_all_structures_atomically() -> None:
    reg = FoundGridRegistry.from_seed_data()
    res = reg.submit_found_item(
        report_id=1200,
        title="Diplomatic Passport",
        category="Passport / ID",
        venue_id="V01",
        finder_officer="Ofc. Test",
        storage_locker="Z-99",
    )

    assert res["report"].is_high_priority is True
    assert res["cll_telemetry"] is not None
    assert len(reg.unclaimed_list) == 29
    assert len(reg.report_bst) == 29
    assert len(reg.priority_ticker) == 8
    assert reg.report_bst.search(1200).value is not None
    assert reg.priority_ticker.verify_circular_invariant()

    # Duplicate Report ID rejected cleanly.
    with pytest.raises(ValueError):
        reg.submit_found_item(
            report_id=1200,
            title="Duplicate",
            category="Electronics",
            venue_id="V01",
        )


def test_claim_and_close_removes_from_singly_bst_and_circular_ticker() -> None:
    reg = FoundGridRegistry.from_seed_data()
    # Report #1050 is high priority (Passport) AND the BST root (2-child delete!).
    claim_res = reg.claim_and_close_item(1050, officer_name="Supv. Audit")
    assert claim_res["removed_report"].report_id == 1050
    assert len(reg.unclaimed_list) == 27
    assert len(reg.report_bst) == 27
    assert len(reg.priority_ticker) == 6
    assert reg.report_bst.search(1050).value is None
    assert reg.priority_ticker.verify_circular_invariant()
    assert len(reg.claimed_history) == 1

    # Reset restores exact 28-item seed state.
    reg.reset_to_seed_data()
    assert len(reg.unclaimed_list) == 28
    assert len(reg.report_bst) == 28
    assert len(reg.priority_ticker) == 7
    assert reg.report_bst.root.report.report_id == 1050


def test_search_sort_bfs_and_arrival_comparisons() -> None:
    reg = FoundGridRegistry.from_seed_data()

    # Search comparison (Linear vs Binary vs BST)
    s_cmp = reg.compare_id_searches(1038)
    assert s_cmp["linear"].value.report_id == 1038
    assert s_cmp["binary"].value.report_id == 1038
    assert s_cmp["bst"].value.report_id == 1038

    # Dynamic live arrival comparison (BST vs Sorted Fixed Array)
    arr_cmp = reg.compare_bst_vs_sorted_array_arrival(1001)
    assert arr_cmp["sorted_array"].telemetry.mutations == 28  # shifted all 28 elements right!
    assert arr_cmp["bst"].telemetry.mutations == 1  # 1 pointer link, 0 shifts!

    # Sort comparison
    sort_cmp = reg.run_sort_comparison(sort_by="date_found", preset_order="nearly_sorted", descending=False)
    assert [r.report_id for r in sort_cmp["bubble"].value] == [
        r.report_id for r in sort_cmp["insertion"].value
    ]
    assert (
        sort_cmp["insertion"].telemetry.comparisons
        < sort_cmp["bubble"].telemetry.comparisons
    )

    # Commute BFS from Campus Library (V02)
    bfs_res = reg.run_commute_bfs("V02")
    assert bfs_res.value["hop_map"]["V02"] == 0
    assert len(bfs_res.value["visited_order"]) == 11
    assert len(bfs_res.value["ranked_matches"]) == 28
