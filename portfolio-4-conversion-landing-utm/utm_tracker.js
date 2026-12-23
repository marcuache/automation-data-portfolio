/**
 * End-to-End UTM Attribution, Form Handling & IntersectionObserver Reveals
 */

(function () {
  const UTM_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
  const STORAGE_KEY = "medflow_utm_params";

  // Enable progressive scroll reveal only when JS is active
  document.documentElement.classList.add("js-ready");

  function initScrollReveals() {
    const targets = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window)) {
      targets.forEach((el) => el.classList.add("is-visible"));
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );

    targets.forEach((el) => observer.observe(el));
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
    const toggleEl = document.getElementById("utmToggle");
    if (debugEl) {
      debugEl.textContent = JSON.stringify(
        Object.keys(active).length ? active : { status: "No UTMs in URL yet" },
        null,
        2
      );
    }
    if (toggleEl) {
      const count = Object.keys(active).length;
      toggleEl.textContent = count > 0 ? `UTM Attribution: ${count} active` : "UTM Attribution: Ready";
    }

    return active;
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
      const sourceLabel = activeUtms.utm_source ? ` (source: ${activeUtms.utm_source})` : "";
      feedback.className = "form-feedback";
      feedback.textContent = `Audit request captured for ${name}${sourceLabel}. Ready for CRM handoff.`;
    });
  }

  const toggleBtn = document.getElementById("utmToggle");
  const panel = document.getElementById("utmPanel");
  const simBtn = document.getElementById("simulateUtmBtn");

  if (toggleBtn && panel) {
    toggleBtn.addEventListener("click", () => {
      panel.hidden = !panel.hidden;
    });
  }

  if (simBtn) {
    simBtn.addEventListener("click", () => {
      const url = new URL(window.location.href);
      url.searchParams.set("utm_source", "meta_ads");
      url.searchParams.set("utm_medium", "cpc");
      url.searchParams.set("utm_campaign", "clinic_audit_q1");
      window.history.replaceState({}, "", url.toString());
      syncUtms();
    });
  }

  initScrollReveals();
  syncUtms();
})();
