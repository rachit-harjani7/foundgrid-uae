"""FoundGrid REST API (FastAPI) wrapping the untouched core_dsa/ and services/ backend.

Deployable directly to Vercel Serverless Python (`vercel.json`) and runnable
locally with:
    python api/index.py
or:
    uvicorn api.index:app --reload
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
import os
from pathlib import Path
import sys
from typing import Any, Optional
from urllib.parse import parse_qsl, urlencode

from fastapi import APIRouter, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Ensure project root is importable both locally and inside Vercel's Python runtime.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core_dsa.benchmark import generate_synthetic_reports, run_scaling_benchmarks
from core_dsa.fixed_array import CapacityOverflowError, FixedCapacityArray
from core_dsa.models import (
    ALL_CATEGORIES,
    HIGH_PRIORITY_CATEGORIES,
    FoundItemReport,
    VerificationStage,
)
from core_dsa.telemetry import OperationTelemetry
from services.registry import FoundGridRegistry
from ui.visualizers import (
    render_bst_svg,
    render_circular_ll_svg,
    render_doubly_ll_svg,
    render_singly_ll_svg,
    render_venue_graph_svg,
)

app = FastAPI(
    title="FoundGrid API",
    description="Pure-Python DSA Lost & Found Engine (CLO1-CLO5) exposed via FastAPI.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Live in-memory registry instance (powered by untouched core_dsa/ & services/).
REGISTRY: FoundGridRegistry = FoundGridRegistry.from_seed_data()

# Mount every API endpoint on an APIRouter registered under BOTH `/api` and ``
# so it works identically locally AND whether Vercel preserves or strips `/api`.
router = APIRouter()


# ---------------------------------------------------------------------------
# Serialization Helpers
# ---------------------------------------------------------------------------
def _ser_report(r: Optional[FoundItemReport]) -> Optional[dict[str, Any]]:
    return asdict(r) if r is not None else None


def _ser_telemetry(t: Optional[OperationTelemetry]) -> Optional[dict[str, Any]]:
    return asdict(t) if t is not None else None


def _build_dashboard_snapshot() -> dict[str, Any]:
    active_alert = REGISTRY.priority_ticker.get_current_alert()
    ring_nodes = REGISTRY.priority_ticker.export_ring_nodes()
    chain_preview = REGISTRY.unclaimed_list.export_chain_preview(limit=5)
    return {
        "kpis": REGISTRY.dashboard_kpis(),
        "active_alert": _ser_report(active_alert),
        "circular_invariant_ok": REGISTRY.priority_ticker.verify_circular_invariant(),
        "circular_svg": render_circular_ll_svg(ring_nodes),
        "singly_preview_svg": render_singly_ll_svg(chain_preview, len(REGISTRY.unclaimed_list)),
        "venues": [asdict(v) for v in REGISTRY.venue_graph.get_all_venues()],
        "corridor_count": REGISTRY.venue_graph.edge_count(),
        "categories": list(ALL_CATEGORIES),
        "high_priority_categories": list(HIGH_PRIORITY_CATEGORIES),
        "next_report_id": REGISTRY.next_available_report_id(),
        "fixed_array_stats": REGISTRY.fixed_array_demo.memory_stats(),
        "fixed_array_slots": REGISTRY.fixed_array_demo.slot_snapshot(),
        "telemetry": _ser_telemetry(REGISTRY.get_telemetry("command_center")),
    }


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------
class SubmitItemRequest(BaseModel):
    report_id: int = Field(..., ge=1, le=99999)
    title: str = Field(..., min_length=1, max_length=140)
    category: str
    venue_id: str
    finder_officer: str = "Ofc. Fatima Al Mansoori"
    storage_locker: str = "A-12"
    description: str = ""


class ClaimItemRequest(BaseModel):
    officer_name: str = "Supv. Khalid Al Mazrouei"
    notes: str = "Verified UAE PASS / Emirates ID and released item."


class OpenClaimRequest(BaseModel):
    report_id: int
    officer_name: str = "RTA Desk Officer"
    initial_note: str = "Commuter opened ownership verification claim."


class StepTimelineRequest(BaseModel):
    direction: str = Field(..., pattern="^(next|prev)$")


class AppendStageRequest(BaseModel):
    stage_name: str
    officer_name: str = "Supv. Khalid Al Mazrouei"
    notes: str = ""


class RevertTimelineRequest(BaseModel):
    audit_note: str = "Supervisor rolled back disputed verification stages."


class BenchmarkRequest(BaseModel):
    fixed_capacity: int = Field(6000, ge=5000, le=10000)


class FixedArrayDemoRequest(BaseModel):
    action: str = Field(..., pattern="^(insert_front|delete_front)$")


# ---------------------------------------------------------------------------
# Page 1: Command Center & Global State Endpoints
# ---------------------------------------------------------------------------
@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "engine": "FoundGrid Pure-Python Core DSA"}


@router.get("/state")
def get_state() -> dict[str, Any]:
    return _build_dashboard_snapshot()


@router.post("/reset")
def reset_demo_data() -> dict[str, Any]:
    REGISTRY.reset_to_seed_data()
    return {"message": "Demo data reset to 11 venues, 28 items, and 4 claims.", "state": _build_dashboard_snapshot()}


@router.post("/alerts/rotate")
def rotate_alert() -> dict[str, Any]:
    res = REGISTRY.rotate_priority_alert()
    return {
        "active_alert": _ser_report(res.value),
        "telemetry": _ser_telemetry(res.telemetry),
        "state": _build_dashboard_snapshot(),
    }


@router.post("/items")
def submit_item(payload: SubmitItemRequest) -> dict[str, Any]:
    try:
        outcome = REGISTRY.submit_found_item(
            report_id=payload.report_id,
            title=payload.title,
            category=payload.category,
            venue_id=payload.venue_id,
            finder_officer=payload.finder_officer,
            storage_locker=payload.storage_locker,
            description=payload.description,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "report": _ser_report(outcome["report"]),
        "sll_telemetry": _ser_telemetry(outcome["sll_telemetry"]),
        "bst_telemetry": _ser_telemetry(outcome["bst_telemetry"]),
        "cll_telemetry": _ser_telemetry(outcome["cll_telemetry"]),
        "fixed_array_overflowed": outcome["fixed_array_overflowed"],
        "state": _build_dashboard_snapshot(),
    }


@router.get("/items/{report_id}")
def get_item_detail(report_id: int) -> dict[str, Any]:
    res = REGISTRY.report_bst.search(report_id)
    if res.value is None:
        raise HTTPException(status_code=404, detail=f"Report #{report_id} not found.")
    return {
        "report": _ser_report(res.value),
        "telemetry": _ser_telemetry(res.telemetry),
    }


@router.post("/items/{report_id}/claim")
def claim_item(report_id: int, payload: ClaimItemRequest) -> dict[str, Any]:
    outcome = REGISTRY.claim_and_close_item(
        report_id=report_id,
        officer_name=payload.officer_name,
        notes=payload.notes,
    )
    if outcome["removed_report"] is None:
        raise HTTPException(status_code=404, detail=f"Report #{report_id} not found.")
    return {
        "removed_report": _ser_report(outcome["removed_report"]),
        "sll_telemetry": _ser_telemetry(outcome["sll_telemetry"]),
        "bst_telemetry": _ser_telemetry(outcome["bst_telemetry"]),
        "cll_telemetry": _ser_telemetry(outcome["cll_telemetry"]),
        "state": _build_dashboard_snapshot(),
    }


# ---------------------------------------------------------------------------
# Page 2: Commute Search (CLO5 — Graph + BFS)
# ---------------------------------------------------------------------------
@router.get("/commute/bfs")
def commute_bfs(
    start_venue_id: str = Query("V02"),
    category: str = Query("ALL"),
    keyword: str = Query(""),
    max_hops: Optional[int] = Query(None),
    highlight_report_id: Optional[int] = Query(None),
) -> dict[str, Any]:
    try:
        bfs_res = REGISTRY.run_commute_bfs(
            start_venue_id=start_venue_id,
            category_filter=category,
            keyword_filter=keyword,
            max_hops=max_hops,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    data = bfs_res.value
    highlight_path_ids: Optional[list[str]] = None
    ranked_serialized: list[dict[str, Any]] = []
    for entry in data["ranked_matches"]:
        rep = entry["report"]
        if highlight_report_id is not None and rep.report_id == highlight_report_id:
            highlight_path_ids = entry["commute_path_ids"]
        ranked_serialized.append(
            {
                "report": _ser_report(rep),
                "hop_distance": entry["hop_distance"],
                "commute_path_ids": entry["commute_path_ids"],
                "commute_path_names": entry["commute_path_names"],
            }
        )

    geometry = REGISTRY.venue_graph.export_graph_geometry(
        hop_map=data["hop_map"],
        item_counts=REGISTRY.venue_item_counts(),
    )
    graph_svg = render_venue_graph_svg(
        geometry,
        start_venue_id=start_venue_id,
        highlight_path_ids=highlight_path_ids,
    )

    hop_rings_named = {
        str(h): [REGISTRY.venue_graph.get_venue(vid).name for vid in vids]
        for h, vids in data["hop_rings"].items()
    }
    visited_named = [
        {
            "venue_id": vid,
            "name": REGISTRY.venue_graph.get_venue(vid).name,
            "hop": data["hop_map"][vid],
        }
        for vid in data["visited_order"]
    ]

    return {
        "start_venue_id": start_venue_id,
        "graph_svg": graph_svg,
        "visited_order": visited_named,
        "total_venues": len(REGISTRY.venue_graph.get_all_venues()),
        "hop_rings": hop_rings_named,
        "bfs_steps": data["bfs_steps"],
        "ranked_matches": ranked_serialized,
        "telemetry": _ser_telemetry(bfs_res.telemetry),
    }


# ---------------------------------------------------------------------------
# Page 3: Unclaimed Inventory (CLO4 Singly LL) & Sorting Arena (CLO3)
# ---------------------------------------------------------------------------
@router.get("/inventory")
def get_inventory(
    venue_id: str = Query("ALL"),
    category: str = Query("ALL"),
    keyword: str = Query(""),
    preview_limit: int = Query(7, ge=3, le=14),
) -> dict[str, Any]:
    filt_res = REGISTRY.unclaimed_list.filter_items(
        venue_id=venue_id,
        category=category,
        keyword=keyword,
    )
    REGISTRY.record_telemetry("inventory", filt_res.telemetry)
    chain_nodes = REGISTRY.unclaimed_list.export_chain_preview(limit=preview_limit)
    return {
        "total_unclaimed": len(REGISTRY.unclaimed_list),
        "singly_svg": render_singly_ll_svg(chain_nodes, len(REGISTRY.unclaimed_list)),
        "items": [_ser_report(r) for r in filt_res.value],
        "telemetry": _ser_telemetry(filt_res.telemetry),
    }


@router.get("/sort/compare")
def compare_sorts(
    sort_by: str = Query("priority_score"),
    preset: str = Query("nearly_sorted"),
    descending: bool = Query(True),
) -> dict[str, Any]:
    try:
        cmp = REGISTRY.run_sort_comparison(
            sort_by=sort_by,
            preset_order=preset,
            descending=descending,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "sort_by": sort_by,
        "preset": preset,
        "descending": descending,
        "bubble_telemetry": _ser_telemetry(cmp["bubble"].telemetry),
        "insertion_telemetry": _ser_telemetry(cmp["insertion"].telemetry),
        "ranked_items": [_ser_report(r) for r in cmp["insertion"].value],
    }


# ---------------------------------------------------------------------------
# Page 4: Report ID Lookup (CLO3) & Live BST Inspector (CLO5)
# ---------------------------------------------------------------------------
@router.get("/lookup/compare")
def lookup_compare(target_id: int = Query(1038)) -> dict[str, Any]:
    cmp = REGISTRY.compare_id_searches(target_id)
    bst_res = cmp["bst"]
    bst_path = bst_res.telemetry.trace[0]["path"] if bst_res.telemetry.trace else []
    bst_steps = bst_res.telemetry.trace[0].get("steps", []) if bst_res.telemetry.trace else []

    inorder_reports = REGISTRY.report_bst.inorder_traversal().value
    inorder_ids = [r.report_id for r in inorder_reports]
    tree_layout = REGISTRY.report_bst.export_tree_layout()

    return {
        "target_id": target_id,
        "found_report": _ser_report(bst_res.value),
        "linear": _ser_telemetry(cmp["linear"].telemetry),
        "binary": _ser_telemetry(cmp["binary"].telemetry),
        "bst": _ser_telemetry(bst_res.telemetry),
        "bst_path": bst_path,
        "bst_steps": bst_steps,
        "bst_svg": render_bst_svg(tree_layout, highlighted_path=bst_path),
        "inorder_ids": inorder_ids,
        "tree_height": tree_layout["height"],
        "node_count": tree_layout["count"],
        "deletion_examples": REGISTRY.report_bst.find_deletion_case_examples(),
        "next_report_id": REGISTRY.next_available_report_id(),
    }


@router.get("/bst/arrival-compare")
def bst_arrival_compare(probe_id: int = Query(1001)) -> dict[str, Any]:
    cmp = REGISTRY.compare_bst_vs_sorted_array_arrival(probe_id)
    return {
        "probe_id": cmp["probe_id"],
        "current_n": cmp["current_n"],
        "sorted_array": _ser_telemetry(cmp["sorted_array"].telemetry),
        "bst": _ser_telemetry(cmp["bst"].telemetry),
    }


# ---------------------------------------------------------------------------
# Page 5: Claim Verification Timeline (CLO4 — Doubly Linked List)
# ---------------------------------------------------------------------------
def _serialize_timeline(claim_id: str) -> dict[str, Any]:
    tl = REGISTRY.claim_timelines.get(claim_id)
    if tl is None:
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found.")
    nodes = tl.export_timeline_nodes()
    active_stage = tl.get_current_stage()
    can_prev = tl.current_cursor is not None and tl.current_cursor.prev is not None
    can_next = tl.current_cursor is not None and tl.current_cursor.next is not None
    prev_name = tl.current_cursor.prev.stage.stage_name if can_prev else "NULL (At HEAD)"
    next_name = tl.current_cursor.next.stage.stage_name if can_next else "NULL (At TAIL)"
    return {
        "claim_id": tl.claim_id,
        "report_id": tl.report_id,
        "item_title": tl.item_title,
        "size": len(tl),
        "active_stage": asdict(active_stage) if active_stage else None,
        "can_prev": can_prev,
        "can_next": can_next,
        "prev_name": prev_name,
        "next_name": next_name,
        "nodes": nodes,
        "doubly_svg": render_doubly_ll_svg(nodes),
    }


@router.get("/claims")
def list_claims(selected_id: Optional[str] = Query(None)) -> dict[str, Any]:
    summaries = [
        {
            "claim_id": tl.claim_id,
            "report_id": tl.report_id,
            "item_title": tl.item_title,
            "size": len(tl),
        }
        for tl in REGISTRY.claim_timelines.values()
    ]
    active_id = selected_id
    if not active_id or active_id not in REGISTRY.claim_timelines:
        active_id = "CLM-202" if "CLM-202" in REGISTRY.claim_timelines else (summaries[0]["claim_id"] if summaries else None)

    return {
        "claims": summaries,
        "selected": _serialize_timeline(active_id) if active_id else None,
        "unclaimed_items": [_ser_report(r) for r in REGISTRY.unclaimed_list.to_list()],
        "telemetry": _ser_telemetry(REGISTRY.get_telemetry("claim_timeline")),
    }


@router.post("/claims/open")
def open_claim(payload: OpenClaimRequest) -> dict[str, Any]:
    try:
        tl = REGISTRY.open_claim_timeline(
            report_id=payload.report_id,
            officer_name=payload.officer_name,
            initial_note=payload.initial_note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "selected": _serialize_timeline(tl.claim_id),
        "telemetry": _ser_telemetry(REGISTRY.get_telemetry("claim_timeline")),
    }


@router.post("/claims/{claim_id}/step")
def step_claim(claim_id: str, payload: StepTimelineRequest) -> dict[str, Any]:
    tl = REGISTRY.claim_timelines.get(claim_id)
    if tl is None:
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found.")
    res = tl.step_forward() if payload.direction == "next" else tl.step_backward()
    REGISTRY.record_telemetry("claim_timeline", res.telemetry)
    return {
        "selected": _serialize_timeline(claim_id),
        "telemetry": _ser_telemetry(res.telemetry),
    }


@router.post("/claims/{claim_id}/append")
def append_claim_stage(claim_id: str, payload: AppendStageRequest) -> dict[str, Any]:
    tl = REGISTRY.claim_timelines.get(claim_id)
    if tl is None:
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found.")
    stage = VerificationStage(
        stage_name=payload.stage_name,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
        officer_name=payload.officer_name.strip() or "Desk Officer",
        notes=payload.notes.strip(),
    )
    res = tl.append_stage(stage)
    REGISTRY.record_telemetry("claim_timeline", res.telemetry)
    return {
        "selected": _serialize_timeline(claim_id),
        "telemetry": _ser_telemetry(res.telemetry),
    }


@router.post("/claims/{claim_id}/revert")
def revert_claim_stages(claim_id: str, payload: RevertTimelineRequest) -> dict[str, Any]:
    tl = REGISTRY.claim_timelines.get(claim_id)
    if tl is None:
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found.")
    res = tl.revert_after_cursor(payload.audit_note)
    REGISTRY.record_telemetry("claim_timeline", res.telemetry)
    return {
        "removed_count": res.value,
        "selected": _serialize_timeline(claim_id),
        "telemetry": _ser_telemetry(res.telemetry),
    }


@router.post("/claims/{claim_id}/complete")
def complete_and_close_claim(claim_id: str) -> dict[str, Any]:
    tl = REGISTRY.claim_timelines.get(claim_id)
    if tl is None:
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found.")
    outcome = REGISTRY.claim_and_close_item(
        report_id=tl.report_id,
        officer_name="Supv. Khalid Al Mazrouei",
        notes="UAE PASS identity verified — item released and closed across all UAE desks.",
    )
    if outcome["removed_report"] is None:
        # Item already removed earlier; still append closed stage if not already closed.
        if tl.get_current_stage() is None or tl.get_current_stage().stage_name != "Claimed & Closed":
            tl.append_stage(
                VerificationStage(
                    stage_name="Claimed & Closed",
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
                    officer_name="Supv. Khalid Al Mazrouei",
                    notes="Claim archived and closed.",
                )
            )
    return {
        "selected": _serialize_timeline(claim_id),
        "state": _build_dashboard_snapshot(),
        "telemetry": _ser_telemetry(outcome["sll_telemetry"]),
    }


# ---------------------------------------------------------------------------
# Page 6: Complexity & Benchmark Lab (CLO1 & CLO2)
# ---------------------------------------------------------------------------
@router.post("/fixed-array/demo-op")
def fixed_array_live_op(payload: FixedArrayDemoRequest) -> dict[str, Any]:
    """Execute a live O(n) front-insert or front-delete on the 32-slot FixedCapacityArray."""
    if payload.action == "insert_front":
        new_id = 9000 + REGISTRY.fixed_array_demo.size + 1
        sample = FoundItemReport(
            report_id=new_id,
            title=f"UAE Express Arrival #{new_id}",
            category="Electronics",
            venue_id="V05",
            venue_name="BurJuman Interchange",
            date_found=datetime.now().strftime("%Y-%m-%d %H:%M"),
            priority_score=70,
            is_high_priority=False,
        )
        try:
            res = REGISTRY.fixed_array_demo.insert_at(0, sample)
        except CapacityOverflowError as exc:
            return {
                "overflowed": True,
                "error_message": str(exc),
                "memory_stats": REGISTRY.fixed_array_demo.memory_stats(),
                "slots": REGISTRY.fixed_array_demo.slot_snapshot(),
                "telemetry": None,
            }
        REGISTRY.record_telemetry("benchmark_lab", res.telemetry)
        return {
            "overflowed": False,
            "message": f"Inserted #{new_id} at slot[0] — manually shifted {res.telemetry.mutations} element(s) right!",
            "memory_stats": REGISTRY.fixed_array_demo.memory_stats(),
            "slots": REGISTRY.fixed_array_demo.slot_snapshot(),
            "telemetry": _ser_telemetry(res.telemetry),
        }

    # delete_front
    if REGISTRY.fixed_array_demo.is_empty():
        return {
            "overflowed": False,
            "message": "FixedCapacityArray is already empty (0 shifts).",
            "memory_stats": REGISTRY.fixed_array_demo.memory_stats(),
            "slots": REGISTRY.fixed_array_demo.slot_snapshot(),
            "telemetry": None,
        }
    res = REGISTRY.fixed_array_demo.delete_at(0)
    REGISTRY.record_telemetry("benchmark_lab", res.telemetry)
    return {
        "overflowed": False,
        "message": f"Deleted slot[0] (#{res.value.report_id}) — manually shifted {res.telemetry.mutations} element(s) left!",
        "memory_stats": REGISTRY.fixed_array_demo.memory_stats(),
        "slots": REGISTRY.fixed_array_demo.slot_snapshot(),
        "telemetry": _ser_telemetry(res.telemetry),
    }
@router.post("/benchmarks/run")
def execute_benchmarks(payload: BenchmarkRequest) -> dict[str, Any]:
    res = run_scaling_benchmarks(
        sizes=(100, 1000, 5000),
        fixed_capacity=payload.fixed_capacity,
    )
    REGISTRY.record_telemetry("benchmark_lab", res.telemetry)
    return {
        "summary": res.value,
        "telemetry": _ser_telemetry(res.telemetry),
    }


@router.post("/benchmarks/overflow-demo")
def trigger_overflow_demo() -> dict[str, Any]:
    demo_arr = FixedCapacityArray(capacity=5)
    sample_six = generate_synthetic_reports(6, start_id=5001)
    for i in range(5):
        demo_arr.append(sample_six[i])
    try:
        demo_arr.append(sample_six[5])
        return {"overflow_triggered": False, "error_message": ""}
    except CapacityOverflowError as exc:
        return {
            "overflow_triggered": True,
            "error_message": str(exc),
            "memory_stats": demo_arr.memory_stats(),
        }


# Register router under BOTH `/api` and root `` for 100% local & Vercel compatibility.
app.include_router(router, prefix="/api")
app.include_router(router)


class VercelPathRestoreMiddleware:
    """Restore original `/api/<subpath>` when Vercel rewrites `/api/:path*` -> `/api/index?__path=:path*`."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") == "http":
            raw_qs = scope.get("query_string", b"").decode("latin-1")
            if "__path=" in raw_qs:
                pairs = parse_qsl(raw_qs, keep_blank_values=True)
                restored_subpath = ""
                kept_pairs: list[tuple[str, str]] = []
                for k, v in pairs:
                    if k == "__path":
                        restored_subpath = v.lstrip("/")
                    else:
                        kept_pairs.append((k, v))
                if restored_subpath:
                    scope["path"] = f"/api/{restored_subpath}"
                    scope["raw_path"] = scope["path"].encode("latin-1")
                    scope["query_string"] = urlencode(kept_pairs).encode("latin-1")
        await self.app(scope, receive, send)


# Keep `app` as a true FastAPI instance for Vercel's native ASGI detection.
app.add_middleware(VercelPathRestoreMiddleware)


# ---------------------------------------------------------------------------
# Serve Static HTML/CSS/JS Frontend Locally ONLY (Vercel serves public/ via CDN)
# ---------------------------------------------------------------------------
PUBLIC_DIR = PROJECT_ROOT / "public"


@app.get("/portal")
def serve_public_portal() -> FileResponse:
    """Serve the citizen-facing FoundGrid UAE Commuter Portal."""
    portal_file = PUBLIC_DIR / "portal.html"
    if not portal_file.exists():
        raise HTTPException(status_code=404, detail="Public portal not found.")
    return FileResponse(str(portal_file))


if not os.environ.get("VERCEL") and PUBLIC_DIR.exists():
    app.mount("/", StaticFiles(directory=str(PUBLIC_DIR), html=True), name="public")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api.index:app", host="127.0.0.1", port=8000, reload=True)
