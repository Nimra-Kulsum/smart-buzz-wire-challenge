/* Public Demo Shared Helpers, Dark Chart.js Theme & Browser Web Audio Synthesizer */

if (window.Chart) {
  Chart.defaults.color = "#cbd5e1";
  Chart.defaults.borderColor = "rgba(148, 163, 184, 0.14)";
  Chart.defaults.plugins.tooltip.backgroundColor = "#061024";
  Chart.defaults.plugins.tooltip.borderColor = "rgba(0, 229, 255, 0.45)";
  Chart.defaults.plugins.tooltip.borderWidth = 1;
}

window.DemoApp = (() => {
  let audioCtx = null;

  function ensureAudioCtx() {
    if (!audioCtx && (window.AudioContext || window.webkitAudioContext)) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      audioCtx = new Ctx();
    }
    if (audioCtx && audioCtx.state === "suspended") {
      audioCtx.resume();
    }
    return audioCtx;
  }

  function playBeep(type, volume = 0.6) {
    try {
      const ctx = ensureAudioCtx();
      if (!ctx || volume <= 0) return;
      const now = ctx.currentTime;

      const playTone = (freq, startOffset, dur, wave = "sine") => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = wave;
        osc.frequency.setValueAtTime(freq, now + startOffset);
        gain.gain.setValueAtTime(0.001, now + startOffset);
        gain.gain.exponentialRampToValueAtTime(0.28 * volume, now + startOffset + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.001, now + startOffset + dur);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now + startOffset);
        osc.stop(now + startOffset + dur);
      };

      if (type === "start") {
        playTone(523.25, 0.00, 0.14);
        playTone(659.25, 0.12, 0.14);
        playTone(783.99, 0.24, 0.24);
      } else if (type === "mistake") {
        playTone(170, 0.00, 0.28, "sawtooth");
        playTone(230, 0.02, 0.26, "square");
      } else if (type === "victory") {
        playTone(523.25, 0.00, 0.12);
        playTone(659.25, 0.11, 0.12);
        playTone(783.99, 0.22, 0.12);
        playTone(1046.5, 0.34, 0.40);
      }
    } catch (_) {}
  }

  async function apiGet(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  function esc(str) {
    return String(str ?? "").replace(/[&<>"']/g, (m) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[m]));
  }

  function fmtSeconds(v) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "--";
    return `${Number(v).toFixed(2)}s`;
  }

  function fmtAccuracy(v) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "--";
    return `${Number(v).toFixed(1)}%`;
  }

  function resultBadge(result) {
    const map = { WIN: "badge-win", TIMEOUT: "badge-timeout", ABORTED: "badge-aborted" };
    return `<span class="badge ${map[result] || "badge-progress"}">${esc(result)}</span>`;
  }

  function demoBadge() {
    return `<span class="badge badge-sim">SAMPLE / DEMO</span>`;
  }

  function showToast(msg, type = "info") {
    const box = document.getElementById("toastContainer");
    if (!box) return;
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => el.remove(), 3200);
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
  });

  return { apiGet, esc, fmtSeconds, fmtAccuracy, resultBadge, demoBadge, showToast, playBeep };
})();
