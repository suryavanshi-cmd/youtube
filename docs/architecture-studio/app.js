const STORAGE_KEY = "yt_studio_architecture_v2";

function deepClone(obj) {
  return JSON.parse(JSON.stringify(obj));
}

function loadState() {
  const base = deepClone(window.STUDIO_ARCHITECTURE);
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (!saved) return base;
    const parsed = JSON.parse(saved);
    if (parsed && Array.isArray(parsed.nodes) && Array.isArray(parsed.suggestions)) {
      return { ...base, ...parsed };
    }
  } catch {
    // Ignore malformed localStorage and fall back to bundled data
  }
  return base;
}

let state = loadState();
let currentMode = "optimized_v2";
let layerFilter = "all";
let computeFilter = "all";
let zoomScale = 1;
let activeNodeId = null;

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      nodes: state.nodes,
      edges: state.edges,
      suggestions: state.suggestions
    }));
  } catch {
    // Storage quota exceeded or disabled
  }
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => { el.hidden = true; }, 2600);
}

function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else if (k.startsWith("data-")) node.setAttribute(k, v);
    else if (k in node) node[k] = v;
    else node.setAttribute(k, v);
  }
  for (const child of children) {
    if (typeof child === "string") node.append(document.createTextNode(child));
    else if (child) node.append(child);
  }
  return node;
}

// ---------------------------------------------------------------------------
// Accessible Tabs + hidden="until-found" + beforematch sync
// ---------------------------------------------------------------------------
function initTabs() {
  const tablist = document.querySelector('[role="tablist"]');
  const tabs = [...tablist.querySelectorAll('[role="tab"]')];
  const panels = [...document.querySelectorAll('[role="tabpanel"]')];

  function selectTab(selected, moveFocus = false) {
    tabs.forEach((tab, idx) => {
      const active = tab === selected;
      tab.setAttribute("aria-selected", String(active));
      tab.toggleAttribute("focusgroupstart", active);
      const panel = panels[idx];
      if (active) {
        panel.removeAttribute("hidden");
        panel.setAttribute("tabindex", "0");
      } else {
        panel.setAttribute("hidden", "until-found");
        panel.removeAttribute("tabindex");
      }
    });
    selected.scrollIntoView({ block: "nearest", inline: "nearest" });
    if (moveFocus) selected.focus();
  }

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => selectTab(tab));
    tab.addEventListener("focus", () => {
      if (document.activeElement === tab && tab.getAttribute("aria-selected") !== "true") {
        selectTab(tab);
      }
    });
  });

  // Keyboard fallback when native `focusgroup` is unavailable
  if (!Object.hasOwn(HTMLElement.prototype, "focusGroup")) {
    tablist.addEventListener("keydown", (e) => {
      const i = tabs.indexOf(document.activeElement);
      if (i === -1) return;
      if (e.key === "ArrowRight") {
        e.preventDefault();
        selectTab(tabs[(i + 1) % tabs.length], true);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        selectTab(tabs[(i - 1 + tabs.length) % tabs.length], true);
      } else if (e.key === "Home") {
        e.preventDefault();
        selectTab(tabs[0], true);
      } else if (e.key === "End") {
        e.preventDefault();
        selectTab(tabs[tabs.length - 1], true);
      }
    });
  }

  panels.forEach((panel, idx) => {
    panel.addEventListener("beforematch", () => selectTab(tabs[idx]));
  });
}

// ---------------------------------------------------------------------------
// Header Meta, Filters, Legend
// ---------------------------------------------------------------------------
function renderChrome() {
  const metaStrip = document.getElementById("meta-strip");
  metaStrip.replaceChildren(
    el("span", { class: "meta-item" }, [el("strong", { text: "main: " }), state.meta.branches.main.ref]),
    el("span", { class: "meta-item" }, [el("strong", { text: "claude/agents-structure: " }), state.meta.branches.agentsStructure.ref]),
    el("span", { class: "meta-item" }, [el("strong", { text: "Channels: " }), `${state.channels.length} isolated brands`]),
    el("span", { class: "meta-item" }, [el("strong", { text: "Tests: " }), state.meta.tests])
  );

  const layerSel = document.getElementById("filter-layer");
  const editLayer = document.getElementById("edit-layer");
  layerSel.length = 1;
  editLayer.replaceChildren();
  for (const l of state.layers) {
    layerSel.append(el("option", { value: l.id, text: l.label }));
    editLayer.append(el("option", { value: l.id, text: l.label }));
  }

  const compSel = document.getElementById("filter-compute");
  const editComp = document.getElementById("edit-compute");
  compSel.length = 1;
  editComp.replaceChildren();
  for (const [id, c] of Object.entries(state.computeBadges)) {
    compSel.append(el("option", { value: id, text: c.label }));
    editComp.append(el("option", { value: id, text: c.label }));
  }

  const legend = document.getElementById("legend-bar");
  const chips = [
    el("span", { class: "toolbar-label", text: "Layers:" }),
    ...state.layers.map((l) =>
      el("span", { class: "legend-chip" }, [
        el("span", { class: "legend-dot", style: `background:${l.color}` }),
        l.label
      ])
    ),
    el("span", { class: "toolbar-label", text: " | Edges:" }),
    el("span", { class: "legend-chip" }, [el("span", { class: "legend-dot", style: "background:#475569" }), "Data"]),
    el("span", { class: "legend-chip" }, [el("span", { class: "legend-dot", style: "background:#D97706" }), "Gate"]),
    el("span", { class: "legend-chip" }, [el("span", { class: "legend-dot", style: "background:#059669" }), "Colab GPU"]),
    el("span", { class: "legend-chip" }, [el("span", { class: "legend-dot", style: "background:#0F766E" }), "Colab TPU"]),
    el("span", { class: "legend-chip" }, [el("span", { class: "legend-dot", style: "background:#4F46E5" }), "Feedback"])
  ];
  legend.replaceChildren(...chips);
}

// ---------------------------------------------------------------------------
// Wide Diagram Renderer (Nodes + Curved SVG Edges)
// ---------------------------------------------------------------------------
const EDGE_COLORS = {
  data: "#64748b",
  gate: "#d97706",
  feedback: "#4f46e5",
  "offload-gpu": "#059669",
  "offload-tpu": "#0f766e",
  publish: "#0284c7"
};

function layerById(id) {
  return state.layers.find((l) => l.id === id) || state.layers[0];
}

function visibleNodes() {
  return state.nodes.filter((n) => {
    const inMode = !n.modes || n.modes.includes(currentMode);
    if (!inMode) return false;
    const matchLayer = layerFilter === "all" || n.layer === layerFilter;
    const matchCompute = computeFilter === "all" || n.compute === computeFilter;
    return matchLayer && matchCompute;
  });
}

function renderDiagram() {
  const nodesLayer = document.getElementById("nodes-layer");
  const svg = document.getElementById("edges-svg");
  const activeSet = new Set(visibleNodes().map((n) => n.id));
  const nodeMap = new Map(state.nodes.map((n) => [n.id, n]));

  // Render Nodes
  const nodeEls = [];
  for (const n of state.nodes) {
    if (n.modes && !n.modes.includes(currentMode)) continue;
    const layer = layerById(n.layer);
    const comp = state.computeBadges[n.compute] || state.computeBadges.mac;
    const dimmed = !activeSet.has(n.id);

    const card = el("button", {
      type: "button",
      class: `arch-node${dimmed ? " is-dimmed" : ""}`,
      "data-id": n.id,
      style: `left:${n.x}px; top:${n.y}px; width:${n.w}px; height:${n.h}px; --node-color:${layer.color}; --node-border:${layer.border};`
    }, [
      el("div", { class: "node-top" }, [
        el("span", { class: "node-title", text: n.title })
      ]),
      el("div", { class: "node-subtitle", text: n.subtitle }),
      el("div", { class: "node-footer" }, [
        el("span", {
          class: "compute-tag",
          style: `background:${comp.bg}; color:${comp.color};`,
          text: comp.label
        }),
        el("span", {
          class: "status-tag",
          "data-status": n.status,
          text: n.status === "optimized-v2" ? "v2 Opt" : n.status
        })
      ])
    ]);

    card.addEventListener("click", () => openNodeInspector(n.id));
    card.addEventListener("mouseenter", () => highlightNeighborhood(n.id));
    card.addEventListener("mouseleave", () => highlightNeighborhood(null));
    nodeEls.push(card);
  }
  nodesLayer.replaceChildren(...nodeEls);

  // Render SVG Edges + Arrow Markers
  const defs = Object.entries(EDGE_COLORS).map(([type, color]) =>
    `<marker id="arrow-${type}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${color}"/></marker>`
  ).join("");

  const paths = [];
  for (const e of state.edges) {
    const a = nodeMap.get(e.from);
    const b = nodeMap.get(e.to);
    if (!a || !b) continue;
    if ((a.modes && !a.modes.includes(currentMode)) || (b.modes && !b.modes.includes(currentMode))) continue;

    const ax = a.x + a.w / 2;
    const ay = a.y + a.h / 2;
    const bx = b.x + b.w / 2;
    const by = b.y + b.h / 2;

    // Anchor on nearest horizontal or vertical border
    const dx = bx - ax;
    const dy = by - ay;
    let x1 = ax, y1 = ay, x2 = bx, y2 = by;
    if (Math.abs(dx) >= Math.abs(dy)) {
      x1 = dx >= 0 ? a.x + a.w : a.x;
      x2 = dx >= 0 ? b.x : b.x + b.w;
    } else {
      y1 = dy >= 0 ? a.y + a.h : a.y;
      y2 = dy >= 0 ? b.y : b.y + b.h;
    }

    const cx = (x1 + x2) / 2;
    const cy = (y1 + y2) / 2;
    const d = Math.abs(dx) >= Math.abs(dy)
      ? `M ${x1} ${y1} C ${cx} ${y1}, ${cx} ${y2}, ${x2} ${y2}`
      : `M ${x1} ${y1} C ${x1} ${cy}, ${x2} ${cy}, ${x2} ${y2}`;

    const color = EDGE_COLORS[e.type] || "#64748b";
    const dashed = e.type === "feedback" || e.type.startsWith("offload") ? 'stroke-dasharray="6 4"' : "";
    const dim = !activeSet.has(a.id) || !activeSet.has(b.id) ? "0.18" : "0.85";

    paths.push(
      `<g class="edge-group" data-from="${e.from}" data-to="${e.to}" opacity="${dim}">
        <path d="${d}" fill="none" stroke="${color}" stroke-width="2.2" ${dashed} marker-end="url(#arrow-${e.type})"/>
        <rect x="${cx - 46}" y="${cy - 9}" width="92" height="17" rx="4" fill="#ffffff" stroke="${color}" stroke-opacity="0.3"/>
        <text x="${cx}" y="${cy + 3}" text-anchor="middle" font-size="9.5" font-weight="600" fill="${color}">${escapeHtml(e.label)}</text>
      </g>`
    );
  }
  svg.innerHTML = `<defs>${defs}</defs>${paths.join("")}`;
}

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, (m) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;"
  }[m]));
}

function highlightNeighborhood(nodeId) {
  const nodes = [...document.querySelectorAll(".arch-node")];
  const edges = [...document.querySelectorAll(".edge-group")];
  if (!nodeId) {
    renderDiagram();
    return;
  }
  const connected = new Set([nodeId]);
  edges.forEach((g) => {
    const f = g.getAttribute("data-from");
    const t = g.getAttribute("data-to");
    const hit = f === nodeId || t === nodeId;
    g.setAttribute("opacity", hit ? "1" : "0.1");
    if (hit) { connected.add(f); connected.add(t); }
  });
  nodes.forEach((n) => {
    n.classList.toggle("is-dimmed", !connected.has(n.getAttribute("data-id")));
  });
}

function applyZoom(scale) {
  zoomScale = Math.max(0.45, Math.min(1.45, scale));
  const stage = document.getElementById("diagram-stage");
  stage.style.transform = `scale(${zoomScale})`;
  document.getElementById("zoom-readout").textContent = `${Math.round(zoomScale * 100)}%`;
}

function fitWidth() {
  const vp = document.getElementById("diagram-viewport");
  const w = vp.clientWidth || 1100;
  applyZoom(Math.min(1, Math.max(0.48, (w - 24) / 2100)));
}

// ---------------------------------------------------------------------------
// Node Inspector & Editor (<dialog>)
// ---------------------------------------------------------------------------
function openNodeInspector(nodeId) {
  const dialog = document.getElementById("node-dialog");
  const isNew = nodeId === null;
  activeNodeId = nodeId;
  const node = isNew
    ? {
        id: `custom_${Date.now()}`,
        title: "New Studio Agent",
        subtitle: "Custom stage",
        layer: "compute",
        compute: "colab-gpu",
        status: "optimized-v2",
        modes: ["current_split", "unified_v1", "optimized_v2"],
        branch: "Custom",
        x: 920, y: 500, w: 230, h: 112,
        files: ["custom/module.py"],
        inputs: ["Upstream artifact"],
        outputs: ["Downstream artifact"],
        gate: "Define validation gate",
        bottleneck: "",
        optimization: ""
      }
    : state.nodes.find((n) => n.id === nodeId);

  if (!node) return;
  const layer = layerById(node.layer);
  const badge = document.getElementById("dialog-layer-badge");
  badge.textContent = layer.label;
  badge.style.background = layer.bg;
  badge.style.color = layer.color;

  document.getElementById("dialog-title").textContent = isNew ? "Add Architecture Node" : node.title;
  document.getElementById("edit-title").value = node.title;
  document.getElementById("edit-subtitle").value = node.subtitle;
  document.getElementById("edit-layer").value = node.layer;
  document.getElementById("edit-compute").value = node.compute;
  document.getElementById("edit-status").value = node.status;
  document.getElementById("edit-gate").value = node.gate || "";
  document.getElementById("edit-bottleneck").value = node.bottleneck || "";
  document.getElementById("edit-optimization").value = node.optimization || "";

  document.getElementById("inspector-meta").replaceChildren(
    el("div", {}, [el("strong", { text: "Branch Origin: " }), node.branch || "Custom"]),
    el("div", {}, [el("strong", { text: "Code Files: " }), ...(node.files || []).map((f, i) => [i ? ", " : "", el("code", { text: f })]).flat()]),
    el("div", {}, [el("strong", { text: "Inputs: " }), (node.inputs || []).join(" • ")]),
    el("div", {}, [el("strong", { text: "Outputs: " }), (node.outputs || []).join(" • ")])
  );

  document.getElementById("btn-delete-node").hidden = isNew;
  dialog._draftNode = node;
  dialog.showModal();
}

function initDialog() {
  const dialog = document.getElementById("node-dialog");

  // Safari fallback for closedby="any"
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    const outside = (e) => {
      const r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    let pressedOutside = false;
    dialog.addEventListener("pointerdown", (e) => { pressedOutside = outside(e); });
    dialog.addEventListener("pointerup", (e) => { if (pressedOutside && outside(e)) dialog.close("cancel"); });
  }

  dialog.addEventListener("close", () => {
    const action = dialog.returnValue;
    dialog.returnValue = "";
    if (action !== "save") return;
    const draft = dialog._draftNode;
    draft.title = document.getElementById("edit-title").value.trim() || draft.title;
    draft.subtitle = document.getElementById("edit-subtitle").value.trim() || draft.subtitle;
    draft.layer = document.getElementById("edit-layer").value;
    draft.compute = document.getElementById("edit-compute").value;
    draft.status = document.getElementById("edit-status").value;
    draft.gate = document.getElementById("edit-gate").value.trim();
    draft.bottleneck = document.getElementById("edit-bottleneck").value.trim();
    draft.optimization = document.getElementById("edit-optimization").value.trim();

    if (activeNodeId === null) {
      state.nodes.push(draft);
      showToast(`Added node "${draft.title}"`);
    } else {
      showToast(`Updated "${draft.title}"`);
    }
    saveState();
    renderDiagram();
  });

  document.getElementById("btn-delete-node").addEventListener("click", () => {
    if (!activeNodeId) return;
    state.nodes = state.nodes.filter((n) => n.id !== activeNodeId);
    state.edges = state.edges.filter((e) => e.from !== activeNodeId && e.to !== activeNodeId);
    saveState();
    dialog.close("cancel");
    renderDiagram();
    showToast("Node removed from diagram");
  });
}

// ---------------------------------------------------------------------------
// Algorithms, Compute, UX, Channels, Suggestions Renderers
// ---------------------------------------------------------------------------
function renderAlgorithms() {
  const grid = document.getElementById("algo-grid");
  grid.replaceChildren(...state.algorithms.map((a) =>
    el("article", { class: "card algo-card" }, [
      el("div", { class: "algo-head" }, [
        el("div", {}, [
          el("h3", { text: a.title }),
          el("div", { class: "algo-meta" }, [
            el("code", { text: a.sourceFile }),
            ` • ${a.complexity}`
          ])
        ]),
        el("span", { class: "badge-pill", text: a.badge })
      ]),
      el("p", { style: "margin:0; font-size:0.88rem; color:var(--text-muted);", text: a.summary }),
      el("div", { class: "algo-steps" }, a.steps.map((s) =>
        el("div", { class: "algo-step" }, [
          el("strong", { text: s.name }),
          el("span", { text: s.detail })
        ])
      )),
      el("div", { class: "algo-formula", text: a.formula })
    ])
  ));
}

function renderCompute() {
  const flow = document.getElementById("compute-flow-diagram");
  flow.replaceChildren(
    el("div", { class: "route-box", style: "border-top:4px solid #334155" }, [
      el("h4", { text: "Mac Mini (Local Control Plane)" }),
      el("ul", {}, [
        el("li", { text: "Orchestrator, Compliance Gate & Human Review" }),
        el("li", { text: "Fast 2D HTML draft previews & contact sheets" }),
        el("li", { text: "OAuth credential custody & guard-upload hooks" })
      ])
    ]),
    el("div", { class: "route-box", style: "border-top:4px solid #047857" }, [
      el("h4", { text: "Colab GPU (L4 / A100 / H100)" }),
      el("ul", {}, [
        el("li", { text: "Blender Cycles OptiX 3D (10–30× faster)" }),
        el("li", { text: "WhisperX Marathi ms forced alignment" }),
        el("li", { text: "Flux.1 / Wan2.1 B-roll + LivePortrait host" })
      ])
    ]),
    el("div", { class: "route-box", style: "border-top:4px solid #0F766E" }, [
      el("h4", { text: "Colab TPU (v5e / v2-8 XLA)" }),
      el("ul", {}, [
        el("li", { text: "Marathi LoRA fine-tuning (Gemma/Qwen)" }),
        el("li", { text: "10-channel semantic topic deduplication" }),
        el("li", { text: "MusicGen audio beds & retention bandit ML" })
      ])
    ]),
    el("div", { class: "route-box", style: "border-top:4px solid #6D28D9" }, [
      el("h4", { text: "Paid APIs & Cloud Infra" }),
      el("ul", {}, [
        el("li", { text: "Sarvam Bulbul v3 + ElevenLabs + Chirp 3 HD" }),
        el("li", { text: "Cloudflare R2 (HTTPS URLs for IG Graph API)" }),
        el("li", { text: "Supabase/Neon Postgres for multi-worker caps" })
      ])
    ])
  );

  const cards = document.getElementById("compute-cards");
  cards.replaceChildren(...state.computeAndSubscriptions.map((c) => {
    const badge = state.computeBadges[c.badge] || state.computeBadges.mac;
    return el("article", { class: "card" }, [
      el("div", { style: "display:flex; justify-content:space-between; align-items:start; gap:0.5rem;" }, [
        el("h3", { style: "margin:0; font-size:1.02rem;", text: c.tier }),
        el("span", { class: "badge-pill", style: `background:${badge.bg}; color:${badge.color};`, text: c.costProfile })
      ]),
      el("p", { style: "font-size:0.84rem; color:var(--text-muted); margin:0.4rem 0 0.75rem;", text: `Best for: ${c.bestFor}` }),
      ...c.workloads.map((w) =>
        el("div", { class: "workload-item" }, [
          el("div", { class: "workload-top" }, [
            el("strong", { style: "font-size:0.86rem;", text: w.task }),
            el("span", { class: "speed-pill", text: w.speedup })
          ]),
          el("div", { style: "font-size:0.8rem; color:var(--text-muted); margin-top:0.2rem;", text: w.detail })
        ])
      ),
      el("div", { class: "avoid-note" }, [el("strong", { text: "Anti-pattern: " }), c.avoidFor])
    ]);
  }));
}

function renderUX() {
  const notes = document.getElementById("safe-zone-notes");
  notes.replaceChildren(
    ...state.uxAndPlatforms.safeZones.zones.map((z) =>
      el("div", { style: "font-size:0.78rem; margin-bottom:0.25rem;" }, [
        el("span", { class: "legend-dot", style: `display:inline-block; vertical-align:middle; margin-right:6px; background:${z.color}` }),
        el("strong", { text: `${z.label}: ` }),
        z.note
      ])
    )
  );

  document.querySelectorAll(".ux-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".ux-toggle").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      document.getElementById("phone-frame").setAttribute("data-overlay", btn.dataset.ux);
    });
  });

  const funnel = document.getElementById("funnel-list");
  funnel.replaceChildren(...state.uxAndPlatforms.funnel.map((f) =>
    el("div", { class: "funnel-card" }, [
      el("div", { style: "font-weight:800; color:#0284C7;", text: `${f.window} — ${f.goal}` }),
      el("div", { style: "margin-top:0.25rem;" }, [el("strong", { text: "YT: " }), f.ytSignal]),
      el("div", {}, [el("strong", { text: "IG: " }), f.igSignal]),
      el("p", { style: "margin:0.35rem 0 0; color:var(--text-muted);", text: f.tactic })
    ])
  ));

  const platforms = document.getElementById("platforms-grid");
  platforms.replaceChildren(...state.uxAndPlatforms.platforms.map((p) =>
    el("article", { class: "card", style: `border-top:4px solid ${p.color};` }, [
      el("h3", { style: "margin:0 0 0.3rem;", text: p.name }),
      el("div", { style: "font-size:0.8rem; color:var(--text-muted); margin-bottom:0.5rem;", text: p.spec }),
      el("div", { style: "font-size:0.8rem; margin-bottom:0.5rem;" }, [el("strong", { text: "Repo Status: " }), p.apiStatus]),
      el("strong", { style: "font-size:0.82rem;", text: "Algorithm Signals:" }),
      el("ul", { style: "margin:0.25rem 0 0.6rem; padding-left:1.1rem; font-size:0.8rem; color:var(--text-muted);" },
        p.algorithmDrivers.map((d) => el("li", { text: d }))),
      el("strong", { style: "font-size:0.82rem;", text: "Gaps & Recommended Fixes:" }),
      el("ul", { style: "margin:0.25rem 0 0; padding-left:1.1rem; font-size:0.8rem; color:#991b1b;" },
        p.gapsAndFixes.map((g) => el("li", { text: g })))
    ])
  ));
}

function renderChannels() {
  const tbody = document.querySelector("#channels-table tbody");
  tbody.replaceChildren(...state.channels.map((ch) =>
    el("tr", {}, [
      el("td", {}, [el("code", { text: ch.id })]),
      el("td", { style: "font-weight:700;", text: ch.name }),
      el("td", {}, [el("span", { class: "badge-pill", text: ch.lang.toUpperCase() })]),
      el("td", { text: ch.topic }),
      el("td", { text: ch.tts }),
      el("td", { text: ch.visual }),
      el("td", {}, [el("span", { class: "status-tag", "data-status": "partial", text: ch.status })])
    ])
  ));
}

function renderSuggestions() {
  const list = document.getElementById("suggest-list");
  document.getElementById("suggest-count").textContent = `${state.suggestions.length} items`;
  list.replaceChildren(...state.suggestions.map((s) =>
    el("div", { class: "suggest-item" }, [
      el("div", { class: "suggest-item-head" }, [
        el("div", { style: "display:flex; align-items:center; gap:0.45rem; flex-wrap:wrap;" }, [
          el("span", { class: `prio-pill prio-${s.priority}`, text: s.priority }),
          el("span", { class: "badge-pill", text: s.target }),
          el("strong", { text: s.title })
        ]),
        el("div", { style: "display:flex; gap:0.35rem; align-items:center;" }, [
          el("span", { class: "status-tag", text: `${s.effort} effort` }),
          el("button", {
            type: "button",
            class: "btn btn-sm",
            text: s.status === "accepted" ? "Accepted ✓" : "Mark Accepted",
            onclick: () => {
              s.status = s.status === "accepted" ? "proposed" : "accepted";
              saveState();
              renderSuggestions();
            }
          }),
          el("button", {
            type: "button",
            class: "btn btn-sm btn-danger",
            text: "Remove",
            onclick: () => {
              state.suggestions = state.suggestions.filter((item) => item.id !== s.id);
              saveState();
              renderSuggestions();
            }
          })
        ])
      ]),
      el("div", { style: "font-size:0.84rem; color:var(--text-muted);", text: s.impact })
    ])
  ));
}

// ---------------------------------------------------------------------------
// Export / Import / Form Handlers
// ---------------------------------------------------------------------------
function initActions() {
  document.querySelectorAll('[data-mode]').forEach((btn) => {
    btn.addEventListener("click", () => {
      currentMode = btn.dataset.mode;
      document.querySelectorAll('[data-mode]').forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      renderDiagram();
    });
  });

  document.getElementById("filter-layer").addEventListener("change", (e) => {
    layerFilter = e.target.value;
    renderDiagram();
  });
  document.getElementById("filter-compute").addEventListener("change", (e) => {
    computeFilter = e.target.value;
    renderDiagram();
  });

  document.getElementById("zoom-in").addEventListener("click", () => applyZoom(zoomScale + 0.1));
  document.getElementById("zoom-out").addEventListener("click", () => applyZoom(zoomScale - 0.1));
  document.getElementById("zoom-fit").addEventListener("click", fitWidth);
  document.getElementById("btn-add-node").addEventListener("click", () => openNodeInspector(null));

  document.getElementById("suggest-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    state.suggestions.unshift({
      id: `SUG-${String(state.suggestions.length + 1).padStart(2, "0")}`,
      priority: fd.get("priority"),
      target: fd.get("target"),
      title: String(fd.get("title")).trim(),
      impact: String(fd.get("impact")).trim(),
      effort: fd.get("effort"),
      status: "proposed"
    });
    e.target.reset();
    saveState();
    renderSuggestions();
    showToast("Suggestion added & saved locally");
  });

  document.getElementById("btn-export-json").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "youtube-automation-architecture.json";
    a.click();
    URL.revokeObjectURL(url);
    showToast("Downloaded architecture JSON spec");
  });

  document.getElementById("btn-export-md").addEventListener("click", async () => {
    const lines = [
      `# Updated Architecture & Optimization Brief (${new Date().toISOString().slice(0, 10)})`,
      "",
      "## Active Nodes & Recommended Upgrades",
      ...state.nodes.map((n) => `- **${n.title}** [${n.compute} / ${n.status}]: ${n.optimization || n.subtitle}`),
      "",
      "## Prioritized Change Suggestions",
      ...state.suggestions.map((s) => `- [${s.priority}][${s.status}] (${s.target}) **${s.title}** — ${s.impact}`)
    ];
    try {
      await navigator.clipboard.writeText(lines.join("\n"));
      showToast("Copied Markdown Agent Brief to clipboard");
    } catch {
      showToast("Clipboard unavailable — use Export Spec JSON");
    }
  });

  const fileInput = document.getElementById("import-file-input");
  document.getElementById("btn-import-json").addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", async () => {
    const file = fileInput.files?.[0];
    if (!file) return;
    try {
      const imported = JSON.parse(await file.text());
      if (!Array.isArray(imported.nodes)) throw new Error("Invalid schema");
      state = { ...deepClone(window.STUDIO_ARCHITECTURE), ...imported };
      saveState();
      renderChrome();
      renderDiagram();
      renderSuggestions();
      showToast("Imported architecture JSON");
    } catch {
      showToast("Invalid JSON file");
    }
    fileInput.value = "";
  });

  document.getElementById("btn-reset-data").addEventListener("click", () => {
    localStorage.removeItem(STORAGE_KEY);
    state = deepClone(window.STUDIO_ARCHITECTURE);
    renderChrome();
    renderDiagram();
    renderAlgorithms();
    renderCompute();
    renderUX();
    renderChannels();
    renderSuggestions();
    showToast("Reset architecture to repository defaults");
  });
}

// Boot
initTabs();
initDialog();
renderChrome();
renderDiagram();
renderAlgorithms();
renderCompute();
renderUX();
renderChannels();
renderSuggestions();
initActions();
fitWidth();
