# FoundGrid — Cross-Venue City-Wide Lost & Found Registry

**FoundGrid** is a full-stack **HTML + CSS + Vanilla JavaScript** frontend powered by a **100% Pure-Python Data Structures & Algorithms (`core_dsa/` + `services/`)** backend exposed via **FastAPI** and ready for 1-click deployment on **Vercel**.

Designed for an undergraduate **DSA Capstone**, it fulfills **CLO1 through CLO5** with zero core-DSA library shortcuts, live telemetry instrumentation, custom pure-Python SVG diagrams, interactive charts, and an automated `pytest` verification suite.

---

## Quickstart (Run Locally)

```powershell
# 1. Install minimal backend dependencies (zero databases, zero networkx, zero Graphviz binaries)
pip install -r requirements.txt

# 2. Run the full automated unit, API, and academic-integrity test suite
pytest -v

# 3. Launch FoundGrid locally (FastAPI backend + HTML/CSS/JS frontend)
python api/index.py
# Open http://127.0.0.1:8000 in your browser
```

---

## Deploy to Vercel

The repository is preconfigured with [vercel.json](vercel.json), [api/index.py](api/index.py), [.vercelignore](.vercelignore), and static frontend assets in `public/`:

1. **Via Vercel CLI:**
   ```powershell
   vercel --prod
   ```
2. **Via GitHub:** Push this repository to GitHub and import it in [vercel.com/new](https://vercel.com/new) — Vercel automatically detects `vercel.json`, serves `public/` (`index.html`, `styles.css`, `app.js`) via CDN, and routes `/api/*` to the Python FastAPI function at `api/index.py`.

---

## Architecture Overview

- **`core_dsa/` *(Untouched Pure-Python Engine)*:** 100% from-scratch implementations of `FixedCapacityArray`, `UnclaimedInventoryList` (Singly LL), `ClaimVerificationTimeline` (Doubly LL), `PriorityAlertTicker` (Circular LL), Linear & Binary Search, Bubble & Insertion Sort, `ReportIDBST`, `CustomQueue`, `CityVenueGraph` (BFS), and the 100/1,000/5,000 Benchmark Engine. Zero `.sort()`, `sorted()`, `bisect`, `collections.deque`, `heapq`, or `networkx`.
- **`services/` *(Untouched Controller & Seed Layer)*:** `FoundGridRegistry` and deterministic 11-venue / 28-item balanced-BST seed data generator.
- **`api/index.py` *(Thin FastAPI Wrapper)*:** Exposes REST JSON endpoints (`/api/state`, `/api/items`, `/api/commute/bfs`, `/api/inventory`, `/api/sort/compare`, `/api/lookup/compare`, `/api/claims`, `/api/benchmarks/run`) calling directly into `services/` and `core_dsa/`, plus pure-Python SVG output from `ui/visualizers.py`.
- **`public/` *(HTML5 + CSS3 + Vanilla JS Frontend)*:** Zero-build static dashboard (`index.html`, `styles.css`, `app.js`) with all 6 interactive views, Chart.js scaling charts, and the persistent **CLO Inspector** panel.

---

## CLO1–CLO5 Academic Mapping Matrix

| CLO | Core Requirement | Pure-Python Module (`core_dsa/`) | Data Structure / Algorithm | Big-O Complexity | Dashboard View |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CLO1 & CLO2** | Need for dynamic structures & complexity benchmarking | `core_dsa/fixed_array.py`<br>`core_dsa/benchmark.py` | `FixedCapacityArray` (`[None] * capacity`, manual shifts, `CapacityOverflowError`) vs. `UnclaimedInventoryList` across **100 / 1,000 / 5,000** reports | Front Insert/Delete: $O(n)$ shifts vs. $O(1)$ pointer ops; Memory: $O(\text{cap})$ vs. $O(n)$ | **View 6:** Complexity & Bench Lab |
| **CLO3 (Search)** | Comparing linear vs. logarithmic lookup by Report ID | `core_dsa/searching.py` | `linear_search_by_id` vs. iterative `binary_search_by_id` (`low/mid/high` trace) | Linear: $O(n)$ \| Binary: $O(\log n)$ | **View 4:** Lookup & BST Inspector |
| **CLO3 (Sort)** | Ranking found items & adaptive log behavior | `core_dsa/sorting.py` | `bubble_sort_reports` (early-exit `swapped`) vs. `insertion_sort_reports` on *Nearly Sorted* vs. *Reversed* logs | Worst: $O(n^2)$ \| Nearly-Sorted Insertion: $O(n)$ | **View 3:** Inventory & Sorting |
| **CLO4 (Singly LL)** | Active unclaimed inventory across venues | `core_dsa/singly_linked_list.py` | `UnclaimedInventoryList` ($O(1)$ head insert, filtered traversal, $O(1)$ unlink) | Insert Head: $O(1)$ \| Filter: $O(n)$ | **View 1 & View 3** |
| **CLO4 (Doubly LL)** | Bidirectional claim verification & dispute audit | `core_dsa/doubly_linked_list.py` | `ClaimVerificationTimeline` (`prev` / `next` cursor navigation, tail append, dispute revert) | Step Forward / Backward / Append / Revert: $O(1)$ | **View 5:** Claim Timeline |
| **CLO4 (Circular LL)** | Endless rotating broadcast for urgent items | `core_dsa/circular_linked_list.py` | `PriorityAlertTicker` (`tail.next is head` ring; handles sole, head, tail, interior removal) | Add / Rotate: $O(1)$ \| Remove: $O(n)$ + $O(1)$ unlink | **View 1:** Command Center Banner |
| **CLO5 (BST)** | Dynamic Report ID indexing without array shifting | `core_dsa/bst.py` | `ReportIDBST` (`insert`, path-tracing `search`, 3-case `delete` via inorder successor, `inorder_traversal`) | Avg: $O(\log n)$ \| Inorder: $O(n)$ \| Insert Shifts: `0` | **View 4:** Lookup & BST Inspector |
| **CLO5 (Graph + BFS)** | Outward commute radius search across connected venues | `core_dsa/venue_graph.py`<br>`core_dsa/custom_queue.py` | `CityVenueGraph` (undirected adjacency list) + linked `CustomQueue` + hop-ring `bfs_commute_search` | Time: $O(V + E)$ \| Space: $O(V)$ | **View 2:** Commute Search |
