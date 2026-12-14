# ADR 0003 — CSV com `;`, UTF-8 com BOM e neutralização de fórmulas

- **Status:** Aceito
- **Contexto:** o usuário final abre o arquivo no Excel em português.
- **Decisão:** separador `;` (padrão do Excel pt-BR), codificação `utf-8-sig` (BOM) para preservar acentos, e prefixo `'` em células que começam com `=`, `+`, `-`, `@` para evitar injeção de fórmulas. A exportação respeita os filtros ativos na tela.
- **Consequências:** abre corretamente no Excel e no LibreOffice. Programas que esperam `,` precisarão configurar o delimitador.
