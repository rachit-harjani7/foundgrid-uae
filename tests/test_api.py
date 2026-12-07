"""End-to-end tests for FoundGrid's FastAPI + HTML/CSS/JS Vercel backend."""

from __future__ import annotations

import json
from pathlib import Path

from api import index as api_mod

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_frontend_static_assets_and_routes_registered() -> None:
    public_dir = PROJECT_ROOT / "public"
    html_text = (public_dir / "index.html").read_text(encoding="utf-8")
    css_text = (public_dir / "styles.css").read_text(encoding="utf-8")
    js_text = (public_dir / "app.js").read_text(encoding="utf-8")

    assert "FoundGrid" in html_text
    assert "/styles.css" in html_text
    assert "/app.js" in html_text
    assert ".fg-clo-inspector" in css_text
    assert "/api/commute/bfs" in js_text

    # Verify separate citizen-facing Public Commuter Portal files & route
    portal_html = (public_dir / "portal.html").read_text(encoding="utf-8")
    portal_css = (public_dir / "portal.css").read_text(encoding="utf-8")
    portal_js = (public_dir / "portal.js").read_text(encoding="utf-8")
    assert "Public Lost &amp; Found Commuter Portal" in portal_html
    assert "/portal.css" in portal_html
    assert "/portal.js" in portal_html
    assert ".up-hero" in portal_css
    assert "/api/commute/bfs" in portal_js
    assert api_mod.serve_public_portal().path.endswith("portal.html")

    registered_paths = {getattr(r, "path", "") for r in api_mod.app.routes}
    for expected in (
        "/portal",
        "/api/health",
        "/api/state",
        "/api/reset",
        "/api/alerts/rotate",
        "/api/items",
        "/api/items/{report_id}/claim",
        "/api/commute/bfs",
        "/api/inventory",
        "/api/sort/compare",
        "/api/lookup/compare",
        "/api/bst/arrival-compare",
        "/api/claims",
        "/api/benchmarks/run",
        "/api/benchmarks/overflow-demo",
    ):
        assert expected in registered_paths, f"Missing route: {expected}"

    assert api_mod.health_check()["status"] == "ok"


def test_full_api_workflow_across_all_clos() -> None:
    # Reset cleanly first
    reset_res = api_mod.reset_demo_data()
    snap = reset_res["state"]
    assert snap["kpis"]["active_unclaimed"] == 28
    assert snap["kpis"]["urgent_alerts"] == 7
    assert "<svg" in snap["circular_svg"]
    json.dumps(reset_res)  # Verify strictly JSON-serializable

    # Rotate Circular Linked List urgent alert
    rot = api_mod.rotate_alert()
    assert rot["telemetry"]["time_complexity"] == "O(1)"

    # Submit a new urgent item -> updates Singly LL, BST, and Circular Ticker
    created = api_mod.submit_item(
        api_mod.SubmitItemRequest(
            report_id=1255,
            title="Embassy Passport",
            category="Passport / ID",
            venue_id="V01",
            finder_officer="Ofc. Test",
            storage_locker="Z-1",
            description="API integration test",
        )
    )
    assert created["state"]["kpis"]["active_unclaimed"] == 29
    assert created["state"]["kpis"]["urgent_alerts"] == 8
    json.dumps(created)

    # Commute BFS (CLO5)
    bfs = api_mod.commute_bfs(
        start_venue_id="V02",
        category="ALL",
        keyword="",
        max_hops=None,
        highlight_report_id=1255,
    )
    assert len(bfs["visited_order"]) == 11
    assert "<svg" in bfs["graph_svg"]
    json.dumps(bfs)

    # Inventory & Sorting Arena (CLO4 + CLO3)
    inv = api_mod.get_inventory(venue_id="ALL", category="ALL", keyword="", preview_limit=7)
    assert "<svg" in inv["singly_svg"]
    json.dumps(inv)

    srt = api_mod.compare_sorts(sort_by="date_found", preset="nearly_sorted", descending=False)
    assert (
        srt["insertion_telemetry"]["comparisons"]
        < srt["bubble_telemetry"]["comparisons"]
    )
    json.dumps(srt)

    # Report ID Lookup & BST Arrival Compare (CLO3 + CLO5)
    lkp = api_mod.lookup_compare(target_id=1255)
    assert lkp["found_report"]["report_id"] == 1255
    assert "<svg" in lkp["bst_svg"]
    json.dumps(lkp)

    arr_cmp = api_mod.bst_arrival_compare(probe_id=1001)
    assert arr_cmp["sorted_array"]["mutations"] > 20
    assert arr_cmp["bst"]["mutations"] == 1
    json.dumps(arr_cmp)

    # Doubly LL Claim Timeline (CLO4)
    claims = api_mod.list_claims(selected_id=None)
    assert claims["selected"]["claim_id"] == "CLM-202"
    step_prev = api_mod.step_claim("CLM-202", api_mod.StepTimelineRequest(direction="prev"))
    assert step_prev["telemetry"]["time_complexity"] == "O(1)"
    json.dumps(step_prev)

    # Overflow demo, interactive Fixed Array shift demo & Benchmarks (CLO1 & CLO2)
    ov = api_mod.trigger_overflow_demo()
    assert ov["overflow_triggered"] is True
    json.dumps(ov)

    fa_ins = api_mod.fixed_array_live_op(api_mod.FixedArrayDemoRequest(action="insert_front"))
    assert fa_ins["overflowed"] is False
    assert fa_ins["telemetry"]["mutations"] >= 28
    fa_del = api_mod.fixed_array_live_op(api_mod.FixedArrayDemoRequest(action="delete_front"))
    assert fa_del["telemetry"]["mutations"] >= 28

    # Item detail modal endpoint & UAE localization check
    detail = api_mod.get_item_detail(1050)
    assert "BurJuman" in detail["report"]["venue_name"]

    # Complete & close claim endpoint
    closed = api_mod.complete_and_close_claim("CLM-202")
    assert closed["selected"]["active_stage"]["stage_name"] == "Claimed & Closed"

    bench = api_mod.execute_benchmarks(api_mod.BenchmarkRequest(fixed_capacity=6000))
    assert len(bench["summary"]["rows"]) == 3
    json.dumps(bench)

    # Restore clean seed state
    assert api_mod.reset_demo_data()["state"]["kpis"]["active_unclaimed"] == 28
