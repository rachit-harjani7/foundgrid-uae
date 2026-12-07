"""Page 1: Command Center & Intake (Circular LL Urgent Alert Ticker + Atomic Intake)."""

from __future__ import annotations

import html

import streamlit as st

from core_dsa.models import ALL_CATEGORIES, HIGH_PRIORITY_CATEGORIES
from services.registry import FoundGridRegistry
from ui.clo_inspector import render_clo_inspector
from ui.visualizers import render_circular_ll_svg, render_singly_ll_svg


def render_command_center(registry: FoundGridRegistry) -> None:
    """Render Page 1: Rotating Circular Urgent Ticker, KPIs, and Found Item Intake."""
    st.markdown(
        """
        <div class="fg-hero">
            <div class="fg-hero-title">FoundGrid Command Center &amp; Live Intake</div>
            <div class="fg-hero-sub">
                Cross-Venue City-Wide Lost &amp; Found Registry — Unified Security Desk Broadcast &amp; Multi-Structure Intake
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------------------------------------------------
    # 1. Live Rotating Circular Linked List Urgent Alert Banner (CLO4)
    # ------------------------------------------------------------------
    active_alert = registry.priority_ticker.get_current_alert()
    ring_size = len(registry.priority_ticker)

    banner_col, ctrl_col = st.columns([4.2, 1.3], vertical_alignment="center")
    with banner_col:
        if active_alert is not None:
            st.markdown(
                f"""
                <div class="fg-ticker-banner">
                    <div>
                        <span class="fg-ticker-pill">URGENT BROADCAST · CIRCULAR LL ({ring_size} IN RING)</span>
                        <span style="font-size:0.8rem; color:#fecaca;">
                            tail.next == head: <strong>{registry.priority_ticker.verify_circular_invariant()}</strong>
                        </span>
                    </div>
                    <div class="fg-ticker-title">
                        Report #{active_alert.report_id} — {html.escape(active_alert.title)} ({html.escape(active_alert.category)})
                    </div>
                    <div class="fg-ticker-meta">
                        Holding Venue: <strong>{html.escape(active_alert.venue_name)}</strong> ·
                        Locker: <strong>{html.escape(active_alert.storage_locker)}</strong> ·
                        Priority Score: <strong>{active_alert.priority_score}/100</strong> ·
                        Logged: {html.escape(active_alert.date_found)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.info("No urgent alerts currently rotating in the Circular Linked List ticker.")

    with ctrl_col:
        if st.button(
            "Next Alert (Rotate Ring)",
            use_container_width=True,
            type="primary",
            disabled=(ring_size == 0),
        ):
            registry.rotate_priority_alert()
            st.rerun()

        if st.button(
            "Mark Alert Recovered",
            use_container_width=True,
            disabled=(active_alert is None),
            help="Removes active urgent item from Circular Ticker, Singly LL, and BST while preserving tail.next == head.",
        ):
            assert active_alert is not None
            registry.claim_and_close_item(
                active_alert.report_id,
                officer_name="Command Desk",
                notes="Recovered directly from urgent broadcast ticker.",
            )
            st.toast(f"Recovered Report #{active_alert.report_id} and re-linked circular ring!")
            st.rerun()

    with st.expander("Visualize Circular Linked List Ring (tail.next -> head)", expanded=True):
        ring_svg = render_circular_ll_svg(registry.priority_ticker.export_ring_nodes())
        st.markdown(ring_svg, unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 2. Live Registry KPI Strip
    # ------------------------------------------------------------------
    kpis = registry.dashboard_kpis()
    c1, c2, c3, c4 = st.columns(4)
    kpi_specs = [
        ("Active Unclaimed", kpis["active_unclaimed"], "Singly LL + BST live nodes"),
        ("Urgent Broadcast Ring", kpis["urgent_alerts"], "Circular LL (Passports/IDs/Med)"),
        ("Connected Venues", kpis["connected_venues"], f"{registry.venue_graph.edge_count()} undirected transit corridors"),
        ("Claim Timelines / BST H", f"{kpis['active_claims']} / H={kpis['bst_height']}", "Doubly LL audits & Tree depth"),
    ]
    for col, (label, val, sub) in zip((c1, c2, c3, c4), kpi_specs):
        with col:
            st.markdown(
                f"""
                <div class="fg-kpi-card">
                    <div class="fg-kpi-label">{html.escape(label)}</div>
                    <div class="fg-kpi-value">{html.escape(str(val))}</div>
                    <div class="fg-kpi-sub">{html.escape(sub)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 3. "Report Found Item" Atomic Multi-Structure Intake Form
    # ------------------------------------------------------------------
    form_col, feed_col = st.columns([1.2, 1.0], gap="large")

    with form_col:
        st.subheader("Report Found Item (Live Desk Intake)")
        st.caption(
            "Submitting inserts simultaneously into **UnclaimedInventoryList** (Singly LL $O(1)$), "
            "**ReportIDBST** ($O(\\log n)$ avg), and **PriorityAlertTicker** (Circular LL $O(1)$) "
            "if Passport/ID, Wallet, or Medical."
        )

        venues = registry.venue_graph.get_all_venues()
        venue_options = {f"{v.venue_id} — {v.name} ({v.zone})": v.venue_id for v in venues}
        suggested_id = registry.next_available_report_id()

        with st.form("intake_found_item_form", clear_on_submit=True):
            f1, f2 = st.columns([1, 2])
            with f1:
                report_id = st.number_input(
                    "Unique Report ID",
                    min_value=1000,
                    max_value=99999,
                    value=int(suggested_id),
                    step=1,
                )
            with f2:
                title = st.text_input(
                    "Item Title",
                    placeholder="e.g., German Biometric Passport or Black Leather Wallet",
                )

            f3, f4 = st.columns(2)
            with f3:
                category = st.selectbox("Category", options=list(ALL_CATEGORIES))
            with f4:
                venue_label = st.selectbox("Found at Venue", options=list(venue_options.keys()))

            f5, f6 = st.columns(2)
            with f5:
                officer = st.text_input("Logging Security Officer", value="Ofc. Amina H.")
            with f6:
                locker = st.text_input("Storage Locker", value="A-12")

            description = st.text_area(
                "Identifying Details / Security Notes",
                placeholder="Color, distinguishing marks, serial suffix, exact platform or gate...",
                height=72,
            )

            submitted = st.form_submit_button("Log Found Item to FoundGrid", type="primary", use_container_width=True)

        if submitted:
            if not title.strip():
                st.error("Please enter an item title before submitting.")
            else:
                try:
                    outcome = registry.submit_found_item(
                        report_id=int(report_id),
                        title=title,
                        category=category,
                        venue_id=venue_options[venue_label],
                        finder_officer=officer,
                        storage_locker=locker,
                        description=description,
                    )
                    st.session_state["last_intake_outcome"] = outcome
                    st.success(
                        f"Logged Report #{outcome['report'].report_id} ({outcome['report'].title})!"
                    )
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

    with feed_col:
        st.subheader("Live Multi-Structure Intake Telemetry")
        last_intake = st.session_state.get("last_intake_outcome")
        if last_intake:
            rep = last_intake["report"]
            sll_t = last_intake["sll_telemetry"]
            bst_t = last_intake["bst_telemetry"]
            cll_t = last_intake["cll_telemetry"]

            st.success(
                f"Last Inserted: **#{rep.report_id} — {rep.title}** "
                f"({'HIGH PRIORITY' if rep.is_high_priority else 'Standard'})"
            )
            st.markdown(
                f"- **Singly LL (`insert_head`):** `{sll_t.time_complexity}` · "
                f"`{sll_t.mutations} pointer ops` · `{sll_t.elapsed_us:.1f} µs`\n"
                f"- **BST (`insert`):** `{bst_t.time_complexity}` · "
                f"`{bst_t.comparisons} comparisons` · `{bst_t.elapsed_us:.1f} µs` · {bst_t.notes}\n"
                + (
                    f"- **Circular Ticker (`add_alert`):** `{cll_t.time_complexity}` · "
                    f"`{cll_t.mutations} pointer ops` · `{cll_t.elapsed_us:.1f} µs`"
                    if cll_t is not None
                    else "- **Circular Ticker:** Skipped (non-urgent category)"
                )
            )
            if last_intake.get("fixed_array_overflowed"):
                st.warning(
                    "Note: The 32-slot `FixedCapacityArray` demo buffer reached capacity and "
                    "rejected this item (`CapacityOverflowError`), while Linked Lists & BST scaled dynamically!"
                )
        else:
            st.info(
                "Submit a found item on the left (try a **Passport / ID**, **Wallet / Purse**, or **Medical** item "
                "to watch it enter the Circular Urgent Alert Ring automatically!)."
            )

        st.markdown("**Most Recent Unclaimed Arrivals (Singly LL Head Preview)**")
        chain_svg = render_singly_ll_svg(
            registry.unclaimed_list.export_chain_preview(limit=4),
            total_size=len(registry.unclaimed_list),
        )
        st.markdown(chain_svg, unsafe_allow_html=True)

        st.caption(
            f"Urgent Categories triggering Circular Ticker: {', '.join(HIGH_PRIORITY_CATEGORIES)}"
        )

    # ------------------------------------------------------------------
    # 4. Persistent CLO Inspector Panel
    # ------------------------------------------------------------------
    render_clo_inspector(
        default_clo="CLO4 & CLO5",
        default_file="core_dsa/circular_linked_list.py",
        default_structure="Circular LL + Singly LL + BST",
        default_big_o="Insert: O(1) LL / O(log n) BST | Rotate: O(1)",
        telemetry=registry.get_telemetry("command_center"),
        expanded=True,
    )
