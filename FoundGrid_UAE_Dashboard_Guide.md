# FoundGrid UAE — Complete 6-Page Dashboard Guide & Viva Walkthrough

**Application:** FoundGrid UAE — Dubai Cross-Venue Lost & Found Network  
**Academic Scope:** Undergraduate Data Structures & Algorithms (DSA) — Full Coverage of **CLO1 through CLO5**  
**Architecture:** HTML5 + CSS3 + Vanilla JavaScript (`public/`) → FastAPI REST Bridge (`api/index.py`) → Untouched Pure-Python DSA Engine (`core_dsa/` & `services/`)  
**Run Locally:** `python api/index.py` → `http://127.0.0.1:8000` | **Deploy:** `vercel --prod`

---

## 1. High-Level System Overview

FoundGrid UAE connects **11 real-life Dubai transit, academic, retail, and airport security desks** into one unified lost-and-found platform. Every button click, search query, sort race, timeline step, and benchmark in the browser executes **from-scratch Python data structures** in `core_dsa/` (with zero `.sort()`, `sorted()`, `bisect`, `collections.deque`, `heapq`, or `networkx`) and returns live instrumentation telemetry.

```mermaid
flowchart LR
    UI["Frontend Dashboard (public/index.html, styles.css, app.js)"] -->|"JSON REST Calls (/api/*)"| API["FastAPI Wrapper (api/index.py)"]
    API --> SVG["Pure-Python SVG Generators (ui/visualizers.py)"]
    API --> SVC["FoundGridRegistry & UAE Seed Data (services/)"]
    SVC --> DSA["Pure-Python DSA Engine (core_dsa/*)"]
    DSA -->|"Result + OperationTelemetry"| API
    SVG -->|"Clickable Inline SVG"| API
    API -->|"Live State, SVGs & Telemetry"| UI
```

### Master 6-Page Quick Reference

| Page | Dashboard View | CLOs | Core DSA Structures & Algorithms | Pure-Python File(s) | Key API Endpoints |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Command Center & Live Intake** | CLO4, CLO5 | Circular LL (`PriorityAlertTicker`), Singly LL (`UnclaimedInventoryList`), BST (`ReportIDBST`) | `circular_linked_list.py`, `singly_linked_list.py`, `bst.py` | `GET /api/state`, `POST /api/alerts/rotate`, `POST /api/items`, `POST /api/items/{id}/claim` |
| **2** | **UAE Commute Search** | CLO5 | Undirected Adjacency-List Graph (`CityVenueGraph`), Linked FIFO `CustomQueue`, Hop-Ring BFS | `venue_graph.py`, `custom_queue.py` | `GET /api/commute/bfs`, `POST /api/claims/open` |
| **3** | **Inventory & Ranking Arena** | CLO4, CLO3 | Singly LL (`UnclaimedInventoryList`), Bubble Sort (early-exit), Insertion Sort | `singly_linked_list.py`, `sorting.py` | `GET /api/inventory`, `GET /api/sort/compare`, `POST /api/items/{id}/claim` |
| **4** | **Lookup & BST Inspector** | CLO3, CLO5 | Linear Search, Binary Search, `ReportIDBST` (3-case Delete, Inorder), Sorted `FixedCapacityArray` | `searching.py`, `bst.py`, `fixed_array.py` | `GET /api/lookup/compare`, `GET /api/bst/arrival-compare`, `POST /api/items` |
| **5** | **Claim Verification Timeline** | CLO4 | Bidirectional Doubly LL (`ClaimVerificationTimeline`) | `doubly_linked_list.py` | `GET /api/claims`, `POST /api/claims/{id}/step`, `append`, `revert`, `complete` |
| **6** | **Complexity & Benchmark Lab** | CLO1, CLO2 | Static `FixedCapacityArray` (`[None] * cap`) vs. Dynamic `UnclaimedInventoryList` (`100 / 1,000 / 5,000`) | `fixed_array.py`, `benchmark.py` | `POST /api/fixed-array/demo-op`, `POST /api/benchmarks/overflow-demo`, `POST /api/benchmarks/run` |

---

## 2. Global Persistent Components (Visible on Every Page)

### 2.1 Left Navigation Sidebar
- **Brand Header & Live Status Pill:** Displays `FoundGrid UAE — Dubai Transit & Venue Network` and a pulsing green **`LIVE PURE-PYTHON DSA ENGINE`** badge.
- **6-Page Router:** Switches cleanly between Pages 1–6 without reloading the browser, displaying each page's CLO tags (`CLO4/5`, `CLO5·BFS`, `CLO4/3`, `CLO3/5`, `CLO4·DLL`, `CLO1/2`).
- **Live Dubai Registry Pulse:** Four live counters synced across the entire app:
  - **Unclaimed** (`28` at startup)
  - **Urgent Ring** (`7` high-priority alerts)
  - **UAE Venues** (`11` connected locations)
  - **BST Height** (`5` levels at startup)
- **Reset UAE Demo Data Button (`POST /api/reset`):** Restores the exact seed dataset at any time during a live demo or after testing deletions/overflows.

### 2.2 Persistent Collapsible "CLO Inspector" Drawer
Docked at the bottom of **every single page**, updating automatically after every user action:
- **Active CLO** — e.g., `CLO5`
- **Pure Python File** — exact source file executed (e.g., `core_dsa/bst.py`)
- **Data Structure / Algo** — structure or algorithm name
- **Big-O Complexity** — theoretical Time and Space complexity
- **Live Ops & Runtime** — exact measured `comparisons`, `shifts / swaps / pointer ops`, and wall-clock `ms` (`time.perf_counter()`), plus a 1-line trace summary.

### 2.3 Interactive Quick Item Modal
Clicking **any item node** inside the Circular Alert Ring SVG (Page 1) or Singly Linked List SVG (Pages 1 & 3) calls `GET /api/items/{report_id}` and opens a glassmorphic detail popup showing category, UAE holding venue, locker code, officer, priority score, and notes — with 3 direct actions:
1. **Trace in BST (Page 4)** — jumps directly to Page 4 and highlights that item's BST search path.
2. **Open Claim Timeline** — initializes a Doubly Linked List claim timeline and opens Page 5.
3. **Claim & Unlink** — removes the item across Singly LL, BST, and Circular Ticker immediately.

---

## 3. Detailed Page-by-Page Breakdown

---

### Page 1: Command Center & Live Intake
> [!NOTE]
> **CLOs Covered:** CLO4 (Circular Linked List + Singly Linked List) & CLO5 (Binary Search Tree)  
> **Core Python Files:** `core_dsa/circular_linked_list.py`, `core_dsa/singly_linked_list.py`, `core_dsa/bst.py`

#### Purpose & UAE Scenario
Acts as the live RTA / Dubai cross-venue dispatch console. High-priority items (UAE Passports, Emirates IDs, Nol Gold Wallets, EpiPens, Insulin Kits) must never get buried in a flat queue — they rotate endlessly across all security desk screens via a **Circular Linked List**, while every newly found item logged by an officer is atomically synchronized across all core structures.

#### UI Sections & Interactive Controls
1. **Urgent Broadcast Banner (`PriorityAlertTicker` — Circular Linked List)**
   - Shows the currently broadcast urgent item (`Report #`, title, category, UAE venue, locker, priority score, timestamp) and live verification of the circular invariant: **`tail.next == head: true`**.
   - **Next Alert ⟳ (`POST /api/alerts/rotate`):** Advances `current_pointer = current_pointer.next` in $O(1)$ time, wrapping smoothly from `TAIL` back to `HEAD` with no `NULL` terminator.
   - **▶ Auto / ⏸ Pause:** Automatically rotates the circular ring every `3.2` seconds so the broadcast cycles live on screen.
   - **Mark Alert Recovered (`POST /api/items/{id}/claim`):** Unlinks the active urgent alert from the Circular Ring while strictly preserving `tail.next == head` across all 4 edge cases (empty ring, sole remaining node, removing `head`, removing `tail`), and simultaneously removes it from the Singly LL and BST.
2. **Interactive Circular Linked List Ring SVG**
   - Expandable SVG showing every node in the urgent ring with `HEAD`, `TAIL`, and `ACTIVE` badges and a dashed red wrap-around pointer `TAIL.next → HEAD`. Clicking any node opens the Quick Item Modal.
3. **4 KPI Metric Cards**
   - Displays `Active Unclaimed`, `Urgent Broadcast Ring`, `Connected UAE Venues` (`16 undirected UAE transit corridors`), and `Claims / BST Height`.
4. **Quick-Launch BFS Search by UAE Hub**
   - Displays clickable chips for all 11 UAE venues (`V01`–`V11`). Clicking any chip jumps straight to Page 2 and launches outward BFS from that venue.
5. **Report Found Item Intake Form (`POST /api/items`) + Live Multi-Structure Telemetry**
   - Form fields: Unique Report ID (auto-suggested), Item Title, Category, Found at UAE Venue, Logging Security Officer (default `Ofc. Fatima Al Mansoori`), Storage Locker, and Security Notes.
   - On submission, updates **3 DSA structures atomically** and displays exact microsecond telemetry:
     - **Singly LL (`insert_head`):** $O(1)$, `2` pointer ops
     - **BST (`insert`):** $O(\log n)$ avg, prints root-to-leaf insertion path
     - **Circular Ticker (`add_alert`):** $O(1)$ if category is `Passport / ID`, `Wallet / Purse`, or `Medical`
     - Also appends to the 32-slot `FixedCapacityArray` mirror — if capacity exceeds 32, a live warning highlights `CapacityOverflowError` while the Linked Lists and BST continue scaling dynamically.
   - Includes a live **Singly LL Head Preview SVG** (`HEAD -> [#id] -> ... -> NULL`) confirming the new item landed at `HEAD`.

#### Viva Talking Point
*"Click **Next Alert** to prove `tail.next == head` never hits `NULL`, then submit a new **Emirates ID** to show one intake event updating our Singly LL in $O(1)$, BST in $O(\log n)$, and Circular Ticker in $O(1)$ simultaneously."*

---

### Page 2: UAE Commute Search (Graph + BFS)
> [!NOTE]
> **CLOs Covered:** CLO5 (Undirected Adjacency-List Graph + Custom FIFO Queue + Breadth-First Search)  
> **Core Python Files:** `core_dsa/venue_graph.py`, `core_dsa/custom_queue.py`

#### Purpose & UAE Scenario
When a commuter loses an item between **DIAC Knowledge Library**, **DMCC Metro**, **BurJuman Interchange**, **The Dubai Mall**, **DIFC**, and **DXB Terminal 3**, they don't know which security desk received it. Modeling the city as an **Undirected Graph** and running **Breadth-First Search (BFS)** from their **Last Known Venue** searches level-by-level outward (`Hop 0 → Hop 1 → Hop 2 → ...`), prioritizing the closest desks first.

#### UI Sections & Interactive Controls
1. **Filter Bar & Animated BFS Wave Player (`GET /api/commute/bfs`)**
   - **Last Known UAE Venue (Hop 0):** Starting vertex for BFS.
   - **Category Filter, Keyword Filter, & Max Hop Radius:** Narrows matched items (`All Hops` or `0`–`4` hops).
   - **▶ Play BFS Hop Wave:** Animates BFS live every `0.85s` (`Hop 0 → Hop 1 → Hop 2 → Hop 3 → Hop 4 → All`), visually radiating concentric rings across Dubai!
   - **Step +1 Hop / Show All Hops:** Manual hop-by-hop stepping for viva explanations.
   - **Highlight Shortest Path Dropdown:** Highlights the shortest transit corridor path from Hop 0 to any matched item's holding venue in bright gold (reconstructed via BFS `parent_map`).
2. **Clickable Dubai / UAE Transit Map SVG**
   - Displays all 11 UAE venues across 3 zone labels (*Academic City & Knowledge Park*, *RTA Metro & Taxi Corridor*, *Downtown · DIFC · DXB Hub*) and 16 undirected corridors.
   - **Color-Coded Hop Rings:** Green (`Hop 0`), Cyan (`Hop 1`), Blue (`Hop 2`), Indigo (`Hop 3`), Purple (`Hop 4+`), Slate (`Unreached`).
   - Corner badge on each circle shows the number of active unclaimed items currently held at that venue.
   - **Direct Manipulation:** Click **any venue circle directly on the map** to make it Hop 0 and re-run BFS instantly.
3. **BFS Metrics & Hop Rings Breakdown**
   - Displays `Venues Explored`, `Hop Rings`, `Matching Items`, and `Queue / Edge Checks`, plus a column card for each discovered hop ring listing all venues in that ring.
4. **Collapsible BFS Visited Order & `CustomQueue` Snapshots**
   - Shows the exact visited sequence and a step-by-step table proving our pointer-based **`CustomQueue`** (zero `collections.deque`, zero `list.pop(0)`) enqueues and dequeues vertices in strict FIFO order ($O(1)$ per queue op, $O(V + E)$ total).
5. **Ranked Matching Found Items Table**
   - Matches ranked by **(Hop Distance ASC, Priority Score DESC)** using our custom Insertion Sort (zero `.sort()`), displaying the full **Shortest Corridor Path** and a 1-click **Open Claim** button that launches Page 5.

#### Viva Talking Point
*"Click **DIAC Knowledge Library (`V02`)** directly on the map, press **▶ Play BFS Hop Wave** to watch the 5 concentric hop rings radiate toward DXB Terminal 3, then open the `CustomQueue` trace table to prove $O(V + E)$ level-order traversal."*

---

### Page 3: Unclaimed Inventory & Ranking Arena
> [!NOTE]
> **CLOs Covered:** CLO4 (Singly Linked List) & CLO3 (Bubble Sort vs. Insertion Sort)  
> **Core Python Files:** `core_dsa/singly_linked_list.py`, `core_dsa/sorting.py`

This page is split into **2 focused sub-tabs**:

#### Sub-Tab A: Singly Linked List Inventory (CLO4)
1. **Live Singly Linked List SVG Chain (`HEAD -> [...] -> ... -> NULL`)**
   - Slider controls how many leading nodes (`4`–`12`) appear in the SVG preview. Urgent items are bordered in amber; standard items in cyan. Clicking any node opens the Quick Item Modal.
2. **Filtered Traversal (`GET /api/inventory`)**
   - Filters active items by UAE Venue, Category, or Keyword via `UnclaimedInventoryList.filter_items()` ($O(n)$ traversal), reporting exact nodes visited and runtime in microseconds.
3. **Active Inventory Table + `Claim & Unlink`**
   - Clicking **Claim & Unlink** removes the node in $O(1)$ pointer relinking (`prev.next = curr.next`) once located, updating Singly LL, BST, and Circular Ticker together.

#### Sub-Tab B: Bubble Sort vs. Insertion Sort Arena (CLO3)
1. **Controls (`GET /api/sort/compare`)**
   - **Rank Items By:** `Match Priority Score`, `Date Found`, or `Category`.
   - **Dataset Order Preset:**
     - **Nearly Sorted Daily Log (Adaptive $O(n)$):** Chronological daily desk arrivals with 2 slightly late out-of-order entries — visually proves why **Insertion Sort beats Bubble Sort** on realistic daily security logs.
     - **Reversed / Worst-Case Log ($O(n^2)$):** Reversed input demonstrating worst-case quadratic behavior.
   - **Direction:** `Descending` or `Ascending`.
2. **Comparison KPIs & Winner Insight Banner**
   - Side-by-side cards for `Bubble Comparisons`, `Insertion Comparisons`, `Bubble Swaps`, and `Insertion Shifts`, plus a dynamic banner reporting the exact **percentage fewer comparisons** achieved by Insertion Sort.
3. **2 Interactive Chart.js Bar Charts**
   - **Exact Operation Counts** (Comparisons and Swaps/Shifts side-by-side) and **Measured Execution Time (µs)**.
4. **Collapsible Pass-by-Pass Traces & Ranked Output Table**
   - Displays Bubble Sort's early-exit `swapped` flag trace alongside Insertion Sort's prefix-shift trace and the final ranked UAE item list.

#### Viva Talking Point
*"Switch between **Nearly Sorted Daily Log** and **Reversed Log** in the Sorting Arena to prove Insertion Sort's adaptive $O(n)$ efficiency on realistic desk logs vs. $O(n^2)$ worst-case behavior — all implemented from scratch with zero `.sort()`."*

---

### Page 4: Report ID Lookup & Interactive BST Inspector
> [!NOTE]
> **CLOs Covered:** CLO3 (Linear Search vs. Binary Search) & CLO5 (Binary Search Tree)  
> **Core Python Files:** `core_dsa/searching.py`, `core_dsa/bst.py`, `core_dsa/fixed_array.py`

#### Section 1: Side-by-Side Search Race (`GET /api/lookup/compare`)
- Query any integer `Report ID` or click presets: **DIAC ID (`#1038`)**, **Emirates ID (`#1088`)**, **Deep Leaf (`#1097`)**, or **Miss (`#9999`)**.
- Simultaneously runs:
  1. **Linear Search ($O(n)$)** on unsorted inventory snapshot
  2. **Binary Search ($O(\log n)$)** on an inorder-sorted array snapshot (produced via `BST.inorder_traversal()` — zero `.sort()`)
  3. **Live `ReportIDBST.search()` ($O(\log n)$ avg)**
- Displays a Match/Miss banner, 3 comparison/µs metric cards, a **Binary Search `low / mid / high` Step-by-Step Trace Table**, a **Horizontal Search Comparisons Chart**, and the **BST Root-to-Target Path** (e.g., `#1050 → #1025 → #1038`) with Left/Right branch decisions.

#### Section 2: Clickable BST Diagram & 3-Case Deletion Workbench (CLO5)
- **Interactive Hierarchical BST SVG:** Renders the balanced 28-node tree (`ROOT #1050`, height `5`, labeled `L` / `R` edges) with the active search path glowing amber and the matched node glowing emerald.
  - **Direct Manipulation:** Click **any BST node directly on the tree** to run the 3-way search race on that ID and glow its path immediately!
- **1-Click Textbook 3-Case Deletion Buttons:** Automatically identifies live candidates currently in the tree for:
  - **Delete Case 1: Leaf (0 children)**
  - **Delete Case 2: 1-Child** (single left or right child promoted)
  - **Delete Case 3: 2-Children** (replaced by **Inorder Successor** — minimum node in the right subtree)
  - Logs the exact case triggered and successor ID used, keeping BST, Singly LL, and Circular Ticker synchronized.
- **Insert Custom Node Form + Manual Delete Dropdown + Inorder Traversal Strip (`O(n)`):** Insert any ID, delete any active ID, and confirm the **Inorder Traversal** remains strictly ascending.

#### Section 3: Why BST Beats a Sorted Static Array on Live Arrivals (`GET /api/bst/arrival-compare`)
- Enter an incoming `Report ID` (default `#1001`) and click **Compare Arrival**.
- Plots side-by-side Chart.js bars contrasting **Sorted `FixedCapacityArray`** (`28` manual shifts — $O(n)$) against **`ReportIDBST`** (`1` pointer link, **`0` array shifts** — $O(\log n)$ avg), proving why a dynamic BST is superior to maintaining a sorted array when reports arrive continuously.

#### Viva Talking Point
*"Click **Miss (`#9999`)** to contrast Linear Search (`28` comparisons) vs. Binary/BST (`5` steps), click all three **Delete Case** buttons while pointing to the sorted Inorder strip, then highlight the **Live Arrival Chart** (`28 shifts` vs. `0 shifts`)."*

---

### Page 5: Claim Verification Timeline (Doubly Linked List)
> [!NOTE]
> **CLOs Covered:** CLO4 (Doubly Linked List)  
> **Core Python File:** `core_dsa/doubly_linked_list.py`

#### Purpose & UAE Scenario
Ownership claims pass through formal UAE security verification stages (`Reported Lost ⇄ Potential Match Flagged ⇄ Security Desk Holding ⇄ Owner ID Verified ⇄ Supervisor Audit Hold ⇄ Claimed & Closed`). If a second claimant disputes ownership, a supervisor must step **backward** (`prev`) to audit earlier stages or roll back invalidated steps — impossible in $O(1)$ with a Singly Linked List, effortless with a **Doubly Linked List**.

#### UI Sections & Interactive Controls
1. **Claim Selector & Bidirectional Cursor Bar (`GET /api/claims`, `POST /api/claims/{id}/...`)**
   - Preloaded with 4 UAE claims (`CLM-201` UAE Passport, `CLM-202` Disputed DIAC MacBook Air, `CLM-203` Dubai Mall EpiPen, `CLM-204` DMCC Nol Gold Wallet). Defaults to `CLM-202` positioned at Stage 3 so both `prev` and `next` are active on load.
   - **← Step Backward (`prev`):** $O(1)$ retreat (`current_cursor = current_cursor.prev`). Supports **`←` Left Arrow** keyboard shortcut!
   - **Step Forward (`next`) →:** $O(1)$ advance (`current_cursor = current_cursor.next`). Supports **`→` Right Arrow** keyboard shortcut!
   - **Revert Disputed Stages:** Truncates downstream nodes after `current_cursor` in $O(1)$ pointer update (`current_cursor.next = None; tail = current_cursor`).
   - **Complete & Close Claim:** Appends `"Claimed & Closed"` and removes the item across Singly LL, BST, and Circular Ticker in 1 click.
2. **Bidirectional Doubly Linked List SVG**
   - Renders `NULL ← [Stage 1] ⇄ [Stage 2] ⇄ [ACTIVE CURSOR] ⇄ ... → NULL` with blue `next` arrows, amber `prev` arrows, and `HEAD` / `TAIL` / `ACTIVE CURSOR` tags.
3. **Active Cursor Audit Card, Open New Claim Form, & Append Stage Form**
   - Shows the active node's officer, timestamp, notes, and exact `prev` / `next` neighbor stage names.
   - Lets officers open a new timeline for any active unclaimed UAE item or append a new verification stage at `tail` in $O(1)$.

#### Viva Talking Point
*"Use the **← / → arrow keys** on `CLM-202` to demonstrate $O(1)$ bidirectional traversal via `prev` and `next` pointers, then click **Revert Disputed Stages** to show $O(1)$ pointer truncation."*

---

### Page 6: Complexity & Benchmark Lab
> [!NOTE]
> **CLOs Covered:** CLO1 & CLO2 (Need for Dynamic Data Structures & Empirical Complexity Analysis)  
> **Core Python Files:** `core_dsa/fixed_array.py`, `core_dsa/benchmark.py`

#### Purpose & Academic Proof
Because Python's built-in `list` is already a dynamic array, `FixedCapacityArray` implements an **honest static array** backed by `[None] * capacity` with manual `for`-loop shifting and strict `CapacityOverflowError` enforcement. This lab proves visually and quantitatively why static arrays break down under unpredictable UAE daily lost-and-found volume compared to Linked Lists.

#### UI Sections & Interactive Controls
1. **Interactive Static Array Buffer (`[None] * 32`)**
   - Visual 32-slot contiguous grid distinguishing occupied `#ReportID` slots (blue) from wasted idle `None` slots (gray), paired with 4 KPIs (`Allocated Capacity`, `Logical Size`, `Wasted Slots`, `Utilization %`).
   - **+ Insert at `[0]` ($O(n)$ Shift):** Calls `POST /api/fixed-array/demo-op`, inserts at slot `0`, and prints the exact number of elements shifted right (or catches `CapacityOverflowError` when full!).
   - **− Delete `[0]` ($O(n)$ Shift):** Deletes slot `0` and reports exact leftward shifts.
   - **Trigger Overflow (5-Slot Cap):** Dedicated 1-click test (`POST /api/benchmarks/overflow-demo`) inserting 6 reports into a 5-slot array and displaying the exact caught `CapacityOverflowError`.
2. **Live Scaling Stress Test (`100 · 1,000 · 5,000` Reports — `POST /api/benchmarks/run`)**
   - **Peak Cap Slider (`5,000`–`10,000`, default `6,000`)**, **Run Stress Test** button (~0.8s live execution), and **Export CSV** download (`foundgrid_uae_benchmarks.csv`).
   - **Measured Results Table & 4 Interactive Chart.js Scaling Charts:**
     - **A. Bulk Front Insertion Runtime (ms):** Quadratic $O(n^2)$ Fixed Array spike (`~727 ms` at $N=5{,}000$) vs. linear $O(n)$ Linked List (`~11 ms`).
     - **B. Claiming Cost (60 Claims):** Linear $O(n)$ manual array shifts (`3,010 → 30,460 → 152,460`) vs. constant $O(1)$ Linked List pointer relinks (`60 → 60 → 60`).
     - **C. Static Array Memory Waste:** Stacked bar showing thousands of wasted pre-allocated slots on quiet days (`100` or `1,000` reports) when capacity is sized for peak `6,000` volume.
     - **D. Unsorted Lookup (60 Queries):** Both unsorted structures scale linearly $O(n)$ — directly motivating our **CLO5 BST** on Page 4!
3. **Theoretical Big-O Summary Table**
   - Textbook comparison across `FixedCapacityArray`, `UnclaimedInventoryList (Singly LL)`, and `ReportIDBST (CLO5)`.

#### Viva Talking Point
*"Click **+ Insert at [0]** to show manual shifting on the 32-slot buffer, trigger **Overflow (5-Slot Cap)**, then run the **100 / 1,000 / 5,000** benchmark — pointing straight to Chart B (`152,460` shifts vs. `60` pointer relinks) and Chart C (wasted static slots)."*

---

## 4. Preloaded UAE Seed Dataset Reference (`services/seed_data.py`)

| Venue ID | UAE Venue Name | Zone | Sample Seeded Items |
| :--- | :--- | :--- | :--- |
| `V02` | **DIAC Knowledge Library** | Academic City | `#1012` MacBook Air, `#1056` DSA Textbook, `#1009` Casio Calculator |
| `V01` | **Dubai Knowledge Park** | Academic Hub | `#1038` Student ID & DIAC Lab Badge (Urgent), `#1094` AI Lab RFID Card |
| `V03` | **Academic City Hub** | Academic City | `#1018` iPad Air + Pencil, `#1003` Hydro Flask, `#1028` Grid Notebook + SSD |
| `V04` | **DMCC Metro Station** | RTA Red Line | `#1025` Nol Gold Card & Wallet (Urgent), `#1031` Canvas Backpack, `#1047` UV Umbrella |
| `V06` | **RTA Taxi Hub Al Barsha** | RTA Road Hub | `#1006` Nissan Patrol Key + Villa Keys, `#1021` Galaxy S24 Ultra (RTA Taxi #4182) |
| `V05` | **BurJuman Interchange** | RTA Metro Hub | `#1050` UAE Biometric Passport (BST Root · Urgent), `#1044` Insulin Kit (Urgent), `#1041` 1TB SSD |
| `V07` | **The Dubai Mall Link** | Downtown Retail | `#1075` EpiPen Medical Pouch (Urgent), `#1015` Ray-Ban Glasses |
| `V08` | **Mall of the Emirates** | Al Barsha Retail | `#1062` Sony WH-1000XM5 Headphones, `#1078` Kindle Paperwhite |
| `V09` | **DIFC Gate Village** | Financial Hub | `#1068` AirPods Pro, `#1053` Logitech Presenter, `#1097` DIFC Proximity Card |
| `V10` | **Dubai Marina / JBR Tram** | Waterfront Tram | `#1081` Burgundy Cardholder & Nol Silver (Urgent), `#1065` Linen Overshirt |
| `V11` | **DXB Airport Terminal 3** | Emirates Hub | `#1088` UAE Emirates ID Smart Card (Urgent), `#1085` Leather Laptop Sleeve |

- **Initial Balanced BST:** Root `#1050`, `28` nodes, height `5` — includes ready-made Leaf (`#1003`, `#1097`, ...), 1-Child (`#1056`, `#1068`, `#1094`), and 2-Children (`#1025`, `#1050`, `#1075`, ...) deletion targets on startup.
- **Initial Claim Timelines:** `CLM-201` (UAE Passport), `CLM-202` (Disputed MacBook Air — cursor mid-timeline), `CLM-203` (Dubai Mall EpiPen), and `CLM-204` (DMCC Nol Gold Wallet).
