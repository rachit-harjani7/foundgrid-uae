"""Phase 2 unit tests: ReportIDBST (3-case delete), CustomQueue, CityVenueGraph BFS & Benchmarks."""

from __future__ import annotations

import pytest

from core_dsa.benchmark import run_scaling_benchmarks
from core_dsa.bst import ReportIDBST
from core_dsa.custom_queue import CustomQueue
from core_dsa.models import FoundItemReport, VenueInfo
from core_dsa.venue_graph import CityVenueGraph


def _make_report(
    report_id: int,
    venue_id: str = "V01",
    category: str = "Electronics",
    priority_score: int = 70,
) -> FoundItemReport:
    return FoundItemReport(
        report_id=report_id,
        title=f"Item #{report_id}",
        category=category,
        venue_id=venue_id,
        venue_name=f"Venue {venue_id}",
        date_found="2026-12-06 10:00",
        priority_score=priority_score,
        is_high_priority=priority_score >= 80,
    )


# ---------------------------------------------------------------------------
# CLO5: Binary Search Tree (ReportIDBST)
# ---------------------------------------------------------------------------
def test_bst_insert_search_inorder_and_three_case_delete() -> None:
    bst = ReportIDBST()
    assert bst.is_empty()
    assert bst.search(1050).value is None

    # Build a balanced tree:
    #         1050
    #       /      \
    #    1025      1075
    #    /  \      /   \
    # 1010 1035 1060  1090
    #                   \
    #                   1095 (gives 1090 exactly 1 child)
    ids = [1050, 1025, 1075, 1010, 1035, 1060, 1090, 1095]
    for rid in ids:
        res = bst.insert(_make_report(rid))
        assert res.value is True

    # Duplicate insert rejected
    assert bst.insert(_make_report(1050)).value is False
    assert len(bst) == len(ids)

    # Search path verification
    s_res = bst.search(1035)
    assert s_res.value is not None and s_res.value.report_id == 1035
    assert s_res.telemetry.trace[0]["path"] == [1050, 1025, 1035]

    # Inorder traversal must be strictly ascending
    inorder_ids = [r.report_id for r in bst.inorder_traversal().value]
    assert inorder_ids == [1010, 1025, 1035, 1050, 1060, 1075, 1090, 1095]

    # Case 1: Delete leaf node (1010)
    d1 = bst.delete(1010)
    assert d1.value.report_id == 1010
    assert "Case 1" in d1.telemetry.trace[0]["case"]
    assert [r.report_id for r in bst.inorder_traversal().value] == [
        1025, 1035, 1050, 1060, 1075, 1090, 1095
    ]

    # Case 2: Delete 1-child node (1090 has single right child 1095)
    d2 = bst.delete(1090)
    assert d2.value.report_id == 1090
    assert "Case 2" in d2.telemetry.trace[0]["case"]
    assert [r.report_id for r in bst.inorder_traversal().value] == [
        1025, 1035, 1050, 1060, 1075, 1095
    ]

    # Case 3: Delete 2-children root node (1050 -> replaced by inorder successor 1060)
    d3 = bst.delete(1050)
    assert d3.value.report_id == 1050
    assert "Case 3" in d3.telemetry.trace[0]["case"]
    assert bst.root.report.report_id == 1060
    assert [r.report_id for r in bst.inorder_traversal().value] == [
        1025, 1035, 1060, 1075, 1095
    ]
    assert len(bst) == 5

    # Delete non-existent ID
    assert bst.delete(9999).value is None
    assert len(bst) == 5


# ---------------------------------------------------------------------------
# CLO5: CustomQueue & CityVenueGraph + BFS
# ---------------------------------------------------------------------------
def test_custom_queue_fifo_and_empty_error() -> None:
    q = CustomQueue()
    assert q.is_empty()
    with pytest.raises(IndexError):
        q.dequeue()

    q.enqueue("V01")
    q.enqueue("V02")
    q.enqueue("V03")
    assert q.peek() == "V01"
    assert q.to_list() == ["V01", "V02", "V03"]
    assert q.dequeue() == "V01"
    assert q.dequeue() == "V02"
    assert q.dequeue() == "V03"
    assert q.is_empty()


def test_city_venue_graph_bfs_hops_ranking_and_unreachable_venue() -> None:
    graph = CityVenueGraph()
    graph.add_venue(VenueInfo("V01", "Campus Gate", "Campus", 100, 100))
    graph.add_venue(VenueInfo("V02", "Metro North", "Transit", 250, 100))
    graph.add_venue(VenueInfo("V03", "Central Interchange", "Transit", 400, 100))
    graph.add_venue(VenueInfo("V04", "Mall Entrance", "Retail", 550, 100))
    # Disconnected venue to test BFS unreachable edge case
    graph.add_venue(VenueInfo("V99", "Closed Maintenance Depot", "Closed", 700, 300))

    graph.add_corridor("V01", "V02")
    graph.add_corridor("V02", "V03")
    graph.add_corridor("V03", "V04")

    items = [
        _make_report(101, venue_id="V04", category="Wallet / Purse", priority_score=95),
        _make_report(102, venue_id="V02", category="Wallet / Purse", priority_score=80),
        _make_report(103, venue_id="V02", category="Wallet / Purse", priority_score=92),
        _make_report(104, venue_id="V99", category="Wallet / Purse", priority_score=99),
    ]

    res = graph.bfs_commute_search(
        start_venue_id="V01",
        unclaimed_items=items,
        category_filter="Wallet / Purse",
    )
    data = res.value
    assert data["hop_map"] == {"V01": 0, "V02": 1, "V03": 2, "V04": 3}
    assert data["unreachable_venues"] == ["V99"]

    # Ranked order: Hop 1 higher priority (103), Hop 1 lower priority (102), Hop 3 (101); V99 excluded!
    ranked_ids = [entry["report"].report_id for entry in data["ranked_matches"]]
    assert ranked_ids == [103, 102, 101]
    assert data["ranked_matches"][2]["commute_path_ids"] == ["V01", "V02", "V03", "V04"]


# ---------------------------------------------------------------------------
# CLO1 & CLO2: Scaling Benchmark Engine Smoke Test
# ---------------------------------------------------------------------------
def test_benchmark_engine_runs_cleanly() -> None:
    res = run_scaling_benchmarks(sizes=(50, 200), fixed_capacity=500)
    data = res.value
    assert data["overflow_verified"] is True
    assert len(data["rows"]) == 2
    row_200 = data["rows"][1]
    assert row_200["arr_insert_shifts"] > row_200["ll_insert_ptr_ops"]
    assert row_200["arr_wasted_slots"] == 300
    assert row_200["ll_wasted_slots"] == 0
