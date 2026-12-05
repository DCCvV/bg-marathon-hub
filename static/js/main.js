/* Beogradski maraton - tema, navigacija i osnovne interakcije. */

(() => {
  "use strict";

  /* Tema ---------------------------------------------------------- */

  const root = document.documentElement;
  const themeToggle = document.querySelector("[data-theme-toggle]");
  const themeIcon = document.querySelector("[data-theme-icon]");
  const themeLabel = document.querySelector("[data-theme-label]");
  const themeMeta = document.querySelector('meta[name="theme-color"]');

  let theme = root.dataset.theme === "light" ? "light" : "dark";

  function updateThemeUi() {
    const isDark = theme === "dark";
    if (themeIcon) themeIcon.textContent = isDark ? "☀" : "☾";
    if (themeLabel) themeLabel.textContent = isDark ? "Svetla tema" : "Tamna tema";
    if (themeToggle) {
      const label = isDark ? "Prebaci na svetlu temu" : "Prebaci na tamnu temu";
      themeToggle.setAttribute("aria-label", label);
      themeToggle.title = label;
    }
    if (themeMeta) themeMeta.content = isDark ? "#000000" : "#f4f4ef";
  }

  function applyTheme(nextTheme) {
    theme = nextTheme;
    root.dataset.theme = theme;
    root.style.colorScheme = theme;
    updateThemeUi();
  }

  applyTheme(theme);

  themeToggle?.addEventListener("click", () => {
    applyTheme(theme === "dark" ? "light" : "dark");
    try {
      localStorage.setItem("bgm-theme", theme);
    } catch {
      /* localStorage moze biti blokiran - tema i dalje vazi za stranicu. */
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

  /* Validacija formi ---------------------------------------------- */

  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  const validationMessages = {
    full_name: "Ime i prezime je obavezno.",
    email: "Unesi ispravnu imejl adresu.",
    category: "Izaberi kategoriju.",
    checkpoint_id: "Izaberi okrepnu stanicu.",
    shirt_size: "Izaberi ispravnu veličinu majice.",
  };

  let validationId = 0;

  function formFields(form) {
    return [...form.querySelectorAll("input, select")].filter(
      (field) =>
        field.name && field.type !== "checkbox" && field.type !== "hidden",
    );
  }

  const errorNodeFor = (field) => {
    const holder = field.closest(".field");
    if (!holder) return null;
    let node = holder.querySelector(".field-error");
    if (!node) {
      node = document.createElement("p");
      node.className = "field-error";
      node.id = `field-error-${++validationId}`;
      node.setAttribute("role", "alert");
      holder.append(node);
    }
    return node;
  };

  const setFieldState = (field, message) => {
    const holder = field.closest(".field");
    const node = errorNodeFor(field);
    const invalid = Boolean(message);

    holder?.classList.toggle("is-invalid", invalid);

    if (invalid) {
      field.setAttribute("aria-invalid", "true");
      if (node) {
        node.textContent = message;
        node.hidden = false;
        field.setAttribute("aria-describedby", node.id);
      }
      return;
    }

    field.removeAttribute("aria-invalid");
    if (node) {
      node.textContent = "";
      node.hidden = true;
      if (field.getAttribute("aria-describedby") === node.id) {
        field.removeAttribute("aria-describedby");
      }
    }
  };

  const fieldMessage = (field) => {
    const value = field.value.trim();

    if (field.required && !value) {
      return validationMessages[field.name] || "Ovo polje je obavezno.";
    }
    if (field.name === "email" && value && !emailPattern.test(value)) {
      return validationMessages.email;
    }
    if (field.name === "checkpoint_id" && value && !/^\d+$/.test(value)) {
      return validationMessages.checkpoint_id;
    }
    if (
      field.name === "shirt_size" &&
      value &&
      field instanceof HTMLSelectElement
    ) {
      const valid = [...field.options].some((option) => option.value === value);
      if (!valid) return validationMessages.shirt_size;
    }
    return "";
  };

  // Na submit proveravamo sva polja; posle toga greske se ciste na input/change.
  document.querySelectorAll("form[data-validate]").forEach((form) => {
    form.noValidate = true;
    const fields = formFields(form);
    const summary = form.querySelector("[data-form-error]");

    fields.forEach((field) => {
      const revalidate = () => {
        if (field.getAttribute("aria-invalid") === "true") {
          setFieldState(field, fieldMessage(field));
        }
        if (
          summary &&
          fields.every((item) => item.getAttribute("aria-invalid") !== "true")
        ) {
          summary.textContent = "";
          summary.hidden = true;
        }
      };

      field.addEventListener("input", revalidate);
      field.addEventListener("change", revalidate);
      field.addEventListener("blur", () => {
        if (field.value.trim() || field.required) {
          setFieldState(field, fieldMessage(field));
        }
      });
    });

    form.addEventListener("submit", (event) => {
      let firstInvalid = null;

      fields.forEach((field) => {
        const message = fieldMessage(field);
        setFieldState(field, message);
        if (message && !firstInvalid) firstInvalid = field;
      });

      if (firstInvalid) {
        event.preventDefault();
        if (summary) {
          summary.textContent = "Ispravi označena polja.";
          summary.hidden = false;
        }
        firstInvalid.focus();
        return;
      }

      if (summary) {
        summary.textContent = "";
        summary.hidden = true;
      }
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
