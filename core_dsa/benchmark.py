"""[CLO1 & CLO2 — Benchmark Engine] Live scaling stress tests (100, 1,000, 5,000).

Compares our honest `FixedCapacityArray` (static pre-allocated `[None] * capacity`
buffer with manual `for`-loop shifting) directly against our dynamic
`UnclaimedInventoryList` (Singly Linked List) across:
  1. Front Insertion Time & Memory Utilization (wasted pre-allocated array slots)
  2. Deletion / Item Claiming Cost (O(n) array shifts vs. O(1) pointer relink)
  3. Report Matching & Lookup Cost
"""

from __future__ import annotations

from core_dsa.fixed_array import CapacityOverflowError, FixedCapacityArray
from core_dsa.models import ALL_CATEGORIES, FoundItemReport
from core_dsa.singly_linked_list import UnclaimedInventoryList
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


def generate_synthetic_reports(count: int, start_id: int = 10000) -> list[FoundItemReport]:
    """Deterministically generate `count` realistic lost/found reports for benchmarking."""
    reports: list[FoundItemReport] = []
    num_cats = len(ALL_CATEGORIES)
    for i in range(count):
        rid = start_id + i
        cat = ALL_CATEGORIES[i % num_cats]
        is_urgent = i % 5 == 0
        reports.append(
            FoundItemReport(
                report_id=rid,
                title=f"Benchmark Item #{rid}",
                category=cat,
                venue_id=f"V{(i % 11) + 1:02d}",
                venue_name=f"Venue {(i % 11) + 1}",
                date_found=f"2026-12-06 {(i % 24):02d}:{(i % 60):02d}",
                priority_score=90 if is_urgent else 45,
                is_high_priority=is_urgent,
            )
        )
    return reports


def run_scaling_benchmarks(
    sizes: tuple[int, ...] = (100, 1000, 5000),
    fixed_capacity: int = 6000,
    claim_sample_size: int = 60,
    lookup_sample_size: int = 60,
) -> OperationResult:
    """Execute side-by-side FixedCapacityArray vs. UnclaimedInventoryList stress tests."""
    rows: list[dict[str, object]] = []
    overflow_verified = False

    with Stopwatch() as total_timer:
        # Verify strict CapacityOverflowError behavior on a tiny demo array.
        tiny_arr = FixedCapacityArray(capacity=2)
        tiny_items = generate_synthetic_reports(3, start_id=90000)
        tiny_arr.append(tiny_items[0])
        tiny_arr.append(tiny_items[1])
        try:
            tiny_arr.append(tiny_items[2])
        except CapacityOverflowError:
            overflow_verified = True

        for n in sizes:
            reports = generate_synthetic_reports(n, start_id=20000)
            cap = fixed_capacity if fixed_capacity >= n else n

            # ---------------------------------------------------------------
            # 1. Insertion (front / most-recent-first log) & Memory Overhead
            # ---------------------------------------------------------------
            fixed_arr = FixedCapacityArray(capacity=cap)
            arr_insert_shifts = 0
            with Stopwatch() as arr_ins_timer:
                for item in reports:
                    res = fixed_arr.insert_at(0, item)
                    arr_insert_shifts += res.telemetry.mutations

            arr_mem = fixed_arr.memory_stats()

            linked_list = UnclaimedInventoryList()
            ll_insert_ptr_ops = 0
            with Stopwatch() as ll_ins_timer:
                for item in reports:
                    res = linked_list.insert_head(item)
                    ll_insert_ptr_ops += res.telemetry.mutations

            # ---------------------------------------------------------------
            # 2. Report Matching / Lookup Cost (distributed sample queries)
            # ---------------------------------------------------------------
            q_count = lookup_sample_size if lookup_sample_size < n else n
            step = max(1, n // q_count)
            target_ids = [reports[idx].report_id for idx in range(0, n, step)][:q_count]

            arr_lookup_comps = 0
            with Stopwatch() as arr_lookup_timer:
                for tid in target_ids:
                    arr_lookup_comps += fixed_arr.find_by_id(tid).telemetry.comparisons

            ll_lookup_comps = 0
            with Stopwatch() as ll_lookup_timer:
                for tid in target_ids:
                    ll_lookup_comps += linked_list.find_by_id(tid).telemetry.comparisons

            # ---------------------------------------------------------------
            # 3. Deletion / Item Claiming Cost (O(n) shifts vs O(1) relink)
            # ---------------------------------------------------------------
            # Pick distributed items from newest (front) toward oldest so
            # claiming exercises realistic mid/front array shifting even at N=100.
            c_count = claim_sample_size if claim_sample_size < n else n
            claim_ids = [
                reports[n - 1 - ((k * n) // c_count)].report_id
                for k in range(c_count)
            ]

            arr_del_shifts = 0
            arr_del_comps = 0
            with Stopwatch() as arr_del_timer:
                for cid in claim_ids:
                    del_res = fixed_arr.delete_by_id(cid)
                    arr_del_shifts += del_res.telemetry.mutations
                    arr_del_comps += del_res.telemetry.comparisons

            ll_del_ptr_ops = 0
            ll_del_comps = 0
            with Stopwatch() as ll_del_timer:
                for cid in claim_ids:
                    del_res = linked_list.remove_by_id(cid)
                    ll_del_ptr_ops += del_res.telemetry.mutations
                    ll_del_comps += del_res.telemetry.comparisons

            rows.append(
                {
                    "n": n,
                    "fixed_capacity": cap,
                    "arr_wasted_slots": arr_mem["wasted_slots"],
                    "arr_utilization_pct": arr_mem["utilization_pct"],
                    "ll_wasted_slots": 0,
                    "arr_insert_ms": round(arr_ins_timer.elapsed_ms, 3),
                    "ll_insert_ms": round(ll_ins_timer.elapsed_ms, 3),
                    "arr_insert_shifts": arr_insert_shifts,
                    "ll_insert_ptr_ops": ll_insert_ptr_ops,
                    "arr_delete_ms": round(arr_del_timer.elapsed_ms, 3),
                    "ll_delete_ms": round(ll_del_timer.elapsed_ms, 3),
                    "arr_delete_shifts": arr_del_shifts,
                    "ll_delete_ptr_ops": ll_del_ptr_ops,
                    "arr_delete_comps": arr_del_comps,
                    "ll_delete_comps": ll_del_comps,
                    "arr_lookup_ms": round(arr_lookup_timer.elapsed_ms, 3),
                    "ll_lookup_ms": round(ll_lookup_timer.elapsed_ms, 3),
                    "arr_lookup_comps": arr_lookup_comps,
                    "ll_lookup_comps": ll_lookup_comps,
                    "claim_sample_size": len(claim_ids),
                    "lookup_sample_size": len(target_ids),
                }
            )

    summary = {
        "rows": rows,
        "overflow_verified": overflow_verified,
        "total_elapsed_ms": round(total_timer.elapsed_ms, 2),
    }
    telemetry = OperationTelemetry(
        operation_name=f"Scaling Benchmark Suite (N={list(sizes)})",
        clo_tag="CLO1 & CLO2",
        dsa_module="core_dsa/benchmark.py",
        data_structure="FixedCapacityArray vs. UnclaimedInventoryList",
        time_complexity="O(n^2) bulk front-insert vs. O(n)",
        space_complexity="O(capacity) static vs. O(n) dynamic",
        comparisons=sum(int(r["arr_lookup_comps"]) + int(r["ll_lookup_comps"]) for r in rows),
        mutations=sum(int(r["arr_insert_shifts"]) + int(r["arr_delete_shifts"]) for r in rows),
        mutation_label="total array shifts",
        elapsed_ms=total_timer.elapsed_ms,
        elapsed_us=total_timer.elapsed_us,
        trace=[f"Completed benchmarks for N={list(sizes)} in {total_timer.elapsed_ms:.1f} ms."],
        notes="Demonstrates O(n) manual array shifts & wasted pre-allocated slots vs. O(1) linked pointer ops.",
    )
    return OperationResult(value=summary, telemetry=telemetry)
