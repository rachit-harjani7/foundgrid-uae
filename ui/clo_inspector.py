"""Reusable persistent 'CLO Inspector' academic telemetry card for every FoundGrid page."""

from __future__ import annotations

import html
from typing import Optional

import streamlit as st

from core_dsa.telemetry import OperationTelemetry


def render_clo_inspector(
    default_clo: str,
    default_file: str,
    default_structure: str,
    default_big_o: str,
    telemetry: Optional[OperationTelemetry] = None,
    expanded: bool = False,
) -> None:
    """Render collapsible academic card showing live DSA file, Big-O, and measured telemetry."""
    clo = telemetry.clo_tag if telemetry else default_clo
    dsa_file = telemetry.dsa_module if telemetry else default_file
    structure = telemetry.data_structure if telemetry else default_structure
    big_o = (
        f"Time: {telemetry.time_complexity} | Space: {telemetry.space_complexity}"
        if telemetry
        else default_big_o
    )
    if telemetry:
        live_ops = (
            f"{telemetry.comparisons} cmp | {telemetry.mutations} {telemetry.mutation_label} "
            f"| {telemetry.elapsed_ms:.3f} ms"
        )
        title_suffix = f"— Last Op: {telemetry.operation_name}"
    else:
        live_ops = "Run an action on this page for live counts"
        title_suffix = "— Ready"

    with st.expander(f"CLO Inspector | {clo} {title_suffix}", expanded=expanded):
        st.markdown(
            f"""
            <div class="fg-clo-grid">
                <div class="fg-clo-cell">
                    <div class="fg-clo-k">Active CLO</div>
                    <div class="fg-clo-v">{html.escape(clo)}</div>
                </div>
                <div class="fg-clo-cell">
                    <div class="fg-clo-k">Pure Python File</div>
                    <div class="fg-clo-v">{html.escape(dsa_file)}</div>
                </div>
                <div class="fg-clo-cell">
                    <div class="fg-clo-k">Data Structure / Algo</div>
                    <div class="fg-clo-v">{html.escape(structure)}</div>
                </div>
                <div class="fg-clo-cell">
                    <div class="fg-clo-k">Big-O Complexity</div>
                    <div class="fg-clo-v">{html.escape(big_o)}</div>
                </div>
                <div class="fg-clo-cell">
                    <div class="fg-clo-k">Live Ops &amp; Runtime</div>
                    <div class="fg-clo-v">{html.escape(live_ops)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if telemetry and telemetry.notes:
            st.caption(f"Trace Summary: {telemetry.notes}")
        elif telemetry and telemetry.trace:
            first_trace = telemetry.trace[0]
            if isinstance(first_trace, str):
                st.caption(f"Trace: {first_trace}")
