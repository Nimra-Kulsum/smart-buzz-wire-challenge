/* Shared Dashboard Utilities, Dark Chart.js Theme, Topbar Polling, and Scope Management */

if (window.Chart) {
  Chart.defaults.color = "#cbd5e1";
  Chart.defaults.borderColor = "rgba(148, 163, 184, 0.14)";
  Chart.defaults.plugins.tooltip.backgroundColor = "#061024";
  Chart.defaults.plugins.tooltip.borderColor = "rgba(0, 229, 255, 0.45)";
  Chart.defaults.plugins.tooltip.borderWidth = 1;
}

window.BuzzApp = (() => {
  const SCOPE_KEY = "buzz_wire_scope";

  function getScope() {
    return localStorage.getItem(SCOPE_KEY) || "all";
  }

  function setScope(val) {
    localStorage.setItem(SCOPE_KEY, val);
    window.dispatchEvent(new CustomEvent("buzz:scope-changed", { detail: val }));
  }

  async function apiGet(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  async function apiPost(url, body = {}) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  function showToast(msg, type = "info") {
    const box = document.getElementById("toastContainer");
    if (!box) return;
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => el.remove(), 3400);
  }

  function fmtSeconds(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return "--";
    return `${Number(val).toFixed(2)}s`;
  }

  function fmtAccuracy(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return "--";
    return `${Number(val).toFixed(1)}%`;
  }

  function esc(str) {
    return String(str ?? "").replace(/[&<>"']/g, (m) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[m]));
  }

  function resultBadge(result) {
    const map = {
      WIN: "badge-win",
      ABORTED: "badge-aborted",
      TIMEOUT: "badge-timeout",
      IN_PROGRESS: "badge-progress",
    };
    return `<span class="badge ${map[result] || "badge-progress"}">${esc(result)}</span>`;
  }

  function sourceBadge(isSim) {
    return isSim
      ? `<span class="badge badge-sim">SIMULATED</span>`
      : `<span class="badge badge-hw">ARDUINO</span>`;
  }

  async function refreshTopbarStatus() {
    try {
      const data = await apiGet("/api/game/live");
      const ard = data.arduino || {};
      const live = data.live || {};
      const ardEl = document.getElementById("topArduinoPill");
      const liveEl = document.getElementById("topLivePill");

      if (ardEl) {
        if (ard.connected) {
          ardEl.className = "status-pill pill-connected";
          ardEl.innerHTML = `<span class="dot-pulse"></span> Arduino: ${esc(ard.port || "USB")}`;
        } else {
          ardEl.className = "status-pill pill-disconnected";
          ardEl.innerHTML = `<span class="dot-pulse"></span> Arduino: Disconnected`;
        }
      }

      if (liveEl) {
        let cls = "pill-disconnected";
        if (live.status === "PLAYING") cls = "pill-playing";
        else if (live.status === "PAUSED") cls = "pill-paused";
        else if (live.simulation_mode) cls = "pill-sim";
        const simTag = live.simulation_mode ? " • SIM" : "";
        liveEl.className = `status-pill ${cls}`;
        liveEl.textContent = `Game: ${live.status || "IDLE"}${simTag}`;
      }
    } catch (_) {
      // Topbar silent retry
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const toggle = document.getElementById("menuToggle");
    const closeBtn = document.getElementById("sidebarClose");
    const backdrop = document.getElementById("sidebarBackdrop");
    const closeNav = () => {
      if (sidebar) sidebar.classList.remove("open");
      if (backdrop) backdrop.classList.remove("open");
    };
    if (toggle && sidebar) {
      toggle.addEventListener("click", () => {
        sidebar.classList.toggle("open");
        if (backdrop) backdrop.classList.toggle("open", sidebar.classList.contains("open"));
      });
    }
    if (closeBtn) closeBtn.addEventListener("click", closeNav);
    if (backdrop) backdrop.addEventListener("click", closeNav);

    const scopeSel = document.getElementById("globalScopeSelect");
    if (scopeSel) {
      scopeSel.value = getScope();
      scopeSel.addEventListener("change", (e) => setScope(e.target.value));
    }

    refreshTopbarStatus();
    setInterval(refreshTopbarStatus, 3000);
  });

  return {
    getScope,
    setScope,
    apiGet,
    apiPost,
    showToast,
    fmtSeconds,
    fmtAccuracy,
    esc,
    resultBadge,
    sourceBadge,
    refreshTopbarStatus,
  };
})();
