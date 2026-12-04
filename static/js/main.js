/* Beogradski maraton — shared interactions (progressive enhancement only). */

(() => {
  "use strict";

  const header = document.querySelector("[data-header]");
  const navToggle = document.querySelector("[data-nav-toggle]");

  const closeNav = () => {
    if (!header || !navToggle) return;
    header.classList.remove("nav-open");
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "Open menu");
  };

  navToggle?.addEventListener("click", () => {
    if (!header) return;
    const open = header.classList.toggle("nav-open");
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  });

  document.querySelectorAll("#primary-nav a").forEach((link) => {
    link.addEventListener("click", closeNav);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeNav();
  });

  document.addEventListener("click", (event) => {
    if (!header?.classList.contains("nav-open")) return;
    if (!header.contains(event.target)) closeNav();
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 860) closeNav();
  });

  const syncHeaderShadow = () => {
    header?.classList.toggle("is-scrolled", window.scrollY > 8);
  };
  syncHeaderShadow();
  window.addEventListener("scroll", syncHeaderShadow, { passive: true });

  /* Race-day countdown ------------------------------------------------ */

  const countdown = document.querySelector("[data-countdown]");
  if (countdown) {
    const target = new Date(countdown.dataset.target || "").getTime();
    const units = ["days", "hours", "minutes", "seconds"];
    const pad = (value) => String(value).padStart(2, "0");

    const tick = () => {
      const diff = target - Date.now();
      if (Number.isNaN(target)) return;

      if (diff <= 0) {
        countdown.innerHTML =
          '<p class="countdown-live">The gun has fired — see you at Terazije.</p>';
        return;
      }

      const values = {
        days: String(Math.floor(diff / 86_400_000)),
        hours: pad(Math.floor((diff / 3_600_000) % 24)),
        minutes: pad(Math.floor((diff / 60_000) % 60)),
        seconds: pad(Math.floor((diff / 1_000) % 60)),
      };

      units.forEach((unit) => {
        const el = countdown.querySelector(`[data-unit="${unit}"]`);
        if (el) el.textContent = values[unit];
      });
    };

    tick();
    window.setInterval(tick, 1000);
  }

  /* Runner filtering -------------------------------------------------- */

  const runnerGrid = document.querySelector("[data-runner-grid]");
  if (runnerGrid) {
    const cards = Array.from(runnerGrid.querySelectorAll("[data-runner]"));
    const search = document.querySelector("[data-runner-search]");
    const category = document.querySelector("[data-runner-category]");
    const reset = document.querySelector("[data-runner-reset]");
    const count = document.querySelector("[data-runner-count]");
    const empty = document.querySelector("[data-runner-empty]");

    const applyFilters = () => {
      const query = (search?.value || "").trim().toLowerCase();
      const selected = category?.value || "";
      let visible = 0;

      cards.forEach((card) => {
        const haystack = card.dataset.name || "";
        const matchesText = !query || haystack.includes(query);
        const matchesCategory =
          !selected || card.dataset.category === selected;
        const show = matchesText && matchesCategory;

        card.hidden = !show;
        if (show) visible += 1;
      });

      if (count) {
        count.textContent = `Showing ${visible} of ${cards.length} runners`;
      }
      if (empty) empty.hidden = visible !== 0;
    };

    search?.addEventListener("input", applyFilters);
    category?.addEventListener("change", applyFilters);
    reset?.addEventListener("click", () => {
      if (search) search.value = "";
      if (category) category.value = "";
      applyFilters();
      search?.focus();
    });

    applyFilters();
  }

  /* Registration helpers ---------------------------------------------- */

  const categorySelect = document.querySelector("[data-category-select]");
  const feeNote = document.querySelector("[data-fee-note]");

  const updateFee = () => {
    const option = categorySelect?.selectedOptions?.[0];
    if (option && feeNote) {
      feeNote.textContent = `Entry fee: ${option.dataset.fee || "—"}`;
    }
  };

  categorySelect?.addEventListener("change", updateFee);
  updateFee();

  const volunteer = document.querySelector("[data-volunteer]");
  const volunteerNote = document.querySelector("[data-volunteer-note]");

  const syncVolunteerNote = () => {
    if (volunteerNote) volunteerNote.hidden = !volunteer?.checked;
  };

  volunteer?.addEventListener("change", syncVolunteerNote);
  syncVolunteerNote();
})();
