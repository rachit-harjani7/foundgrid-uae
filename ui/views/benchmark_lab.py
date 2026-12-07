"""Page 6: Complexity & Benchmark Lab (CLO1 & CLO2 — Fixed Array vs. Linked List)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core_dsa.benchmark import generate_synthetic_reports, run_scaling_benchmarks
from core_dsa.fixed_array import CapacityOverflowError, FixedCapacityArray
from services.registry import FoundGridRegistry
from ui.clo_inspector import render_clo_inspector


def _render_slot_buffer_html(slots: list[int | None]) -> str:
    """Render a compact visual grid of pre-allocated contiguous static array slots."""
    cells: list[str] = []
    for idx, val in enumerate(slots):
        if val is not None:
            bg, border, fg, label = "#0c4a6e", "#38bdf8", "#f8fafc", f"#{val}"
        else:
            bg, border, fg, label = "#1e293b", "#475569", "#64748b", "None"
        cells.append(
            f'<div style="background:{bg}; border:1px solid {border}; border-radius:6px; '
            f'padding:4px 6px; text-align:center; font-family:monospace; font-size:11px; color:{fg};">'
            f'<div style="font-size:9px; color:#94a3b8;">[{idx}]</div>{label}</div>'
        )
    return (
        '<div style="display:grid; grid-template-columns:repeat(8, minmax(0, 1fr)); '
        'gap:6px; margin:0.5rem 0 0.8rem 0;">'
        + "".join(cells)
        + "</div>"
    )


def render_benchmark_lab(registry: FoundGridRegistry) -> None:
    """Render Page 6: FixedCapacityArray Inspector & Live 100/1,000/5,000 Stress-Test Lab."""
    st.markdown(
        """
        <div class="fg-hero">
            <div class="fg-hero-title">Complexity &amp; Benchmark Lab (CLO1 &amp; CLO2)</div>
            <div class="fg-hero-sub">
                Empirically prove why static pre-allocated arrays break down under unpredictable lost-and-found volume compared to dynamic Linked Lists across 100, 1,000, and 5,000 live reports.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------------------------------------------------
    # 1. Honest Static Array (`FixedCapacityArray`) Slot & Overflow Inspector
    # ------------------------------------------------------------------
    st.subheader("1. Honest Static Array Inspector (`[None] * capacity`)")
    mem = registry.fixed_array_demo.memory_stats()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Allocated Capacity", mem["allocated_capacity"])
    k2.metric("Logical Size", mem["logical_size"])
    k3.metric("Wasted Pre-Allocated Slots", mem["wasted_slots"])
    k4.metric("Memory Utilization", f"{mem['utilization_pct']}%")

    with st.expander("Inspect Contiguous Static Buffer Slots (Occupied vs. Wasted `None` Slots)", expanded=True):
        st.markdown(
            _render_slot_buffer_html(registry.fixed_array_demo.slot_snapshot()),
            unsafe_allow_html=True,
        )
        ov_col1, ov_col2 = st.columns([1.4, 2.2], vertical_alignment="center")
        with ov_col1:
            if st.button("Simulate CapacityOverflowError (5-Slot Cap)", use_container_width=True):
                demo_arr = FixedCapacityArray(capacity=5)
                sample_six = generate_synthetic_reports(6, start_id=5001)
                for i in range(5):
                    demo_arr.append(sample_six[i])
                try:
                    demo_arr.append(sample_six[5])
                except CapacityOverflowError as exc:
                    st.session_state["overflow_demo_error"] = str(exc)
        with ov_col2:
            if "overflow_demo_error" in st.session_state:
                st.error(f"**Caught Exception:** `{st.session_state['overflow_demo_error']}`")
            else:
                st.caption(
                    "Click to insert 6 daily reports into a 5-slot `FixedCapacityArray` and trigger "
                    "a strict `CapacityOverflowError` — proving why static capacity guesses fail."
                )

    st.divider()

    # ------------------------------------------------------------------
    # 2. Live 100 / 1,000 / 5,000 Stress-Test Runner
    # ------------------------------------------------------------------
    st.subheader("2. Live Scaling Stress Test: 100 vs. 1,000 vs. 5,000 Reports")

    ctrl1, ctrl2 = st.columns([2.0, 1.4], vertical_alignment="bottom")
    with ctrl1:
        fixed_cap = st.slider(
            "Static Array Pre-Allocated Peak Capacity (to hold up to 5,000+ daily reports)",
            min_value=5000,
            max_value=10000,
            value=6000,
            step=500,
        )
    with ctrl2:
        run_clicked = st.button(
            "Run Live Stress Test (100 · 1,000 · 5,000)",
            type="primary",
            use_container_width=True,
        )

    if run_clicked or "last_benchmark_result" not in st.session_state:
        with st.spinner("Running live pure-Python benchmarks on 100, 1,000, and 5,000 reports..."):
            bench_res = run_scaling_benchmarks(
                sizes=(100, 1000, 5000),
                fixed_capacity=fixed_cap,
            )
            st.session_state["last_benchmark_result"] = bench_res
            registry.record_telemetry("benchmark_lab", bench_res.telemetry)

    bench_res = st.session_state["last_benchmark_result"]
    rows = bench_res.value["rows"]
    total_ms = bench_res.value["total_elapsed_ms"]

    st.success(
        f"Measured live in **{total_ms:.1f} ms** across **N = 100, 1,000, 5,000** · "
        f"`CapacityOverflowError` guardrail verified: **{bench_res.value['overflow_verified']}**"
    )

    # Measured Results Table
    df_results = pd.DataFrame(
        [
            {
                "Reports (N)": r["n"],
                "Fixed Arr Insert (ms)": r["arr_insert_ms"],
                "Linked List Insert (ms)": r["ll_insert_ms"],
                "Arr Insert Shifts": f"{r['arr_insert_shifts']:,}",
                "LL Pointer Ops": f"{r['ll_insert_ptr_ops']:,}",
                "Arr Claim Shifts (60)": f"{r['arr_delete_shifts']:,}",
                "LL Claim Relinks (60)": r["ll_delete_ptr_ops"],
                "Arr Wasted Slots": f"{r['arr_wasted_slots']:,}",
                "Arr Utilization %": f"{r['arr_utilization_pct']}%",
                "Lookup Comps (60)": f"{r['arr_lookup_comps']:,}",
            }
            for r in rows
        ]
    )
    st.dataframe(df_results, use_container_width=True, hide_index=True)

    # 2x2 Side-by-Side Plotly Scaling Charts
    ns = [r["n"] for r in rows]
    ch1, ch2 = st.columns(2)
    with ch1:
        fig_ins = go.Figure()
        fig_ins.add_trace(
            go.Scatter(
                x=ns,
                y=[r["arr_insert_ms"] for r in rows],
                mode="lines+markers+text",
                name="FixedCapacityArray (Front Insert · O(n) shifts/item)",
                line=dict(color="#ef4444", width=3),
                marker=dict(size=9),
                text=[f"{r['arr_insert_ms']:.1f} ms" for r in rows],
                textposition="top center",
            )
        )
        fig_ins.add_trace(
            go.Scatter(
                x=ns,
                y=[r["ll_insert_ms"] for r in rows],
                mode="lines+markers+text",
                name="UnclaimedInventoryList (Head Insert · O(1)/item)",
                line=dict(color="#10b981", width=3),
                marker=dict(size=9),
                text=[f"{r['ll_insert_ms']:.1f} ms" for r in rows],
                textposition="bottom center",
            )
        )
        fig_ins.update_layout(
            title="A. Bulk Front Insertion Runtime (ms)",
            xaxis_title="Number of Reports (N)",
            yaxis_title="Elapsed Time (ms)",
            template="plotly_dark",
            height=330,
            margin=dict(l=20, r=20, t=48, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.32),
        )
        st.plotly_chart(fig_ins, use_container_width=True)

    with ch2:
        fig_del = go.Figure(
            data=[
                go.Bar(
                    name="Fixed Array Manual Shifts (O(n)/claim)",
                    x=[str(n) for n in ns],
                    y=[r["arr_delete_shifts"] for r in rows],
                    marker_color="#f97316",
                    text=[f"{r['arr_delete_shifts']:,}" for r in rows],
                    textposition="auto",
                ),
                go.Bar(
                    name="Linked List Pointer Relinks (O(1)/claim)",
                    x=[str(n) for n in ns],
                    y=[r["ll_delete_ptr_ops"] for r in rows],
                    marker_color="#10b981",
                    text=[str(r["ll_delete_ptr_ops"]) for r in rows],
                    textposition="auto",
                ),
            ]
        )
        fig_del.update_layout(
            title="B. Structural Claiming Cost (60 Claims: Shifts vs. Relinks)",
            xaxis_title="Active Registry Size (N)",
            yaxis_title="Structural Mutations (log-free count)",
            barmode="group",
            template="plotly_dark",
            height=330,
            margin=dict(l=20, r=20, t=48, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.32),
        )
        st.plotly_chart(fig_del, use_container_width=True)

    ch3, ch4 = st.columns(2)
    with ch3:
        fig_mem = go.Figure(
            data=[
                go.Bar(
                    name="Occupied Array Slots",
                    x=[str(n) for n in ns],
                    y=ns,
                    marker_color="#38bdf8",
                ),
                go.Bar(
                    name="Wasted Pre-Allocated Array Slots",
                    x=[str(n) for n in ns],
                    y=[r["arr_wasted_slots"] for r in rows],
                    marker_color="#ef4444",
                    text=[f"{r['arr_wasted_slots']:,} wasted" for r in rows],
                    textposition="auto",
                ),
            ]
        )
        fig_mem.update_layout(
            title=f"C. Static Array Memory Waste (Pre-Allocated Cap = {rows[0]['fixed_capacity']:,})",
            xaxis_title="Actual Daily Reports (N)",
            yaxis_title="Allocated Buffer Slots",
            barmode="stack",
            template="plotly_dark",
            height=320,
            margin=dict(l=20, r=20, t=48, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.32),
        )
        st.plotly_chart(fig_mem, use_container_width=True)

    with ch4:
        fig_lkp = go.Figure()
        fig_lkp.add_trace(
            go.Scatter(
                x=ns,
                y=[r["arr_lookup_ms"] for r in rows],
                mode="lines+markers",
                name="Fixed Array Linear Lookup (ms)",
                line=dict(color="#60a5fa", width=3),
            )
        )
        fig_lkp.add_trace(
            go.Scatter(
                x=ns,
                y=[r["ll_lookup_ms"] for r in rows],
                mode="lines+markers",
                name="Linked List Traversal Lookup (ms)",
                line=dict(color="#a855f7", width=3, dash="dot"),
            )
        )
        fig_lkp.update_layout(
            title="D. Unsorted Lookup Runtime (60 Queries · Both O(n) -> Motivates CLO5 BST)",
            xaxis_title="Active Registry Size (N)",
            yaxis_title="Elapsed Time (ms)",
            template="plotly_dark",
            height=320,
            margin=dict(l=20, r=20, t=48, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.32),
        )
        st.plotly_chart(fig_lkp, use_container_width=True)

    # ------------------------------------------------------------------
    # 3. Theoretical Big-O Complexity Comparison Summary Table
    # ------------------------------------------------------------------
    st.subheader("3. Theoretical Big-O Summary Table (CLO1 & CLO2)")
    big_o_df = pd.DataFrame(
        [
            {
                "Operation": "Insert New Arrival at Front (Most-Recent Log)",
                "FixedCapacityArray": "O(n) — manual rightward shifts + overflow risk",
                "UnclaimedInventoryList (Singly LL)": "O(1) — 2 pointer assignments, dynamic allocation",
                "ReportIDBST (CLO5 Index)": "O(log n) avg / O(n) worst — 0 shifts",
            },
            {
                "Operation": "Structural Deletion / Item Claiming (Once Located)",
                "FixedCapacityArray": "O(n) — manual leftward shifts",
                "UnclaimedInventoryList (Singly LL)": "O(1) — single prev.next pointer relink",
                "ReportIDBST (CLO5 Index)": "O(log n) avg — 3-case pointer update",
            },
            {
                "Operation": "Lookup by Report ID",
                "FixedCapacityArray": "O(n) unsorted / O(log n) if kept sorted",
                "UnclaimedInventoryList (Singly LL)": "O(n) sequential pointer walk",
                "ReportIDBST (CLO5 Index)": "O(log n) avg dynamic key lookup",
            },
            {
                "Operation": "Memory Footprint & Capacity Flexibility",
                "FixedCapacityArray": "O(capacity) — wasted slots when quiet, overflows when busy",
                "UnclaimedInventoryList (Singly LL)": "O(n) — exact node allocation, zero wasted slots",
                "ReportIDBST (CLO5 Index)": "O(n) — exact node allocation",
            },
        ]
    )
    st.dataframe(big_o_df, use_container_width=True, hide_index=True)

    render_clo_inspector(
        default_clo="CLO1 & CLO2",
        default_file="core_dsa/fixed_array.py & core_dsa/benchmark.py",
        default_structure="FixedCapacityArray vs. UnclaimedInventoryList",
        default_big_o="Array Shift: O(n) | LL Head Insert / Unlink: O(1)",
        telemetry=bench_res.telemetry,
        expanded=True,
    )
