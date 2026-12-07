/* FoundGrid UAE — Interactive Vanilla JavaScript Frontend
 * Direct SVG manipulation, animated BFS wave player, auto-rotating circular
 * ticker, Chart.js analytics, keyboard navigation, and live CLO Inspector.
 */

const AppState = {
  currentView: "command",
  snapshot: null,
  activeAlertId: null,
  modalItemId: null,
  autoRotateTimer: null,
  bfsWaveTimer: null,
  bfsWaveStep: null,
  deletionExamples: { leaf: null, one_child: null, two_children: null },
  selectedClaimId: null,
  lastBenchRows: [],
  charts: {},
  benchmarkLoaded: false,
};

const VIEW_CLO_DEFAULTS = {
  command: {
    clo: "CLO4 & CLO5",
    file: "core_dsa/circular_linked_list.py",
    structure: "Circular LL + Singly LL + BST",
    bigO: "Insert: O(1) LL / O(log n) BST | Rotate: O(1)",
  },
  commute: {
    clo: "CLO5",
    file: "core_dsa/venue_graph.py",
    structure: "Undirected Adjacency-List Graph + CustomQueue BFS",
    bigO: "Time: O(V + E) | Space: O(V)",
  },
  inventory: {
    clo: "CLO4 & CLO3",
    file: "core_dsa/singly_linked_list.py & core_dsa/sorting.py",
    structure: "UnclaimedInventoryList + Bubble/Insertion Sort",
    bigO: "SLL Insert Head: O(1) | Sort: O(n^2) vs O(n) nearly-sorted",
  },
  lookup: {
    clo: "CLO3 & CLO5",
    file: "core_dsa/searching.py & core_dsa/bst.py",
    structure: "Linear/Binary Search + ReportIDBST",
    bigO: "Linear: O(n) | Binary/BST Avg: O(log n) | BST Insert: 0 shifts",
  },
  claims: {
    clo: "CLO4",
    file: "core_dsa/doubly_linked_list.py",
    structure: "Doubly Linked List (ClaimVerificationTimeline)",
    bigO: "Append / Step Next / Step Prev / Revert: O(1)",
  },
  benchmark: {
    clo: "CLO1 & CLO2",
    file: "core_dsa/fixed_array.py & core_dsa/benchmark.py",
    structure: "FixedCapacityArray vs. UnclaimedInventoryList",
    bigO: "Array Shift: O(n) | LL Head Insert / Unlink: O(1)",
  },
};

/* ---------------------------------------------------------------------------
 * Core Utilities
 * ------------------------------------------------------------------------- */
function $(id) {
  return document.getElementById(id);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

function showToast(message) {
  const container = $("toastContainer");
  const el = document.createElement("div");
  el.className = "fg-toast";
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3400);
}

function updateCloInspector(viewKey, telemetry) {
  const def = VIEW_CLO_DEFAULTS[viewKey] || VIEW_CLO_DEFAULTS.command;
  if (telemetry) {
    $("cloInspectorTitle").textContent = `CLO Inspector | ${telemetry.clo_tag} — Last Op: ${telemetry.operation_name}`;
    $("cloTag").textContent = telemetry.clo_tag;
    $("cloFile").textContent = telemetry.dsa_module;
    $("cloStruct").textContent = telemetry.data_structure;
    $("cloBigO").textContent = `Time: ${telemetry.time_complexity} | Space: ${telemetry.space_complexity}`;
    $("cloLive").textContent = `${telemetry.comparisons} cmp | ${telemetry.mutations} ${telemetry.mutation_label} | ${Number(telemetry.elapsed_ms).toFixed(3)} ms`;
    $("cloNote").textContent = telemetry.notes ? `Trace Summary: ${telemetry.notes}` : "";
  } else {
    $("cloInspectorTitle").textContent = `CLO Inspector | ${def.clo} — Ready`;
    $("cloTag").textContent = def.clo;
    $("cloFile").textContent = def.file;
    $("cloStruct").textContent = def.structure;
    $("cloBigO").textContent = def.bigO;
    $("cloLive").textContent = "Run an action on this page for live counts";
    $("cloNote").textContent = "";
  }
}

function upsertChart(canvasId, config) {
  if (typeof Chart === "undefined") return;
  if (AppState.charts[canvasId]) {
    AppState.charts[canvasId].destroy();
  }
  const ctx = $(canvasId).getContext("2d");
  AppState.charts[canvasId] = new Chart(ctx, config);
}

const CHART_DARK_SCALES = {
  x: { ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148,163,184,0.12)" } },
  y: { ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148,163,184,0.12)" }, beginAtZero: true },
};

/* ---------------------------------------------------------------------------
 * Interactive Quick Item Modal (Triggered by clicking Circular / Singly LL SVG nodes)
 * ------------------------------------------------------------------------- */
async function openItemModal(reportId) {
  try {
    const res = await apiFetch(`/api/items/${reportId}`);
    const r = res.report;
    AppState.modalItemId = r.report_id;
    $("modalTitle").textContent = `Report #${r.report_id} — ${r.title}`;
    $("modalBody").innerHTML = `
      <div><strong>Category:</strong> ${escapeHtml(r.category)} ${r.is_high_priority ? "🔴 <code>HIGH PRIORITY</code>" : ""}</div>
      <div><strong>UAE Holding Venue:</strong> ${escapeHtml(r.venue_name)} (<code>${escapeHtml(r.venue_id)}</code>)</div>
      <div><strong>Locker &amp; Officer:</strong> Locker <code>${escapeHtml(r.storage_locker)}</code> · ${escapeHtml(r.finder_officer)}</div>
      <div><strong>Date Found:</strong> <code>${escapeHtml(r.date_found)}</code> · <strong>Priority Score:</strong> ${r.priority_score}/100</div>
      <div><strong>Security Notes:</strong> ${escapeHtml(r.description || "—")}</div>
    `;
    $("itemModal").classList.add("open");
    $("itemModal").setAttribute("aria-hidden", "false");
  } catch (err) {
    showToast(`Could not inspect #${reportId}: ${err.message}`);
  }
}

function closeItemModal() {
  $("itemModal").classList.remove("open");
  $("itemModal").setAttribute("aria-hidden", "true");
  AppState.modalItemId = null;
}

/* ---------------------------------------------------------------------------
 * Global Snapshot & Command Center (Page 1)
 * ------------------------------------------------------------------------- */
function populateDropdownsOnce(snap) {
  const fillSelect = (el, items, includeAll = false) => {
    const prev = el.value;
    el.innerHTML = "";
    if (includeAll) {
      const opt = document.createElement("option");
      opt.value = "ALL";
      opt.textContent = "ALL";
      el.appendChild(opt);
    }
    items.forEach(({ value, label }) => {
      const opt = document.createElement("option");
      opt.value = value;
      opt.textContent = label;
      el.appendChild(opt);
    });
    if (prev && [...el.options].some((o) => o.value === prev)) {
      el.value = prev;
    }
  };

  const venueOpts = snap.venues.map((v) => ({
    value: v.venue_id,
    label: `${v.venue_id} — ${v.name} (${v.zone})`,
  }));
  const catOpts = snap.categories.map((c) => ({ value: c, label: c }));

  fillSelect($("intakeVenue"), venueOpts);
  fillSelect($("intakeCategory"), catOpts);
  fillSelect($("bfsStartVenue"), venueOpts);
  fillSelect($("bfsCategory"), catOpts, true);
  fillSelect($("invVenueFilter"), venueOpts, true);
  fillSelect($("invCategoryFilter"), catOpts, true);
  fillSelect($("bstNewCat"), catOpts);
}

function renderFixedArrayBuffer(stats, slots) {
  $("faCap").textContent = stats.allocated_capacity;
  $("faSize").textContent = stats.logical_size;
  $("faWasted").textContent = stats.wasted_slots;
  $("faUtil").textContent = `${stats.utilization_pct}%`;
  $("slotBufferGrid").innerHTML = slots
    .map((val, idx) =>
      val !== null
        ? `<div class="fg-slot used"><small>[${idx}]</small>#${val}</div>`
        : `<div class="fg-slot empty"><small>[${idx}]</small>None</div>`
    )
    .join("");
}

function renderSnapshot(snap) {
  AppState.snapshot = snap;
  populateDropdownsOnce(snap);

  const k = snap.kpis;
  $("sbUnclaimed").textContent = k.active_unclaimed;
  $("sbUrgent").textContent = k.urgent_alerts;
  $("sbVenues").textContent = k.connected_venues;
  $("sbHeight").textContent = k.bst_height;

  $("kpiUnclaimed").textContent = k.active_unclaimed;
  $("kpiUrgent").textContent = k.urgent_alerts;
  $("kpiVenues").textContent = k.connected_venues;
  $("kpiCorridors").textContent = `${snap.corridor_count} undirected UAE transit corridors`;
  $("kpiClaimsHeight").textContent = `${k.active_claims} / H=${k.bst_height}`;
  $("intakeId").value = snap.next_report_id;

  // Quick UAE hub chips
  $("quickVenueChips").innerHTML = snap.venues
    .map(
      (v) =>
        `<button class="fg-venue-chip" data-jump-venue="${escapeHtml(v.venue_id)}">` +
        `<code>${escapeHtml(v.venue_id)}</code> ${escapeHtml(v.name)}</button>`
    )
    .join("");

  // Urgent Circular Alert Banner
  const alert = snap.active_alert;
  AppState.activeAlertId = alert ? alert.report_id : null;
  $("tickerPill").textContent = `URGENT BROADCAST · CIRCULAR LL (${k.urgent_alerts} IN RING)`;
  $("tickerInvariant").textContent = `tail.next == head: ${snap.circular_invariant_ok}`;
  $("btnRotateAlert").disabled = k.urgent_alerts === 0;
  $("btnRecoverAlert").disabled = !alert;

  if (alert) {
    $("tickerTitle").textContent = `Report #${alert.report_id} — ${alert.title} (${alert.category})`;
    $("tickerMeta").innerHTML =
      `Holding Venue: <strong>${escapeHtml(alert.venue_name)}</strong> · ` +
      `Locker: <strong>${escapeHtml(alert.storage_locker)}</strong> · ` +
      `Priority Score: <strong>${alert.priority_score}/100</strong> · Logged: ${escapeHtml(alert.date_found)}`;
  } else {
    $("tickerTitle").textContent = "No urgent alerts currently rotating in the Circular Linked List.";
    $("tickerMeta").textContent = "Log a Passport / Emirates ID, Wallet, or Medical item below to initialize the ring.";
  }

  $("circularSvgMount").innerHTML = snap.circular_svg;
  $("cmdSinglySvgMount").innerHTML = snap.singly_preview_svg;
  renderFixedArrayBuffer(snap.fixed_array_stats, snap.fixed_array_slots);

  if (AppState.currentView === "command") {
    updateCloInspector("command", snap.telemetry);
  }
}

async function loadInitialState() {
  const snap = await apiFetch("/api/state");
  renderSnapshot(snap);
}

function toggleAutoRotate() {
  if (AppState.autoRotateTimer) {
    clearInterval(AppState.autoRotateTimer);
    AppState.autoRotateTimer = null;
    $("btnAutoRotate").textContent = "▶ Auto";
    $("btnAutoRotate").classList.remove("fg-btn-emerald");
    $("btnAutoRotate").classList.add("fg-btn-secondary");
    return;
  }
  $("btnAutoRotate").textContent = "⏸ Pause";
  $("btnAutoRotate").classList.remove("fg-btn-secondary");
  $("btnAutoRotate").classList.add("fg-btn-emerald");
  AppState.autoRotateTimer = setInterval(async () => {
    if (AppState.currentView !== "command" || !AppState.activeAlertId) return;
    try {
      const res = await apiFetch("/api/alerts/rotate", { method: "POST" });
      renderSnapshot(res.state);
      updateCloInspector("command", res.telemetry);
    } catch (_) {
      /* ignore transient error */
    }
  }, 3200);
}

/* ---------------------------------------------------------------------------
 * Page 2: UAE Commute Search (CLO5 — Graph + BFS + Animated Wave Player)
 * ------------------------------------------------------------------------- */
function stopBfsWave() {
  if (AppState.bfsWaveTimer) {
    clearInterval(AppState.bfsWaveTimer);
    AppState.bfsWaveTimer = null;
    $("btnPlayBfsWave").textContent = "▶ Play BFS Hop Wave";
  }
}

async function loadCommuteBfs() {
  const startVenue = $("bfsStartVenue").value || "V02";
  const category = $("bfsCategory").value || "ALL";
  const keyword = $("bfsKeyword").value.trim();
  const maxHops = $("bfsMaxHops").value;
  const highlightId = $("bfsHighlightSelect").value;

  const params = new URLSearchParams({ start_venue_id: startVenue, category, keyword });
  if (maxHops !== "") params.set("max_hops", maxHops);
  if (highlightId) params.set("highlight_report_id", highlightId);

  const data = await apiFetch(`/api/commute/bfs?${params.toString()}`);

  $("graphSvgMount").innerHTML = data.graph_svg;
  $("bfsExplored").textContent = `${data.visited_order.length} / ${data.total_venues}`;
  $("bfsRingsCount").textContent = Object.keys(data.hop_rings).length;
  $("bfsMatchCount").textContent = data.ranked_matches.length;
  $("bfsOps").textContent = `${data.telemetry.mutations} / ${data.telemetry.comparisons}`;

  const hlSelect = $("bfsHighlightSelect");
  const prevHl = hlSelect.value;
  hlSelect.innerHTML = `<option value="">Highlight Shortest Path: None</option>`;
  data.ranked_matches.forEach((m) => {
    const opt = document.createElement("option");
    opt.value = String(m.report.report_id);
    opt.textContent = `#${m.report.report_id} — ${m.report.title} (${m.report.venue_name}, Hop ${m.hop_distance})`;
    hlSelect.appendChild(opt);
  });
  if (prevHl && [...hlSelect.options].some((o) => o.value === prevHl)) {
    hlSelect.value = prevHl;
  }

  $("bfsRingsBreakdown").innerHTML = Object.entries(data.hop_rings)
    .map(
      ([hop, names]) =>
        `<div class="fg-ring-pill"><strong>Hop ${escapeHtml(hop)}</strong>${names
          .map((n) => `<div>• ${escapeHtml(n)}</div>`)
          .join("")}</div>`
    )
    .join("");

  $("bfsVisitedOrder").textContent =
    "Visited Order: " +
    data.visited_order.map((v, i) => `${i + 1}. ${v.name} (Hop ${v.hop})`).join(" → ");

  $("bfsTraceBody").innerHTML = data.bfs_steps
    .map(
      (s) => `<tr>
        <td>${s.step}</td>
        <td><strong>${escapeHtml(s.dequeued_name)}</strong></td>
        <td>Hop ${s.hop}</td>
        <td>${escapeHtml((s.enqueued_neighbors || []).join(", ") || "—")}</td>
        <td><code>${escapeHtml((s.queue_after || []).join(", ") || "[empty]")}</code></td>
      </tr>`
    )
    .join("");

  if (!data.ranked_matches.length) {
    $("bfsMatchesBody").innerHTML = `<tr><td colspan="8">No unclaimed items match the current radius &amp; filters.</td></tr>`;
  } else {
    $("bfsMatchesBody").innerHTML = data.ranked_matches
      .map((m) => {
        const r = m.report;
        return `<tr>
          <td><code>Hop ${m.hop_distance}</code></td>
          <td><strong>#${r.report_id}</strong></td>
          <td>${escapeHtml(r.title)}</td>
          <td>${escapeHtml(r.category)}</td>
          <td>${r.priority_score}/100 ${r.is_high_priority ? "🔴" : ""}</td>
          <td>${escapeHtml(r.venue_name)} (${escapeHtml(r.storage_locker)})</td>
          <td>${escapeHtml(m.commute_path_names.join(" → "))}</td>
          <td><button class="fg-btn fg-btn-secondary fg-btn-sm" data-open-claim="${r.report_id}">Open Claim</button></td>
        </tr>`;
      })
      .join("");
  }

  updateCloInspector("commute", data.telemetry);
}

async function playBfsWave() {
  if (AppState.bfsWaveTimer) {
    stopBfsWave();
    return;
  }
  $("btnPlayBfsWave").textContent = "⏸ Stop Wave";
  AppState.bfsWaveStep = 0;
  $("bfsMaxHops").value = "0";
  await loadCommuteBfs();

  AppState.bfsWaveTimer = setInterval(async () => {
    AppState.bfsWaveStep += 1;
    if (AppState.bfsWaveStep <= 4) {
      $("bfsMaxHops").value = String(AppState.bfsWaveStep);
      await loadCommuteBfs();
    } else {
      $("bfsMaxHops").value = "";
      await loadCommuteBfs();
      stopBfsWave();
      showToast("BFS Hop Wave completed across the entire UAE network!");
    }
  }, 850);
}

/* ---------------------------------------------------------------------------
 * Page 3: Inventory (CLO4 Singly LL) & Sorting Arena (CLO3)
 * ------------------------------------------------------------------------- */
async function loadInventory() {
  const venueId = $("invVenueFilter").value || "ALL";
  const category = $("invCategoryFilter").value || "ALL";
  const keyword = $("invKeywordFilter").value.trim();
  const limit = $("invPreviewSlider").value;

  const params = new URLSearchParams({
    venue_id: venueId,
    category,
    keyword,
    preview_limit: limit,
  });
  const data = await apiFetch(`/api/inventory?${params.toString()}`);

  $("invSinglySvgMount").innerHTML = data.singly_svg;
  $("invFilterStats").textContent =
    `Singly LL traversal scanned ${data.telemetry.comparisons} node(s) in ` +
    `${Number(data.telemetry.elapsed_us).toFixed(1)} µs → matched ${data.items.length} of ${data.total_unclaimed} active item(s).`;

  if (!data.items.length) {
    $("invTableBody").innerHTML = `<tr><td colspan="8">No unclaimed items match current filters.</td></tr>`;
  } else {
    $("invTableBody").innerHTML = data.items
      .map(
        (r) => `<tr>
          <td><strong>#${r.report_id}</strong></td>
          <td>${escapeHtml(r.title)} ${r.is_high_priority ? "🔴" : ""}</td>
          <td>${escapeHtml(r.category)}</td>
          <td>${escapeHtml(r.venue_name)}</td>
          <td><code>${escapeHtml(r.date_found)}</code></td>
          <td>${r.priority_score}</td>
          <td>${escapeHtml(r.storage_locker)}</td>
          <td><button class="fg-btn fg-btn-danger fg-btn-sm" data-claim-id="${r.report_id}">Claim &amp; Unlink</button></td>
        </tr>`
      )
      .join("");
  }

  updateCloInspector("inventory", data.telemetry);
}

async function loadSortRace() {
  const sortBy = $("sortKeySelect").value;
  const preset = $("sortPresetSelect").value;
  const descending = $("sortDirSelect").value;

  const params = new URLSearchParams({ sort_by: sortBy, preset, descending });
  const data = await apiFetch(`/api/sort/compare?${params.toString()}`);
  const bt = data.bubble_telemetry;
  const it = data.insertion_telemetry;

  $("sortBubbleCmp").textContent = bt.comparisons;
  $("sortInsCmp").textContent = it.comparisons;
  $("sortBubbleMut").textContent = bt.mutations;
  $("sortInsMut").textContent = it.mutations;

  const banner = $("sortInsightBanner");
  if (preset === "nearly_sorted") {
    const pctSaved = bt.comparisons > 0 ? Math.round(((bt.comparisons - it.comparisons) / bt.comparisons) * 100) : 0;
    banner.className = "fg-info-box success";
    banner.innerHTML =
      `<strong>CLO3 Winner — Insertion Sort (${pctSaved}% fewer comparisons):</strong> Needed only ` +
      `<strong>${it.comparisons} comparisons</strong> &amp; <strong>${it.mutations} shifts</strong> vs. Bubble Sort's ` +
      `<strong>${bt.comparisons} comparisons</strong> &amp; <strong>${bt.mutations} swaps</strong> on this nearly sorted UAE desk log.`;
  } else {
    banner.className = "fg-info-box";
    banner.innerHTML =
      `<strong>CLO3 Insight (Reversed Worst-Case):</strong> Both algorithms scale quadratically ` +
      `(${bt.comparisons} vs. ${it.comparisons} comparisons), while Insertion Sort avoids 3-assignment swap overhead.`;
  }

  upsertChart("chartSortOps", {
    type: "bar",
    data: {
      labels: ["Comparisons", "Swaps / Shifts"],
      datasets: [
        { label: "Bubble Sort (Early-Exit)", data: [bt.comparisons, bt.mutations], backgroundColor: "#f97316" },
        { label: "Insertion Sort", data: [it.comparisons, it.mutations], backgroundColor: "#10b981" },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        title: { display: true, text: "Exact Operation Counts (Lower is Better)", color: "#f8fafc" },
        legend: { labels: { color: "#cbd5e1" } },
      },
      scales: CHART_DARK_SCALES,
    },
  });

  upsertChart("chartSortTime", {
    type: "bar",
    data: {
      labels: ["Bubble Sort", "Insertion Sort"],
      datasets: [
        {
          label: "Runtime (µs)",
          data: [Number(bt.elapsed_us).toFixed(2), Number(it.elapsed_us).toFixed(2)],
          backgroundColor: ["#f97316", "#10b981"],
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        title: { display: true, text: "Measured Execution Time (µs)", color: "#f8fafc" },
        legend: { display: false },
      },
      scales: CHART_DARK_SCALES,
    },
  });

  $("bubbleTracePre").textContent = (bt.trace || []).join("\n");
  $("insertionTracePre").textContent = (it.trace || []).join("\n");
  $("sortRankedBody").innerHTML = data.ranked_items
    .map(
      (r, idx) => `<tr>
        <td>${idx + 1}</td><td>#${r.report_id}</td><td>${escapeHtml(r.title)}</td>
        <td>${escapeHtml(r.category)}</td><td><code>${escapeHtml(r.date_found)}</code></td>
        <td>${r.priority_score}</td><td>${escapeHtml(r.venue_name)}</td>
      </tr>`
    )
    .join("");

  updateCloInspector("inventory", it);
}

/* ---------------------------------------------------------------------------
 * Page 4: Report ID Lookup (CLO3) & Clickable BST Inspector (CLO5)
 * ------------------------------------------------------------------------- */
async function loadLookupAndBst(overrideId = null) {
  if (overrideId !== null) $("lookupIdInput").value = overrideId;
  const targetId = Number($("lookupIdInput").value || 1038);
  const data = await apiFetch(`/api/lookup/compare?target_id=${targetId}`);

  const banner = $("lookupBanner");
  if (data.found_report) {
    const r = data.found_report;
    banner.className = "fg-info-box success";
    banner.innerHTML =
      `<strong>MATCH FOUND — Report #${r.report_id}:</strong> ${escapeHtml(r.title)} (${escapeHtml(r.category)}) · ` +
      `Held at <strong>${escapeHtml(r.venue_name)}</strong> (Locker <code>${escapeHtml(r.storage_locker)}</code>) · Priority <code>${r.priority_score}/100</code>`;
  } else {
    banner.className = "fg-info-box warn";
    banner.innerHTML =
      `<strong>SEARCH MISS — Report #${targetId}:</strong> Linear Search scanned all <strong>${data.linear.comparisons}</strong> items, ` +
      `while Binary Search stopped in <strong>${data.binary.comparisons}</strong> steps and BST in <strong>${data.bst.comparisons}</strong> steps!`;
  }

  $("lkpLinCmp").textContent = `${data.linear.comparisons} cmp`;
  $("lkpLinMeta").textContent = `${Number(data.linear.elapsed_us).toFixed(1)} µs · ${data.linear.notes}`;
  $("lkpBinCmp").textContent = `${data.binary.comparisons} cmp`;
  $("lkpBinMeta").textContent = `${Number(data.binary.elapsed_us).toFixed(1)} µs · ${data.binary.notes}`;
  $("lkpBstCmp").textContent = `${data.bst.comparisons} cmp`;
  $("lkpBstMeta").textContent = `${Number(data.bst.elapsed_us).toFixed(1)} µs · ${data.bst.notes}`;

  upsertChart("chartSearchCmp", {
    type: "bar",
    data: {
      labels: ["Linear O(n)", "Binary O(log n)", "BST O(log n)"],
      datasets: [
        {
          label: "Comparisons",
          data: [data.linear.comparisons, data.binary.comparisons, data.bst.comparisons],
          backgroundColor: ["#f59e0b", "#38bdf8", "#10b981"],
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: CHART_DARK_SCALES,
    },
  });

  $("binaryTraceBody").innerHTML = (data.binary.trace || [])
    .map(
      (step) => `<tr>
        <td>${step.iteration}</td><td>${step.low}</td><td><strong>${step.mid}</strong></td>
        <td>${step.high}</td><td><code>#${step.mid_id}</code></td><td>${escapeHtml(step.decision)}</td>
      </tr>`
    )
    .join("");

  $("bstPathCode").textContent = data.bst_path.length
    ? data.bst_path.map((id) => `#${id}`).join(" → ")
    : "Empty BST";
  $("bstStepsList").innerHTML = (data.bst_steps || [])
    .map((s) => `<li>${escapeHtml(s)}</li>`)
    .join("");

  $("bstSvgMount").innerHTML = data.bst_svg;
  $("bstInorderPre").textContent = data.inorder_ids.join("  →  ") || "Empty BST";
  $("bstNewId").value = data.next_report_id;

  // Populate manual delete dropdown
  $("bstManualDelSelect").innerHTML = data.inorder_ids
    .map((id) => `<option value="${id}">#${id}</option>`)
    .join("");
  $("btnManualDel").disabled = !data.inorder_ids.length;

  AppState.deletionExamples = data.deletion_examples;
  const ex = data.deletion_examples;
  $("btnDelLeaf").textContent = ex.leaf ? `Delete Case 1: Leaf (#${ex.leaf})` : "No Leaf Available";
  $("btnDelLeaf").disabled = !ex.leaf;
  $("btnDelOne").textContent = ex.one_child ? `Delete Case 2: 1-Child (#${ex.one_child})` : "No 1-Child Node";
  $("btnDelOne").disabled = !ex.one_child;
  $("btnDelTwo").textContent = ex.two_children ? `Delete Case 3: 2-Children (#${ex.two_children})` : "No 2-Child Node";
  $("btnDelTwo").disabled = !ex.two_children;

  updateCloInspector("lookup", data.bst);
}

async function loadArrivalCompare() {
  const probeId = Number($("arrivalProbeId").value || 1001);
  const data = await apiFetch(`/api/bst/arrival-compare?probe_id=${probeId}`);
  const arrT = data.sorted_array;
  const bstT = data.bst;

  $("arrShiftVal").textContent = `${arrT.mutations} shifts`;
  $("bstPtrVal").textContent = `${bstT.mutations} link (0 shifts)`;

  upsertChart("chartArrivalCmp", {
    type: "bar",
    data: {
      labels: ["Comparisons", "Structural Mutations (Shifts vs Pointer Links)"],
      datasets: [
        { label: "Sorted FixedCapacityArray", data: [arrT.comparisons, arrT.mutations], backgroundColor: "#ef4444" },
        { label: "Live ReportIDBST", data: [bstT.comparisons, bstT.mutations], backgroundColor: "#10b981" },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        title: { display: true, text: `Live Arrival Cost for #${data.probe_id} (n = ${data.current_n})`, color: "#f8fafc" },
        legend: { labels: { color: "#cbd5e1" } },
      },
      scales: CHART_DARK_SCALES,
    },
  });
}

/* ---------------------------------------------------------------------------
 * Page 5: Claim Verification Timeline (CLO4 — Doubly Linked List)
 * ------------------------------------------------------------------------- */
function renderSelectedClaim(sel) {
  if (!sel) return;
  AppState.selectedClaimId = sel.claim_id;
  $("doublySvgMount").innerHTML = sel.doubly_svg;
  $("btnStepPrev").disabled = !sel.can_prev;
  $("btnStepNext").disabled = !sel.can_next;
  $("btnRevertClaim").disabled = !sel.can_next;

  const st = sel.active_stage;
  if (st) {
    $("activeStageCard").innerHTML = `
      <div class="fg-kpi-label">${escapeHtml(sel.claim_id)} · Report #${sel.report_id} · ${sel.size} Stages</div>
      <div class="stage-title">${escapeHtml(st.stage_name)}</div>
      <div class="fg-muted" style="margin-bottom:0.45rem;">
        <strong>Officer:</strong> ${escapeHtml(st.officer_name)} ·
        <strong>Timestamp:</strong> ${escapeHtml(st.timestamp)}
      </div>
      <div style="font-size:0.86rem; margin-bottom:0.65rem;">
        <strong>Audit Notes:</strong> ${escapeHtml(st.notes || "—")}
      </div>
      <div style="font-size:0.8rem;">
        <code>prev</code> → <strong>${escapeHtml(sel.prev_name)}</strong> &nbsp;|&nbsp;
        <code>next</code> → <strong>${escapeHtml(sel.next_name)}</strong>
      </div>
    `;
  }
}

async function loadClaims(selectedId = null) {
  const qs = selectedId ? `?selected_id=${encodeURIComponent(selectedId)}` : "";
  const data = await apiFetch(`/api/claims${qs}`);

  const selEl = $("claimSelect");
  selEl.innerHTML = data.claims
    .map(
      (c) =>
        `<option value="${escapeHtml(c.claim_id)}">${escapeHtml(c.claim_id)} — Report #${c.report_id} (${escapeHtml(c.item_title)})</option>`
    )
    .join("");
  if (data.selected) {
    selEl.value = data.selected.claim_id;
    renderSelectedClaim(data.selected);
  }

  $("openClaimItemSelect").innerHTML = data.unclaimed_items
    .map((r) => `<option value="${r.report_id}">#${r.report_id} — ${escapeHtml(r.title)}</option>`)
    .join("");

  updateCloInspector("claims", data.telemetry);
}

/* ---------------------------------------------------------------------------
 * Page 6: Complexity & Benchmark Lab (CLO1 & CLO2)
 * ------------------------------------------------------------------------- */
async function runBenchmarks() {
  const fixedCap = Number($("benchCapSlider").value || 6000);
  $("btnRunBench").disabled = true;
  $("btnRunBench").textContent = "Running (100 · 1k · 5k)...";
  try {
    const data = await apiFetch("/api/benchmarks/run", {
      method: "POST",
      body: JSON.stringify({ fixed_capacity: fixedCap }),
    });
    AppState.benchmarkLoaded = true;
    const rows = data.summary.rows;
    AppState.lastBenchRows = rows;
    $("benchStatusNote").textContent =
      `Measured live in ${data.summary.total_elapsed_ms} ms across N = 100, 1,000, 5,000 · ` +
      `CapacityOverflowError verified: ${data.summary.overflow_verified}`;

    $("benchTableBody").innerHTML = rows
      .map(
        (r) => `<tr>
          <td><strong>${r.n.toLocaleString()}</strong></td>
          <td>${r.arr_insert_ms}</td>
          <td>${r.ll_insert_ms}</td>
          <td>${r.arr_insert_shifts.toLocaleString()}</td>
          <td>${r.ll_insert_ptr_ops.toLocaleString()}</td>
          <td>${r.arr_delete_shifts.toLocaleString()}</td>
          <td><strong>${r.ll_delete_ptr_ops}</strong></td>
          <td>${r.arr_wasted_slots.toLocaleString()}</td>
          <td>${r.arr_utilization_pct}%</td>
        </tr>`
      )
      .join("");

    const labels = rows.map((r) => String(r.n));

    upsertChart("chartBenchInsert", {
      type: "line",
      data: {
        labels,
        datasets: [
          { label: "FixedCapacityArray (ms)", data: rows.map((r) => r.arr_insert_ms), borderColor: "#ef4444", backgroundColor: "#ef4444", tension: 0.2 },
          { label: "UnclaimedInventoryList (ms)", data: rows.map((r) => r.ll_insert_ms), borderColor: "#10b981", backgroundColor: "#10b981", tension: 0.2 },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { title: { display: true, text: "A. Bulk Front Insertion Runtime (ms)", color: "#f8fafc" }, legend: { labels: { color: "#cbd5e1" } } },
        scales: CHART_DARK_SCALES,
      },
    });

    upsertChart("chartBenchDelete", {
      type: "bar",
      data: {
        labels,
        datasets: [
          { label: "Fixed Array Shifts (O(n)/claim)", data: rows.map((r) => r.arr_delete_shifts), backgroundColor: "#f97316" },
          { label: "Linked List Relinks (O(1)/claim)", data: rows.map((r) => r.ll_delete_ptr_ops), backgroundColor: "#10b981" },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { title: { display: true, text: "B. Claiming Cost (60 Claims: Shifts vs Relinks)", color: "#f8fafc" }, legend: { labels: { color: "#cbd5e1" } } },
        scales: CHART_DARK_SCALES,
      },
    });

    upsertChart("chartBenchMemory", {
      type: "bar",
      data: {
        labels,
        datasets: [
          { label: "Occupied Array Slots", data: rows.map((r) => r.n), backgroundColor: "#38bdf8", stack: "s" },
          { label: "Wasted Pre-Allocated Slots", data: rows.map((r) => r.arr_wasted_slots), backgroundColor: "#ef4444", stack: "s" },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { title: { display: true, text: `C. Static Array Memory Waste (Cap = ${fixedCap.toLocaleString()})`, color: "#f8fafc" }, legend: { labels: { color: "#cbd5e1" } } },
        scales: { ...CHART_DARK_SCALES, x: { ...CHART_DARK_SCALES.x, stacked: true }, y: { ...CHART_DARK_SCALES.y, stacked: true } },
      },
    });

    upsertChart("chartBenchLookup", {
      type: "line",
      data: {
        labels,
        datasets: [
          { label: "Fixed Array Lookup (ms)", data: rows.map((r) => r.arr_lookup_ms), borderColor: "#60a5fa", backgroundColor: "#60a5fa", tension: 0.2 },
          { label: "Linked List Lookup (ms)", data: rows.map((r) => r.ll_lookup_ms), borderColor: "#a855f7", backgroundColor: "#a855f7", borderDash: [5, 5], tension: 0.2 },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { title: { display: true, text: "D. Unsorted Lookup (60 Queries · Both O(n))", color: "#f8fafc" }, legend: { labels: { color: "#cbd5e1" } } },
        scales: CHART_DARK_SCALES,
      },
    });

    updateCloInspector("benchmark", data.telemetry);
  } finally {
    $("btnRunBench").disabled = false;
    $("btnRunBench").textContent = "Run Stress Test";
  }
}

function exportBenchCsv() {
  if (!AppState.lastBenchRows.length) {
    showToast("Run the stress test first before exporting CSV.");
    return;
  }
  const cols = [
    "n",
    "fixed_capacity",
    "arr_insert_ms",
    "ll_insert_ms",
    "arr_insert_shifts",
    "ll_insert_ptr_ops",
    "arr_delete_shifts",
    "ll_delete_ptr_ops",
    "arr_wasted_slots",
    "arr_utilization_pct",
  ];
  const lines = [cols.join(",")].concat(
    AppState.lastBenchRows.map((r) => cols.map((c) => r[c]).join(","))
  );
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "foundgrid_uae_benchmarks.csv";
  a.click();
  URL.revokeObjectURL(a.href);
  showToast("Downloaded foundgrid_uae_benchmarks.csv!");
}

/* ---------------------------------------------------------------------------
 * View Router & Event Wiring
 * ------------------------------------------------------------------------- */
async function switchView(viewName) {
  stopBfsWave();
  AppState.currentView = viewName;
  document.querySelectorAll(".fg-nav-btn").forEach((b) =>
    b.classList.toggle("active", b.dataset.view === viewName)
  );
  document.querySelectorAll(".fg-view").forEach((v) =>
    v.classList.toggle("active", v.id === `view-${viewName}`)
  );

  try {
    if (viewName === "command") {
      await loadInitialState();
    } else if (viewName === "commute") {
      await loadCommuteBfs();
    } else if (viewName === "inventory") {
      await loadInventory();
      await loadSortRace();
    } else if (viewName === "lookup") {
      await loadLookupAndBst();
      await loadArrivalCompare();
    } else if (viewName === "claims") {
      await loadClaims(AppState.selectedClaimId);
    } else if (viewName === "benchmark") {
      await loadInitialState();
      if (!AppState.benchmarkLoaded) {
        await runBenchmarks();
      }
    }
  } catch (err) {
    showToast(`Error: ${err.message}`);
  }
}

function wireEvents() {
  // Sidebar navigation
  $("sidebarNav").addEventListener("click", (e) => {
    const btn = e.target.closest(".fg-nav-btn");
    if (btn) switchView(btn.dataset.view);
  });

  // Global direct-manipulation SVG node click delegation!
  document.addEventListener("click", async (e) => {
    // 1. Clickable UAE venue node on Page 2 BFS Map
    const venueNode = e.target.closest("[data-venue-id]");
    if (venueNode && AppState.currentView === "commute") {
      stopBfsWave();
      const vid = venueNode.getAttribute("data-venue-id");
      $("bfsStartVenue").value = vid;
      $("bfsMaxHops").value = "";
      $("bfsHighlightSelect").value = "";
      await loadCommuteBfs();
      showToast(`Launched outward BFS from ${vid}!`);
      return;
    }

    // 2. Clickable BST node on Page 4 BST Diagram
    const bstNode = e.target.closest("[data-bst-id]");
    if (bstNode && AppState.currentView === "lookup") {
      const rid = Number(bstNode.getAttribute("data-bst-id"));
      await loadLookupAndBst(rid);
      showToast(`Traced root-to-target search for Report #${rid}!`);
      return;
    }

    // 3. Clickable Singly / Circular Linked List item node -> Quick Item Modal
    const itemNode = e.target.closest("[data-item-id]");
    if (itemNode) {
      const rid = Number(itemNode.getAttribute("data-item-id"));
      await openItemModal(rid);
    }
  });

  // Quick UAE hub chips on Page 1 -> jump directly into Page 2 BFS
  $("quickVenueChips").addEventListener("click", async (e) => {
    const chip = e.target.closest("[data-jump-venue]");
    if (!chip) return;
    const vid = chip.getAttribute("data-jump-venue");
    $("bfsStartVenue").value = vid;
    $("bfsMaxHops").value = "";
    await switchView("commute");
    showToast(`Exploring UAE commute rings outward from ${vid}!`);
  });

  // Modal controls
  $("btnCloseModal").addEventListener("click", closeItemModal);
  $("itemModal").addEventListener("click", (e) => {
    if (e.target === $("itemModal")) closeItemModal();
  });
  $("btnModalTraceBst").addEventListener("click", async () => {
    const rid = AppState.modalItemId;
    closeItemModal();
    if (!rid) return;
    $("lookupIdInput").value = rid;
    await switchView("lookup");
  });
  $("btnModalOpenClaim").addEventListener("click", async () => {
    const rid = AppState.modalItemId;
    closeItemModal();
    if (!rid) return;
    const res = await apiFetch("/api/claims/open", {
      method: "POST",
      body: JSON.stringify({
        report_id: rid,
        officer_name: "Ofc. Fatima Al Mansoori",
        initial_note: "Opened directly from interactive Linked List node inspector.",
      }),
    });
    AppState.selectedClaimId = res.selected.claim_id;
    showToast(`Opened ${res.selected.claim_id} for Report #${rid}!`);
    await switchView("claims");
  });
  $("btnModalClaimNow").addEventListener("click", async () => {
    const rid = AppState.modalItemId;
    closeItemModal();
    if (!rid) return;
    const res = await apiFetch(`/api/items/${rid}/claim`, {
      method: "POST",
      body: JSON.stringify({ officer_name: "Supv. Khalid Al Mazrouei" }),
    });
    renderSnapshot(res.state);
    showToast(`Claimed & unlinked Report #${rid} across all structures!`);
    await switchView(AppState.currentView);
  });

  // Reset Demo Data
  $("btnResetDemo").addEventListener("click", async () => {
    stopBfsWave();
    const res = await apiFetch("/api/reset", { method: "POST" });
    renderSnapshot(res.state);
    AppState.selectedClaimId = null;
    $("bstActionNote").style.display = "none";
    $("fixedArrayOpMsg").style.display = "none";
    $("overflowDemoMsg").style.display = "none";
    showToast("UAE demo network restored (11 venues, 28 items, 4 claims).");
    await switchView(AppState.currentView);
  });

  // Page 1: Circular Ticker Controls
  $("btnRotateAlert").addEventListener("click", async () => {
    const res = await apiFetch("/api/alerts/rotate", { method: "POST" });
    renderSnapshot(res.state);
    updateCloInspector("command", res.telemetry);
  });
  $("btnAutoRotate").addEventListener("click", toggleAutoRotate);
  $("btnRecoverAlert").addEventListener("click", async () => {
    if (!AppState.activeAlertId) return;
    const rid = AppState.activeAlertId;
    const res = await apiFetch(`/api/items/${rid}/claim`, {
      method: "POST",
      body: JSON.stringify({ officer_name: "RTA Command Desk", notes: "Recovered from urgent ring." }),
    });
    renderSnapshot(res.state);
    updateCloInspector("command", res.cll_telemetry || res.sll_telemetry);
    showToast(`Recovered Report #${rid} and preserved circular ring!`);
  });

  // Page 1: Intake Form
  $("intakeForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/api/items", {
        method: "POST",
        body: JSON.stringify({
          report_id: Number($("intakeId").value),
          title: $("intakeTitle").value.trim(),
          category: $("intakeCategory").value,
          venue_id: $("intakeVenue").value,
          finder_officer: $("intakeOfficer").value.trim(),
          storage_locker: $("intakeLocker").value.trim(),
          description: $("intakeDesc").value.trim(),
        }),
      });
      renderSnapshot(res.state);
      $("intakeTitle").value = "";
      $("intakeDesc").value = "";
      const rep = res.report;
      const sll = res.sll_telemetry;
      const bst = res.bst_telemetry;
      const cll = res.cll_telemetry;
      const box = $("intakeTelemetryBox");
      box.className = "fg-info-box success";
      box.innerHTML =
        `<strong>Logged #${rep.report_id} — ${escapeHtml(rep.title)}</strong> (${rep.is_high_priority ? "HIGH PRIORITY" : "Standard"})<br/>` +
        `• <strong>Singly LL:</strong> <code>${sll.time_complexity}</code> · ${sll.mutations} pointer ops · ${Number(sll.elapsed_us).toFixed(1)} µs<br/>` +
        `• <strong>BST Insert:</strong> <code>${bst.time_complexity}</code> · ${bst.comparisons} cmp · ${escapeHtml(bst.notes)}<br/>` +
        (cll
          ? `• <strong>Circular Ticker:</strong> <code>${cll.time_complexity}</code> · Added to UAE urgent broadcast ring!`
          : `• <strong>Circular Ticker:</strong> Skipped (standard priority)`) +
        (res.fixed_array_overflowed
          ? `<br/><span style="color:#fbbf24;">Note: 32-slot FixedCapacityArray overflowed while Linked Lists &amp; BST scaled dynamically!</span>`
          : "");
      updateCloInspector("command", cll || sll);
      showToast(`Logged Report #${rep.report_id} at ${rep.venue_name}!`);
    } catch (err) {
      showToast(`Intake error: ${err.message}`);
    }
  });

  // Page 2: Commute BFS & Wave Player
  $("btnRunBfs").addEventListener("click", () => {
    stopBfsWave();
    loadCommuteBfs();
  });
  $("btnPlayBfsWave").addEventListener("click", playBfsWave);
  $("btnStepBfsWave").addEventListener("click", async () => {
    stopBfsWave();
    const curr = $("bfsMaxHops").value;
    const next = curr === "" ? 0 : Math.min(4, Number(curr) + 1);
    $("bfsMaxHops").value = String(next);
    await loadCommuteBfs();
  });
  $("btnResetBfsWave").addEventListener("click", async () => {
    stopBfsWave();
    $("bfsMaxHops").value = "";
    await loadCommuteBfs();
  });
  ["bfsStartVenue", "bfsCategory", "bfsMaxHops", "bfsHighlightSelect"].forEach((id) =>
    $(id).addEventListener("change", loadCommuteBfs)
  );
  $("bfsMatchesBody").addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-open-claim]");
    if (!btn) return;
    const rid = Number(btn.dataset.openClaim);
    const res = await apiFetch("/api/claims/open", {
      method: "POST",
      body: JSON.stringify({
        report_id: rid,
        officer_name: "RTA BFS Match Desk",
        initial_note: `Matched via outward BFS from ${$("bfsStartVenue").value}.`,
      }),
    });
    AppState.selectedClaimId = res.selected.claim_id;
    showToast(`Opened ${res.selected.claim_id} for Report #${rid}!`);
    await switchView("claims");
  });

  // Page 3: Subtabs, Inventory & Sort Arena
  document.querySelectorAll(".fg-subtab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".fg-subtab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".fg-subpanel").forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      $(`subtab-${tab.dataset.subtab}`).classList.add("active");
      if (tab.dataset.subtab === "inv-sort") loadSortRace();
      else loadInventory();
    });
  });

  $("invPreviewSlider").addEventListener("input", () => {
    $("invPreviewVal").textContent = $("invPreviewSlider").value;
    loadInventory();
  });
  $("btnFilterInv").addEventListener("click", loadInventory);
  $("invVenueFilter").addEventListener("change", loadInventory);
  $("invCategoryFilter").addEventListener("change", loadInventory);

  $("invTableBody").addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-claim-id]");
    if (!btn) return;
    const rid = Number(btn.dataset.claimId);
    const res = await apiFetch(`/api/items/${rid}/claim`, {
      method: "POST",
      body: JSON.stringify({ officer_name: "UAE Inventory Desk" }),
    });
    renderSnapshot(res.state);
    await loadInventory();
    showToast(`Unlinked #${rid} in O(1) pointer relink (${res.sll_telemetry.comparisons} cmp).`);
  });

  $("btnRunSortRace").addEventListener("click", loadSortRace);
  ["sortKeySelect", "sortPresetSelect", "sortDirSelect"].forEach((id) =>
    $(id).addEventListener("change", loadSortRace)
  );

  // Page 4: Lookup & BST Workbench
  $("btnRunLookup").addEventListener("click", () => loadLookupAndBst());
  document.querySelectorAll("[data-preset-id]").forEach((btn) =>
    btn.addEventListener("click", () => loadLookupAndBst(Number(btn.dataset.presetId)))
  );

  async function deleteBstCase(reportId) {
    if (!reportId) return;
    const res = await apiFetch(`/api/items/${reportId}/claim`, {
      method: "POST",
      body: JSON.stringify({ officer_name: "BST Workbench" }),
    });
    renderSnapshot(res.state);
    const noteEl = $("bstActionNote");
    noteEl.style.display = "block";
    noteEl.className = "fg-info-box success";
    noteEl.textContent = res.bst_telemetry.notes;
    await loadLookupAndBst();
    await loadArrivalCompare();
    updateCloInspector("lookup", res.bst_telemetry);
    showToast(res.bst_telemetry.notes);
  }

  $("btnDelLeaf").addEventListener("click", () => deleteBstCase(AppState.deletionExamples.leaf));
  $("btnDelOne").addEventListener("click", () => deleteBstCase(AppState.deletionExamples.one_child));
  $("btnDelTwo").addEventListener("click", () => deleteBstCase(AppState.deletionExamples.two_children));
  $("btnManualDel").addEventListener("click", () => deleteBstCase(Number($("bstManualDelSelect").value)));

  $("bstInsertForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const rid = Number($("bstNewId").value);
      const res = await apiFetch("/api/items", {
        method: "POST",
        body: JSON.stringify({
          report_id: rid,
          title: $("bstNewTitle").value.trim(),
          category: $("bstNewCat").value,
          venue_id: "V07",
        }),
      });
      renderSnapshot(res.state);
      const noteEl = $("bstActionNote");
      noteEl.style.display = "block";
      noteEl.className = "fg-info-box success";
      noteEl.textContent = res.bst_telemetry.notes;
      await loadLookupAndBst(rid);
      await loadArrivalCompare();
      showToast(`Inserted #${rid} into BST!`);
    } catch (err) {
      showToast(`BST Insert error: ${err.message}`);
    }
  });

  $("btnCompareArrival").addEventListener("click", loadArrivalCompare);

  // Page 5: Claim Verification Timeline (Doubly LL + Keyboard ← / → support)
  $("claimSelect").addEventListener("change", () => loadClaims($("claimSelect").value));
  const stepClaimDir = async (direction) => {
    if (!AppState.selectedClaimId) return;
    const res = await apiFetch(`/api/claims/${AppState.selectedClaimId}/step`, {
      method: "POST",
      body: JSON.stringify({ direction }),
    });
    renderSelectedClaim(res.selected);
    updateCloInspector("claims", res.telemetry);
  };
  $("btnStepPrev").addEventListener("click", () => stepClaimDir("prev"));
  $("btnStepNext").addEventListener("click", () => stepClaimDir("next"));

  document.addEventListener("keydown", (e) => {
    if (AppState.currentView !== "claims") return;
    if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
    if (e.key === "ArrowLeft" && !$("btnStepPrev").disabled) stepClaimDir("prev");
    if (e.key === "ArrowRight" && !$("btnStepNext").disabled) stepClaimDir("next");
  });

  $("btnRevertClaim").addEventListener("click", async () => {
    const res = await apiFetch(`/api/claims/${AppState.selectedClaimId}/revert`, {
      method: "POST",
      body: JSON.stringify({ audit_note: "Supervisor rolled back disputed verification steps." }),
    });
    renderSelectedClaim(res.selected);
    updateCloInspector("claims", res.telemetry);
    showToast(`Reverted ${res.removed_count} downstream stage(s) via cursor.next = NULL!`);
  });

  $("btnCompleteClaim").addEventListener("click", async () => {
    if (!AppState.selectedClaimId) return;
    const res = await apiFetch(`/api/claims/${AppState.selectedClaimId}/complete`, { method: "POST" });
    renderSnapshot(res.state);
    renderSelectedClaim(res.selected);
    updateCloInspector("claims", res.telemetry);
    showToast(`Completed & closed ${AppState.selectedClaimId} across all UAE desks!`);
  });

  $("appendStageForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiFetch(`/api/claims/${AppState.selectedClaimId}/append`, {
      method: "POST",
      body: JSON.stringify({
        stage_name: $("appendStageName").value,
        officer_name: $("appendStageOfficer").value.trim(),
        notes: $("appendStageNotes").value.trim(),
      }),
    });
    $("appendStageNotes").value = "";
    renderSelectedClaim(res.selected);
    updateCloInspector("claims", res.telemetry);
    showToast("Appended verification stage at tail in O(1)!");
  });

  $("openClaimForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiFetch("/api/claims/open", {
      method: "POST",
      body: JSON.stringify({
        report_id: Number($("openClaimItemSelect").value),
        officer_name: $("openClaimOfficer").value.trim(),
        initial_note: $("openClaimNote").value.trim(),
      }),
    });
    await loadClaims(res.selected.claim_id);
    showToast(`Opened ${res.selected.claim_id}!`);
  });

  // Page 6: Complexity & Benchmark Lab + Live Fixed Array Micro-Lab
  $("benchCapSlider").addEventListener("input", () => {
    $("benchCapVal").textContent = $("benchCapSlider").value;
  });
  $("btnRunBench").addEventListener("click", runBenchmarks);
  $("btnExportCsv").addEventListener("click", exportBenchCsv);

  const runFixedDemo = async (action) => {
    const res = await apiFetch("/api/fixed-array/demo-op", {
      method: "POST",
      body: JSON.stringify({ action }),
    });
    renderFixedArrayBuffer(res.memory_stats, res.slots);
    const msgBox = $("fixedArrayOpMsg");
    const errBox = $("overflowDemoMsg");
    if (res.overflowed) {
      errBox.style.display = "block";
      errBox.textContent = `Caught CapacityOverflowError: ${res.error_message}`;
      msgBox.style.display = "none";
    } else {
      msgBox.style.display = "block";
      msgBox.className = "fg-info-box success";
      msgBox.textContent = res.message;
      if (res.telemetry) updateCloInspector("benchmark", res.telemetry);
    }
  };
  $("btnArrInsertFront").addEventListener("click", () => runFixedDemo("insert_front"));
  $("btnArrDeleteFront").addEventListener("click", () => runFixedDemo("delete_front"));

  $("btnOverflowDemo").addEventListener("click", async () => {
    const res = await apiFetch("/api/benchmarks/overflow-demo", { method: "POST" });
    const box = $("overflowDemoMsg");
    box.style.display = "block";
    box.textContent = `Caught CapacityOverflowError: ${res.error_message}`;
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  wireEvents();
  try {
    await loadInitialState();
  } catch (err) {
    $("tickerTitle").textContent = "Backend API unavailable — check /api/health";
    $("tickerMeta").textContent = `Error: ${err.message}`;
    showToast(`Failed to connect to Python API: ${err.message}`);
  }
});
