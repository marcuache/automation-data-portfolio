/**
 * Interactive Workspace Tabs & End-to-End UTM Attribution Handler
 */

(function () {
  const UTM_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
  const STORAGE_KEY = "medflow_utm_params";

  function switchTab(tabName) {
    document.querySelectorAll(".shell-tab").forEach((btn) => {
      const active = btn.getAttribute("data-tab") === tabName;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });

    document.querySelectorAll(".shell-panel").forEach((panel) => {
      const active = panel.getAttribute("data-panel") === tabName;
      panel.classList.toggle("is-active", active);
      panel.hidden = !active;
    });
  }

  document.querySelectorAll(".shell-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      switchTab(btn.getAttribute("data-tab"));
    });
  });

  const openUtmLink = document.getElementById("openUtmTabLink");
  if (openUtmLink) {
    openUtmLink.addEventListener("click", () => switchTab("attribution"));
  }

  function readQueryUtms() {
    const params = new URLSearchParams(window.location.search);
    const found = {};
    UTM_KEYS.forEach((key) => {
      const val = params.get(key);
      if (val) found[key] = val.trim();
    });
    return found;
  }

  function getPersistedUtms() {
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  }

  function saveUtms(utms) {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(utms));
    } catch {
      // Ignore storage restrictions
    }
  }

  function syncUtms() {
    const incoming = readQueryUtms();
    const stored = getPersistedUtms();
    const active = Object.keys(incoming).length > 0 ? { ...stored, ...incoming } : stored;

    if (Object.keys(active).length > 0) {
      saveUtms(active);
    }

    UTM_KEYS.forEach((key) => {
      const el = document.getElementById(key);
      if (el) el.value = active[key] || "";
    });

    const debugEl = document.getElementById("utmDebugOutput");
    const footerEl = document.getElementById("utmFooterStatus");
    const payload = {
      utm_parameters: Object.keys(active).length ? active : { status: "none_in_url_yet" },
      persisted_in: "sessionStorage",
    };

    if (debugEl) {
      debugEl.textContent = JSON.stringify(payload, null, 2);
    }
    if (footerEl) {
      const count = Object.keys(active).length;
      footerEl.textContent = count > 0 ? `UTM session: ${count} active (${active.utm_source || "tracked"})` : "UTM session: ready";
    }

    return active;
  }

  const simBtn = document.getElementById("simulateUtmBtn");
  if (simBtn) {
    simBtn.addEventListener("click", () => {
      const url = new URL(window.location.href);
      url.searchParams.set("utm_source", "meta_ads");
      url.searchParams.set("utm_medium", "cpc");
      url.searchParams.set("utm_campaign", "clinic_walkthrough_q1");
      window.history.replaceState({}, "", url.toString());
      syncUtms();
    });
  }

  const form = document.getElementById("auditForm");
  const feedback = document.getElementById("formFeedback");

  if (form && feedback) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("fullName").value.trim();
      const email = document.getElementById("workEmail").value.trim();
      const emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

      if (!name || !emailValid) {
        feedback.className = "form-feedback error";
        feedback.textContent = "Please enter your name and a valid work email.";
        return;
      }

      const activeUtms = syncUtms();
      const sourceLabel = activeUtms.utm_source ? ` (UTM source: ${activeUtms.utm_source})` : "";
      feedback.className = "form-feedback";
      feedback.textContent = `Walkthrough requested for ${name}${sourceLabel}. Ready for CRM handoff.`;
    });
  }

  syncUtms();
})();
