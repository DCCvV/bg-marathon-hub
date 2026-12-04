/* Beogradski maraton — tema, navigacija i osnovne interakcije. */

(() => {
  "use strict";

  /* Tema ---------------------------------------------------------- */

  const root = document.documentElement;
  const themeToggle = document.querySelector("[data-theme-toggle]");
  const themeIcon = document.querySelector("[data-theme-icon]");
  const themeLabel = document.querySelector("[data-theme-label]");
  const themeMeta = document.querySelector('meta[name="theme-color"]');

  let theme = root.dataset.theme === "light" ? "light" : "dark";

  const syncThemeUi = () => {
    const isDark = theme === "dark";
    if (themeIcon) themeIcon.textContent = isDark ? "☀" : "☾";
    if (themeLabel) themeLabel.textContent = isDark ? "Svetla tema" : "Tamna tema";
    if (themeToggle) {
      themeToggle.setAttribute(
        "aria-label",
        isDark ? "Prebaci na svetlu temu" : "Prebaci na tamnu temu",
      );
      themeToggle.title = isDark ? "Prebaci na svetlu temu" : "Prebaci na tamnu temu";
    }
    if (themeMeta) themeMeta.content = isDark ? "#000000" : "#f4f4ef";
  };

  const applyTheme = () => {
    root.dataset.theme = theme;
    root.style.colorScheme = theme;
    syncThemeUi();
  };

  applyTheme();

  themeToggle?.addEventListener("click", () => {
    theme = theme === "dark" ? "light" : "dark";
    applyTheme();
    try {
      localStorage.setItem("bgm-theme", theme);
    } catch (_) {
      /* localStorage može biti blokiran — tema i dalje važi za stranicu. */
    }
  });

  /* Mobilna navigacija -------------------------------------------- */

  const header = document.querySelector("[data-header]");
  const navToggle = document.querySelector("[data-nav-toggle]");

  const closeNav = () => {
    if (!header || !navToggle) return;
    header.classList.remove("nav-open");
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "Otvori meni");
  };

  navToggle?.addEventListener("click", () => {
    if (!header) return;
    const open = header.classList.toggle("nav-open");
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Zatvori meni" : "Otvori meni");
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
    if (window.innerWidth > 760) closeNav();
  });

  /* Potvrda brisanja ---------------------------------------------- */

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const message = form.dataset.confirm || "Obrisati zapis?";
      if (!window.confirm(message)) event.preventDefault();
    });
  });

  /* Kotizacija na prijavi ----------------------------------------- */

  const categorySelect = document.querySelector("[data-category-select]");
  const feeNote = document.querySelector("[data-fee-note]");

  const updateFee = () => {
    const option = categorySelect?.selectedOptions?.[0];
    if (option && feeNote) {
      feeNote.textContent = `Kotizacija: ${option.dataset.fee || "—"}`;
    }
  };

  categorySelect?.addEventListener("change", updateFee);
  updateFee();
})();
