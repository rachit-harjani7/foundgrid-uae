"""FoundGrid — Cross-Venue City-Wide Lost & Found Registry (Main Streamlit Entry Point).

Run locally offline with:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from services.registry import FoundGridRegistry
from ui.styles import inject_custom_css
from ui.views.benchmark_lab import render_benchmark_lab
from ui.views.claim_timeline import render_claim_timeline
from ui.views.command_center import render_command_center
from ui.views.commute_search import render_commute_search
from ui.views.inventory_ranking import render_inventory_ranking
from ui.views.lookup_bst import render_lookup_bst

PAGES = (
    "1. Command Center & Intake",
    "2. Commute Search (CLO5 · BFS)",
    "3. Inventory & Ranking (CLO4 · CLO3)",
    "4. Report Lookup & BST (CLO3 · CLO5)",
    "5. Claim Timeline (CLO4 · Doubly LL)",
    "6. Complexity Lab (CLO1 · CLO2)",
)


def init_session_state() -> FoundGridRegistry:
    """Initialize and persist the live FoundGridRegistry across Streamlit reruns."""
    if "registry" not in st.session_state:
        st.session_state["registry"] = FoundGridRegistry.from_seed_data()
    return st.session_state["registry"]


def render_sidebar(registry: FoundGridRegistry) -> str:
    """Render sidebar navigation, live registry pulse, and Reset Demo Data button."""
    with st.sidebar:
        st.markdown(
            """
            <div class="fg-sidebar-brand">
                <h2>FoundGrid</h2>
                <p>City-Wide Lost &amp; Found · DSA CLO1–CLO5</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            "Navigation",
            options=list(PAGES),
            label_visibility="collapsed",
        )

        st.divider()
        kpis = registry.dashboard_kpis()
        st.markdown("**Live Registry State**")
        s1, s2 = st.columns(2)
        s1.metric("Unclaimed", kpis["active_unclaimed"])
        s2.metric("Urgent Ring", kpis["urgent_alerts"])
        s3, s4 = st.columns(2)
        s3.metric("Venues", kpis["connected_venues"])
        s4.metric("BST Height", kpis["bst_height"])

        st.divider()
        if st.button("Reset Demo Data", use_container_width=True, type="secondary"):
            registry.reset_to_seed_data()
            st.session_state.pop("last_intake_outcome", None)
            st.session_state.pop("last_benchmark_result", None)
            st.toast("Demo data restored to 11 venues, 28 items, and 4 claims.")
            st.rerun()

        st.caption("100% Pure Python `core_dsa/` · Zero DB / Zero External APIs")

    return selected_page


def main() -> None:
    st.set_page_config(
        page_title="FoundGrid — City Lost & Found DSA Platform",
        page_icon="FG",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()
    registry = init_session_state()
    selected = render_sidebar(registry)

    if selected == PAGES[0]:
        render_command_center(registry)
    elif selected == PAGES[1]:
        render_commute_search(registry)
    elif selected == PAGES[2]:
        render_inventory_ranking(registry)
    elif selected == PAGES[3]:
        render_lookup_bst(registry)
    elif selected == PAGES[4]:
        render_claim_timeline(registry)
    elif selected == PAGES[5]:
        render_benchmark_lab(registry)


if __name__ == "__main__":
    main()
