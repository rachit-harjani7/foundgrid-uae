"""Page 4: Report ID Lookup & BST Inspector (CLO3 Linear/Binary Search + CLO5 BST)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core_dsa.models import ALL_CATEGORIES
from services.registry import FoundGridRegistry
from ui.clo_inspector import render_clo_inspector
from ui.visualizers import render_bst_svg


def render_lookup_bst(registry: FoundGridRegistry) -> None:
    """Render Page 4: Linear vs. Binary vs. BST Search, SVG BST Diagram & 3-Case Delete Workbench."""
    st.markdown(
        """
        <div class="fg-hero">
            <div class="fg-hero-title">Report ID Lookup &amp; Live BST Inspector (CLO3 · CLO5)</div>
            <div class="fg-hero-sub">
                Race Linear Search O(n), Binary Search O(log n), and our live Binary Search Tree side-by-side — inspect the root-to-target path, test 3-case BST deletion, and prove why BST avoids O(n) sorted-array shifting.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    inorder_res = registry.report_bst.inorder_traversal()
    all_ids = [r.report_id for r in inorder_res.value]
    default_id = 1038 if 1038 in all_ids else (all_ids[0] if all_ids else 1050)

    # ------------------------------------------------------------------
    # 1. Side-by-Side Search Race (Linear vs. Binary vs. BST)
    # ------------------------------------------------------------------
    st.subheader("1. Side-by-Side Report ID Search Race (CLO3 + CLO5)")

    q_col, b1, b2, b3 = st.columns([1.8, 1.0, 1.0, 1.0], vertical_alignment="bottom")
    if "lookup_target_id" not in st.session_state:
        st.session_state["lookup_target_id"] = default_id

    with b1:
        if st.button("Preset: Mid (#1038)", use_container_width=True):
            st.session_state["lookup_target_id"] = 1038
    with b2:
        deep_id = all_ids[-1] if all_ids else 1097
        if st.button(f"Preset: Deep (#{deep_id})", use_container_width=True):
            st.session_state["lookup_target_id"] = deep_id
    with b3:
        if st.button("Preset: Miss (#9999)", use_container_width=True):
            st.session_state["lookup_target_id"] = 9999

    with q_col:
        target_id = int(
            st.number_input(
                "Query Report ID",
                min_value=1,
                max_value=99999,
                value=int(st.session_state["lookup_target_id"]),
                step=1,
            )
        )
        st.session_state["lookup_target_id"] = target_id

    cmp_res = registry.compare_id_searches(target_id)
    lin_r = cmp_res["linear"]
    bin_r = cmp_res["binary"]
    bst_r = cmp_res["bst"]
    bst_path = bst_r.telemetry.trace[0]["path"] if bst_r.telemetry.trace else []

    if bst_r.value is not None:
        item = bst_r.value
        st.success(
            f"**MATCH FOUND — Report #{item.report_id}:** {item.title} "
            f"({item.category}) · Held at **{item.venue_name}** (Locker `{item.storage_locker}`) · "
            f"Priority `{item.priority_score}/100`"
        )
    else:
        st.warning(
            f"**SEARCH MISS — Report #{target_id} not in active registry.** "
            f"Notice how Linear Search had to inspect all **{lin_r.telemetry.comparisons}** items "
            f"while Binary Search terminated in **{bin_r.telemetry.comparisons}** steps and BST in "
            f"**{bst_r.telemetry.comparisons}** steps!"
        )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric(
            "Linear Search — O(n)",
            f"{lin_r.telemetry.comparisons} comparisons",
            delta=f"{lin_r.telemetry.elapsed_us:.1f} µs",
            delta_color="off",
        )
        st.caption(lin_r.telemetry.notes)
    with c2:
        st.metric(
            "Binary Search (Sorted Copy) — O(log n)",
            f"{bin_r.telemetry.comparisons} comparisons",
            delta=f"{bin_r.telemetry.elapsed_us:.1f} µs",
            delta_color="off",
        )
        st.caption(bin_r.telemetry.notes)
    with c3:
        st.metric(
            "Live ReportIDBST — O(log n) avg",
            f"{bst_r.telemetry.comparisons} comparisons",
            delta=f"{bst_r.telemetry.elapsed_us:.1f} µs",
            delta_color="off",
        )
        st.caption(bst_r.telemetry.notes)

    tr1, tr2 = st.columns([1.35, 1.0])
    with tr1:
        st.markdown("**Binary Search Step-by-Step Trace (`low` / `mid` / `high`)**")
        if bin_r.telemetry.trace:
            st.dataframe(
                pd.DataFrame(bin_r.telemetry.trace),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.caption("Empty dataset — 0 iterations.")
    with tr2:
        st.markdown("**BST Root-to-Target Traversal Path**")
        path_str = " → ".join(f"#{pid}" for pid in bst_path) if bst_path else "Empty Tree"
        st.code(path_str, language="text")
        steps = bst_r.telemetry.trace[0].get("steps", []) if bst_r.telemetry.trace else []
        for s in steps:
            st.caption(f"• {s}")

    st.divider()

    # ------------------------------------------------------------------
    # 2. Live Interactive BST Diagram & 3-Case Deletion Workbench (CLO5)
    # ------------------------------------------------------------------
    st.subheader("2. Live Binary Search Tree Diagram & 3-Case Delete Workbench (CLO5)")

    tree_layout = registry.report_bst.export_tree_layout()
    st.markdown(
        render_bst_svg(tree_layout, highlighted_path=bst_path),
        unsafe_allow_html=True,
    )

    last_bst_msg = st.session_state.get("last_bst_action_msg")
    if last_bst_msg:
        st.info(last_bst_msg)

    examples = registry.report_bst.find_deletion_case_examples()
    st.markdown("**1-Click Textbook BST Deletion Case Demos** *(synchronizes BST + Singly LL + Circular Ticker)*")
    d1, d2, d3 = st.columns(3)

    with d1:
        leaf_id = examples["leaf"]
        if st.button(
            f"Delete Case 1: Leaf (#{leaf_id})" if leaf_id else "No Leaf Available",
            use_container_width=True,
            disabled=(leaf_id is None),
        ):
            out = registry.claim_and_close_item(int(leaf_id), officer_name="BST Workbench")
            st.session_state["last_bst_action_msg"] = out["bst_telemetry"].notes
            st.rerun()

    with d2:
        one_id = examples["one_child"]
        if st.button(
            f"Delete Case 2: 1-Child (#{one_id})" if one_id else "No 1-Child Node",
            use_container_width=True,
            disabled=(one_id is None),
        ):
            out = registry.claim_and_close_item(int(one_id), officer_name="BST Workbench")
            st.session_state["last_bst_action_msg"] = out["bst_telemetry"].notes
            st.rerun()

    with d3:
        two_id = examples["two_children"]
        if st.button(
            f"Delete Case 3: 2-Children (#{two_id})" if two_id else "No 2-Child Node",
            use_container_width=True,
            disabled=(two_id is None),
        ):
            out = registry.claim_and_close_item(int(two_id), officer_name="BST Workbench")
            st.session_state["last_bst_action_msg"] = out["bst_telemetry"].notes
            st.rerun()

    # Manual BST Insert & Delete controls
    m_ins, m_del = st.columns(2, gap="large")
    with m_ins:
        with st.form("bst_quick_insert_form", clear_on_submit=True):
            st.markdown("**Insert Custom Node into Live BST**")
            i1, i2 = st.columns([1, 1.5])
            with i1:
                new_id = st.number_input(
                    "New Report ID",
                    min_value=1000,
                    max_value=99999,
                    value=int(registry.next_available_report_id()),
                    step=1,
                )
            with i2:
                new_title = st.text_input("Item Title", value="Commuter Smartwatch")
            new_cat = st.selectbox("Category", options=list(ALL_CATEGORIES), index=3)
            if st.form_submit_button("Insert into BST & Registry", use_container_width=True):
                try:
                    out = registry.submit_found_item(
                        report_id=int(new_id),
                        title=new_title or f"Item #{int(new_id)}",
                        category=new_cat,
                        venue_id="V05",
                    )
                    st.session_state["lookup_target_id"] = int(new_id)
                    st.session_state["last_bst_action_msg"] = out["bst_telemetry"].notes
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

    with m_del:
        with st.form("bst_quick_delete_form"):
            st.markdown("**Delete Any Node by Report ID**")
            del_choice = st.selectbox(
                "Select Active Report ID to Delete",
                options=all_ids if all_ids else [0],
            )
            if st.form_submit_button(
                "Delete Selected Node from BST",
                use_container_width=True,
                disabled=(not all_ids),
            ):
                out = registry.claim_and_close_item(int(del_choice), officer_name="BST Workbench")
                st.session_state["last_bst_action_msg"] = out["bst_telemetry"].notes
                st.rerun()

    # Inorder traversal sorted ascending strip
    with st.expander(f"Inorder Traversal — Sorted Ascending Report IDs ({len(all_ids)} nodes · O(n))", expanded=True):
        st.code("  →  ".join(str(rid) for rid in all_ids) if all_ids else "Empty BST", language="text")

    st.divider()

    # ------------------------------------------------------------------
    # 3. BST vs. Sorted Array Dynamic Live Arrival Comparison Panel
    # ------------------------------------------------------------------
    st.subheader("3. Why Use a BST Over Binary Search on a Sorted Array?")
    st.caption(
        "Binary Search on a sorted array matches BST lookup speed ($O(\\log n)$), **but** every time "
        "a new found item arrives live, keeping a static array sorted requires $O(n)$ manual shifts. "
        "Simulate inserting a new arrival below to compare exact mutations:"
    )

    a1, a2 = st.columns([1.2, 2.2])
    with a1:
        probe_id = int(
            st.number_input(
                "Simulated Incoming Report ID",
                min_value=1,
                max_value=99999,
                value=1001,
                step=1,
                help="Try #1001 (lowest ID -> shifts entire sorted array!) or #1049 (middle ID).",
            )
        )
        arr_cmp = registry.compare_bst_vs_sorted_array_arrival(probe_id)
        arr_t = arr_cmp["sorted_array"].telemetry
        bst_t = arr_cmp["bst"].telemetry

        st.metric("Sorted Fixed Array Shifts", f"{arr_t.mutations} shifts", delta="O(n) structural cost", delta_color="inverse")
        st.metric("BST Pointer Links", f"{bst_t.mutations} pointer link", delta="0 array shifts · O(log n)", delta_color="normal")

    with a2:
        fig_arr = go.Figure(
            data=[
                go.Bar(
                    name="Sorted FixedCapacityArray",
                    x=["Comparisons", "Structural Mutations (Shifts vs Pointer Links)"],
                    y=[arr_t.comparisons, arr_t.mutations],
                    marker_color="#ef4444",
                    text=[arr_t.comparisons, arr_t.mutations],
                    textposition="auto",
                ),
                go.Bar(
                    name="Live ReportIDBST",
                    x=["Comparisons", "Structural Mutations (Shifts vs Pointer Links)"],
                    y=[bst_t.comparisons, bst_t.mutations],
                    marker_color="#10b981",
                    text=[bst_t.comparisons, bst_t.mutations],
                    textposition="auto",
                ),
            ]
        )
        fig_arr.update_layout(
            title=f"Live Arrival Cost for Incoming Report #{probe_id} (n = {arr_cmp['current_n']})",
            barmode="group",
            template="plotly_dark",
            height=290,
            margin=dict(l=20, r=20, t=46, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_arr, use_container_width=True)

    render_clo_inspector(
        default_clo="CLO3 & CLO5",
        default_file="core_dsa/searching.py & core_dsa/bst.py",
        default_structure="Linear/Binary Search + ReportIDBST",
        default_big_o="Linear: O(n) | Binary/BST Avg: O(log n) | BST Insert: 0 shifts",
        telemetry=registry.get_telemetry("lookup_bst"),
        expanded=True,
    )
