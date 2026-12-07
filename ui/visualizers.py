"""Pure-Python Interactive SVG visualizers for FoundGrid's custom DSA structures.

Generates inline SVG directly from our custom node and adjacency objects with
ZERO external Graphviz binaries and ZERO `networkx` dependency. Every rendered
node carries `class="fg-svg-node"` and semantic `data-*` attributes so the
HTML/JS frontend enables direct-manipulation clicking and glowing hover feedback.
"""

from __future__ import annotations

import html
from typing import Optional


def _truncate(text: str, max_len: int = 18) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


# ---------------------------------------------------------------------------
# 1. Circular Linked List Ring Visualizer (CLO4)
# ---------------------------------------------------------------------------
def render_circular_ll_svg(ring_nodes: list[dict[str, object]]) -> str:
    """Render Circular Linked List ring with explicit wrap-around arrow TAIL.next -> HEAD."""
    if not ring_nodes:
        return (
            '<div class="fg-svg-box">'
            '<svg width="620" height="84" viewBox="0 0 620 84" xmlns="http://www.w3.org/2000/svg">'
            '<text x="20" y="48" fill="#94a3b8" font-family="monospace" font-size="14">'
            "PriorityAlertTicker is empty (HEAD = TAIL = CURRENT = NULL)"
            "</text></svg></div>"
        )

    node_w = 158
    node_h = 66
    gap = 38
    margin_x = 34
    top_y = 38
    total_w = max(720, margin_x * 2 + len(ring_nodes) * node_w + (len(ring_nodes) - 1) * gap)
    total_h = 172

    parts: list[str] = [
        '<div class="fg-svg-box">',
        f'<svg width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}" '
        'xmlns="http://www.w3.org/2000/svg">',
        "<defs>"
        '<marker id="fg-arrow-red" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#f87171"/></marker>'
        '<marker id="fg-arrow-cyan" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8"/></marker>'
        "</defs>",
    ]

    first_center_x = margin_x + node_w / 2
    last_center_x = margin_x + (len(ring_nodes) - 1) * (node_w + gap) + node_w / 2

    for idx, node in enumerate(ring_nodes):
        x = margin_x + idx * (node_w + gap)
        rid = int(node["report_id"])
        is_current = bool(node["is_current"])
        is_head = bool(node["is_head"])
        is_tail = bool(node["is_tail"])

        fill = "#7f1d1d" if is_current else "#1e293b"
        stroke = "#f87171" if is_current else "#475569"
        stroke_w = "2.8" if is_current else "1.5"

        badges: list[str] = []
        if is_head:
            badges.append("HEAD")
        if is_tail:
            badges.append("TAIL")
        if is_current:
            badges.append("ACTIVE")
        badge_str = " · ".join(badges)

        if badge_str:
            badge_color = "#fca5a5" if is_current else "#38bdf8"
            parts.append(
                f'<text x="{x + node_w / 2:.1f}" y="{top_y - 10}" text-anchor="middle" '
                f'fill="{badge_color}" font-family="monospace" font-size="11" font-weight="700">'
                f"{html.escape(badge_str)}</text>"
            )

        parts.append(f'<g class="fg-svg-node" data-item-id="{rid}">')
        parts.append(
            f'<rect x="{x}" y="{top_y}" width="{node_w}" height="{node_h}" rx="10" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 23}" fill="#f8fafc" '
            'font-family="monospace" font-size="12" font-weight="700">'
            f'#{rid} | {html.escape(_truncate(str(node["category"]), 12))}</text>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 42}" fill="#e2e8f0" '
            'font-family="sans-serif" font-size="11">'
            f'{html.escape(_truncate(str(node["title"]), 21))}</text>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 57}" fill="#94a3b8" '
            'font-family="monospace" font-size="9.5">'
            f'{html.escape(_truncate(str(node["venue_name"]), 22))}</text>'
        )
        parts.append(f"<title>Click to inspect Report #{rid}</title></g>")

        if idx < len(ring_nodes) - 1:
            x1 = x + node_w
            x2 = x + node_w + gap - 4
            cy = top_y + node_h / 2
            parts.append(
                f'<line x1="{x1}" y1="{cy:.1f}" x2="{x2}" y2="{cy:.1f}" '
                'stroke="#38bdf8" stroke-width="2" marker-end="url(#fg-arrow-cyan)"/>'
            )

    bottom_y = top_y + node_h + 36
    start_y = top_y + node_h
    parts.append(
        f'<path d="M {last_center_x:.1f} {start_y} L {last_center_x:.1f} {bottom_y} '
        f'L {first_center_x:.1f} {bottom_y} L {first_center_x:.1f} {start_y + 5}" '
        'fill="none" stroke="#f87171" stroke-width="2.2" stroke-dasharray="6,4" '
        'marker-end="url(#fg-arrow-red)"/>'
    )
    mid_x = (first_center_x + last_center_x) / 2
    parts.append(
        f'<text x="{mid_x:.1f}" y="{bottom_y + 18}" text-anchor="middle" '
        'fill="#fca5a5" font-family="monospace" font-size="11.5" font-weight="700">'
        "TAIL.next → HEAD (Endless Circular Ring — Click any node to inspect)"
        "</text>"
    )

    parts.append("</svg></div>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2. Singly Linked List Chain Visualizer (CLO4)
# ---------------------------------------------------------------------------
def render_singly_ll_svg(chain_nodes: list[dict[str, object]], total_size: int) -> str:
    """Render Singly Linked List preview: HEAD -> [ID | Title] -> ... -> NULL."""
    if not chain_nodes:
        return (
            '<div class="fg-svg-box">'
            '<svg width="460" height="72" viewBox="0 0 460 72" xmlns="http://www.w3.org/2000/svg">'
            '<text x="18" y="42" fill="#94a3b8" font-family="monospace" font-size="14">'
            "HEAD -> NULL (0 unclaimed items)"
            "</text></svg></div>"
        )

    node_w = 158
    node_h = 64
    gap = 34
    start_x = 84
    top_y = 22
    has_more = total_size > len(chain_nodes)
    tail_pad = 165
    total_w = start_x + len(chain_nodes) * (node_w + gap) + tail_pad
    total_h = 110

    parts: list[str] = [
        '<div class="fg-svg-box">',
        f'<svg width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}" '
        'xmlns="http://www.w3.org/2000/svg">',
        "<defs>"
        '<marker id="fg-sll-arrow" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8"/></marker>'
        "</defs>",
        f'<rect x="12" y="{top_y + 16}" width="52" height="30" rx="6" fill="#0284c7"/>',
        f'<text x="38" y="{top_y + 36}" text-anchor="middle" fill="#ffffff" '
        'font-family="monospace" font-size="12" font-weight="700">HEAD</text>',
        f'<line x1="64" y1="{top_y + 31}" x2="{start_x - 4}" y2="{top_y + 31}" '
        'stroke="#38bdf8" stroke-width="2" marker-end="url(#fg-sll-arrow)"/>',
    ]

    for idx, node in enumerate(chain_nodes):
        x = start_x + idx * (node_w + gap)
        rid = int(node["report_id"])
        urgent = bool(node["is_high_priority"])
        stroke = "#f59e0b" if urgent else "#38bdf8"

        parts.append(f'<g class="fg-svg-node" data-item-id="{rid}">')
        parts.append(
            f'<rect x="{x}" y="{top_y}" width="{node_w}" height="{node_h}" rx="9" '
            f'fill="#1e293b" stroke="{stroke}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 21}" fill="#f8fafc" '
            'font-family="monospace" font-size="12" font-weight="700">'
            f'#{rid} {"[URGENT]" if urgent else ""}</text>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 39}" fill="#cbd5e1" '
            'font-family="sans-serif" font-size="11">'
            f'{html.escape(_truncate(str(node["title"]), 21))}</text>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 54}" fill="#94a3b8" '
            'font-family="monospace" font-size="9.5">'
            f'{html.escape(_truncate(str(node["venue_name"]), 23))}</text>'
        )
        parts.append(f"<title>Click to inspect or claim Report #{rid}</title></g>")

        x1 = x + node_w
        x2 = x + node_w + gap - 4
        cy = top_y + node_h / 2
        parts.append(
            f'<line x1="{x1}" y1="{cy:.1f}" x2="{x2}" y2="{cy:.1f}" '
            'stroke="#38bdf8" stroke-width="2" marker-end="url(#fg-sll-arrow)"/>'
        )

    end_x = start_x + len(chain_nodes) * (node_w + gap)
    end_label = f"... (+{total_size - len(chain_nodes)}) → NULL" if has_more else "NULL"
    parts.append(
        f'<text x="{end_x + 4}" y="{top_y + 36}" fill="#94a3b8" '
        'font-family="monospace" font-size="12.5" font-weight="700">'
        f"{html.escape(end_label)}</text>"
    )
    parts.append("</svg></div>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. Doubly Linked List Bidirectional Timeline Visualizer (CLO4)
# ---------------------------------------------------------------------------
def render_doubly_ll_svg(timeline_nodes: list[dict[str, object]]) -> str:
    """Render bidirectional Doubly Linked List nodes with `prev`/`next` pointers and active cursor."""
    if not timeline_nodes:
        return (
            '<div class="fg-svg-box">'
            '<svg width="460" height="80" viewBox="0 0 460 80" xmlns="http://www.w3.org/2000/svg">'
            '<text x="18" y="46" fill="#94a3b8" font-family="monospace" font-size="14">'
            "Timeline is empty (HEAD = TAIL = CURSOR = NULL)"
            "</text></svg></div>"
        )

    node_w = 184
    node_h = 86
    gap = 48
    start_x = 76
    top_y = 42
    total_w = start_x + len(timeline_nodes) * node_w + (len(timeline_nodes) - 1) * gap + 82
    total_h = 168

    parts: list[str] = [
        '<div class="fg-svg-box">',
        f'<svg width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}" '
        'xmlns="http://www.w3.org/2000/svg">',
        "<defs>"
        '<marker id="fg-dll-next" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8"/></marker>'
        '<marker id="fg-dll-prev" viewBox="0 0 10 10" refX="8" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#f59e0b"/></marker>'
        "</defs>",
        f'<text x="14" y="{top_y + 46}" fill="#64748b" font-family="monospace" '
        'font-size="12" font-weight="700">NULL</text>',
        f'<line x1="72" y1="{top_y + 42}" x2="50" y2="{top_y + 42}" '
        'stroke="#f59e0b" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#fg-dll-prev)"/>',
    ]

    for idx, node in enumerate(timeline_nodes):
        x = start_x + idx * (node_w + gap)
        is_active = bool(node["is_active"])
        is_head = idx == 0
        is_tail = idx == len(timeline_nodes) - 1

        fill = "#064e3b" if is_active else "#1e293b"
        stroke = "#10b981" if is_active else "#475569"
        stroke_w = "2.9" if is_active else "1.4"

        tags: list[str] = []
        if is_head:
            tags.append("HEAD")
        if is_tail:
            tags.append("TAIL")
        if is_active:
            tags.append("ACTIVE CURSOR")
        tag_str = " · ".join(tags)
        if tag_str:
            tag_color = "#34d399" if is_active else "#94a3b8"
            parts.append(
                f'<text x="{x + node_w / 2:.1f}" y="{top_y - 11}" text-anchor="middle" '
                f'fill="{tag_color}" font-family="monospace" font-size="10.5" font-weight="700">'
                f"{html.escape(tag_str)}</text>"
            )

        parts.append(f'<g class="fg-svg-node" data-dll-index="{idx}">')
        parts.append(
            f'<rect x="{x}" y="{top_y}" width="{node_w}" height="{node_h}" rx="11" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 22}" fill="#94a3b8" '
            'font-family="monospace" font-size="10">'
            f'Stage {idx + 1} · {html.escape(str(node["timestamp"])[-5:])}</text>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 44}" fill="#f8fafc" '
            'font-family="sans-serif" font-size="12" font-weight="700">'
            f'{html.escape(_truncate(str(node["stage_name"]), 23))}</text>'
        )
        parts.append(
            f'<text x="{x + 10}" y="{top_y + 65}" fill="#cbd5e1" '
            'font-family="sans-serif" font-size="10.5">'
            f'{html.escape(_truncate(str(node["officer_name"]), 25))}</text>'
        )
        parts.append(f"<title>{html.escape(str(node['notes']))}</title></g>")

        if idx < len(timeline_nodes) - 1:
            x1 = x + node_w
            x2 = x + node_w + gap
            y_next = top_y + 31
            y_prev = top_y + 55
            parts.append(
                f'<line x1="{x1 + 2}" y1="{y_next}" x2="{x2 - 5}" y2="{y_next}" '
                'stroke="#38bdf8" stroke-width="2" marker-end="url(#fg-dll-next)"/>'
            )
            parts.append(
                f'<text x="{(x1 + x2) / 2:.1f}" y="{y_next - 6}" text-anchor="middle" '
                'fill="#38bdf8" font-family="monospace" font-size="9">next</text>'
            )
            parts.append(
                f'<line x1="{x2 - 2}" y1="{y_prev}" x2="{x1 + 5}" y2="{y_prev}" '
                'stroke="#f59e0b" stroke-width="2" marker-end="url(#fg-dll-prev)"/>'
            )
            parts.append(
                f'<text x="{(x1 + x2) / 2:.1f}" y="{y_prev + 13}" text-anchor="middle" '
                'fill="#f59e0b" font-family="monospace" font-size="9">prev</text>'
            )

    last_right = start_x + len(timeline_nodes) * node_w + (len(timeline_nodes) - 1) * gap
    parts.append(
        f'<line x1="{last_right + 2}" y1="{top_y + 42}" x2="{last_right + 28}" y2="{top_y + 42}" '
        'stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#fg-dll-next)"/>'
    )
    parts.append(
        f'<text x="{last_right + 34}" y="{top_y + 46}" fill="#64748b" font-family="monospace" '
        'font-size="12" font-weight="700">NULL</text>'
    )
    parts.append(
        f'<text x="16" y="{total_h - 10}" fill="#94a3b8" font-family="monospace" font-size="11">'
        "Blue = forward `next` O(1) · Amber = backward audit `prev` O(1) · Use ← / → arrow keys to step"
        "</text>"
    )
    parts.append("</svg></div>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 4. Hierarchical Binary Search Tree Visualizer (CLO5)
# ---------------------------------------------------------------------------
def render_bst_svg(
    tree_layout: dict[str, object],
    highlighted_path: Optional[list[int]] = None,
) -> str:
    """Render hierarchical clickable BST SVG with glowing root-to-target search path."""
    nodes: list[dict[str, object]] = list(tree_layout.get("nodes", []))
    edges: list[dict[str, object]] = list(tree_layout.get("edges", []))
    height = int(tree_layout.get("height", 0))

    if not nodes:
        return (
            '<div class="fg-svg-box">'
            '<svg width="460" height="80" viewBox="0 0 460 80" xmlns="http://www.w3.org/2000/svg">'
            '<text x="20" y="45" fill="#94a3b8" font-family="monospace" font-size="14">'
            "ReportIDBST is empty (ROOT = NULL)"
            "</text></svg></div>"
        )

    path_list = highlighted_path or []
    path_set = set(path_list)
    target_id = path_list[-1] if path_list else None
    path_edges: set[tuple[int, int]] = set()
    for i in range(len(path_list) - 1):
        path_edges.add((path_list[i], path_list[i + 1]))

    x_step = 42
    y_step = 74
    pad_x = 46
    pad_y = 44
    total_w = max(860, pad_x * 2 + max(1, len(nodes) - 1) * x_step + 40)
    total_h = max(240, pad_y * 2 + max(1, height - 1) * y_step + 34)

    coords: dict[int, tuple[float, float]] = {}
    for n in nodes:
        rid = int(n["report_id"])
        cx = pad_x + int(n["x_index"]) * x_step
        cy = pad_y + int(n["depth"]) * y_step
        coords[rid] = (float(cx), float(cy))

    parts: list[str] = [
        '<div class="fg-svg-box">',
        f'<svg width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}" '
        'xmlns="http://www.w3.org/2000/svg">',
    ]

    for edge in edges:
        pid = int(edge["parent_id"])
        cid = int(edge["child_id"])
        side = str(edge["side"])
        x1, y1 = coords[pid]
        x2, y2 = coords[cid]
        is_hl = (pid, cid) in path_edges
        stroke = "#f59e0b" if is_hl else "#334155"
        stroke_w = "3.2" if is_hl else "1.6"
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{stroke_w}"/>'
        )
        mx = (x1 + x2) / 2 + (-6 if side == "L" else 6)
        my = (y1 + y2) / 2 - 2
        parts.append(
            f'<text x="{mx:.1f}" y="{my:.1f}" text-anchor="middle" '
            f'fill="{"#fbbf24" if is_hl else "#64748b"}" font-family="monospace" font-size="9.5">'
            f"{side}</text>"
        )

    for n in nodes:
        rid = int(n["report_id"])
        cx, cy = coords[rid]
        is_target = rid == target_id
        in_path = rid in path_set
        is_root = bool(n["is_root"])
        child_count = int(n["child_count"])

        if is_target:
            fill, stroke, sw = "#065f46", "#34d399", "3.2"
        elif in_path:
            fill, stroke, sw = "#78350f", "#fbbf24", "2.6"
        elif is_root:
            fill, stroke, sw = "#1d4ed8", "#60a5fa", "2.4"
        else:
            fill, stroke, sw = "#1e293b", "#38bdf8", "1.6"

        parts.append(f'<g class="fg-svg-node" data-bst-id="{rid}">')
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="20" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" fill="#f8fafc" '
            'font-family="monospace" font-size="11" font-weight="700">'
            f"{rid}</text>"
        )
        if is_root:
            parts.append(
                f'<text x="{cx:.1f}" y="{cy - 26:.1f}" text-anchor="middle" fill="#60a5fa" '
                'font-family="monospace" font-size="10" font-weight="700">ROOT</text>'
            )
        parts.append(
            f'<title>Click to search Report #{rid} — {html.escape(str(n["title"]))} '
            f'({html.escape(str(n["category"]))}) | Children: {child_count}</title></g>'
        )

    parts.append(
        f'<text x="16" y="{total_h - 10}" fill="#94a3b8" font-family="monospace" font-size="11">'
        f"Nodes: {len(nodes)} · Height: {height} · Click ANY BST node to trace Linear vs. Binary vs. BST search!"
        "</text>"
    )
    parts.append("</svg></div>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. Hop-Ring UAE / Dubai City Venue Graph Map Visualizer (CLO5 — Graph + BFS)
# ---------------------------------------------------------------------------
HOP_COLORS = {
    0: ("#065f46", "#34d399", "Hop 0 (Origin)"),
    1: ("#155e75", "#22d3ee", "Hop 1 (Adjacent)"),
    2: ("#1e3a8a", "#60a5fa", "Hop 2"),
    3: ("#312e81", "#818cf8", "Hop 3"),
    4: ("#581c87", "#c084fc", "Hop 4+"),
}


def render_venue_graph_svg(
    graph_geometry: dict[str, object],
    start_venue_id: Optional[str] = None,
    highlight_path_ids: Optional[list[str]] = None,
) -> str:
    """Render clickable 11-venue UAE transit map color-coded by outward BFS Hop Ring."""
    nodes: list[dict[str, object]] = list(graph_geometry.get("nodes", []))
    edges: list[dict[str, str]] = list(graph_geometry.get("edges", []))

    node_by_id = {str(n["venue_id"]): n for n in nodes}
    path_edges: set[tuple[str, str]] = set()
    if highlight_path_ids and len(highlight_path_ids) > 1:
        for i in range(len(highlight_path_ids) - 1):
            a, b = highlight_path_ids[i], highlight_path_ids[i + 1]
            path_edges.add((a, b) if a < b else (b, a))

    total_w = 1000
    total_h = 548

    parts: list[str] = [
        '<div class="fg-svg-box">',
        f'<svg width="100%" viewBox="0 0 {total_w} {total_h}" '
        'xmlns="http://www.w3.org/2000/svg">',
        '<rect x="0" y="0" width="1000" height="548" rx="10" fill="#0b1220"/>',
        # Subtle UAE zone watermark labels
        '<text x="30" y="28" fill="#1e293b" font-family="monospace" font-size="12" font-weight="800">'
        "ACADEMIC CITY &amp; KNOWLEDGE PARK</text>",
        '<text x="385" y="28" fill="#1e293b" font-family="monospace" font-size="12" font-weight="800">'
        "RTA METRO &amp; TAXI CORRIDOR</text>",
        '<text x="720" y="28" fill="#1e293b" font-family="monospace" font-size="12" font-weight="800">'
        "DOWNTOWN · DIFC · DXB HUB</text>",
    ]

    for edge in edges:
        src = edge["source"]
        dst = edge["target"]
        u = node_by_id[src]
        v = node_by_id[dst]
        pair = (src, dst) if src < dst else (dst, src)
        is_path = pair in path_edges
        both_visited = (u.get("hop") is not None) and (v.get("hop") is not None)

        if is_path:
            stroke, sw, dash = "#f59e0b", "4.8", ""
        elif both_visited:
            stroke, sw, dash = "#38bdf8", "2.2", ""
        else:
            stroke, sw, dash = "#334155", "1.6", 'stroke-dasharray="5,5"'

        parts.append(
            f'<line x1="{u["x"]}" y1="{u["y"]}" x2="{v["x"]}" y2="{v["y"]}" '
            f'stroke="{stroke}" stroke-width="{sw}" {dash} opacity="0.9"/>'
        )

    for n in nodes:
        vid = str(n["venue_id"])
        x = float(n["x"])
        y = float(n["y"])
        hop = n.get("hop")
        count = int(n.get("item_count", 0))
        name = str(n["name"])
        zone = str(n["zone"])

        if hop is None:
            fill, stroke = "#1e293b", "#64748b"
            hop_tag = "Unreached"
        else:
            hop_int = int(hop)
            fill, stroke, _ = HOP_COLORS.get(hop_int if hop_int < 4 else 4, HOP_COLORS[4])
            hop_tag = f"Hop {hop_int}"

        is_origin = vid == start_venue_id
        r = 30 if is_origin else 25
        sw = "3.6" if is_origin else "2.2"

        parts.append(f'<g class="fg-svg-node" data-venue-id="{html.escape(vid)}">')
        if is_origin:
            parts.append(
                f'<circle cx="{x}" cy="{y}" r="{r + 9}" fill="none" '
                'stroke="#34d399" stroke-width="2" stroke-dasharray="4,3" opacity="0.9"/>'
            )

        parts.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        parts.append(
            f'<text x="{x}" y="{y - 2}" text-anchor="middle" fill="#ffffff" '
            'font-family="monospace" font-size="11.5" font-weight="800">'
            f"{html.escape(vid)}</text>"
        )
        parts.append(
            f'<text x="{x}" y="{y + 12}" text-anchor="middle" fill="#e2e8f0" '
            'font-family="monospace" font-size="9.5" font-weight="700">'
            f"{html.escape(hop_tag)}</text>"
        )

        bx = x + r - 4
        by = y - r + 4
        badge_fill = "#ef4444" if count >= 3 else ("#0284c7" if count > 0 else "#475569")
        parts.append(
            f'<circle cx="{bx}" cy="{by}" r="11" fill="{badge_fill}" stroke="#0b1220" stroke-width="2"/>'
        )
        parts.append(
            f'<text x="{bx}" y="{by + 3.8}" text-anchor="middle" fill="#ffffff" '
            f'font-family="monospace" font-size="10" font-weight="800">{count}</text>'
        )

        label_y = y + r + 16
        parts.append(
            f'<text x="{x}" y="{label_y}" text-anchor="middle" fill="#e2e8f0" '
            'font-family="sans-serif" font-size="11.5" font-weight="600">'
            f"{html.escape(name)}</text>"
        )
        parts.append(
            f"<title>Click to start BFS from {html.escape(name)} ({html.escape(zone)}) · "
            f"{hop_tag} · {count} active item(s)</title></g>"
        )

    legend_x = 24
    legend_y = 524
    for hop_key in (0, 1, 2, 3, 4):
        fill, stroke, label = HOP_COLORS[hop_key]
        parts.append(
            f'<circle cx="{legend_x}" cy="{legend_y - 4}" r="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
        )
        parts.append(
            f'<text x="{legend_x + 12}" y="{legend_y}" fill="#cbd5e1" '
            f'font-family="monospace" font-size="11">{html.escape(label)}</text>'
        )
        legend_x += 136

    parts.append(
        f'<text x="{legend_x + 8}" y="{legend_y}" fill="#fbbf24" '
        'font-family="monospace" font-size="11">Click ANY UAE venue node to launch BFS!</text>'
    )
    parts.append("</svg></div>")
    return "".join(parts)
