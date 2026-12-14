"use strict";

document.addEventListener("DOMContentLoaded", () => {
  /* Menu mobile */
  const botao = document.querySelector(".menu-botao");
  const menu = document.getElementById("menu");
  if (botao && menu) {
    botao.addEventListener("click", () => {
      const aberto = menu.classList.toggle("aberto");
      botao.setAttribute("aria-expanded", String(aberto));
    });
  }

  /* Filtro rápido na tabela, sem recarregar a página */
  const tabela = document.querySelector("table[data-filtravel]");
  const campoBusca = document.querySelector('.filtros input[name="q"]');
  const contagem = document.querySelector(".contagem");
  if (tabela && campoBusca) {
    const linhas = Array.from(tabela.tBodies[0].rows).filter((l) => !l.querySelector(".vazio"));
    campoBusca.addEventListener("input", () => {
      const termo = campoBusca.value.trim().toLowerCase();
      let visiveis = 0;
      linhas.forEach((linha) => {
        const mostrar = linha.textContent.toLowerCase().includes(termo);
        linha.hidden = !mostrar;
        if (mostrar) visiveis += 1;
      });
      if (contagem) contagem.textContent = `${visiveis} registro(s)`;
    });
  }

  /* Estado de "carregando" no botão de exportar */
  const exportar = document.getElementById("btn-exportar");
  if (exportar) {
    exportar.addEventListener("click", () => {
      exportar.setAttribute("aria-busy", "true");
      setTimeout(() => exportar.removeAttribute("aria-busy"), 1500);
    });
  }

  /* Confirmação para ações destrutivas: <button data-confirmar="Tem certeza?"> */
  document.addEventListener("click", (ev) => {
    const alvo = ev.target.closest("[data-confirmar]");
    if (alvo && !window.confirm(alvo.dataset.confirmar)) ev.preventDefault();
  });

  /* Alertas somem sozinhos */
  document.querySelectorAll(".alerta").forEach((a) => setTimeout(() => a.remove(), 6000));
});
