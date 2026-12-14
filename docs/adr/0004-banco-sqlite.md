# ADR 0004 — Banco de dados (decisão da Pessoa 1)

- **Status:** Rascunho — **a Pessoa 1 confirma a escolha**
- **Contexto:** a interface é independente do banco (ver `contrato-integracao.md`).
- **Sugestão:** SQLite para o projeto acadêmico (arquivo único, sem servidor, fácil de demonstrar).
- **Consequências:** nenhuma para a interface: ela só consome as 3 funções do contrato.
