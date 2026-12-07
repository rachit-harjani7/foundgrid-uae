"""Page 5: Claim Verification Timeline (CLO4 — Doubly Linked List)."""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from core_dsa.models import VerificationStage
from services.registry import FoundGridRegistry
from ui.clo_inspector import render_clo_inspector
from ui.visualizers import render_doubly_ll_svg

VERIFICATION_STAGES = (
    "Reported Lost",
    "Potential Match Flagged",
    "Security Desk Holding",
    "Owner ID Verified",
    "Supervisor Audit Hold",
    "Claimed & Closed",
)


def render_claim_timeline(registry: FoundGridRegistry) -> None:
    """Render Page 5: Bidirectional Doubly Linked List Claim Verification Timeline."""
    st.markdown(
        """
        <div class="fg-hero">
            <div class="fg-hero-title">Claim Verification Timeline — Doubly Linked List (CLO4)</div>
            <div class="fg-hero-sub">
                Audit and verify ownership claims bidirectionally with O(1) Step Forward (next), Step Backward (prev), O(1) tail stage append, and dispute rollback.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    claim_ids = list(registry.claim_timelines.keys())
    if not claim_ids:
        st.warning("No claim timelines available. Open a claim below or Reset Demo Data.")
        return

    # Default to CLM-202 (disputed MacBook Air positioned mid-timeline so both prev & next work immediately).
    default_idx = claim_ids.index("CLM-202") if "CLM-202" in claim_ids else 0

    sel_col, open_col = st.columns([2.2, 1.5], vertical_alignment="bottom")
    with sel_col:
        claim_options = {
            f"{cid} — Report #{registry.claim_timelines[cid].report_id} ({registry.claim_timelines[cid].item_title})": cid
            for cid in claim_ids
        }
        option_labels = list(claim_options.keys())
        chosen_label = st.selectbox(
            "Select Active Claim Verification Timeline",
            options=option_labels,
            index=default_idx,
        )
        selected_cid = claim_options[chosen_label]

    with open_col:
        with st.popover("Open New Claim from Unclaimed Item", use_container_width=True):
            unclaimed = registry.unclaimed_list.to_list()
            if unclaimed:
                u_opts = {f"#{r.report_id} — {r.title}": r.report_id for r in unclaimed}
                u_pick = st.selectbox("Choose Unclaimed Item", options=list(u_opts.keys()))
                u_officer = st.text_input("Intake Officer", value="Ofc. Rania S.")
                u_note = st.text_input("Opening Note", value="Commuter presented claim ticket.")
                if st.button("Create Doubly LL Timeline", type="primary", use_container_width=True):
                    new_tl = registry.open_claim_timeline(
                        report_id=u_opts[u_pick],
                        officer_name=u_officer,
                        initial_note=u_note,
                    )
                    st.toast(f"Created {new_tl.claim_id}!")
                    st.rerun()
            else:
                st.caption("No unclaimed items available.")

    timeline = registry.claim_timelines[selected_cid]
    nodes = timeline.export_timeline_nodes()
    active_stage = timeline.get_current_stage()

    # ------------------------------------------------------------------
    # 1. Bidirectional Doubly Linked List SVG Diagram
    # ------------------------------------------------------------------
    st.markdown(render_doubly_ll_svg(nodes), unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # 2. Cursor Navigation Controls (Step Backward / Step Forward / Revert)
    # ------------------------------------------------------------------
    can_prev = timeline.current_cursor is not None and timeline.current_cursor.prev is not None
    can_next = timeline.current_cursor is not None and timeline.current_cursor.next is not None

    b1, b2, b3 = st.columns([1.2, 1.2, 1.6])
    with b1:
        if st.button(
            "← Step Backward (prev)",
            use_container_width=True,
            disabled=not can_prev,
        ):
            res = timeline.step_backward()
            registry.record_telemetry("claim_timeline", res.telemetry)
            st.rerun()

    with b2:
        if st.button(
            "Step Forward (next) →",
            use_container_width=True,
            type="primary",
            disabled=not can_next,
        ):
            res = timeline.step_forward()
            registry.record_telemetry("claim_timeline", res.telemetry)
            st.rerun()

    with b3:
        if st.button(
            "Revert Disputed Stages After Cursor",
            use_container_width=True,
            disabled=not can_next,
            help="Truncates invalidated downstream nodes after the active cursor in O(1) pointer update.",
        ):
            res = timeline.revert_after_cursor("Supervisor rolled back disputed verification steps.")
            registry.record_telemetry("claim_timeline", res.telemetry)
            st.toast(f"Reverted {res.value} downstream stage(s) via cursor.next = NULL!")
            st.rerun()

    # ------------------------------------------------------------------
    # 3. Active Stage Audit Card & Append Stage Form
    # ------------------------------------------------------------------
    left_col, right_col = st.columns([1.15, 1.0], gap="large")

    with left_col:
        st.subheader("Active Cursor Node Details")
        if active_stage is not None:
            prev_name = (
                timeline.current_cursor.prev.stage.stage_name
                if timeline.current_cursor and timeline.current_cursor.prev
                else "NULL (At HEAD)"
            )
            next_name = (
                timeline.current_cursor.next.stage.stage_name
                if timeline.current_cursor and timeline.current_cursor.next
                else "NULL (At TAIL)"
            )
            st.markdown(
                f"""
                <div class="fg-kpi-card">
                    <div class="fg-kpi-label">{timeline.claim_id} · Report #{timeline.report_id} · {len(timeline)} Stages</div>
                    <div class="fg-kpi-value" style="font-size:1.35rem; color:#34d399;">{active_stage.stage_name}</div>
                    <div class="fg-kpi-sub" style="margin-top:0.5rem;">
                        <strong>Officer:</strong> {active_stage.officer_name} ·
                        <strong>Timestamp:</strong> {active_stage.timestamp}<br/>
                        <strong>Audit Notes:</strong> {active_stage.notes or '—'}<br/><br/>
                        <code>prev</code> → <strong>{prev_name}</strong> &nbsp;|&nbsp;
                        <code>next</code> → <strong>{next_name}</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right_col:
        st.subheader("Append Verification Stage (O(1) Tail Insert)")
        with st.form("append_stage_form", clear_on_submit=True):
            stage_name = st.selectbox("Verification Stage", options=list(VERIFICATION_STAGES), index=3)
            officer_name = st.text_input("Verifying Officer", value="Supv. Karim Z.")
            notes = st.text_area(
                "Verification / Audit Notes",
                placeholder="Document ID match, serial number confirmation, or dispute rationale...",
                height=72,
            )
            if st.form_submit_button("Append Stage to Tail", type="primary", use_container_width=True):
                new_stage = VerificationStage(
                    stage_name=stage_name,
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
                    officer_name=officer_name.strip() or "Desk Officer",
                    notes=notes.strip(),
                )
                res = timeline.append_stage(new_stage)
                registry.record_telemetry("claim_timeline", res.telemetry)
                st.toast(f"Appended '{stage_name}' to {timeline.claim_id} in O(1)!")
                st.rerun()

    render_clo_inspector(
        default_clo="CLO4",
        default_file="core_dsa/doubly_linked_list.py",
        default_structure="Doubly Linked List (ClaimVerificationTimeline)",
        default_big_o="Append Tail / Step Next / Step Prev / Revert: O(1)",
        telemetry=registry.get_telemetry("claim_timeline"),
        expanded=True,
    )
