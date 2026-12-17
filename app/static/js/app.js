"use strict";

/* =========================================================
   Tema: "claro", "escuro" ou automático (segue o sistema).
   A escolha fica salva no navegador (localStorage).
   O <head> de base.html aplica o tema salvo antes da pintura,
   para a página não "piscar".
   ========================================================= */
const TEMA_CHAVE = "vertice-tema";
const COR_DO_NAVEGADOR = { light: "#f4f6fb", dark: "#080d19" };

function temaSalvo() {
  try { return localStorage.getItem(TEMA_CHAVE); } catch (erro) { return null; }
}

function salvarTema(valor) {
  try {
    if (valor) localStorage.setItem(TEMA_CHAVE, valor);
    else localStorage.removeItem(TEMA_CHAVE);
  } catch (erro) { /* navegador sem armazenamento: o tema vale só nesta página */ }
}

/* Tema que está de fato sendo exibido: "light" ou "dark". */
function temaEfetivo() {
  const atributo = document.documentElement.dataset.theme;
  if (atributo === "light" || atributo === "dark") return atributo;
  return window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
}

function atualizarControlesDeTema() {
  const efetivo = temaEfetivo();
  const escolha = temaSalvo();

  const meta = document.getElementById("meta-theme-color");
  if (meta) meta.setAttribute("content", COR_DO_NAVEGADOR[efetivo]);

  document.querySelectorAll("[data-tema]").forEach((botao) => {
    const ativo = botao.dataset.tema === "automatico" ? !escolha
      : botao.dataset.tema === escolha;
    botao.classList.toggle("is-active", ativo);
    botao.setAttribute("aria-pressed", String(ativo));
  });

  document.querySelectorAll("[data-tema-status]").forEach((texto) => {
    const nomeAgora = efetivo === "light" ? "claro" : "escuro";
    texto.textContent = escolha
      ? `Manual: ${escolha}. Clique em uma opção para mudar.`
      : `Automático: segue o sistema (agora ${nomeAgora}).`;
  });

  document.querySelectorAll("[data-theme-toggle]").forEach((botao) => {
    const proximo = efetivo === "light" ? "escuro" : "claro";
    botao.textContent = efetivo === "light" ? "☾" : "☀";
    botao.title = `Mudar para tema ${proximo}`;
    botao.setAttribute("aria-label", `Mudar para tema ${proximo}`);
  });
}

function aplicarTema(valor) {
  const raiz = document.documentElement;
  if (valor === "claro") raiz.dataset.theme = "light";
  else if (valor === "escuro") raiz.dataset.theme = "dark";
  else delete raiz.dataset.theme;
  salvarTema(valor);
  atualizarControlesDeTema();
}

document.addEventListener("DOMContentLoaded", () => {
  /* ----- Tema ----- */
  atualizarControlesDeTema();
  window.matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => {
    if (!temaSalvo()) atualizarControlesDeTema();
  });
  document.querySelectorAll("[data-theme-toggle]").forEach((botao) => {
    botao.addEventListener("click", () => {
      aplicarTema(temaEfetivo() === "light" ? "escuro" : "claro");
    });
  });
  document.querySelectorAll("[data-tema]").forEach((botao) => {
    botao.addEventListener("click", () => {
      aplicarTema(botao.dataset.tema === "automatico" ? null : botao.dataset.tema);
    });
  });

  /* ----- Menu mobile ----- */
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

  /* ----- Filtro rápido na tabela ----- */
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

  /* ----- Confirmação de ações destrutivas ----- */
  document.addEventListener("click", (event) => {
    const target = event.target.closest("[data-confirmar]");
    if (target && !window.confirm(target.dataset.confirmar)) event.preventDefault();
  });

  /* ----- Mensagens que somem sozinhas ----- */
  document.querySelectorAll(".mensagem").forEach((message) => {
    window.setTimeout(() => message.remove(), 7000);
  });
});
