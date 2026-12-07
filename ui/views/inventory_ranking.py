"""Page 3: Unclaimed Inventory & Ranking (CLO4 Singly LL + CLO3 Bubble vs. Insertion Sort)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core_dsa.models import ALL_CATEGORIES
from services.registry import FoundGridRegistry
from ui.clo_inspector import render_clo_inspector
from ui.visualizers import render_singly_ll_svg


def render_inventory_ranking(registry: FoundGridRegistry) -> None:
    """Render Page 3: Singly Linked List Inventory Chain & Bubble vs. Insertion Sort Arena."""
    st.markdown(
        """
        <div class="fg-hero">
            <div class="fg-hero-title">Unclaimed Inventory &amp; Ranking Arena (CLO4 · CLO3)</div>
            <div class="fg-hero-sub">
                Inspect live Singly Linked List inventory nodes, unlink claimed items in O(1) pointer relinking, and benchmark Bubble Sort vs. Insertion Sort on real security desk logs.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_inv, tab_sort = st.tabs(
        [
            "Singly Linked List Inventory (CLO4)",
            "Bubble Sort vs. Insertion Sort Arena (CLO3)",
        ]
    )

    # ==================================================================
    # TAB 1: CLO4 — Singly Linked List (UnclaimedInventoryList)
    # ==================================================================
    with tab_inv:
        p1, p2 = st.columns([3.2, 1.2], vertical_alignment="bottom")
        with p1:
            st.subheader("Live Singly Linked List Node Chain Preview")
        with p2:
            preview_limit = st.slider("Nodes in SVG Preview", min_value=4, max_value=12, value=7)

        st.markdown(
            render_singly_ll_svg(
                registry.unclaimed_list.export_chain_preview(limit=preview_limit),
                total_size=len(registry.unclaimed_list),
            ),
            unsafe_allow_html=True,
        )

        # Filtering controls powered by UnclaimedInventoryList.filter_items()
        venues = registry.venue_graph.get_all_venues()
        venue_map = {"ALL": "ALL"} | {f"{v.venue_id} — {v.name}": v.venue_id for v in venues}
        f1, f2, f3 = st.columns([1.6, 1.5, 1.6])
        with f1:
            v_choice = st.selectbox("Filter by Venue", options=list(venue_map.keys()))
        with f2:
            c_choice = st.selectbox("Filter by Category", options=["ALL"] + list(ALL_CATEGORIES))
        with f3:
            kw_choice = st.text_input("Filter by Keyword", placeholder="Title or description...")

        filt_res = registry.unclaimed_list.filter_items(
            venue_id=venue_map[v_choice],
            category=c_choice,
            keyword=kw_choice,
        )
        registry.record_telemetry("inventory", filt_res.telemetry)
        filtered_items = filt_res.value

        st.caption(
            f"Singly LL traversal scanned **{filt_res.telemetry.comparisons} node(s)** in "
            f"**{filt_res.telemetry.elapsed_us:.1f} µs** → matched **{len(filtered_items)}** item(s)."
        )

        if filtered_items:
            inv_df = pd.DataFrame(
                [
                    {
                        "Report ID": r.report_id,
                        "Item": r.title,
                        "Category": r.category,
                        "Venue": r.venue_name,
                        "Date Found": r.date_found,
                        "Priority": r.priority_score,
                        "Urgent Ring": "Yes" if r.is_high_priority else "No",
                        "Locker": r.storage_locker,
                        "Officer": r.finder_officer,
                    }
                    for r in filtered_items
                ]
            )
            st.dataframe(inv_df, use_container_width=True, hide_index=True)

            # Live Claim / Unlink action
            st.markdown("**Claim & Remove Item from Active Singly Linked List**")
            cl1, cl2, cl3 = st.columns([2.2, 1.5, 1.1], vertical_alignment="bottom")
            with cl1:
                claim_label = st.selectbox(
                    "Select Item to Claim & Close",
                    options=[
                        f"#{r.report_id} — {r.title} ({r.venue_name})" for r in filtered_items
                    ],
                )
            with cl2:
                officer_name = st.text_input("Releasing Officer", value="Supv. Karim Z.")
            with cl3:
                if st.button("Claim & Unlink Node", type="primary", use_container_width=True):
                    rid = int(claim_label.split(" — ")[0].lstrip("#"))
                    outcome = registry.claim_and_close_item(rid, officer_name=officer_name)
                    sll_t = outcome["sll_telemetry"]
                    st.toast(
                        f"Unlinked #{rid}: {sll_t.comparisons} comparisons, "
                        f"{sll_t.mutations} pointer relink (O(1) unlink)!"
                    )
                    st.rerun()
        else:
            st.info("No unclaimed items match the active Singly LL filters.")

    # ==================================================================
    # TAB 2: CLO3 — Bubble Sort vs. Insertion Sort Arena
    # ==================================================================
    with tab_sort:
        st.subheader("Side-by-Side Ranking Benchmark: Bubble Sort vs. Insertion Sort")
        st.caption(
            "Both algorithms run from scratch on an identical snapshot of active found items "
            "(zero `.sort()` / `sorted()`). Switch between **Nearly Sorted Daily Log** and "
            "**Reversed / Worst-Case Log** to observe Insertion Sort's $O(n)$ adaptive advantage."
        )

        s1, s2, s3 = st.columns([1.6, 1.8, 1.2])
        sort_key_labels = {
            "Match Priority Score": "priority_score",
            "Date Found": "date_found",
            "Category": "category",
        }
        preset_labels = {
            "Nearly Sorted Daily Log (Realistic Desk Arrivals)": "nearly_sorted",
            "Reversed / Worst-Case Log (O(n^2) Stress Test)": "reversed_random",
        }
        with s1:
            chosen_key_label = st.selectbox("Rank Items By", options=list(sort_key_labels.keys()))
        with s2:
            chosen_preset_label = st.selectbox("Dataset Initial Order", options=list(preset_labels.keys()))
        with s3:
            order_dir = st.radio(
                "Direction",
                options=["Descending", "Ascending"],
                index=0 if sort_key_labels[chosen_key_label] == "priority_score" else 1,
                horizontal=True,
            )

        sort_by = sort_key_labels[chosen_key_label]
        preset = preset_labels[chosen_preset_label]
        descending = order_dir == "Descending"

        sort_cmp = registry.run_sort_comparison(
            sort_by=sort_by,
            preset_order=preset,
            descending=descending,
        )
        b_res = sort_cmp["bubble"]
        i_res = sort_cmp["insertion"]
        bt = b_res.telemetry
        it = i_res.telemetry

        # Side-by-side metric comparison cards
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Bubble Comparisons", bt.comparisons)
        k2.metric(
            "Insertion Comparisons",
            it.comparisons,
            delta=f"{it.comparisons - bt.comparisons} vs Bubble",
            delta_color="inverse",
        )
        k3.metric("Bubble Swaps", bt.mutations)
        k4.metric(
            "Insertion Shifts",
            it.mutations,
            delta=f"{it.mutations - bt.mutations} vs Bubble",
            delta_color="inverse",
        )

        # Side-by-side Plotly comparison charts
        ch1, ch2 = st.columns(2)
        with ch1:
            fig_ops = go.Figure(
                data=[
                    go.Bar(
                        name="Bubble Sort (Early-Exit)",
                        x=["Comparisons", "Swaps / Shifts"],
                        y=[bt.comparisons, bt.mutations],
                        marker_color="#f97316",
                        text=[bt.comparisons, bt.mutations],
                        textposition="auto",
                    ),
                    go.Bar(
                        name="Insertion Sort",
                        x=["Comparisons", "Swaps / Shifts"],
                        y=[it.comparisons, it.mutations],
                        marker_color="#10b981",
                        text=[it.comparisons, it.mutations],
                        textposition="auto",
                    ),
                ]
            )
            fig_ops.update_layout(
                title="Exact Operation Counts (Lower is Better)",
                barmode="group",
                template="plotly_dark",
                height=310,
                margin=dict(l=20, r=20, t=46, b=20),
                legend=dict(orientation="h", yanchor="bottom", y=1.02),
            )
            st.plotly_chart(fig_ops, use_container_width=True)

        with ch2:
            fig_time = go.Figure(
                data=[
                    go.Bar(
                        x=["Bubble Sort", "Insertion Sort"],
                        y=[round(bt.elapsed_us, 2), round(it.elapsed_us, 2)],
                        marker_color=["#f97316", "#10b981"],
                        text=[f"{bt.elapsed_us:.1f} µs", f"{it.elapsed_us:.1f} µs"],
                        textposition="auto",
                    )
                ]
            )
            fig_time.update_layout(
                title="Measured Execution Time (µs)",
                yaxis_title="Microseconds (µs)",
                template="plotly_dark",
                height=310,
                margin=dict(l=20, r=20, t=46, b=20),
            )
            st.plotly_chart(fig_time, use_container_width=True)

        if preset == "nearly_sorted":
            st.success(
                f"**CLO3 Insight (Nearly Sorted Log):** Insertion Sort required only "
                f"**{it.comparisons} comparisons** and **{it.mutations} shifts** vs. Bubble Sort's "
                f"**{bt.comparisons} comparisons** and **{bt.mutations} swaps** because Insertion Sort "
                "terminates each inner loop as soon as the ordered prefix condition holds — $O(n)$ adaptive behavior."
            )
        else:
            st.info(
                f"**CLO3 Insight (Reversed Worst-Case):** Both algorithms degrade to $O(n^2)$ "
                f"comparisons ({bt.comparisons} vs. {it.comparisons}), yet Insertion Sort still avoids "
                "3-assignment swap overhead by shifting elements cleanly into place."
            )

        with st.expander("View Pass-by-Pass Trace & Ranked Output Table", expanded=False):
            t1, t2 = st.columns(2)
            with t1:
                st.markdown("**Bubble Sort Trace**")
                for line in bt.trace:
                    st.code(line, language="text")
            with t2:
                st.markdown("**Insertion Sort Trace**")
                for line in it.trace:
                    st.code(line, language="text")

            ranked_df = pd.DataFrame(
                [
                    {
                        "Rank": idx + 1,
                        "Report ID": r.report_id,
                        "Item": r.title,
                        "Category": r.category,
                        "Date Found": r.date_found,
                        "Priority": r.priority_score,
                        "Venue": r.venue_name,
                    }
                    for idx, r in enumerate(i_res.value)
                ]
            )
            st.dataframe(ranked_df, use_container_width=True, hide_index=True)

    render_clo_inspector(
        default_clo="CLO4 & CLO3",
        default_file="core_dsa/singly_linked_list.py & core_dsa/sorting.py",
        default_structure="UnclaimedInventoryList + Bubble/Insertion Sort",
        default_big_o="SLL Insert Head: O(1) | Sort: O(n^2) vs O(n) nearly-sorted",
        telemetry=registry.get_telemetry("inventory"),
        expanded=True,
    )
