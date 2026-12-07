/* FoundGrid UAE — Citizen / Commuter Public Portal Frontend (Vanilla JS)
 * Speaks directly to the exact same pure-Python FastAPI backend (/api/*)
 * as the Security Desk Admin Console, presented in clean consumer UX.
 */

const PortalState = {
  snapshot: null,
  activeTab: "find",
  activeCategory: "ALL",
  activeUrgentAlert: null,
  claimModalReport: null,
  selectedClaimId: null,
  mapOpen: false,
};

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

function showToast(msg) {
  const wrap = $("portalToast");
  const el = document.createElement("div");
  el.className = "up-toast";
  el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

function friendlyDistanceBadge(hop) {
  if (hop === 0) return { label: "Found Right Here", cls: "up-hop-0" };
  if (hop === 1) return { label: "1 Stop Away", cls: "up-hop-1" };
  if (hop === 2) return { label: "2 Stops Away", cls: "up-hop-2" };
  return { label: `${hop} Stops Away`, cls: "up-hop-far" };
}

/* ---------------------------------------------------------------------------
 * Global Snapshot, Urgent Banner & Category Pills
 * ------------------------------------------------------------------------- */
function applySnapshot(snap) {
  PortalState.snapshot = snap;

  // Live trust metrics
  $("trustUnclaimed").textContent = snap.kpis.active_unclaimed;
  $("trustVenues").textContent = snap.kpis.connected_venues;
  $("trustUrgent").textContent = snap.kpis.urgent_alerts;

  // Urgent Recovery Strip
  const alert = snap.active_alert;
  PortalState.activeUrgentAlert = alert;
  if (alert) {
    $("urgentStripText").innerHTML =
      `<strong>${escapeHtml(alert.title)}</strong> (${escapeHtml(alert.category)}) found at ` +
      `<strong>${escapeHtml(alert.venue_name)}</strong> · Ref <code>#${alert.report_id}</code>`;
    $("btnPortalClaimAlert").disabled = false;
  } else {
    $("urgentStripText").textContent = "All urgent Passports, Emirates IDs, and Medical items have been returned!";
    $("btnPortalClaimAlert").disabled = true;
  }

  // Populate venue dropdowns once (preserving selection)
  const fillSelect = (el, items) => {
    const prev = el.value;
    el.innerHTML = items
      .map((i) => `<option value="${escapeHtml(i.value)}">${escapeHtml(i.label)}</option>`)
      .join("");
    if (prev && [...el.options].some((o) => o.value === prev)) el.value = prev;
  };

  const venueOpts = snap.venues.map((v) => ({
    value: v.venue_id,
    label: `${v.name} (${v.zone})`,
  }));
  const catOpts = snap.categories.map((c) => ({ value: c, label: c }));

  fillSelect($("portalVenueSelect"), venueOpts);
  fillSelect($("repVenue"), venueOpts);
  fillSelect($("repCategory"), catOpts);

  // Render category quick-filter pills
  const allCats = ["ALL", ...snap.categories];
  $("portalCategoryPills").innerHTML = allCats
    .map(
      (cat) =>
        `<button class="up-cat-pill ${PortalState.activeCategory === cat ? "active" : ""}" data-cat="${escapeHtml(cat)}">` +
        `${cat === "ALL" ? "All Items" : escapeHtml(cat)}</button>`
    )
    .join("");
}

async function refreshSnapshot() {
  const snap = await apiFetch("/api/state");
  applySnapshot(snap);
}

/* ---------------------------------------------------------------------------
 * Tab 1: Find Lost Item (Commute Finder powered by BFS)
 * ------------------------------------------------------------------------- */
async function runCommuteFinder() {
  const venueId = $("portalVenueSelect").value || "V02";
  const keyword = $("portalKeywordInput").value.trim();
  const maxHops = $("portalRadiusSelect").value;

  const params = new URLSearchParams({
    start_venue_id: venueId,
    category: PortalState.activeCategory,
    keyword,
  });
  if (maxHops !== "") params.set("max_hops", maxHops);

  const data = await apiFetch(`/api/commute/bfs?${params.toString()}`);

  // Update optional visual Dubai Transit Map
  $("portalMapMount").innerHTML = data.graph_svg;
  $("portalMapSummary").textContent = `${data.visited_order.length} of ${data.total_venues} Dubai desks checked`;

  const selectedVenueName =
    $("portalVenueSelect").options[$("portalVenueSelect").selectedIndex]?.text || venueId;
  $("resultsHeading").textContent = `Found Items Near ${selectedVenueName.split(" (")[0]}`;
  $("resultsSubheading").textContent =
    PortalState.activeCategory === "ALL"
      ? "Ordered closest-first along your Dubai commute network."
      : `Filtered by "${PortalState.activeCategory}" — ordered closest-first along your route.`;
  $("resultsCountBadge").textContent = `${data.ranked_matches.length} item${data.ranked_matches.length === 1 ? "" : "s"}`;

  const grid = $("portalItemsGrid");
  if (!data.ranked_matches.length) {
    grid.innerHTML = `
      <div class="up-panel-card" style="grid-column:1 / -1; text-align:center;">
        <h3>No matching items found in this range</h3>
        <p class="up-muted">Try expanding your Search Range to <strong>Entire Dubai Network</strong> or clearing the keyword filter.</p>
      </div>
    `;
    return;
  }

  grid.innerHTML = data.ranked_matches
    .map((m) => {
      const r = m.report;
      const badge = friendlyDistanceBadge(m.hop_distance);
      return `
        <article class="up-item-card">
          <div class="up-card-badges">
            <span class="up-hop-badge ${badge.cls}">${badge.label}</span>
            <span class="up-cat-tag ${r.is_high_priority ? "up-urgent-tag" : ""}">
              ${r.is_high_priority ? "Urgent · " : ""}${escapeHtml(r.category)}
            </span>
          </div>
          <h3 class="up-item-title">${escapeHtml(r.title)}</h3>
          <div class="up-item-meta">
            <div><strong>Held at:</strong> ${escapeHtml(r.venue_name)}</div>
            <div><strong>Found:</strong> ${escapeHtml(r.date_found)} · <strong>Locker:</strong> <code>${escapeHtml(r.storage_locker)}</code></div>
            <div>${escapeHtml(r.description || "Logged securely at UAE venue desk.")}</div>
          </div>
          <div class="up-item-route">
            <strong>Route:</strong> ${escapeHtml(m.commute_path_names.join(" → "))}
          </div>
          <div class="up-card-footer">
            <span class="up-ref-code">Ref #${r.report_id}</span>
            <button class="up-btn up-btn-primary" style="padding:0.46rem 0.88rem; font-size:0.82rem;" data-claim-report='${JSON.stringify({
              report_id: r.report_id,
              title: r.title,
              category: r.category,
              venue_name: r.venue_name,
              storage_locker: r.storage_locker,
            }).replaceAll("'", "&#39;")}'>
              This is Mine
            </button>
          </div>
        </article>
      `;
    })
    .join("");
}

/* ---------------------------------------------------------------------------
 * Tab 3: Track My Claim (Consumer Stepper powered by Doubly Linked List)
 * ------------------------------------------------------------------------- */
async function loadClaimTracker(selectedId = null) {
  const qs = selectedId ? `?selected_id=${encodeURIComponent(selectedId)}` : "";
  const data = await apiFetch(`/api/claims${qs}`);

  const sel = $("portalClaimSelect");
  sel.innerHTML = data.claims
    .map(
      (c) =>
        `<option value="${escapeHtml(c.claim_id)}">${escapeHtml(c.claim_id)} — ${escapeHtml(c.item_title)} (#${c.report_id})</option>`
    )
    .join("");

  const active = data.selected;
  if (!active) {
    $("claimTrackerHero").innerHTML = "<p>No active claims yet. Claim an item from the search tab to track it here.</p>";
    $("claimStepper").innerHTML = "";
    $("claimActivityFeed").innerHTML = "";
    return;
  }

  PortalState.selectedClaimId = active.claim_id;
  sel.value = active.claim_id;

  const activeStage = active.active_stage;
  const activeIdx = active.nodes.findIndex((n) => n.is_active);

  $("claimTrackerHero").innerHTML = `
    <div class="up-between">
      <div>
        <span class="up-pill-teal">${escapeHtml(active.claim_id)} · REPORT #${active.report_id}</span>
        <h3 style="margin:0.35rem 0 0.15rem;">${escapeHtml(active.item_title)}</h3>
        <div class="up-muted" style="margin:0;">
          Current Status: <strong>${escapeHtml(activeStage ? activeStage.stage_name : "Pending")}</strong>
          · Updated by ${escapeHtml(activeStage ? activeStage.officer_name : "Security Desk")}
        </div>
      </div>
      <div style="text-align:right; font-size:0.84rem; color:#0f766e;">
        <strong>Bring Emirates ID / UAE PASS</strong><br/>
        for in-person desk verification
      </div>
    </div>
  `;

  $("claimStepper").innerHTML = active.nodes
    .map((n, idx) => {
      const stateCls = n.is_active ? "current" : idx < activeIdx ? "done" : "";
      const prefix = n.is_active ? "● CURRENT" : idx < activeIdx ? "✓ COMPLETED" : "PENDING";
      return `
        <div class="up-step-card ${stateCls}">
          <div class="up-step-num">STEP ${idx + 1} · ${prefix}</div>
          <div class="up-step-name">${escapeHtml(n.stage_name)}</div>
          <div class="up-step-time">${escapeHtml(n.timestamp)} · ${escapeHtml(n.officer_name)}</div>
        </div>
      `;
    })
    .join("");

  $("claimActivityFeed").innerHTML = [...active.nodes]
    .reverse()
    .map(
      (n) => `
        <div class="up-activity-item ${n.is_active ? "active" : ""}">
          <strong>${escapeHtml(n.stage_name)}</strong> — <span>${escapeHtml(n.officer_name)}</span>
          <span style="color:#64748b; font-size:0.78rem;"> (${escapeHtml(n.timestamp)})</span>
          <div style="margin-top:0.2rem; color:#334155;">${escapeHtml(n.notes || "Stage logged.")}</div>
        </div>
      `
    )
    .join("");
}

/* ---------------------------------------------------------------------------
 * Tab 4: Check Ticket # (Direct Lookup powered by BST)
 * ------------------------------------------------------------------------- */
async function lookupTicket(reportId) {
  $("ticketIdInput").value = reportId;
  const data = await apiFetch(`/api/lookup/compare?target_id=${Number(reportId)}`);
  const box = $("ticketResultBox");

  if (!data.found_report) {
    box.innerHTML = `
      <div class="up-panel-card" style="background:#fffbeb; border-color:#fcd34d;">
        <h3 style="margin:0 0 0.25rem; color:#92400e;">Ticket #${Number(reportId)} Not Found in Active Inventory</h3>
        <p style="margin:0; font-size:0.88rem; color:#78350f;">
          This item may have already been returned to its owner, or the report number may be mistyped. Try searching by venue in <strong>Find Lost Item</strong>.
        </p>
      </div>
    `;
    return;
  }

  const r = data.found_report;
  box.innerHTML = `
    <div class="up-panel-card" style="background:#f0fdfa; border-color:#5eead4;">
      <div class="up-between">
        <div>
          <span class="up-pill-teal">ITEM LOCATED · REF #${r.report_id}</span>
          <h3 style="margin:0.35rem 0 0.25rem;">${escapeHtml(r.title)}</h3>
          <div class="up-item-meta">
            <div><strong>Category:</strong> ${escapeHtml(r.category)} ${r.is_high_priority ? "· <strong>Urgent Priority</strong>" : ""}</div>
            <div><strong>Holding UAE Venue:</strong> ${escapeHtml(r.venue_name)} (Locker <code>${escapeHtml(r.storage_locker)}</code>)</div>
            <div><strong>Logged:</strong> ${escapeHtml(r.date_found)} by ${escapeHtml(r.finder_officer)}</div>
            <div><strong>Details:</strong> ${escapeHtml(r.description || "Held safely at venue security desk.")}</div>
          </div>
        </div>
        <button class="up-btn up-btn-primary" data-claim-report='${JSON.stringify({
          report_id: r.report_id,
          title: r.title,
          category: r.category,
          venue_name: r.venue_name,
          storage_locker: r.storage_locker,
        }).replaceAll("'", "&#39;")}'>
          This is Mine — Claim
        </button>
      </div>
    </div>
  `;
}

/* ---------------------------------------------------------------------------
 * Citizen Ownership Claim Modal
 * ------------------------------------------------------------------------- */
function openClaimModal(itemMeta) {
  PortalState.claimModalReport = itemMeta;
  $("claimModalHeading").textContent = `Claim Report #${itemMeta.report_id}`;
  $("claimModalItemSummary").innerHTML =
    `<strong>${escapeHtml(itemMeta.title)}</strong> (${escapeHtml(itemMeta.category)})<br/>` +
    `Currently held at <strong>${escapeHtml(itemMeta.venue_name)}</strong> · Locker <code>${escapeHtml(itemMeta.storage_locker)}</code>`;
  $("citizenClaimForm").style.display = "flex";
  $("claimSuccessBox").style.display = "none";
  $("citizenClaimForm").reset();
  $("claimModal").classList.add("open");
  $("claimModal").setAttribute("aria-hidden", "false");
}

function closeClaimModal() {
  $("claimModal").classList.remove("open");
  $("claimModal").setAttribute("aria-hidden", "true");
  PortalState.claimModalReport = null;
}

/* ---------------------------------------------------------------------------
 * Tab Navigation & Event Wiring
 * ------------------------------------------------------------------------- */
async function switchTab(tabName) {
  PortalState.activeTab = tabName;
  document.querySelectorAll(".up-nav-link").forEach((btn) =>
    btn.classList.toggle("active", btn.dataset.tab === tabName)
  );
  document.querySelectorAll(".up-tab-panel").forEach((panel) =>
    panel.classList.toggle("active", panel.id === `tab-${tabName}`)
  );

  try {
    if (tabName === "find") {
      await runCommuteFinder();
    } else if (tabName === "track") {
      await loadClaimTracker(PortalState.selectedClaimId);
    } else if (tabName === "ticket") {
      await lookupTicket(Number($("ticketIdInput").value || 1050));
    }
  } catch (err) {
    showToast(`Could not load section: ${err.message}`);
  }
}

function wireEvents() {
  // Top nav tabs
  $("portalNav").addEventListener("click", (e) => {
    const btn = e.target.closest(".up-nav-link");
    if (btn) switchTab(btn.dataset.tab);
  });

  // Urgent Recovery Strip controls
  $("btnPortalNextAlert").addEventListener("click", async () => {
    const res = await apiFetch("/api/alerts/rotate", { method: "POST" });
    applySnapshot(res.state);
  });
  $("btnPortalClaimAlert").addEventListener("click", () => {
    const a = PortalState.activeUrgentAlert;
    if (a) openClaimModal(a);
  });

  // Tab 1: Search form, category pills & map toggle
  $("portalSearchForm").addEventListener("submit", (e) => {
    e.preventDefault();
    runCommuteFinder();
  });
  $("portalVenueSelect").addEventListener("change", runCommuteFinder);
  $("portalRadiusSelect").addEventListener("change", runCommuteFinder);

  $("portalCategoryPills").addEventListener("click", (e) => {
    const pill = e.target.closest("[data-cat]");
    if (!pill) return;
    PortalState.activeCategory = pill.dataset.cat;
    document.querySelectorAll(".up-cat-pill").forEach((p) =>
      p.classList.toggle("active", p.dataset.cat === PortalState.activeCategory)
    );
    runCommuteFinder();
  });

  $("btnToggleMap").addEventListener("click", () => {
    PortalState.mapOpen = !PortalState.mapOpen;
    $("portalMapCollapse").style.display = PortalState.mapOpen ? "block" : "none";
    $("btnToggleMap").textContent = PortalState.mapOpen ? "Hide Dubai Desk Map" : "Show Dubai Desk Map";
  });

  // Direct click on UAE map venues inside the commuter portal
  $("portalMapMount").addEventListener("click", async (e) => {
    const node = e.target.closest("[data-venue-id]");
    if (!node) return;
    const vid = node.getAttribute("data-venue-id");
    $("portalVenueSelect").value = vid;
    await runCommuteFinder();
    showToast(`Now searching outward from ${vid}!`);
  });

  // Global delegation for "This is Mine" buttons across Search & Ticket tabs
  document.addEventListener("click", (e) => {
    const claimBtn = e.target.closest("[data-claim-report]");
    if (!claimBtn) return;
    const meta = JSON.parse(claimBtn.getAttribute("data-claim-report"));
    openClaimModal(meta);
  });

  // Tab 2: Citizen "I Found Something" intake form
  $("portalReportForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await refreshSnapshot();
      const nextId = PortalState.snapshot.next_report_id;
      const res = await apiFetch("/api/items", {
        method: "POST",
        body: JSON.stringify({
          report_id: nextId,
          title: $("repTitle").value.trim(),
          category: $("repCategory").value,
          venue_id: $("repVenue").value,
          finder_officer: $("repFinder").value.trim() || "Dubai Commuter (Good Samaritan)",
          storage_locker: "DROP-IN",
          description: $("repDesc").value.trim(),
        }),
      });
      applySnapshot(res.state);
      $("portalReportForm").reset();
      const r = res.report;
      const receipt = $("reportReceiptCard");
      receipt.style.display = "block";
      receipt.innerHTML = `
        <h3 style="margin:0 0 0.35rem;">Thank You! Found Report Logged</h3>
        <div style="font-size:0.9rem;">
          <strong>Reference Ticket:</strong> <code>#${r.report_id}</code><br/>
          <strong>Item:</strong> ${escapeHtml(r.title)} (${escapeHtml(r.category)})<br/>
          <strong>Drop-Off Venue:</strong> ${escapeHtml(r.venue_name)}<br/>
          ${
            r.is_high_priority
              ? "<strong>Priority Broadcast Activated:</strong> Because this is a high-priority item, it has been added to the city-wide Urgent Recovery Alert bar immediately!"
              : "This item is now live and searchable by commuters across the Dubai network."
          }
        </div>
      `;
      showToast(`Logged Found Item #${r.report_id} — thank you for helping!`);
    } catch (err) {
      showToast(`Could not submit report: ${err.message}`);
    }
  });

  // Tab 3: Claim Tracker controls
  $("portalClaimSelect").addEventListener("change", () => loadClaimTracker($("portalClaimSelect").value));
  $("btnRefreshClaim").addEventListener("click", () => loadClaimTracker($("portalClaimSelect").value));

  // Tab 4: Ticket Lookup controls
  $("ticketLookupForm").addEventListener("submit", (e) => {
    e.preventDefault();
    lookupTicket(Number($("ticketIdInput").value));
  });
  document.querySelectorAll("[data-ticket]").forEach((btn) =>
    btn.addEventListener("click", () => lookupTicket(Number(btn.dataset.ticket)))
  );

  // Ownership Verification Modal submission
  $("btnCloseClaimModal").addEventListener("click", closeClaimModal);
  $("claimModal").addEventListener("click", (e) => {
    if (e.target === $("claimModal")) closeClaimModal();
  });

  $("citizenClaimForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const item = PortalState.claimModalReport;
    if (!item) return;
    const name = $("claimantName").value.trim();
    const idRef = $("claimantIdRef").value.trim();
    const proof = $("claimantProof").value.trim();

    try {
      const res = await apiFetch("/api/claims/open", {
        method: "POST",
        body: JSON.stringify({
          report_id: item.report_id,
          officer_name: `UAE PASS Portal (${name})`,
          initial_note: `Claimant: ${name} | ID Ref: ${idRef} | Proof: ${proof}`,
        }),
      });
      const claimId = res.selected.claim_id;
      PortalState.selectedClaimId = claimId;
      $("citizenClaimForm").style.display = "none";
      const box = $("claimSuccessBox");
      box.style.display = "block";
      box.innerHTML = `
        <h3 style="margin:0 0 0.3rem;">Claim Submitted Successfully!</h3>
        <p style="margin:0 0 0.75rem; font-size:0.88rem;">
          Your tracking number is <strong><code>${escapeHtml(claimId)}</code></strong> for Report <code>#${item.report_id}</code>.
          A security officer at <strong>${escapeHtml(item.venue_name)}</strong> has received your verification request.
        </p>
        <button id="btnGoTrackNewClaim" class="up-btn up-btn-primary up-w-full">
          Track Claim ${escapeHtml(claimId)} Live →
        </button>
      `;
      $("btnGoTrackNewClaim").addEventListener("click", async () => {
        closeClaimModal();
        await switchTab("track");
      });
      showToast(`Claim ${claimId} opened and sent to ${item.venue_name}!`);
    } catch (err) {
      showToast(`Claim error: ${err.message}`);
    }
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  wireEvents();
  try {
    await refreshSnapshot();
    await runCommuteFinder();
  } catch (err) {
    $("urgentStripText").textContent = `API connection issue: ${err.message}`;
    showToast(`Connection error: ${err.message}`);
  }
});
