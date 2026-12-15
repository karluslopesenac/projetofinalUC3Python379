# ADR 0001 — Flask + Jinja2 com renderização no servidor

- **Status:** Proposto (confirmar com a equipe no dia 1)
- **Contexto:** projeto acadêmico de 7 dias, 4 pessoas, sem necessidade de API pública.
- **Decisão:** usar Flask com templates Jinja2 renderizados no servidor.
- **Consequências:** (+) menos peças para integrar, curva de aprendizado baixa, deploy simples. (−) menos interatividade que uma SPA; interações pontuais ficam em JavaScript puro.
- **Alternativas:** SPA (React/Vue) — descartada pelo prazo e pela necessidade de uma API separada.
