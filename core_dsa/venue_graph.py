"""[CLO5 — Graph & Breadth-First Search] City Commute Venue Network.

Models connected campus, metro, taxi, mall, and transit venues as a custom
Undirected Adjacency-List Graph (zero `networkx`). Executes level-by-level
outward Breadth-First Search (BFS) using `CustomQueue` from the commuter's
Last Known Venue, grouping reachable venues into Hop Rings (Hop 0, Hop 1, ...),
reconstructing shortest commute paths, and ranking matched found items by
(hop_distance ASC, priority_score DESC) via our custom Insertion Sort.
"""

from __future__ import annotations

from typing import Optional

from core_dsa.custom_queue import CustomQueue
from core_dsa.models import FoundItemReport, VenueInfo
from core_dsa.sorting import insertion_sort_generic
from core_dsa.telemetry import OperationResult, OperationTelemetry, Stopwatch


class CityVenueGraph:
    """Undirected Adjacency-List Graph modeling city commute venues."""

    def __init__(self) -> None:
        self._venues: dict[str, VenueInfo] = {}
        self._adj: dict[str, list[str]] = {}

    def add_venue(self, venue: VenueInfo) -> None:
        """Register a venue vertex in the graph."""
        self._venues[venue.venue_id] = venue
        if venue.venue_id not in self._adj:
            self._adj[venue.venue_id] = []

    def add_corridor(self, venue_a: str, venue_b: str) -> None:
        """Add an undirected commute corridor edge between `venue_a` and `venue_b`."""
        if venue_a not in self._venues or venue_b not in self._venues:
            raise KeyError(f"Both venues must exist before linking: {venue_a}, {venue_b}")
        if venue_a == venue_b:
            return
        if venue_b not in self._adj[venue_a]:
            self._adj[venue_a].append(venue_b)
        if venue_a not in self._adj[venue_b]:
            self._adj[venue_b].append(venue_a)

    def get_venue(self, venue_id: str) -> Optional[VenueInfo]:
        return self._venues.get(venue_id)

    def get_all_venues(self) -> list[VenueInfo]:
        return list(self._venues.values())

    def get_neighbors(self, venue_id: str) -> list[str]:
        return list(self._adj.get(venue_id, []))

    def edge_count(self) -> int:
        total_degree = 0
        for neighbors in self._adj.values():
            total_degree += len(neighbors)
        return total_degree // 2

    def reconstruct_path(
        self,
        parent_map: dict[str, Optional[str]],
        target_venue_id: str,
    ) -> list[str]:
        """Reconstruct shortest hop path from BFS origin to `target_venue_id`."""
        if target_venue_id not in parent_map:
            return []
        reversed_path: list[str] = []
        curr: Optional[str] = target_venue_id
        while curr is not None:
            reversed_path.append(curr)
            curr = parent_map[curr]
        path: list[str] = []
        for idx in range(len(reversed_path) - 1, -1, -1):
            path.append(reversed_path[idx])
        return path

    def bfs_commute_search(
        self,
        start_venue_id: str,
        unclaimed_items: list[FoundItemReport],
        category_filter: Optional[str] = None,
        keyword_filter: Optional[str] = None,
        max_hops: Optional[int] = None,
    ) -> OperationResult:
        """Explore outward level-by-level from `start_venue_id` using `CustomQueue`."""
        if start_venue_id not in self._venues:
            raise KeyError(f"Unknown start venue: {start_venue_id}")

        comparisons = 0
        queue_ops = 0
        visited_order: list[str] = []
        hop_map: dict[str, int] = {}
        hop_rings: dict[int, list[str]] = {}
        parent_map: dict[str, Optional[str]] = {}
        bfs_steps: list[dict[str, object]] = []
        clean_kw = keyword_filter.strip().lower() if keyword_filter else ""

        with Stopwatch() as timer:
            queue = CustomQueue()
            queue.enqueue(start_venue_id)
            queue_ops += 1
            hop_map[start_venue_id] = 0
            parent_map[start_venue_id] = None

            while not queue.is_empty():
                current_id = queue.dequeue()
                queue_ops += 1
                current_hop = hop_map[current_id]
                visited_order.append(current_id)

                if current_hop not in hop_rings:
                    hop_rings[current_hop] = []
                hop_rings[current_hop].append(current_id)

                newly_enqueued: list[str] = []
                if max_hops is None or current_hop < max_hops:
                    for neighbor_id in self._adj[current_id]:
                        comparisons += 1
                        if neighbor_id not in hop_map:
                            hop_map[neighbor_id] = current_hop + 1
                            parent_map[neighbor_id] = current_id
                            queue.enqueue(neighbor_id)
                            queue_ops += 1
                            newly_enqueued.append(neighbor_id)

                bfs_steps.append(
                    {
                        "step": len(visited_order),
                        "dequeued_id": current_id,
                        "dequeued_name": self._venues[current_id].name,
                        "hop": current_hop,
                        "enqueued_neighbors": [self._venues[n].name for n in newly_enqueued],
                        "queue_after": [self._venues[q].name for q in queue.to_list()],
                    }
                )

            # Collect matching unclaimed items found at any BFS-reached venue.
            matched_entries: list[dict[str, object]] = []
            for item in unclaimed_items:
                if item.venue_id not in hop_map:
                    continue
                cat_ok = (
                    (category_filter is None)
                    or (category_filter == "ALL")
                    or (item.category == category_filter)
                )
                kw_ok = (
                    (not clean_kw)
                    or (clean_kw in item.title.lower())
                    or (clean_kw in item.description.lower())
                    or (clean_kw in item.category.lower())
                )
                if cat_ok and kw_ok:
                    hop_dist = hop_map[item.venue_id]
                    shortest_ids = self.reconstruct_path(parent_map, item.venue_id)
                    matched_entries.append(
                        {
                            "report": item,
                            "hop_distance": hop_dist,
                            "commute_path_ids": shortest_ids,
                            "commute_path_names": [self._venues[vid].name for vid in shortest_ids],
                        }
                    )

            # Rank matches by (hop_distance ASC, priority_score DESC, report_id ASC)
            # using our custom Insertion Sort (zero `.sort()` / `sorted()`).
            ranked_matches = insertion_sort_generic(
                matched_entries,
                key_fn=lambda entry: (
                    entry["hop_distance"],
                    -entry["report"].priority_score,
                    entry["report"].report_id,
                ),
            )

        unreachable_venues = [
            vid for vid in self._venues if vid not in hop_map
        ]

        payload = {
            "start_venue_id": start_venue_id,
            "visited_order": visited_order,
            "hop_map": hop_map,
            "hop_rings": hop_rings,
            "parent_map": parent_map,
            "unreachable_venues": unreachable_venues,
            "ranked_matches": ranked_matches,
            "bfs_steps": bfs_steps,
        }
        telemetry = OperationTelemetry(
            operation_name=f"BFS Commute Search from {self._venues[start_venue_id].name}",
            clo_tag="CLO5",
            dsa_module="core_dsa/venue_graph.py",
            data_structure="Undirected Adjacency-List Graph + CustomQueue",
            time_complexity="O(V + E)",
            space_complexity="O(V)",
            comparisons=comparisons,
            mutations=queue_ops,
            mutation_label="queue ops",
            elapsed_ms=timer.elapsed_ms,
            elapsed_us=timer.elapsed_us,
            trace=bfs_steps,
            notes=(
                f"Explored {len(visited_order)}/{len(self._venues)} venue(s) across "
                f"{len(hop_rings)} hop ring(s); found {len(ranked_matches)} matching item(s)."
            ),
        )
        return OperationResult(value=payload, telemetry=telemetry)

    def export_graph_geometry(
        self,
        hop_map: Optional[dict[str, int]] = None,
        item_counts: Optional[dict[str, int]] = None,
    ) -> dict[str, object]:
        """Export venue coordinates, undirected edges, and hop rings for SVG rendering."""
        nodes: list[dict[str, object]] = []
        for vid, venue in self._venues.items():
            nodes.append(
                {
                    "venue_id": vid,
                    "name": venue.name,
                    "zone": venue.zone,
                    "x": venue.x,
                    "y": venue.y,
                    "hop": hop_map.get(vid) if hop_map is not None else None,
                    "item_count": item_counts.get(vid, 0) if item_counts is not None else 0,
                }
            )

        edges: list[dict[str, str]] = []
        seen_pairs: set[tuple[str, str]] = set()
        for u, neighbors in self._adj.items():
            for v in neighbors:
                pair = (u, v) if u < v else (v, u)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    edges.append({"source": pair[0], "target": pair[1]})

        return {"nodes": nodes, "edges": edges}
