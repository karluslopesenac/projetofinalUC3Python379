# Controle de Equipamentos — Interface, painel e documentação (Pessoa 4)

Módulo de interface do projeto: painel inicial, histórico visual de transferências com filtros, exportação CSV, layout responsivo, documentação e testes.

> Esta pasta contém **apenas a parte da Pessoa 4**. Ela roda sozinha com dados de demonstração e é integrada aos módulos das Pessoas 1–3 no dia 4 (ver `docs/contrato-integracao.md`).

## Como executar
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```
Acesse http://127.0.0.1:5000

## Testes
```bash
pytest -v
```

## Estrutura
```
app/
  __init__.py            fábrica da aplicação (create_app)
  ui/routes.py           painel, histórico e exportação CSV
  ui/dados_demo.py       dados de demonstração (trocar na integração)
  templates/             base.html, dashboard, transferências, 404, tabela reutilizável
  static/css/style.css   estilos, tema claro/escuro e responsivo
  static/js/app.js       menu mobile, filtro rápido, confirmações
docs/
  arquitetura-interface.md, diagramas.md, contrato-integracao.md
  manual-usuario.md, roteiro-demonstracao.md
  adr/                   decisões de arquitetura
tests/                   testes da interface e da exportação CSV
```

## Funcionalidades
- Painel com cartões de resumo e últimas transferências
- Histórico com filtros por texto, período e local
- Exportação CSV (respeita filtros; `;`, UTF-8 com BOM; protegida contra injeção de fórmulas)
- Layout responsivo (tabela vira cartões no celular) e tema claro/escuro automático
- Acessibilidade básica: rótulos nos campos, `aria-*` no menu, foco visível

## Documentação
| Documento | Conteúdo |
|---|---|
| `docs/manual-usuario.md` | Passo a passo para o usuário final |
| `docs/diagramas.md` | Componentes, sequência do CSV e navegação (Mermaid) |
| `docs/adr/` | Decisões de arquitetura |
| `docs/contrato-integracao.md` | O que as Pessoas 1–3 precisam entregar para a interface |
| `docs/roteiro-demonstracao.md` | Roteiro da apresentação final |

## Equipe
| Integrante | Responsabilidade |
|---|---|
| Pessoa 1 | Arquitetura, banco e autenticação |
| Pessoa 2 | Equipamentos |
| Pessoa 3 | Categorias e locais |
| Pessoa 4 | Interface, painel, CSV, documentação e demonstração |
