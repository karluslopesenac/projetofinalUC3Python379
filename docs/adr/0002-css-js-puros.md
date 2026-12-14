# ADR 0002 — CSS e JavaScript puros, sem framework

- **Status:** Proposto
- **Contexto:** pouco tempo e interface simples (painel, tabela, filtros).
- **Decisão:** um único `style.css` com variáveis CSS e um `app.js` sem dependências.
- **Consequências:** (+) zero build, zero dependências, funciona offline. (−) sem componentes prontos; mais código de estilo manual.
- **Alternativas:** Bootstrap/Tailwind — viáveis, mas adicionam dependência e dificultam explicar o código na apresentação.
