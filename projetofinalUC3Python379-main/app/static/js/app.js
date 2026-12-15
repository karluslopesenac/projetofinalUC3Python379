"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const menuButton = document.querySelector(".menu-botao");
  const sidebar = document.getElementById("sidebar");
  const scrim = document.getElementById("sidebar-scrim");
  const closeMenu = () => {
    if (!sidebar || !scrim || !menuButton) return;
    sidebar.classList.remove("is-open");
    scrim.classList.remove("is-visible");
    menuButton.setAttribute("aria-expanded", "false");
  };
  if (menuButton && sidebar && scrim) {
    menuButton.addEventListener("click", () => {
      const open = sidebar.classList.toggle("is-open");
      scrim.classList.toggle("is-visible", open);
      menuButton.setAttribute("aria-expanded", String(open));
    });
    scrim.addEventListener("click", closeMenu);
    document.addEventListener("keydown", (event) => { if (event.key === "Escape") closeMenu(); });
  }

  const table = document.querySelector("table[data-filtravel]");
  const search = document.querySelector('.filtros input[name="q"]');
  const count = document.querySelector(".contagem");
  if (table && search && table.tBodies.length) {
    const rows = Array.from(table.tBodies[0].rows).filter((row) => !row.querySelector(".vazio"));
    search.addEventListener("input", () => {
      const term = search.value.trim().toLowerCase();
      let visible = 0;
      rows.forEach((row) => {
        const show = row.textContent.toLowerCase().includes(term);
        row.hidden = !show;
        if (show) visible += 1;
      });
      if (count) count.textContent = `${visible} registro(s)`;
    });
  }
  document.addEventListener("click", (event) => {
    const target = event.target.closest("[data-confirmar]");
    if (target && !window.confirm(target.dataset.confirmar)) event.preventDefault();
  });
  document.querySelectorAll(".mensagem").forEach((message) => {
    window.setTimeout(() => message.remove(), 7000);
  });
});
