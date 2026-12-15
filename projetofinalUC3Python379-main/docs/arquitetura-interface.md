# Arquitetura da interface

- **Renderização no servidor** com Flask + Jinja2 (ver ADR 0001).
- **Blueprint `ui`** (`app/ui/routes.py`): painel, histórico de transferências e exportação CSV.
- **Camada de dados desacoplada**: a interface só conhece 3 funções (ver `contrato-integracao.md`).
- **Templates**: `base.html` define estrutura e menu; `_tabela_transferencias.html` é reutilizado no painel e no histórico.
- **CSS** em um único arquivo, com variáveis (tema claro/escuro automático) e layout responsivo (grid/flexbox). Em telas ≤ 700 px a tabela vira lista de cartões.
- **JavaScript** puro: menu mobile, filtro rápido na tabela, estado de carregamento do botão CSV e confirmação de ações destrutivas.
