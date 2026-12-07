# FoundGrid — Master Engineering Blueprint (`PLAN.md`)

**Project:** FoundGrid — Cross-Venue City-Wide Lost & Found Registry  
**Academic Scope:** Undergraduate Data Structures & Algorithms (DSA) Capstone — Full Coverage of **CLO1 through CLO5**  
**Stack Policy:** 100% Local Offline Python + Streamlit | Zero External APIs | Zero Databases | Zero Core-DSA Library Shortcuts  

> [!IMPORTANT]
> **Strict Academic & Viva Integrity Rule:** Every data structure and algorithm inside `core_dsa/` must be implemented from scratch in clean, readable, well-commented Python with **zero Streamlit imports** and **zero forbidden standard/third-party shortcuts** (`.sort()`, `sorted()`, `bisect`, `collections.deque`, `heapq`, or `networkx`). Every line in `core_dsa/` is designed to be explained confidently during a live professor viva.

---

## 1. System Architecture & Locked Tech Stack

### 1.1 End-to-End Architecture & Data Flow
FoundGrid follows a strict **three-tier layered architecture** running entirely in-process inside a local Python environment:

1. **Presentation & Interactive Visualization Layer (`app.py` + `ui/`):**
   - Renders a 6-page startup-grade Streamlit dashboard, custom pure-Python SVG diagrams (Linked List node chains, bidirectional timelines, circular wrap-around rings, hierarchical BST diagrams, and hop-ring city venue transit maps), Plotly scaling charts, and the persistent **CLO Inspector** academic telemetry card.
   - Persists a single live `FoundGridRegistry` controller inside `st.session_state["registry"]` so every insertion, claim deletion, BST mutation, Doubly Linked List cursor step, and Circular Linked List alert rotation survives across Streamlit reruns.
2. **Application Service & Orchestration Layer (`services/`):**
   - `FoundGridRegistry` acts as the single source of truth coordinating cross-structure workflows (e.g., submitting one "Found Passport" atomically inserts into the Singly Linked List inventory in $O(1)$, indexes in the BST in $O(\log n)$ average time, and registers in the Circular Linked List urgent alert ticker in $O(1)$).
   - `seed_data.py` deterministically constructs the 11-venue city commute graph, 28 realistic lost/found items (ordered so the initial BST is balanced and ready for 0-, 1-, and 2-child deletion demos), and 4 multi-stage verification timelines.
   - Contains **zero Streamlit imports**, allowing full headless integration testing via `pytest`.
3. **Pure-Python Core DSA & Telemetry Engine (`core_dsa/`):**
   - Implements all mandatory CLO1–CLO5 data structures and algorithms from scratch.
   - Every public operation wraps its output in a standardized `OperationResult` containing an `OperationTelemetry` payload: exact `comparisons`, `mutations` (array shifts, element swaps, or pointer relinks), high-resolution `elapsed_ms` / `elapsed_us` (`time.perf_counter()`), step-by-step `trace` snapshots, theoretical Big-O time/space labels, source module path, and CLO tag.

```mermaid
flowchart TB
    subgraph UI["Presentation Layer (app.py + ui/)"]
        Shell["app.py Sidebar Shell + Reset Demo Data"]
        Views["6 Interactive Dashboard Views (ui/views/*)"]
        SVG["Pure-Python SVG Visualizers (ui/visualizers.py)"]
        Inspector["Persistent CLO Inspector Card (ui/clo_inspector.py)"]
        Charts["Plotly Benchmark & Sort Charts"]
    end

    subgraph State["Streamlit Session Persistence"]
        Session["st.session_state['registry']"]
    end

    subgraph Service["Orchestration Layer (services/) — Zero Streamlit Imports"]
        Registry["FoundGridRegistry Controller (services/registry.py)"]
        Seed["Deterministic Seed Generator (services/seed_data.py)"]
    end

    subgraph Core["Pure-Python Core DSA Engine (core_dsa/) — Zero Shortcuts & Zero UI Imports"]
        Models["Domain Models & OperationTelemetry"]
        CLO12["CLO1 & CLO2: FixedCapacityArray + BenchmarkRunner"]
        CLO3["CLO3: Linear/Binary Search + Bubble/Insertion Sort"]
        CLO4["CLO4: Singly LL + Doubly LL + Circular LL"]
        CLO5["CLO5: ReportIDBST + CustomQueue + CityVenueGraph (BFS)"]
    end

    Shell --> Views
    Views --> Session
    Session --> Registry
    Seed --> Registry
    Registry --> CLO12
    Registry --> CLO3
    Registry --> CLO4
    Registry --> CLO5
    CLO12 --> Models
    CLO3 --> Models
    CLO4 --> Models
    CLO5 --> Models
    Registry -->|"Data + OperationTelemetry"| Views
    Views --> SVG
    Views --> Inspector
    Views --> Charts
```

### 1.2 Locked Offline Tech Stack
To honor the project's academic constraints, **no external APIs, cloud services, frontend JS toolchains, databases, or system binary installers (such as Graphviz `dot`) are used**. Everything installs via standard `pip` wheels and runs 100% offline:

| Layer / Concern | Library / Tool | Version | Exact Role & Rationale |
| :--- | :--- | :--- | :--- |
| **Language** | Python | `>=3.10` | Dataclasses, type hints, `time.perf_counter()`, clean viva readability |
| **Web UI Framework** | `streamlit` | `>=1.38.0` | Interactive multipage-style dashboard, forms, metrics, `st.session_state` |
| **Interactive Charts** | `plotly` | `>=5.22.0` | Interactive hover-enabled scaling curves (CLO1/2) & sort comparison bars (CLO3) |
| **Static Plot Fallback** | `matplotlib` | `>=3.8.0` | Optional static academic export charts if needed during lab reporting |
| **DSA Node/Graph Diagrams** | Custom Python SVG (`ui/visualizers.py`) | Built-in | Generates crisp inline HTML/SVG directly from custom Python nodes/adjacency lists—**avoids Windows Graphviz binary failures** |
| **Unit Testing** | `pytest` | `>=8.2.0` | Automated terminal test suite verifying all structures & edge cases |
| **External APIs / DBs** | *None* | — | Strictly 100% local in-memory offline execution |

### 1.3 Anti-Cheating & Viva Guardrails Matrix

| Forbidden Construct in `core_dsa/` | Custom Pure-Python Replacement in FoundGrid |
| :--- | :--- |
| Python dynamic `list.append()` / `insert()` / `pop()` for static array | `FixedCapacityArray` backed by fixed `[None] * capacity` buffer, manual `for`-loop index shifting, and explicit `CapacityOverflowError` |
| `list.sort()` or built-in `sorted()` | Custom `bubble_sort_reports()` (with early-exit `swapped` flag) and `insertion_sort_reports()`, plus `ReportIDBST.inorder_traversal()` for ID-sorted snapshots |
| `bisect` module | Custom iterative `binary_search_by_id()` recording `low`, `mid`, `high` per iteration |
| `collections.deque` or `list.pop(0)` | Custom pointer-based `CustomQueue` (`QueueNode` with `head`/`tail` pointers for strict $O(1)$ `enqueue` and $O(1)$ `dequeue`) |
| `networkx` *(not even installed)* | Custom `CityVenueGraph` undirected adjacency list + from-scratch `bfs_commute_search()` |

---

## 2. Complete File-by-File Project Structure

> [!NOTE]
> Dashboard views are placed in `ui/views/` rather than a root `pages/` directory so `app.py` retains full control over custom sidebar navigation, CLO badges, live registry KPIs, and the global **"Reset Demo Data"** button without Streamlit's default filename-based sidebar clutter.

```text
foundgrid/
├── PLAN.md                              # Master engineering blueprint & build roadmap
├── README.md                            # Quickstart commands, CLO mapping table & viva guide
├── requirements.txt                     # Strictly offline dependencies (streamlit, plotly, matplotlib, pytest)
├── app.py                               # Main Streamlit entry point, session state init & sidebar router
│
├── core_dsa/                            # 100% PURE PYTHON — ZERO STREAMLIT IMPORTS, ZERO SHORTCUTS
│   ├── __init__.py                      # Clean public exports for core DSA classes
│   ├── models.py                        # FoundItemReport, VerificationStage, VenueInfo dataclasses
│   ├── telemetry.py                     # OperationTelemetry, OperationResult & perf_counter timer helper
│   ├── fixed_array.py                   # [CLO1/2] FixedCapacityArray ([None]*cap, manual shifts, overflow error)
│   ├── singly_linked_list.py            # [CLO4] SinglyNode & UnclaimedInventoryList (O(1) head insert, remove, filter)
│   ├── doubly_linked_list.py            # [CLO4] DoublyNode & ClaimVerificationTimeline (next/prev cursor, revert)
│   ├── circular_linked_list.py          # [CLO4] CircularNode & PriorityAlertTicker (tail.next == head ring)
│   ├── searching.py                     # [CLO3] linear_search_by_id & binary_search_by_id with low/mid/high trace
│   ├── sorting.py                       # [CLO3] bubble_sort_reports (early-exit) & insertion_sort_reports
│   ├── bst.py                           # [CLO5] BSTNode & ReportIDBST (insert, path search, 3-case delete, inorder)
│   ├── custom_queue.py                  # [CLO5] QueueNode & CustomQueue (O(1) pointer FIFO queue for BFS)
│   ├── venue_graph.py                   # [CLO5] CityVenueGraph (undirected adjacency list + hop-ring BFS)
│   └── benchmark.py                     # [CLO1/2] Stress-test engine (N = 100, 1000, 5000: Array vs Linked List)
│
├── services/                            # THIN CONTROLLER & SEED LAYER — ZERO STREAMLIT IMPORTS
│   ├── __init__.py                      # Service package exports
│   ├── seed_data.py                     # 11-venue city graph, 28 balanced-BST reports & 4 claim timelines
│   └── registry.py                      # FoundGridRegistry coordinating all structures & live telemetry log
│
├── ui/                                  # STREAMLIT PRESENTATION, SVG VISUALIZERS & CLO INSPECTOR
│   ├── __init__.py                      # UI package marker
│   ├── styles.py                        # Custom CSS theme, urgency badges, KPI cards & layout polish
│   ├── clo_inspector.py                 # Reusable collapsible "CLO Inspector" academic telemetry panel
│   ├── visualizers.py                   # Custom SVG renderers (Singly/Doubly/Circular LL, BST tree, Venue Graph)
│   └── views/                           # Six dedicated feature modules routed from app.py
│       ├── __init__.py
│       ├── command_center.py            # Page 1: Urgent Circular Ticker banner, KPIs & Report Found Item intake
│       ├── commute_search.py            # Page 2: [CLO5] City Venue Graph + Outward Hop-Ring BFS Search
│       ├── inventory_ranking.py         # Page 3: [CLO4 Singly LL + CLO3] Inventory chain & Bubble vs Insertion Sort
│       ├── lookup_bst.py                # Page 4: [CLO3 Search + CLO5 BST] Linear/Binary/BST Lookup & 3-Case Delete
│       ├── claim_timeline.py            # Page 5: [CLO4 Doubly LL] Bidirectional Claim Verification Timeline
│       └── benchmark_lab.py             # Page 6: [CLO1 & CLO2] FixedCapacityArray vs Linked List Benchmark Lab
│
└── tests/                               # AUTOMATED TERMINAL VERIFICATION SUITE (pytest)
    ├── __init__.py
    ├── test_fixed_array_and_ll.py       # Tests FixedCapacityArray overflow/shifts + Singly/Doubly/Circular edge cases
    ├── test_searching_and_sorting.py    # Tests Linear/Binary Search misses/hits + Bubble/Insertion Sort parity
    ├── test_bst_and_graph.py            # Tests BST 0/1/2-child delete, inorder order, CustomQueue & unreachable BFS
    └── test_registry_integration.py     # Tests end-to-end intake, claiming, circular removal & seed reset
```

### 2.1 Detailed File-by-File Specification

#### Root Files
1. **`PLAN.md`**
   - **Purpose:** Master architectural specification, file contract, HITL checkpoints, and AI agent build prompts.
   - **Connections:** Referenced by developer and AI coding agent across Phases 1–5.
2. **`requirements.txt`**
   - **Purpose:** Declares minimal, 100% offline-compatible Python dependencies (`streamlit>=1.38.0`, `plotly>=5.22.0`, `matplotlib>=3.8.0`, `pytest>=8.2.0`). Explicitly excludes `networkx`.
   - **Connections:** Consumed by `pip install -r requirements.txt`.
3. **`README.md`**
   - **Purpose:** Setup instructions, `streamlit run app.py` & `pytest -v` commands, CLO1–CLO5 file mapping table, and 5-minute professor demo script.
   - **Connections:** Documents `core_dsa/`, `services/`, `ui/`, and `tests/`.
4. **`app.py`**
   - **Purpose:** Main Streamlit entry point. Configures wide page layout, injects custom CSS (`ui/styles.py`), initializes `st.session_state["registry"] = FoundGridRegistry.from_seed_data()`, renders persistent sidebar navigation (6 pages + live registry counters + **"Reset Demo Data"** button), and dispatches to the active view in `ui/views/`.
   - **Key Functions:** `init_session_state()`, `render_sidebar()`, `main()`.
   - **Connections:** Imports `FoundGridRegistry` from `services/registry.py`, `inject_custom_css` from `ui/styles.py`, and the 6 page renderers from `ui/views/`.

#### Core DSA Package (`core_dsa/` — Pure Python, Zero Streamlit Imports)
5. **`core_dsa/__init__.py`**
   - **Purpose:** Re-exports primary classes and functions for clean imports by `services/` and `tests/`.
6. **`core_dsa/models.py`**
   - **Purpose:** Defines pure-Python domain entities shared across data structures.
   - **Key Classes:**
     - `FoundItemReport`: `report_id: int`, `title: str`, `category: str`, `venue_id: str`, `venue_name: str`, `date_found: str`, `priority_score: int`, `is_high_priority: bool`, `status: str`, `finder_officer: str`, `storage_locker: str`, `description: str`.
     - `VerificationStage`: `stage_name: str`, `timestamp: str`, `officer_name: str`, `notes: str`.
     - `VenueInfo`: `venue_id: str`, `name: str`, `zone: str`, `x: float`, `y: float` (schematic coordinates for SVG map rendering).
   - **Connections:** Imported by all `core_dsa/` structures, `services/`, and `ui/`.
7. **`core_dsa/telemetry.py`**
   - **Purpose:** Standardizes live academic instrumentation across all operations.
   - **Key Classes & Helpers:**
     - `OperationTelemetry`: `operation_name: str`, `clo_tag: str`, `dsa_module: str`, `data_structure: str`, `time_complexity: str`, `space_complexity: str`, `comparisons: int`, `mutations: int`, `mutation_label: str` (e.g., `"array shifts"`, `"swaps"`, `"pointer ops"`), `elapsed_ms: float`, `elapsed_us: float`, `trace: list[dict | str]`.
     - `OperationResult`: Generic wrapper pairing `value: Any` with `telemetry: OperationTelemetry`.
     - `Stopwatch`: Context-helper wrapping `time.perf_counter()`.
   - **Connections:** Returned by every public method in `core_dsa/` and rendered by `ui/clo_inspector.py`.
8. **`core_dsa/fixed_array.py`** *(CLO1 & CLO2)*
   - **Purpose:** Honest static array simulation in Python proving why static pre-allocated buffers struggle under unpredictable daily lost-and-found volume.
   - **Key Classes & Methods:**
     - `CapacityOverflowError(Exception)`: Raised when inserting into a full `FixedCapacityArray`.
     - `FixedCapacityArray(capacity: int)`: Allocates `self._buffer = [None] * capacity`, tracks `self._size = 0`. Never calls `.append()`, `.insert()`, or `.pop()` on `_buffer`.
     - `insert_at(index: int, item: FoundItemReport) -> OperationResult`: Shifts elements `[index .. _size-1]` right via manual backward `for` loop ($O(n)$ shifts); raises `CapacityOverflowError` if `_size >= _capacity`.
     - `insert_sorted_by_id(item: FoundItemReport) -> OperationResult`: Finds insertion index via binary search + performs manual rightward shifts ($O(n)$ shifts)—used in CLO5's BST vs. Sorted Array arrival comparison.
     - `append(item: FoundItemReport) -> OperationResult`: Writes to `_buffer[_size]` if capacity permits ($O(1)$), else raises `CapacityOverflowError`.
     - `delete_at(index: int) -> OperationResult` & `delete_by_id(report_id: int) -> OperationResult`: Shifts elements `[index+1 .. _size-1]` left via manual `for` loop ($O(n)$ shifts) and nulls trailing slot.
     - `memory_stats() -> dict`: Reports `capacity`, `logical_size`, `wasted_slots`, and `utilization_pct`.
   - **Connections:** Used by `core_dsa/benchmark.py`, `services/registry.py`, `ui/views/benchmark_lab.py`, and `ui/views/lookup_bst.py`.
9. **`core_dsa/singly_linked_list.py`** *(CLO4 — Variant 1)*
   - **Purpose:** Manages all active unclaimed found items across venues with dynamic node allocation and $O(1)$ intake.
   - **Key Classes & Methods:**
     - `SinglyNode(report: FoundItemReport, next: SinglyNode | None = None)`
     - `UnclaimedInventoryList`:
       - `insert_head(report) -> OperationResult`: $O(1)$ head pointer insertion (`2` pointer ops, `0` shifts).
       - `remove_by_id(report_id: int) -> OperationResult`: Traverses with `prev`/`curr` pointers; performs $O(1)$ pointer relink once located (handles empty list, head removal, middle/tail removal, and miss).
       - `find_by_id(report_id: int) -> OperationResult`: $O(n)$ traversal lookup.
       - `filter_items(venue_id=None, category=None, keyword=None) -> OperationResult`: $O(n)$ filtered scan.
       - `to_list() -> list[FoundItemReport]` & `export_chain_preview(limit=12) -> list[dict]`: Exports node sequence for `HEAD -> [...] -> NULL` SVG rendering.
   - **Connections:** Used by `services/registry.py`, `core_dsa/benchmark.py`, and `ui/views/inventory_ranking.py`.
10. **`core_dsa/doubly_linked_list.py`** *(CLO4 — Variant 2)*
    - **Purpose:** Models bidirectional claim verification history (`Reported Lost` ⇄ `Potential Match Flagged` ⇄ `Security Desk Holding` ⇄ `Owner ID Verified` ⇄ `Claimed & Closed`) with live officer audit navigation.
    - **Key Classes & Methods:**
      - `DoublyNode(stage: VerificationStage, prev=None, next=None)`
      - `ClaimVerificationTimeline`:
        - `append_stage(stage: VerificationStage) -> OperationResult`: $O(1)$ tail insertion via `self.tail`, linking `prev`/`next` and positioning `current_cursor` on the new stage.
        - `step_forward() -> OperationResult`: $O(1)$ advance (`current_cursor = current_cursor.next`).
        - `step_backward() -> OperationResult`: $O(1)$ retreat (`current_cursor = current_cursor.prev`) for auditing disputed claims.
        - `revert_after_cursor(audit_note: str) -> OperationResult`: $O(1)$ pointer truncation (`current_cursor.next = None; tail = current_cursor`) to roll back invalidated downstream stages during a claim dispute.
        - `export_timeline_nodes() -> list[dict]`: Exports stages with `is_active_cursor`, `has_prev`, `has_next` metadata.
    - **Connections:** Managed per claim in `services/registry.py` and rendered in `ui/views/claim_timeline.py`.
11. **`core_dsa/circular_linked_list.py`** *(CLO4 — Variant 3)*
    - **Purpose:** Endless rotating broadcast ticker for high-priority items (Passports, IDs, Wallets, Medical Items) where `tail.next` strictly points back to `head` with no `None` terminator.
    - **Key Classes & Methods:**
      - `CircularNode(report: FoundItemReport, next=None)`
      - `PriorityAlertTicker`:
        - `add_alert(report: FoundItemReport) -> OperationResult`: $O(1)$ insertion into circular ring; enforces `tail.next = head`.
        - `next_alert() -> OperationResult`: $O(1)$ rotation (`current_pointer = current_pointer.next`) cycling seamlessly from `tail` back to `head`.
        - `get_current_alert() -> FoundItemReport | None`: Reads active banner item without advancing.
        - `remove_alert(report_id: int) -> OperationResult`: Safely unlinks a recovered item while preserving circularity across all 4 edge cases: empty ring, sole remaining node (`head = tail = current_pointer = None`), removing `head` (`head = head.next; tail.next = head`), and removing `tail` (`prev.next = head; tail = prev`).
        - `verify_circular_invariant() -> bool`: Asserts `(size == 0 and head is None) or (tail.next is head)`—used in unit tests and viva inspector.
        - `export_ring_nodes() -> list[dict]`: Bounded traversal (`for _ in range(self.size)`) exporting nodes without infinite looping.
    - **Connections:** Used in `services/registry.py` and `ui/views/command_center.py`.
12. **`core_dsa/searching.py`** *(CLO3 — Searching)*
    - **Purpose:** Side-by-side $O(n)$ Linear Search and $O(\log n)$ Binary Search by unique integer `report_id`.
    - **Key Functions:**
      - `linear_search_by_id(items: list[FoundItemReport], target_id: int) -> OperationResult`: Sequential index scan recording comparisons and inspected IDs.
      - `binary_search_by_id(sorted_items: list[FoundItemReport], target_id: int) -> OperationResult`: Iterative `low`, `mid`, `high` halving recording `{iteration, low, mid, high, mid_id, decision}` at each step.
    - **Connections:** Called by `services/registry.py` and visualized in `ui/views/lookup_bst.py`.
13. **`core_dsa/sorting.py`** *(CLO3 — Sorting)*
    - **Purpose:** From-scratch ranking of active found items comparing adaptive Insertion Sort against Bubble Sort.
    - **Key Functions:**
      - `extract_sort_key(report: FoundItemReport, sort_by: str) -> tuple`: Supports `"date_found"`, `"category"`, and `"priority_score"` (negated when ranking highest priority first, with `report_id` tie-breaker).
      - `bubble_sort_reports(items: list[FoundItemReport], sort_by: str, descending: bool = False) -> OperationResult`: Classic adjacent swap passes with early-exit `swapped` flag; tracks `comparisons`, `swaps`, and `passes`.
      - `insertion_sort_reports(items: list[FoundItemReport], sort_by: str, descending: bool = False) -> OperationResult`: Incremental sorted prefix with `while`-loop element shifting; tracks `comparisons`, `shifts`, and `passes`.
      - `prepare_dataset_order(items: list[FoundItemReport], preset: str, sort_by: str) -> list[FoundItemReport]`: Produces `"nearly_sorted"` (sorted via `insertion_sort_reports` with 2 deterministic adjacent perturbations simulating late security desk entries) or `"reversed_random"` (controlled reverse/shuffled log) to demonstrate Insertion Sort's $O(n)$ advantage on nearly sorted daily logs.
    - **Connections:** Used by `services/registry.py`, `core_dsa/venue_graph.py` (for ranking BFS matches), and `ui/views/inventory_ranking.py`.
14. **`core_dsa/bst.py`** *(CLO5 — Binary Search Tree)*
    - **Purpose:** Live dynamic index keyed by `report_id` supporting fast $O(\log n)$ average lookup, insertion, sorted traversal, and 3-case deletion without array shifting.
    - **Key Classes & Methods:**
      - `BSTNode(report: FoundItemReport, left=None, right=None)`
      - `ReportIDBST`:
        - `insert(report: FoundItemReport) -> OperationResult`: Iterative/recursive BST insert recording root-to-leaf path and comparisons.
        - `search(report_id: int) -> OperationResult`: Returns matched report (or `None`) + exact `traversal_path` list (e.g., `[1050, 1025, 1038]`) and branch directions (`L`/`R`).
        - `delete(report_id: int) -> OperationResult`: Explicitly handles and logs **Case 1 (Leaf)**, **Case 2 (One Child)**, and **Case 3 (Two Children via `_find_min` inorder successor in right subtree)**.
        - `inorder_traversal() -> OperationResult`: Recursive `Left -> Node -> Right` returning all reports in strictly ascending `report_id` order ($O(n)$).
        - `find_deletion_case_examples() -> dict[str, int | None]`: Identifies live `report_id` candidates currently in the tree for Leaf, 1-Child, and 2-Child nodes so the user/professor can test each case in one click.
        - `export_tree_layout() -> dict`: Computes `(x, depth)` layout metadata and parent-child edges for SVG rendering.
    - **Connections:** Used by `services/registry.py` and `ui/views/lookup_bst.py`.
15. **`core_dsa/custom_queue.py`** *(CLO5 — Supporting FIFO Queue)*
    - **Purpose:** From-scratch linked FIFO queue powering `CityVenueGraph` BFS without `collections.deque` or `list.pop(0)`.
    - **Key Classes & Methods:**
      - `QueueNode(value: Any, next=None)`
      - `CustomQueue`: `enqueue(value)` ($O(1)$), `dequeue()` ($O(1)$), `peek()` ($O(1)$), `is_empty()`, `to_list()` (queue snapshot for BFS trace logging).
    - **Connections:** Imported by `core_dsa/venue_graph.py` and tested in `tests/test_bst_and_graph.py`.
16. **`core_dsa/venue_graph.py`** *(CLO5 — Graph & BFS)*
    - **Purpose:** Models the city commute network as an Undirected Adjacency-List Graph and executes level-by-level outward Breadth-First Search from a commuter's last known venue.
    - **Key Classes & Methods:**
      - `CityVenueGraph`:
        - `add_venue(venue: VenueInfo)` & `add_corridor(venue_a: str, venue_b: str)`: Builds undirected adjacency list (`_adj[a]` and `_adj[b]`) with duplicate prevention.
        - `bfs_commute_search(start_venue_id: str, unclaimed_items: list[FoundItemReport], category_filter: str | None = None, keyword: str | None = None, max_hops: int | None = None) -> OperationResult`:
          - Uses `CustomQueue` to visit reachable venues outward (`Hop 0`, `Hop 1`, `Hop 2`, ...).
          - Records `visited_order`, `hop_map` (`venue_id -> hop_distance`), `hop_rings` (`hop -> [venue_ids]`), `parent_map` (for shortest path reconstruction `reconstruct_path(start, target)`), and step-by-step queue snapshots.
          - Filters items at visited venues and ranks matches by `(hop_distance ASC, priority_score DESC)` using `insertion_sort_reports`.
        - `export_graph_geometry(hop_map=None) -> dict`: Supplies node positions, corridor edges, and hop-ring colors to `ui/visualizers.py`.
    - **Connections:** Used by `services/seed_data.py`, `services/registry.py`, and `ui/views/commute_search.py`.
17. **`core_dsa/benchmark.py`** *(CLO1 & CLO2 — Stress-Test Engine)*
    - **Purpose:** Executes live quantitative benchmarks across $N \in \{100, 1000, 5000\}$ synthetic reports comparing `FixedCapacityArray` against `UnclaimedInventoryList`.
    - **Key Functions:**
      - `generate_synthetic_reports(count: int) -> list[FoundItemReport]`: Fast deterministic generator for stress testing.
      - `run_scaling_benchmarks(sizes=(100, 1000, 5000), fixed_capacity=6000) -> dict`:
        1. **Front Insertion & Memory Utilization:** Inserts $N$ live arrivals at index `0` (`FixedCapacityArray` $O(n)$ shifts per arrival + wasted pre-allocated slot tracking vs. `UnclaimedInventoryList.insert_head` $O(1)$ pointer allocation). Also verifies `CapacityOverflowError` when exceeding capacity.
        2. **Item Claiming / Deletion Cost:** Deletes a fixed sample of distributed reports, recording both search comparisons and structural mutations ($O(n)$ manual shifts vs. $O(1)$ pointer relinks).
        3. **Report Matching & Lookup Cost:** Measures sequential lookup/matching runtime and comparisons across $N \in \{100, 1000, 5000\}$.
    - **Connections:** Invoked by `ui/views/benchmark_lab.py` and verified in `tests/test_fixed_array_and_ll.py`.

#### Service & Orchestration Layer (`services/` — Zero Streamlit Imports)
18. **`services/__init__.py`**
    - **Purpose:** Package marker exporting `FoundGridRegistry`.
19. **`services/seed_data.py`**
    - **Purpose:** Provides rich, realistic startup demo data out of the box.
    - **Contents:**
      - **11 Connected Venues:** University Campus Gate (`V01`), Campus Library (`V02`), Student Hub (`V03`), Metro Station North (`V04`), Central Metro Interchange (`V05`), Taxi Hub Central (`V06`), Mall Main Entrance (`V07`), Mall Food Court (`V08`), Business District Bus Stop (`V09`), Waterfront Tram Stop (`V10`), and Airport Express Terminal (`V11`), linked by 14 realistic transit corridors.
      - **28 Lost/Found Reports:** Inserted in median-balanced `report_id` order (`1050` root, depth 4–5) spanning Passports, Student/National IDs, Wallets, EpiPen/Medical kits, Laptops/AirPods, Keys, and Textbooks—with 7 urgent items preloaded into `PriorityAlertTicker`.
      - **4 Sample Claim Timelines:** Multi-step `ClaimVerificationTimeline` instances (including an active disputed laptop claim ready for `Step Backward` / `Step Forward` audit demonstration).
    - **Connections:** Called by `FoundGridRegistry.from_seed_data()` on startup and on **"Reset Demo Data"**.
20. **`services/registry.py`**
    - **Purpose:** Stateful facade coordinating `UnclaimedInventoryList`, `PriorityAlertTicker`, `ClaimVerificationTimeline` map, `ReportIDBST`, `CityVenueGraph`, and a live `FixedCapacityArray` demo mirror.
    - **Key Methods:** `from_seed_data()`, `reset()`, `submit_found_item(...)`, `claim_item(...)`, `rotate_priority_alert()`, `compare_id_searches(report_id)`, `compare_bst_vs_sorted_array_arrival(sample_report)`, `run_sort_comparison(sort_by, preset_order, descending)`, `record_telemetry(page_key, telemetry)`.
    - **Connections:** Instantiated inside `st.session_state["registry"]` by `app.py` and consumed by all 6 views in `ui/views/`.

#### UI & Visualization Layer (`ui/`)
21. **`ui/styles.py`**
    - **Purpose:** Clean, high-contrast startup dashboard CSS (KPI cards, urgent ticker banner styling, hop-ring legend pills, monospace trace badges).
22. **`ui/clo_inspector.py`**
    - **Purpose:** Renders the mandatory persistent **"CLO Inspector"** collapsible card at the top/bottom of every page displaying: *Active CLO | Pure Python File (`core_dsa/...`) | Data Structure / Algorithm | Big-O Time & Space | Live Comparisons, Shifts/Pointer Ops & Execution Time*.
23. **`ui/visualizers.py`**
    - **Purpose:** Pure-Python HTML/SVG visualization generators built directly from our custom node/graph metadata:
      - `render_singly_ll_svg(chain_nodes)` (`HEAD -> [ID #1042 | Wallet] -> ... -> NULL`)
      - `render_doubly_ll_svg(timeline_nodes)` (bidirectional `⇄` arrows + glowing active cursor node)
      - `render_circular_ll_svg(ring_nodes)` (nodes + wrap-around curved SVG connector `TAIL.next ↺ HEAD`)
      - `render_bst_svg(tree_layout, highlighted_path=None)` (hierarchical tree + highlighted root-to-target search path)
      - `render_venue_graph_svg(graph_geometry, start_venue_id=None)` (11-venue transit map color-coded by BFS Hop Ring `Hop 0`..`Hop 4+`)
24. **`ui/views/command_center.py`** *(Page 1)* — Live rotating Circular Linked List urgent alert banner (`Next Alert ⟳`, ring visualizer toggle), 4 registry KPI cards, and `"Report Found Item"` intake form showing live multi-structure telemetry upon submission.
25. **`ui/views/commute_search.py`** *(Page 2 — CLO5 Graph + BFS)* — Last Known Venue selector, category/keyword filter, Hop-Ring SVG City Venue Map, BFS Queue & Visited Order trace inspector, shortest commute corridor path, and ranked matching items table.
26. **`ui/views/inventory_ranking.py`** *(Page 3 — CLO4 Singly LL + CLO3 Sorting)* — Live Singly Linked List SVG node-chain preview, venue/category filter & Claim button, plus side-by-side **Bubble Sort vs. Insertion Sort** benchmark arena (`Date Found` / `Category` / `Match Priority Score` x `Nearly Sorted Daily Log` / `Random-Reversed Log`) with Plotly comparison charts.
27. **`ui/views/lookup_bst.py`** *(Page 4 — CLO3 Search + CLO5 BST)* — Side-by-side **Linear Search vs. Binary Search vs. BST Search** on any `Report ID`, visual Binary Search `low/mid/high` step table, interactive SVG BST diagram highlighting root-to-target path, 1-click 3-case BST Delete tester (Leaf / 1-Child / 2-Child), Inorder Traversal sorted strip, and **BST vs. Sorted Array Live Arrival Comparison** panel.
28. **`ui/views/claim_timeline.py`** *(Page 5 — CLO4 Doubly LL)* — Claim selector + "Open New Claim" trigger, bidirectional SVG Doubly Linked List visualizer, **Step Backward (`prev`)** & **Step Forward (`next`)** cursor buttons, Append Verification Stage form, and Dispute Revert action.
29. **`ui/views/benchmark_lab.py`** *(Page 6 — CLO1 & CLO2)* — Interactive `FixedCapacityArray` live buffer slot inspector (demonstrating wasted slots & `CapacityOverflowError` trigger) + 1-click stress-test runner across **100, 1,000, and 5,000** reports with Big-O summary table and side-by-side Plotly scaling charts (Insertion Time, Memory Utilization, Claim Deletion Shifts vs. Pointer Relinks, and Lookup Cost).

#### Automated Unit Tests (`tests/`)
30. **`tests/test_fixed_array_and_ll.py`** — Verifies empty structures, `FixedCapacityArray` manual shift counts & `CapacityOverflowError`, Singly LL head/tail/missing removal, Doubly LL `next`/`prev` bounds & cursor revert, and Circular LL `tail.next is head` invariant across 1-node, head, and tail removals.
31. **`tests/test_searching_and_sorting.py`** — Verifies Linear & Binary Search hit/miss/single-element/boundary IDs, Bubble Sort early-exit optimization on already-sorted input, Insertion Sort fewer-comparisons advantage on nearly sorted logs, and identical sorted output across all 3 sort keys.
32. **`tests/test_bst_and_graph.py`** — Verifies BST insert, root-to-target search path, miss path, Inorder strictly ascending order, all 3 BST deletion cases (leaf, 1-child, 2-children including root deletion), `CustomQueue` FIFO order, and `CityVenueGraph` BFS hop distances + disconnected/unreachable venue edge case.
33. **`tests/test_registry_integration.py`** — Verifies atomic multi-structure item intake, claiming cleanup across Singly LL + Circular Ticker + BST, and deterministic seed reset.

---

## 3. Step-by-Step Build Order (What to Build First)

Development is sequenced into **5 incremental phases** so core pure-Python correctness is locked and unit-tested first, followed immediately by a working end-to-end Streamlit "happy path" in Phase 3 before building out the remaining specialized visualizers and lab pages.

### Phase 1: Project Skeleton, Domain Models, Telemetry & Linear DSA (`CLO1`, `CLO2`, `CLO4`)
- **Must-Have MVP Tasks:**
  1. Create project folders (`core_dsa/`, `services/`, `ui/views/`, `tests/`) and `requirements.txt`.
  2. Implement `core_dsa/models.py` (`FoundItemReport`, `VerificationStage`, `VenueInfo`) and `core_dsa/telemetry.py` (`OperationTelemetry`, `OperationResult`, `Stopwatch`).
  3. Implement `core_dsa/fixed_array.py` (`FixedCapacityArray` with `[None] * capacity`, manual `for`-loop shifting, memory stats, and `CapacityOverflowError`).
  4. Implement all 3 Linked Lists from scratch:
     - `core_dsa/singly_linked_list.py` (`UnclaimedInventoryList`)
     - `core_dsa/doubly_linked_list.py` (`ClaimVerificationTimeline`)
     - `core_dsa/circular_linked_list.py` (`PriorityAlertTicker` with strict `tail.next == head` enforcement)
  5. Write and pass `tests/test_fixed_array_and_ll.py`.

### Phase 2: Searching, Sorting, Non-Linear DSA (`CLO3`, `CLO5`) & Benchmark Engine
- **Must-Have MVP Tasks:**
  1. Implement `core_dsa/searching.py` (`linear_search_by_id`, `binary_search_by_id` with `low/mid/high` trace).
  2. Implement `core_dsa/sorting.py` (`bubble_sort_reports` with early-exit `swapped` flag, `insertion_sort_reports`, and dataset order presets).
  3. Implement `core_dsa/bst.py` (`ReportIDBST` with `insert`, path-tracing `search`, explicit 3-case `delete`, and `inorder_traversal`).
  4. Implement `core_dsa/custom_queue.py` (`CustomQueue`) and `core_dsa/venue_graph.py` (`CityVenueGraph` + hop-ring `bfs_commute_search`).
  5. Implement `core_dsa/benchmark.py` (`run_scaling_benchmarks` for $N \in \{100, 1000, 5000\}$).
  6. Write and pass `tests/test_searching_and_sorting.py` and `tests/test_bst_and_graph.py`. Verify **zero** `streamlit` or forbidden library imports exist in `core_dsa/`.

### Phase 3: Registry Controller, Seed Data & End-to-End "Happy Path" Streamlit App
- **Must-Have MVP Tasks:**
  1. Implement `services/seed_data.py` (11 connected venues, 28 median-balanced lost/found items including 7 urgent alerts, 4 sample claim timelines).
  2. Implement `services/registry.py` (`FoundGridRegistry`) and pass `tests/test_registry_integration.py`.
  3. Build `ui/styles.py`, `ui/clo_inspector.py`, and initial Circular/Singly SVG renderers in `ui/visualizers.py`.
  4. Build `app.py` (session state persistence, 6-page sidebar router, live counters, **"Reset Demo Data"** button) + `ui/views/command_center.py` (Page 1: rotating Circular Alert Banner + KPIs + `"Report Found Item"` intake form).
  5. Launch `streamlit run app.py` to confirm a working end-to-end happy path (rotating urgent alerts, submitting a new item, seeing live telemetry update in the CLO Inspector, and resetting demo data).

### Phase 4: Full CLO Feature Views & Interactive SVG Diagrams (Pages 2–6)
- **Must-Have MVP Tasks:**
  1. Complete remaining SVG visualizers in `ui/visualizers.py` (Hop-Ring City Venue Map, Hierarchical BST Diagram with highlighted search path, Bidirectional Doubly Linked List Timeline).
  2. Build **Page 2 (`ui/views/commute_search.py`):** City Venue Graph + Outward BFS Hop-Ring Map, queue/visited trace, and ranked item matches.
  3. Build **Page 3 (`ui/views/inventory_ranking.py`):** Singly Linked List chain visualizer, venue/category filtering, item claiming, and side-by-side Bubble vs. Insertion Sort Arena with Plotly charts.
  4. Build **Page 4 (`ui/views/lookup_bst.py`):** Linear vs. Binary vs. BST Search race, Binary Search `low/mid/high` trace, SVG BST diagram, 1-click 3-case BST Delete workbench, Inorder strip, and BST vs. Sorted Array dynamic arrival panel.
  5. Build **Page 5 (`ui/views/claim_timeline.py`):** Doubly Linked List timeline with `Step Forward (next)`, `Step Backward (prev)`, stage append, and dispute revert.
  6. Build **Page 6 (`ui/views/benchmark_lab.py`):** Interactive `FixedCapacityArray` slot overflow demo + live $100 / 1,000 / 5,000$ stress-test runner with Big-O summary table and Plotly scaling curves.

### Phase 5: Viva Polish, Documentation & Final Verification
- **Must-Have MVP Tasks:**
  1. Audit docstrings and inline academic comments across `core_dsa/` so every pointer manipulation, shift loop, and 3-case BST branch reads like a textbook reference.
  2. Run full `pytest -v` test suite and verify zero warnings/errors across all 6 Streamlit pages.
  3. Write `README.md` with quickstart instructions, CLO-to-file index, and a guided professor viva walkthrough.

### Must-Have MVP vs. Nice-to-Have Stretch Features

| Scope Tier | Features Included |
| :--- | :--- |
| **Must-Have MVP (100% Required for Full CLO1–CLO5 Marks)** | All 8 custom structures/algorithms in `core_dsa/` with zero shortcuts; full telemetry (`comparisons`, `mutations`, `elapsed_ms`, `trace`, Big-O); all 6 Streamlit pages; persistent `CLO Inspector` card on every page; SVG diagrams for Singly/Doubly/Circular LLs, BST, and Hop-Ring Venue Graph; Plotly charts for Sorting & $100/1000/5000$ Benchmarks; 11-venue/28-item seed data + Reset button; complete `pytest` suite. |
| **Nice-to-Have Stretch Features (Add Only After MVP Passes Checkpoint 3)** | 1. **Shortest Commute Path Highlight:** Highlight exact corridor edges from `Last Known Venue` to a matched item's venue using BFS `parent_map`.<br>2. **1-Click "Viva Cheat-Sheet" Expander:** Optional inline code-snippet viewer inside the CLO Inspector showing the exact pure-Python method that just executed.<br>3. **Benchmark CSV/Markdown Export:** Download button on Page 6 to export live benchmark tables for lab report submission.<br>4. **Isolated Venue Maintenance Toggle:** Toggle closing a transit corridor on Page 2 to visually demonstrate BFS unreachable-node handling live in the UI. |

---

## 4. Human-in-the-Loop (HITL) Checkpoints

> [!WARNING]
> **Mandatory Agent Pause Protocol:** The AI coding agent must **STOP** at each Human Checkpoint below, present verification output, and wait for explicit approval before starting the next phase.

### Human Checkpoint 0 — Blueprint & Assumptions Sign-Off *(Current Stage)*
- **When:** Before writing any `.py` or `requirements.txt` files.
- **What You Review & Decide:**
  1. Confirm the 5-phase architecture, folder layout (`core_dsa/`, `services/`, `ui/views/`, `tests/`), and pure-Python SVG visualization strategy (no external Graphviz binary needed).
  2. Confirm whether the 11 default city venue names (Campus Gate, Metro North, Central Interchange, Mall Food Court, etc.) should stay generic or be localized to a specific city/university campus (e.g., Dubai Metro / local campus names).

### Human Checkpoint 1 — Pure-Python Core DSA & Viva Readability Audit *(End of Phase 2)*
- **When:** After all `core_dsa/` files and core unit tests (`test_fixed_array_and_ll.py`, `test_searching_and_sorting.py`, `test_bst_and_graph.py`) are implemented and passing.
- **What the Agent Presents:** `pytest -v` terminal output + automated import scan proving zero `streamlit`, `networkx`, `bisect`, `heapq`, `deque`, `.sort()`, or `sorted()` calls in `core_dsa/`.
- **What You Review & Decide:**
  1. Skim 2–3 core methods (`PriorityAlertTicker.remove_alert`, `ReportIDBST.delete`, `CityVenueGraph.bfs_commute_search`) to confirm coding style and comments feel natural to explain in your live professor viva.
  2. Check execution time of `run_scaling_benchmarks((100, 1000, 5000))` on your laptop (target: `0.5s – 2.0s` total) so Page 6 feels snappy during live demo.

### Human Checkpoint 2 — End-to-End "Happy Path" & Dashboard UX Sign-Off *(End of Phase 3)*
- **When:** After `services/`, `app.py`, `ui/clo_inspector.py`, and **Page 1 (Command Center & Intake)** are running live in Streamlit.
- **What the Agent Presents:** Instructions to launch `streamlit run app.py` and test rotating the Circular Alert Ticker, submitting a new Found Passport, inspecting live telemetry, and clicking **"Reset Demo Data"**.
- **What You Review & Decide:**
  1. Approve visual theme, font sizing (especially for classroom projector readability), sidebar navigation flow, and `CLO Inspector` card layout before the remaining 5 pages replicate that pattern.

### Human Checkpoint 3 — Full 6-Page CLO Walkthrough & Scope Finalization *(End of Phase 4)*
- **When:** After all 6 pages, custom SVG diagrams, and Plotly charts are wired and functional.
- **What You Review & Decide:**
  1. Walk through each CLO requirement (CLO1/2 Benchmark Lab, CLO3 Search/Sort races, CLO4 Singly/Doubly/Circular LLs, CLO5 BST 3-case delete & Graph BFS map).
  2. Decide whether to include any **Nice-to-Have Stretch Features** in Phase 5 or proceed straight to final documentation and viva polish.

---

## 5. AI Coding Agent Handoff Prompts

Use these sequential, self-contained prompts to build FoundGrid phase by phase without losing architectural context or violating academic constraints.

### Prompt 1 — Build Phase 1 (Models, Telemetry, Fixed Array & All 3 Linked Lists)
```text
Read `PLAN.md` carefully. Execute ONLY Phase 1 of FoundGrid:
1. Create `requirements.txt` (`streamlit>=1.38.0`, `plotly>=5.22.0`, `matplotlib>=3.8.0`, `pytest>=8.2.0` — NO `networkx`).
2. Implement `core_dsa/models.py`, `core_dsa/telemetry.py`, `core_dsa/fixed_array.py`, `core_dsa/singly_linked_list.py`, `core_dsa/doubly_linked_list.py`, `core_dsa/circular_linked_list.py`, and `core_dsa/__init__.py` strictly following Section 2.1 of `PLAN.md`.
3. Enforce ZERO Streamlit imports and ZERO forbidden shortcuts (`.sort()`, `sorted()`, `bisect`, `collections.deque`, `heapq`) in `core_dsa/`. `FixedCapacityArray` must use `[None] * capacity`, manual `for`-loop shifting, and raise `CapacityOverflowError` when full. `PriorityAlertTicker` must strictly maintain `tail.next is head` across empty, single-node, head, and tail removals.
4. Write `tests/test_fixed_array_and_ll.py` covering all operations and edge cases, then run `pytest -v` to verify 100% pass before proceeding to Phase 2.
```

### Prompt 2 — Build Phase 2 (Searching, Sorting, BST, Custom Queue, Venue Graph BFS & Benchmarks + HITL Stop 1)
```text
Read `PLAN.md` and inspect existing Phase 1 files in `core_dsa/`. Execute ONLY Phase 2:
1. Implement `core_dsa/searching.py` (Linear Search & iterative Binary Search with `low/mid/high` step trace).
2. Implement `core_dsa/sorting.py` (Bubble Sort with early-exit `swapped` flag, Insertion Sort, and dataset order preparation for Nearly Sorted vs. Reversed/Random logs across `date_found`, `category`, and `priority_score`).
3. Implement `core_dsa/bst.py` (`ReportIDBST` with `insert`, path-tracing `search`, explicit annotated 3-case `delete` via inorder successor, `inorder_traversal`, and SVG tree layout export).
4. Implement `core_dsa/custom_queue.py` (`CustomQueue` with linked `head`/`tail` pointers) and `core_dsa/venue_graph.py` (`CityVenueGraph` undirected adjacency list + hop-ring `bfs_commute_search`).
5. Implement `core_dsa/benchmark.py` comparing `FixedCapacityArray` vs. `UnclaimedInventoryList` on N = 100, 1000, and 5000 items.
6. Write `tests/test_searching_and_sorting.py` and `tests/test_bst_and_graph.py`. Run `pytest -v` and run a grep check confirming zero forbidden shortcuts or Streamlit imports exist in `core_dsa/`.
STOP here for **Human Checkpoint 1** and report test results and benchmark timing.
```

### Prompt 3 — Build Phase 3 (Registry Service, Balanced Seed Data & Streamlit Happy-Path Shell + HITL Stop 2)
```text
Read `PLAN.md` and execute ONLY Phase 3:
1. Implement `services/seed_data.py` with the 11 connected city venues, 28 realistic lost/found items ordered so `ReportIDBST` forms a clean 4-to-5-level balanced tree (including ready-made Leaf, 1-Child, and 2-Child delete candidates and 7 high-priority items in `PriorityAlertTicker`), and 4 multi-stage `ClaimVerificationTimeline` histories.
2. Implement `services/registry.py` (`FoundGridRegistry`) with zero Streamlit imports, then write and pass `tests/test_registry_integration.py`.
3. Implement `ui/styles.py`, `ui/clo_inspector.py` (persistent collapsible CLO Inspector card), initial Singly & Circular Linked List SVG renderers in `ui/visualizers.py`, `app.py` (session state init, 6-page sidebar navigation, KPI counters, "Reset Demo Data" button), and `ui/views/command_center.py` (Page 1: rotating Circular Alert Ticker + KPIs + "Report Found Item" form). Add clean placeholder stubs for Pages 2–6 so navigation runs error-free.
4. Verify `pytest -v` passes and smoke-test `app.py`.
STOP here for **Human Checkpoint 2** so we can review the live UI layout and happy-path workflow.
```

### Prompt 4 — Build Phase 4 (SVG Visualizers & Pages 2–6 Full CLO Implementation + HITL Stop 3)
```text
Read `PLAN.md` and execute Phase 4 to complete all remaining visualizers and feature pages:
1. Complete `ui/visualizers.py` with pure-Python SVG generators for the Hop-Ring City Venue Graph map, Hierarchical BST Diagram (highlighting searched root-to-target paths), and Bidirectional Doubly Linked List Timeline.
2. Implement `ui/views/commute_search.py` (Page 2 — CLO5 Graph + Outward BFS Search).
3. Implement `ui/views/inventory_ranking.py` (Page 3 — CLO4 Singly LL Chain + CLO3 Bubble vs. Insertion Sort Arena with Plotly charts).
4. Implement `ui/views/lookup_bst.py` (Page 4 — CLO3 Linear vs. Binary Search + CLO5 Interactive BST Inspector, 1-click 3-case Delete tester, Inorder strip, and BST vs. Sorted Array live arrival comparison).
5. Implement `ui/views/claim_timeline.py` (Page 5 — CLO4 Doubly LL Claim Verification Timeline with `Step Forward`, `Step Backward`, stage append, and dispute revert).
6. Implement `ui/views/benchmark_lab.py` (Page 6 — CLO1 & CLO2 `FixedCapacityArray` overflow inspector + live 100 / 1,000 / 5,000 stress-test runner with Big-O summary table and Plotly scaling charts).
7. Ensure EVERY page renders the persistent `CLO Inspector` card wired to live `OperationTelemetry`.
STOP here for **Human Checkpoint 3** and summarize how to test each of the 6 pages.
```

### Prompt 5 — Build Phase 5 (Viva Code Comments, Edge-Case Audit & README)
```text
Read `PLAN.md` and execute Phase 5:
1. Perform a full viva-readability pass across `core_dsa/`, ensuring every class and algorithm includes crystal-clear step comments, Big-O docstrings, and zero dead code or forbidden helpers.
2. Implement any approved stretch features from Human Checkpoint 3 (if requested).
3. Run the complete `pytest -v` suite and verify clean imports/startup across all modules.
4. Create `README.md` with offline installation commands, `streamlit run app.py` & `pytest -v` instructions, a complete CLO1–CLO5 architecture matrix, and a step-by-step 5-minute professor demo script.
```

---

## 6. Architectural Assumptions & Decisions to Confirm

Before we proceed from **Human Checkpoint 0** into building Phase 1, please confirm (or adjust) these defaults:

1. **Zero-Binary Pure-Python SVG Diagrams (`ui/visualizers.py`):** Instead of Graphviz (which requires installing a separate OS-level `dot` executable on Windows and frequently fails on university/professor machines), we will render the Linked List chains, BST hierarchy, and City Venue Graph using **custom pure-Python inline SVG components**—100% self-contained after `pip install -r requirements.txt`.
2. **Plotly Primary Charts:** We will use **Plotly** (`st.plotly_chart`) as the primary charting engine for interactive hover tooltips on the CLO1/2 scaling curves and CLO3 sort comparisons (with `matplotlib` also included in `requirements.txt` for compatibility).
3. **City Venue Theme:** Seed data defaults to a universal metropolitan university commute network (*University Campus Gate, Campus Library, Student Hub, Metro Station North, Central Metro Interchange, Taxi Hub Central, Mall Main Entrance, Mall Food Court, Business District Bus Stop, Waterfront Tram Stop, Airport Express Terminal*). Let me know if you want these named after a specific city (e.g., Dubai / Abu Dhabi transit landmarks) instead!
4. **Project Workspace Location:** Initialized at `C:\Users\harja\.gemini\antigravity\scratch\foundgrid\`.
