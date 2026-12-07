"""Page 2: Commute Search (CLO5 — Undirected City Venue Graph + Outward BFS)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core_dsa.models import ALL_CATEGORIES
from services.registry import FoundGridRegistry
from ui.clo_inspector import render_clo_inspector
from ui.visualizers import render_venue_graph_svg


def render_commute_search(registry: FoundGridRegistry) -> None:
    """Render Page 2: Hop-ring BFS City Venue Map, Queue Trace, and Ranked Matches."""
    st.markdown(
        """
        <div class="fg-hero">
            <div class="fg-hero-title">Commute Outward Search — City Venue Graph &amp; BFS (CLO5)</div>
            <div class="fg-hero-sub">
                Select your Last Known Venue to radiate outward level-by-level (Hop 0 → Hop 1 → Hop 2...) using our from-scratch Adjacency-List Graph and pointer-based CustomQueue.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    venues = registry.venue_graph.get_all_venues()
    venue_label_to_id = {f"{v.venue_id} — {v.name} ({v.zone})": v.venue_id for v in venues}
    venue_labels = list(venue_label_to_id.keys())

    # ------------------------------------------------------------------
    # 1. Search Controls
    # ------------------------------------------------------------------
    c1, c2, c3, c4 = st.columns([2.2, 1.4, 1.5, 1.0])
    with c1:
        selected_label = st.selectbox(
            "Last Known Venue (BFS Origin · Hop 0)",
            options=venue_labels,
            index=0,
        )
    with c2:
        category = st.selectbox(
            "Category Filter",
            options=["ALL"] + list(ALL_CATEGORIES),
        )
    with c3:
        keyword = st.text_input(
            "Keyword Filter (optional)",
            placeholder="e.g., passport, wallet, macbook...",
        )
    with c4:
        max_hop_choice = st.selectbox(
            "Max Hop Radius",
            options=["All Hops", 1, 2, 3, 4],
            index=0,
        )

    start_venue_id = venue_label_to_id[selected_label]
    max_hops = None if max_hop_choice == "All Hops" else int(max_hop_choice)

    bfs_result = registry.run_commute_bfs(
        start_venue_id=start_venue_id,
        category_filter=category,
        keyword_filter=keyword,
        max_hops=max_hops,
    )
    data = bfs_result.value
    telemetry = bfs_result.telemetry
    ranked_matches = data["ranked_matches"]

    # Optional shortest-path highlight selector
    highlight_path_ids = None
    if ranked_matches:
        path_options = ["None (Show Hop Rings Only)"] + [
            f"#{m['report'].report_id} — {m['report'].title} ({m['report'].venue_name}, Hop {m['hop_distance']})"
            for m in ranked_matches
        ]
        chosen_hl = st.selectbox(
            "Highlight Shortest Commute Corridor Path to Matched Item (via BFS parent_map)",
            options=path_options,
        )
        if chosen_hl != path_options[0]:
            idx = path_options.index(chosen_hl) - 1
            highlight_path_ids = ranked_matches[idx]["commute_path_ids"]

    # ------------------------------------------------------------------
    # 2. Color-Coded Hop-Ring City Venue SVG Map
    # ------------------------------------------------------------------
    geometry = registry.venue_graph.export_graph_geometry(
        hop_map=data["hop_map"],
        item_counts=registry.venue_item_counts(),
    )
    st.markdown(
        render_venue_graph_svg(
            geometry,
            start_venue_id=start_venue_id,
            highlight_path_ids=highlight_path_ids,
        ),
        unsafe_allow_html=True,
    )

    # ------------------------------------------------------------------
    # 3. BFS Hop Rings & Queue Visited-Order Telemetry
    # ------------------------------------------------------------------
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Venues Explored", f"{len(data['visited_order'])} / {len(venues)}")
    m2.metric("Hop Rings Discovered", len(data["hop_rings"]))
    m3.metric("Matching Found Items", len(ranked_matches))
    m4.metric("Queue Ops / Edge Checks", f"{telemetry.mutations} / {telemetry.comparisons}")

    ring_cols = st.columns(max(1, len(data["hop_rings"])))
    for col, (hop_num, vids) in zip(ring_cols, data["hop_rings"].items()):
        venue_names = [registry.venue_graph.get_venue(v).name for v in vids]
        with col:
            st.markdown(f"**Hop {hop_num}**")
            for vname in venue_names:
                st.caption(f"• {vname}")

    with st.expander("Inspect Live BFS Traversal Order & CustomQueue Snapshots", expanded=False):
        visited_names = [
            f"{i + 1}. {registry.venue_graph.get_venue(vid).name} (Hop {data['hop_map'][vid]})"
            for i, vid in enumerate(data["visited_order"])
        ]
        st.markdown("**Visited Order:** " + " → ".join(visited_names))
        trace_df = pd.DataFrame(
            [
                {
                    "Step": step["step"],
                    "Dequeued Venue": step["dequeued_name"],
                    "Hop": step["hop"],
                    "Newly Enqueued Neighbors": ", ".join(step["enqueued_neighbors"]) or "—",
                    "CustomQueue After Step": ", ".join(step["queue_after"]) or "[empty]",
                }
                for step in data["bfs_steps"]
            ]
        )
        st.dataframe(trace_df, use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # 4. Ranked Matching Found Items (Hop Distance ASC, Priority DESC)
    # ------------------------------------------------------------------
    st.subheader(f"Matching Found Items Ranked by Hop Distance & Priority ({len(ranked_matches)})")
    if ranked_matches:
        match_rows = []
        for entry in ranked_matches:
            rep = entry["report"]
            match_rows.append(
                {
                    "Hop": f"Hop {entry['hop_distance']}",
                    "Report ID": rep.report_id,
                    "Item": rep.title,
                    "Category": rep.category,
                    "Priority": f"{rep.priority_score}/100" + (" 🔴" if rep.is_high_priority else ""),
                    "Holding Venue": rep.venue_name,
                    "Locker": rep.storage_locker,
                    "Shortest Commute Path": " → ".join(entry["commute_path_names"]),
                }
            )
        st.dataframe(pd.DataFrame(match_rows), use_container_width=True, hide_index=True)

        # Quick action to open a Doubly LL Claim Timeline for a matched item
        q1, q2 = st.columns([3, 1.2], vertical_alignment="bottom")
        with q1:
            claim_target_label = st.selectbox(
                "Open Verification Claim for a Matched Item",
                options=[
                    f"#{m['report'].report_id} — {m['report'].title} ({m['report'].venue_name})"
                    for m in ranked_matches
                ],
            )
        with q2:
            if st.button("Open Claim Timeline", type="primary", use_container_width=True):
                target_id = int(claim_target_label.split(" — ")[0].lstrip("#"))
                tl = registry.open_claim_timeline(
                    report_id=target_id,
                    officer_name="BFS Match Desk",
                    initial_note=f"Matched via BFS outward search from {selected_label}.",
                )
                st.success(
                    f"Opened Claim **{tl.claim_id}** for Report #{target_id}! "
                    "Switch to **Page 5 (Claim Timeline)** to step forward/backward."
                )
    else:
        st.warning("No unclaimed items match the current venue radius and filters.")

    render_clo_inspector(
        default_clo="CLO5",
        default_file="core_dsa/venue_graph.py",
        default_structure="Undirected Adjacency-List Graph + CustomQueue BFS",
        default_big_o="Time: O(V + E) | Space: O(V)",
        telemetry=telemetry,
        expanded=True,
    )
