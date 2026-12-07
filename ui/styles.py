"""Custom CSS styling for FoundGrid's startup-grade Streamlit dashboard."""

from __future__ import annotations

import streamlit as st


def inject_custom_css() -> None:
    """Inject clean typography, card styling, urgent ticker banner, and CLO badges."""
    st.markdown(
        """
        <style>
        /* Clean workspace container spacing */
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1380px;
        }

        /* Top hero header */
        .fg-hero {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0f3d5e 100%);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 14px;
            padding: 1.15rem 1.4rem;
            margin-bottom: 1.1rem;
            color: #f8fafc;
        }
        .fg-hero-title {
            font-size: 1.55rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin: 0;
            color: #f8fafc;
        }
        .fg-hero-sub {
            font-size: 0.92rem;
            color: #cbd5e1;
            margin: 0.25rem 0 0 0;
        }

        /* Urgent Circular Alert Ticker Banner */
        .fg-ticker-banner {
            background: linear-gradient(90deg, #450a0a 0%, #7f1d1d 55%, #991b1b 100%);
            border: 1px solid #f87171;
            border-left: 6px solid #ef4444;
            border-radius: 12px;
            padding: 0.9rem 1.2rem;
            margin-bottom: 1rem;
            color: #fef2f2;
            box-shadow: 0 4px 16px rgba(239, 68, 68, 0.16);
        }
        .fg-ticker-pill {
            display: inline-block;
            background: #ef4444;
            color: #ffffff;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 0.16rem 0.55rem;
            border-radius: 999px;
            text-transform: uppercase;
            margin-right: 0.5rem;
        }
        .fg-ticker-title {
            font-size: 1.08rem;
            font-weight: 700;
            color: #ffffff;
            margin-top: 0.28rem;
        }
        .fg-ticker-meta {
            font-size: 0.86rem;
            color: #fecaca;
            margin-top: 0.2rem;
        }

        /* KPI cards */
        .fg-kpi-card {
            background: #0f172a;
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 12px;
            padding: 0.9rem 1.05rem;
            color: #f8fafc;
        }
        .fg-kpi-label {
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #94a3b8;
            font-weight: 600;
        }
        .fg-kpi-value {
            font-size: 1.75rem;
            font-weight: 800;
            color: #38bdf8;
            margin-top: 0.15rem;
            line-height: 1.15;
        }
        .fg-kpi-sub {
            font-size: 0.78rem;
            color: #cbd5e1;
            margin-top: 0.2rem;
        }

        /* CLO Inspector badge bar */
        .fg-clo-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.65rem;
            margin-top: 0.35rem;
        }
        .fg-clo-cell {
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.24);
            border-radius: 9px;
            padding: 0.55rem 0.7rem;
        }
        .fg-clo-k {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94a3b8;
            font-weight: 600;
        }
        .fg-clo-v {
            font-size: 0.88rem;
            font-weight: 700;
            color: #e2e8f0;
            margin-top: 0.15rem;
            font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        }

        /* SVG container card */
        .fg-svg-box {
            background: #0b1220;
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-radius: 12px;
            padding: 0.75rem;
            overflow-x: auto;
            margin-bottom: 0.9rem;
        }

        /* Sidebar brand badge */
        .fg-sidebar-brand {
            background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%);
            border-radius: 11px;
            padding: 0.85rem 0.95rem;
            margin-bottom: 0.85rem;
            color: #ffffff;
        }
        .fg-sidebar-brand h2 {
            margin: 0;
            font-size: 1.2rem;
            font-weight: 800;
            letter-spacing: -0.01em;
            color: #ffffff;
        }
        .fg-sidebar-brand p {
            margin: 0.18rem 0 0 0;
            font-size: 0.77rem;
            color: #dbeafe;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
