# Vértice Patrimônio

Sistema web de gestão de patrimônio (controle de equipamentos) desenvolvido como projeto final da disciplina **UC3 – Criar aplicações web com Python** (turma 379). A aplicação permite cadastrar equipamentos, organizá-los em categorias e locais, registrar transferências entre locais, acompanhar indicadores em um painel e exportar o histórico para CSV.

O sistema é construído com **Python**, **Flask**, **SQLite** e **templates Jinja2** renderizados no servidor, com CSS e JavaScript puros (sem frameworks de front-end).

---

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Funcionalidades](#2-funcionalidades)
3. [Tecnologias](#3-tecnologias)
4. [Arquitetura](#4-arquitetura)
5. [Estrutura de pastas](#5-estrutura-de-pastas)
6. [Banco de dados](#6-banco-de-dados)
7. [Regras de negócio](#7-regras-de-negócio)
8. [Perfis de usuário e permissões](#8-perfis-de-usuário-e-permissões)
9. [Rotas da aplicação](#9-rotas-da-aplicação)
10. [Interface e telas](#10-interface-e-telas)
11. [Exportação CSV](#11-exportação-csv)
12. [Instalação e execução](#12-instalação-e-execução)
13. [Configuração (variáveis de ambiente)](#13-configuração-variáveis-de-ambiente)
14. [Testes automatizados](#14-testes-automatizados)
15. [Segurança](#15-segurança)
16. [Documentação complementar](#16-documentação-complementar)
17. [Limitações conhecidas](#17-limitações-conhecidas)
18. [Possíveis melhorias futuras](#18-possíveis-melhorias-futuras)
19. [Solução de problemas](#19-solução-de-problemas)

---

## 1. Visão geral

Em uma instituição, o patrimônio (notebooks, projetores, impressoras, monitores etc.) precisa ser identificado, localizado e acompanhado ao longo do tempo. O Vértice Patrimônio resolve isso com:

- um **código único de patrimônio** para cada equipamento (`PAT-00001`, `PAT-00002`, …);
- um **local atual** para cada equipamento, sempre atualizado pelas transferências;
- um **histórico de transferências** com data, hora, origem, destino, responsável e observação;
- **perfis de acesso** que separam quem pode alterar dados de quem apenas consulta;
- **exportação** do histórico filtrado para planilhas (Excel e LibreOffice).

O projeto foi desenvolvido em equipe de quatro pessoas, com divisão por módulos (autenticação, equipamentos, categorias/locais e interface/painel).

---

## 2. Funcionalidades

### 2.1 Autenticação e usuários
- Login por e-mail e senha, com senhas armazenadas como hash (`werkzeug.security`).
- Logout por formulário (método POST, protegido contra CSRF).
- Dois perfis: **Administrador** (`admin`) e **Consulta** (`consulta`).
- Administradores podem cadastrar, editar e excluir usuários.
- Não é possível excluir o próprio usuário nem retirar o próprio perfil de Administrador.
- Não existe senha padrão. O primeiro administrador é criado por linha de comando (ver seção 12).

![Computer](img/para_o_github.JPG)

### 2.2 Equipamentos
- Cadastro com: nome, marca, modelo, número de série, categoria, local atual, data de aquisição, valor e estado.
- Geração automática do código de patrimônio (`PAT-xxxxx`).
- Edição e exclusão (somente Administrador).
- Listagem paginada (10 itens por página) com:
  - **busca** por código, nome ou número de série;
  - **filtros** por categoria, local e estado;
  - **ordenação** por código, nome, valor ou data de aquisição;
  - manutenção dos filtros ao trocar de página.
- Ficha individual do equipamento com todos os dados cadastrais.

![Computer](img/para_o_github2.JPG)

### 2.3 Categorias
- Cadastro, edição e exclusão de categorias (somente Administrador).
- Busca por nome.
- Listagem com a quantidade de equipamentos vinculados a cada categoria.
- Uma categoria **não pode ser excluída** enquanto houver equipamentos ou transferências vinculados a ela.
- Nomes de categoria são únicos, sem diferenciar maiúsculas de minúsculas.

![Computer](img/para_o_github3.JPG)


### 2.4 Locais
- Cadastro, edição e exclusão de locais (somente Administrador).
- Cada local tem: nome, unidade, tipo, descrição e responsável.
- Um local é único pela combinação **nome + unidade** (ex.: "Laboratório 1" na unidade "Matriz").
- Listagem ordenada por unidade e nome, com a quantidade de equipamentos armazenados em cada local.
- Um local **não pode ser excluído** enquanto houver equipamentos armazenados nele ou transferências vinculadas.

![Computer](img/para_o_github4.JPG)


### 2.5 Transferências
- Registro de movimentação de um equipamento para outro local (somente Administrador).
- A origem é preenchida automaticamente com o local atual do equipamento.
- A transferência grava origem, destino, usuário responsável, data/hora e observação opcional, e atualiza o local atual do equipamento **na mesma transação**: ou tudo é gravado, ou nada é.
- Equipamentos com estado **Baixado** não podem ser transferidos.
- Histórico completo com filtros por texto, período e local.

![Computer](img/para_o_github5.JPG)


### 2.6 Painel
- Cartões de resumo: total de equipamentos, em uso, disponíveis (em estoque), em manutenção e total de transferências.
- Lista com as 5 transferências mais recentes e link para o histórico completo.

![Computer](img/para_o_github6.JPG)


### 2.7 Exportação
- Exportação do histórico de transferências em **CSV** (ver seção 11).
- O arquivo contém exatamente o que está filtrado na tela.

![Computer](img/para_o_github7.JPG)


---

## 3. Tecnologias

| Camada | Tecnologia | Versão (requirements.txt) | Função |
|---|---|---|---|
| Linguagem | Python | 3.10 ou superior | Linguagem principal |
| Framework web | Flask | `>=3.0,<4.0` | Rotas, sessões, templates, CLI |
| Templates | Jinja2 (via Flask) | incluído no Flask | Renderização HTML no servidor |
| Proteção CSRF | Flask-WTF | `>=1.2,<2.0` | Token CSRF em todos os formulários |
| Configuração | python-dotenv | `>=1.0,<2.0` | Carrega variáveis do arquivo `.env` |
| Banco de dados | SQLite 3 | incluído no Python | Armazenamento em arquivo único |
| Testes | pytest | `>=8.0,<9.0` | Testes automatizados |
| Estilo | CSS puro | — | Um único arquivo com variáveis (tema claro/escuro) |
| Interatividade | JavaScript puro | — | Menu mobile, filtro rápido, confirmações |

**Decisões de arquitetura registradas** (ver pasta `docs/adr/`): renderização no servidor com Flask/Jinja (ADR 0001), CSS e JS sem framework (ADR 0002), exportação CSV com separador `;` e proteção contra fórmulas (ADR 0003) e SQLite como banco (ADR 0004).

---

## 4. Arquitetura

### 4.1 Padrão em camadas

Os módulos de negócio seguem uma separação em três camadas:

```
Requisição HTTP
     │
     ▼
 routes.py      → recebe o pedido, verifica permissão, chama o serviço e devolve a página
     │
     ▼
 service.py     → decide e valida (regras de negócio), controla a transação
     │
     ▼
 repository.py  → executa SQL parametrizado, sem regra de negócio
     │
     ▼
 SQLite (instance/patrimonio.db)
```

Essa separação está explícita nos docstrings dos módulos: as rotas **não contêm SQL nem regra de negócio**; o serviço **valida e decide**; o repositório **só executa o SQL**.

### 4.2 Application factory

A aplicação é criada pela função `create_app()` em `app/__init__.py`. Ela:

1. carrega a configuração de `app/config.py`;
2. aceita uma configuração de teste (usada pelo pytest);
3. cria a pasta `instance/` se não existir;
4. ativa a proteção CSRF (`CSRFProtect`);
5. inicializa o banco e aplica o `schema.sql`;
6. registra os blueprints;
7. registra o processador de contexto que disponibiliza `usuario_atual` em todos os templates;
8. registra o comando de terminal `criar-admin`;
9. define o tratamento do erro 403.

### 4.3 Blueprints

Cada área funcional é um **blueprint** Flask:

| Blueprint | Prefixo de URL | Responsabilidade |
|---|---|---|
| `auth` | `/auth` | Login, logout e gestão de usuários |
| `equipamentos` | `/equipamentos` | Cadastro, edição, ficha e exclusão de equipamentos |
| `categorias` | `/categorias` | Cadastro de categorias |
| `locais` | `/locais` | Cadastro de locais |
| `ui` | (raiz) | Painel, configurações, transferências e exportação CSV |

### 4.4 Camada de acesso ao banco

- `app/db.py` abre **uma conexão por requisição**, guardada em `flask.g`, e a fecha ao final (`teardown_appcontext`).
- Toda conexão ativa `PRAGMA foreign_keys = ON` (as chaves estrangeiras são verificadas pelo SQLite) e `busy_timeout` de 5 segundos.
- A conexão usa `sqlite3.Row`, permitindo acessar colunas pelo nome (`linha["nome"]`).
- A função `transacao()` é um gerenciador de contexto que executa `BEGIN`, faz `commit` ao final ou `rollback` em caso de erro.
- A função `init_db()` aplica o `schema.sql` (com `CREATE TABLE IF NOT EXISTS`) e faz uma migração simples: se a tabela `transferencias` não tiver a coluna `observacao` (banco de versão anterior), ela é adicionada.

### 4.5 Autorização

Dois decoradores em `app/utils.py` e `app/security.py` controlam o acesso:

- `@login_required`: exige sessão válida. A cada requisição, consulta o usuário no banco e **sincroniza o perfil da sessão** com o cadastro persistido. Se o usuário foi removido, a sessão é encerrada.
- `@admin_required` / `@perfil_requerido("administrador")`: exige login **e** perfil de Administrador. Caso contrário, responde com erro 403 ou redireciona com mensagem.

### 4.6 Camada de interface (`app/ui`)

O módulo `app/ui` concentra o painel, o histórico de transferências e a exportação CSV. Ele consome três funções de consulta do arquivo `dados_demo.py`, conforme o contrato descrito em `docs/contrato-integracao.md`:

- `listar_locais()`: nomes dos locais;
- `resumo()`: totais dos cartões do painel;
- `listar_transferencias(q, inicio, fim, local)`: histórico com filtros.

> **Nota sobre o nome:** o arquivo se chama `dados_demo.py` por razões históricas, mas **não contém dados fictícios**. Todas as consultas são feitas no SQLite real.

---

## 5. Estrutura de pastas

```
projetofinalUC3Python379-main/
├── README.md                      # Este documento
├── requirements.txt               # Dependências do projeto
├── run.py                         # Ponto de entrada (python run.py)
├── schema.sql                     # Estrutura das tabelas do SQLite
├── instance/
│   └── patrimonio.db              # Banco SQLite (criado automaticamente)
├── app/
│   ├── __init__.py                # Fábrica create_app() e comando criar-admin
│   ├── config.py                  # Classe Config (SECRET_KEY, DATABASE, cookies)
│   ├── db.py                      # Conexão, transacao(), init_db()
│   ├── utils.py                   # Decoradores login_required e admin_required
│   ├── security.py                # Decorador perfil_requerido(perfil)
│   ├── blueprints/
│   │   ├── auth/
│   │   │   ├── __init__.py        # Cria o blueprint auth_bp
│   │   │   ├── routes.py          # Login, logout e CRUD de usuários
│   │   │   ├── services.py        # Autenticação, validação e hash de senha
│   │   │   └── repository.py      # SQL da tabela usuarios
│   │   ├── equipamentos/
│   │   │   ├── __init__.py        # Registra o blueprint
│   │   │   ├── routes.py          # Lista, ficha, novo, editar, excluir
│   │   │   ├── service.py         # Validações (RN01, RN07, RN08) e paginação
│   │   │   └── repository.py      # SQL da tabela equipamentos
│   │   ├── categorias/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py          # Listagem, nova, editar, excluir
│   │   │   ├── services.py        # Validação e tratamento de vínculos
│   │   │   └── repository.py      # SQL da tabela categorias
│   │   └── locais/
│   │       ├── __init__.py
│   │       ├── routes.py          # Listagem, novo, editar, excluir
│   │       ├── services.py        # Validação de campos obrigatórios
│   │       └── repository.py      # SQL da tabela locais
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── routes.py              # Painel, transferências, exportação CSV
│   │   └── dados_demo.py          # Consultas de painel e histórico (nome histórico)
│   ├── templates/
│   │   ├── base.html              # Layout comum, menu e estrutura da página
│   │   ├── dashboard.html         # Painel inicial
│   │   ├── transferencias.html    # Histórico com filtros
│   │   ├── _tabela_transferencias.html  # Tabela reutilizada no painel e no histórico
│   │   ├── configuracoes.html     # Página de configurações
│   │   ├── 404.html               # Página de erro 404
│   │   ├── auth/                  # login.html, usuarios.html, form_usuario.html
│   │   ├── equipamentos/          # lista.html, ficha.html, form.html
│   │   ├── categorias/            # index.html, form.html
│   │   └── locais/                # index.html, form.html
│   └── static/
│       ├── css/style.css          # Estilos (variáveis, tema claro/escuro, responsivo)
│       └── js/app.js              # Menu mobile, filtro rápido, confirmações
├── docs/
│   ├── manual-usuario.md          # Manual para o usuário final
│   ├── arquitetura-interface.md   # Decisões da camada de interface
│   ├── contrato-integracao.md     # Funções que a interface consome do banco
│   ├── diagramas.md               # Diagramas Mermaid (componentes, sequência, navegação)
│   └── adr/                       # Registros de decisões de arquitetura (ADR)
└── tests/
    ├── conftest.py                # Fixtures: app, client e dados de exemplo
    ├── test_equipamentos_transferencias.py
    ├── test_exportacao_csv.py
    ├── test_interface.py
    └── test_pessoa3.py
```

### 5.1 Arquivos principais

- **`run.py`**: carrega o `.env` com `load_dotenv()`, cria a aplicação com `create_app()` e a executa em modo de depuração quando chamado diretamente.
- **`schema.sql`**: define as cinco tabelas, as restrições (`CHECK`, `UNIQUE`, `FOREIGN KEY`) e os valores permitidos. É executado automaticamente na inicialização.
- **`app/config.py`**: lê `SECRET_KEY`, `DATABASE` e `SESSION_COOKIE_SECURE` do ambiente e define `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE = "Lax"` e `WTF_CSRF_TIME_LIMIT = None`.

---

## 6. Banco de dados

O banco é um **arquivo SQLite** (`instance/patrimonio.db`), criado automaticamente na primeira execução. Não é necessário instalar nenhum servidor de banco de dados.

### 6.1 Diagrama de relacionamento

```mermaid
erDiagram
    CATEGORIAS ||--o{ EQUIPAMENTOS : "classifica"
    LOCAIS ||--o{ EQUIPAMENTOS : "local atual"
    EQUIPAMENTOS ||--o{ TRANSFERENCIAS : "movimentado em"
    LOCAIS ||--o{ TRANSFERENCIAS : "origem / destino"
    USUARIOS ||--o{ TRANSFERENCIAS : "registra"
```

Em resumo:

- `equipamentos` pertence a uma categoria e está em um local (o local atual).
- `transferencias` referencia um equipamento, dois locais (origem e destino) e um usuário (responsável).

### 6.2 Tabelas

#### `usuarios`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK, AUTOINCREMENT | Identificador |
| `nome` | TEXT | NOT NULL | Nome do usuário |
| `email` | TEXT | NOT NULL, UNIQUE, NOCASE | E-mail de login (sem diferenciar maiúsculas) |
| `senha_hash` | TEXT | NOT NULL | Hash da senha (nunca a senha em texto) |
| `perfil` | TEXT | NOT NULL, CHECK IN (`admin`, `consulta`) | Perfil de acesso |
| `criado_em` | TEXT | DEFAULT CURRENT_TIMESTAMP | Data de criação |

#### `categorias`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK, AUTOINCREMENT | Identificador |
| `nome` | TEXT | NOT NULL, UNIQUE, NOCASE | Nome da categoria |
| `descricao` | TEXT | — | Descrição opcional |

#### `locais`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK, AUTOINCREMENT | Identificador |
| `nome` | TEXT | NOT NULL, NOCASE | Nome do local |
| `unidade` | TEXT | NOT NULL, NOCASE | Unidade (prédio, campus etc.) |
| `tipo` | TEXT | NOT NULL | Tipo do local (ex.: Sala, Almoxarifado) |
| `descricao` | TEXT | — | Descrição opcional |
| `responsavel` | TEXT | — | Pessoa responsável pelo local |
| — | — | UNIQUE (`nome`, `unidade`) | Não há dois locais com o mesmo nome na mesma unidade |

#### `equipamentos`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK, AUTOINCREMENT | Identificador interno |
| `codigo` | TEXT | NOT NULL, UNIQUE, CHECK `PAT-` + 5 dígitos | Código de patrimônio (ex.: `PAT-00001`) |
| `nome` | TEXT | NOT NULL | Nome do equipamento |
| `marca` | TEXT | — | Fabricante |
| `modelo` | TEXT | — | Modelo |
| `numero_serie` | TEXT | UNIQUE | Número de série (único quando preenchido) |
| `categoria_id` | INTEGER | NOT NULL, FK → `categorias`, ON DELETE RESTRICT | Categoria |
| `local_id` | INTEGER | NOT NULL, FK → `locais`, ON DELETE RESTRICT | Local atual |
| `data_aquisicao` | TEXT | NOT NULL | Data de aquisição (`AAAA-MM-DD`) |
| `valor` | REAL | NOT NULL, CHECK `valor >= 0` | Valor de aquisição |
| `estado` | TEXT | NOT NULL, CHECK IN (`Em uso`, `Em estoque`, `Em manutenção`, `Baixado`) | Situação atual |
| `observacoes` | TEXT | — | Campo previsto no schema (ver limitações) |
| `criado_em` | TEXT | DEFAULT CURRENT_TIMESTAMP | Data de criação |
| `atualizado_em` | TEXT | DEFAULT CURRENT_TIMESTAMP | Atualizado nas transferências (ver limitações) |

#### `transferencias`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK, AUTOINCREMENT | Identificador |
| `equipamento_id` | INTEGER | NOT NULL, FK → `equipamentos`, ON DELETE CASCADE | Equipamento movimentado |
| `local_origem_id` | INTEGER | NOT NULL, FK → `locais`, ON DELETE RESTRICT | Local de origem |
| `local_destino_id` | INTEGER | NOT NULL, FK → `locais`, ON DELETE RESTRICT | Local de destino |
| `usuario_id` | INTEGER | NOT NULL, FK → `usuarios`, ON DELETE RESTRICT | Responsável pela transferência |
| `data_hora` | TEXT | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Data e hora do registro |
| `observacao` | TEXT | — | Observação opcional |
| — | — | CHECK (`local_origem_id` <> `local_destino_id`) | Origem e destino não podem ser iguais |

### 6.3 Comportamento de exclusão (ON DELETE)

| Relação | Comportamento | Efeito prático |
|---|---|---|
| Excluir **categoria** com equipamentos ou transferências | **Bloqueado** (RESTRICT) | A aplicação exibe mensagem explicativa |
| Excluir **local** com equipamentos ou transferências | **Bloqueado** (RESTRICT) | A aplicação exibe mensagem explicativa |
| Excluir **usuário** com transferências registradas | **Bloqueado** (RESTRICT) | Preserva a autoria do histórico |
| Excluir **equipamento** | **Permitido**, e remove em cascata seu histórico de transferências | O histórico desse equipamento é apagado junto |

> Atenção: como a exclusão de equipamento remove em cascata as transferências, o histórico de um item excluído **não é preservado**. Se for necessário manter a rastreabilidade, prefira mudar o estado para **Baixado** em vez de excluir.

### 6.4 Índices e consistência

- As restrições `UNIQUE` criam índices automaticamente para `usuarios.email`, `categorias.nome`, `locais(nome, unidade)`, `equipamentos.codigo` e `equipamentos.numero_serie`.
- A integridade referencial é garantida pelo próprio SQLite, graças ao `PRAGMA foreign_keys = ON` em toda conexão.

---

## 7. Regras de negócio

As regras estão identificadas com códigos (RN) nos comentários do código. As regras de cadastro de equipamentos correspondem aos requisitos RF12 a RF18 do documento de requisitos.

| Código | Regra | Onde é aplicada |
|---|---|---|
| **RN01** | O código de patrimônio é gerado automaticamente no formato `PAT-00001`. | `service.cadastrar()` |
| **RN07** | O valor não pode ser negativo, e a data de aquisição não pode ser futura. | `service.validar()` |
| **RN08** | O número de série é obrigatório e deve ser único entre os equipamentos. | `service.validar()` e índice UNIQUE |

### 7.1 Validações do cadastro de equipamento

Ao salvar um equipamento, o serviço verifica, nesta ordem:

1. **Nome** é obrigatório.
2. **Número de série** é obrigatório.
3. **Categoria** deve ser escolhida.
4. **Local** deve ser escolhido.
5. **Valor** deve ser um número finito e não negativo. Aceita vírgula como separador decimal (ex.: `1234,50` ou `1234.50`).
6. **Data de aquisição** deve estar no formato `AAAA-MM-DD` e não pode ser posterior à data atual.
7. **Estado** deve ser um dos valores permitidos: `Em uso`, `Em estoque`, `Em manutenção` ou `Baixado`.
8. **Número de série** não pode existir em outro equipamento.

Se alguma regra falhar, a mensagem de erro é exibida ao usuário e o formulário é reapresentado com os dados já digitados.

### 7.2 Geração do código de patrimônio

O código é montado a partir do próximo identificador disponível: `PAT-` seguido do número com cinco dígitos (`PAT-{id:05d}`). A restrição do banco aceita códigos de `PAT-00001` até `PAT-99999`. Esse cálculo é feito dentro da transação de cadastro. Veja a limitação correspondente na seção 17.

### 7.3 Regras de transferência

Ao registrar uma transferência, a aplicação verifica:

1. O equipamento existe **e não está com estado Baixado**.
2. O local de destino existe.
3. O destino **é diferente** do local atual do equipamento (caso contrário, exibe o aviso "O equipamento já está cadastrado nesse local").

Quando as validações passam, em **uma única transação**:

- é inserida uma linha em `transferencias` com origem = local atual do equipamento, destino, usuário logado e observação;
- o `local_id` do equipamento é atualizado para o destino e o campo `atualizado_em` recebe a data atual.

A origem **não é informada pelo usuário**: ela é sempre o local atual registrado no equipamento, o que garante a consistência do histórico.

---

## 8. Perfis de usuário e permissões

O sistema possui dois perfis, armazenados como `admin` e `consulta` no banco. Na interface, o perfil `admin` aparece como **Administrador** e o perfil `consulta` aparece como **Operador**.

| Funcionalidade | Consulta | Administrador |
|---|:---:|:---:|
| Entrar e sair do sistema | ✅ | ✅ |
| Ver o painel | ✅ | ✅ |
| Listar e pesquisar equipamentos | ✅ | ✅ |
| Ver a ficha de um equipamento | ✅ | ✅ |
| Cadastrar, editar ou excluir equipamento | ❌ | ✅ |
| Listar categorias e locais | ✅ | ✅ |
| Cadastrar, editar ou excluir categorias e locais | ❌ | ✅ |
| Ver o histórico de transferências | ✅ | ✅ |
| Exportar histórico em CSV | ✅ | ✅ |
| Registrar transferência | ❌ | ✅ |
| Gerenciar usuários | ❌ | ✅ |
| Acessar a página de configurações | ✅ | ✅ |

**Regras de proteção da gestão de usuários:**

- Um administrador não pode excluir a própria conta.
- Um administrador não pode retirar o próprio perfil de Administrador (evita ficar sem nenhum administrador por engano).
- A alteração de perfil de um usuário tem efeito imediato, pois o decorador de login sincroniza o perfil da sessão com o banco a cada requisição.

---

## 9. Rotas da aplicação

Todas as rotas retornam páginas HTML, exceto a exportação CSV. Rotas marcadas com **POST** exigem token CSRF.

### 9.1 Autenticação (`/auth`)

| Método | Caminho | Acesso | Descrição |
|---|---|---|---|
| GET, POST | `/auth/login` | Público | Tela e processamento do login |
| POST | `/auth/logout` | Login | Encerra a sessão |
| GET | `/auth/usuarios` | Admin | Lista de usuários |
| GET, POST | `/auth/usuarios/novo` | Admin | Cadastro de usuário |
| GET, POST | `/auth/usuarios/<id>/editar` | Admin | Edição de usuário (senha opcional) |
| POST | `/auth/usuarios/<id>/excluir` | Admin | Exclusão de usuário |

### 9.2 Painel e configurações

| Método | Caminho | Acesso | Descrição |
|---|---|---|---|
| GET | `/` | Login | Painel com cartões e transferências recentes |
| GET | `/configuracoes` | Login | Página de configurações |

### 9.3 Equipamentos (`/equipamentos`)

| Método | Caminho | Acesso | Descrição |
|---|---|---|---|
| GET | `/equipamentos/` | Login | Lista paginada, com busca, filtros e ordenação |
| GET | `/equipamentos/<id>` | Login | Ficha do equipamento |
| GET, POST | `/equipamentos/novo` | Admin | Cadastro de equipamento |
| GET, POST | `/equipamentos/<id>/editar` | Admin | Edição de equipamento |
| POST | `/equipamentos/<id>/excluir` | Admin | Exclusão de equipamento |

Parâmetros aceitos na listagem (`/equipamentos/`):

| Parâmetro | Exemplo | Efeito |
|---|---|---|
| `q` | `q=dell` | Busca em código, nome e número de série |
| `categoria_id` | `categoria_id=2` | Filtra por categoria |
| `local_id` | `local_id=5` | Filtra por local atual |
| `estado` | `estado=Em uso` | Filtra por estado (valores inválidos são ignorados) |
| `ordem` | `ordem=valor` | Ordena por `codigo`, `nome`, `valor` ou `data` (padrão: `codigo`) |
| `pagina` | `pagina=2` | Página solicitada (10 itens por página) |

### 9.4 Categorias (`/categorias`)

| Método | Caminho | Acesso | Descrição |
|---|---|---|---|
| GET | `/categorias/` | Login | Listagem com busca (`?q=`) e contagem de equipamentos |
| GET, POST | `/categorias/nova` | Admin | Cadastro |
| GET, POST | `/categorias/<id>/editar` | Admin | Edição |
| POST | `/categorias/<id>/excluir` | Admin | Exclusão (bloqueada se houver vínculos) |

### 9.5 Locais (`/locais`)

| Método | Caminho | Acesso | Descrição |
|---|---|---|---|
| GET | `/locais/` | Login | Listagem com busca (`?q=`) e contagem de equipamentos |
| GET, POST | `/locais/novo` | Admin | Cadastro |
| GET, POST | `/locais/<id>/editar` | Admin | Edição |
| POST | `/locais/<id>/excluir` | Admin | Exclusão (bloqueada se houver vínculos) |

### 9.6 Transferências e exportação (`/transferencias`)

| Método | Caminho | Acesso | Descrição |
|---|---|---|---|
| GET | `/transferencias` | Login | Histórico com filtros |
| POST | `/transferencias/nova` | Admin | Registra uma transferência |
| GET | `/transferencias/exportar.csv` | Login | Baixa o histórico filtrado em CSV |

Parâmetros aceitos no histórico e na exportação:

| Parâmetro | Formato | Efeito |
|---|---|---|
| `q` | texto | Busca em equipamento, código, origem, destino, responsável e observação |
| `inicio` | `AAAA-MM-DD` | Data inicial (inclusiva). Data inválida é ignorada |
| `fim` | `AAAA-MM-DD` | Data final (inclusiva). Data inválida é ignorada |
| `local` | nome do local | Mostra transferências em que o local é origem **ou** destino |

Campos do formulário de nova transferência (`POST /transferencias/nova`): `equipamento_id`, `destino_id` e `observacao` (opcional).

### 9.7 Erros

| Situação | Resposta |
|---|---|
| Página inexistente | Página `404.html` com status 404 |
| Acesso sem permissão | Mensagem "Acesso não autorizado." com status 403 |
| Acesso sem login | Redirecionamento para `/auth/login` com aviso |
| Registro inexistente em rota de edição | Mensagem de erro e redirecionamento, ou 404 na ficha |

---

## 10. Interface e telas

### 10.1 Telas do sistema

| Tela | Arquivo de template | Conteúdo |
|---|---|---|
| Login | `auth/login.html` | Formulário de e-mail e senha |
| Painel | `dashboard.html` | Cartões de resumo e 5 transferências recentes |
| Lista de equipamentos | `equipamentos/lista.html` | Busca, filtros, ordenação e paginação |
| Ficha de equipamento | `equipamentos/ficha.html` | Todos os dados cadastrais do item |
| Formulário de equipamento | `equipamentos/form.html` | Cadastro e edição |
| Categorias | `categorias/index.html` e `form.html` | Listagem e formulário |
| Locais | `locais/index.html` e `form.html` | Listagem e formulário |
| Usuários | `auth/usuarios.html` e `form_usuario.html` | Listagem e formulário (admin) |
| Transferências | `transferencias.html` | Histórico, filtros e formulário de nova transferência |
| Configurações | `configuracoes.html` | Página de configurações |
| Erro 404 | `404.html` | Página de erro |

O template `_tabela_transferencias.html` é um fragmento reutilizado pelo painel e pelo histórico, evitando duplicação de HTML.

### 10.2 Layout e tema

- **Renderização no servidor** com Jinja2: a página chega pronta ao navegador.
- **Tema claro e escuro automáticos**, definidos por variáveis CSS que seguem a preferência do sistema operacional.
- **Layout responsivo** com grid e flexbox. Em telas de até **700 px**, o menu vira um botão ☰ e a tabela de transferências é exibida como uma lista de cartões, um por registro.
- Um único arquivo de estilo (`style.css`, cerca de 116 linhas), sem framework.

### 10.3 Comportamento em JavaScript

O arquivo `app/static/js/app.js` (cerca de 46 linhas) implementa, sem bibliotecas:

- **Menu mobile**: abre e fecha o menu ao clicar no botão, ao clicar fora (no "scrim") e ao pressionar a tecla Esc.
- **Filtro rápido** na tabela de transferências: enquanto o usuário digita na busca, as linhas são filtradas na hora, sem recarregar a página.
- Conforme a documentação de arquitetura, também há estado de carregamento do botão de exportação e confirmação de ações destrutivas.

A aplicação funciona normalmente sem JavaScript; o JS apenas melhora a experiência.

### 10.4 Mensagens ao usuário

As mensagens de sucesso, aviso e erro são exibidas com o sistema de *flash messages* do Flask, classificadas por categoria (`success`, `warning`, `danger`). Os textos são escritos em português e orientados à ação, por exemplo:

- "Equipamento PAT-00003 cadastrado."
- "Não é possível excluir esta categoria: existem equipamentos ou registros de transferência vinculados a ela."
- "Selecione um equipamento e um local de destino válidos."

---

## 11. Exportação CSV

O botão **Exportar CSV** da tela de transferências gera um arquivo com as seguintes características, definidas pelo **ADR 0003**:

| Característica | Valor | Motivo |
|---|---|---|
| Separador | `;` (ponto e vírgula) | Padrão do Excel em português (pt-BR) |
| Codificação | UTF-8 com BOM (`utf-8-sig`) | Acentos aparecem corretamente ao abrir no Excel |
| Nome do arquivo | `transferencias_AAAAMMDD_HHMM.csv` | Identifica a data da exportação |
| Conteúdo | Exatamente o que está filtrado na tela | Mantém a coerência com o que o usuário vê |

**Colunas:** `ID`, `Data/Hora`, `Equipamento`, `Origem`, `Destino`, `Responsável`, `Observação`.

**Proteção contra injeção de fórmulas:** se um campo de texto começar com `=`, `+`, `-`, `@`, tabulação ou retorno de carro, a aplicação insere um apóstrofo (`'`) na frente. Isso impede que um valor digitado como `=HYPERLINK(...)` seja executado pelo Excel ou LibreOffice ao abrir o arquivo. Esse comportamento é testado em `tests/test_exportacao_csv.py`.

> Programas que esperam vírgula como separador (`,`) precisarão configurar o delimitador ao importar o arquivo.

---

## 12. Instalação e execução

### 12.1 Requisitos

- **Python 3.10 ou superior** (verifique com `python --version`)
- **pip** (instalador de pacotes, normalmente incluído no Python)
- Sistema operacional: Windows, Linux ou macOS

Não é necessário instalar SQLite nem nenhum servidor de banco de dados.

### 12.2 Instalação no Windows (PowerShell)

Abra o terminal dentro da pasta do projeto e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, execute antes, na mesma janela:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 12.3 Instalação no Linux ou macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 12.4 Criar o primeiro administrador

O banco e as tabelas são criados automaticamente na primeira execução. Para cadastrar o primeiro usuário com perfil de administrador, use o comando `criar-admin`:

```bash
python -m flask --app run.py criar-admin
```

O comando pede:

1. **Nome do administrador**;
2. **E-mail** (é convertido para minúsculas);
3. **Senha**, com no mínimo **8 caracteres**, digitada duas vezes para confirmação (a digitação não é exibida).

Se o e-mail já existir, o comando informa o erro e não altera nada. **Não há senha padrão** embutida no projeto.

### 12.5 Executar o sistema

```bash
python run.py
```

Acesse **http://127.0.0.1:5000** no navegador e entre com o usuário administrador criado.

> O `run.py` inicia o servidor de desenvolvimento do Flask com `debug=True`, o que é adequado apenas para uso local. Para publicar a aplicação, use um servidor WSGI de produção (ver seção 15).

### 12.6 Comandos úteis

| Comando | Para que serve |
|---|---|
| `python -m flask --app run.py criar-admin` | Cria um usuário administrador |
| `python -m flask --app run.py init-db` | Cria ou atualiza as tabelas do banco (opcional, o sistema já faz isso ao iniciar) |
| `python run.py` | Inicia o servidor de desenvolvimento |
| `python -m pytest -q` | Executa os testes automatizados |
| `python -m flask --app run.py routes` | Lista todas as rotas registradas |

---

## 13. Configuração (variáveis de ambiente)

A configuração vem de variáveis de ambiente, que podem ser definidas diretamente no sistema ou em um arquivo `.env` na raiz do projeto (carregado automaticamente por `run.py`).

| Variável | Padrão | Descrição |
|---|---|---|
| `SECRET_KEY` | `chave-local-dev-troque-em-producao` | Chave usada para assinar a sessão. **Defina um valor próprio e secreto em qualquer ambiente real.** |
| `DATABASE` | `instance/patrimonio.db` | Caminho do arquivo SQLite. A pasta é criada se não existir. |
| `SESSION_COOKIE_SECURE` | `0` | Use `1` para que o cookie de sessão só trafegue por HTTPS. |

Exemplo de arquivo `.env`:

```env
SECRET_KEY=troque-por-uma-chave-longa-e-aleatoria
DATABASE=instance/patrimonio.db
SESSION_COOKIE_SECURE=0
```

> Observação: o README original citava um arquivo `.env.example`, mas ele não está incluído no projeto. Crie o `.env` manualmente com as variáveis acima.

Gerar uma chave segura de exemplo com Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 14. Testes automatizados

O projeto possui **23 testes** organizados com **pytest** em quatro arquivos.

### 14.1 Como executar

```bash
python -m pytest -q
```

Para ver detalhes de cada teste:

```bash
python -m pytest -v
```

### 14.2 Fixtures (`tests/conftest.py`)

- **`app`**: cria a aplicação com um banco SQLite temporário (em `tmp_path`), desativa o CSRF e insere dados de exemplo: um administrador de teste, 5 locais, 1 categoria e 8 equipamentos, cada um com uma transferência registrada.
- **`client`**: cliente HTTP do Flask já autenticado como administrador de teste.

### 14.3 Cobertura por arquivo

| Arquivo | Testes | O que verifica |
|---|:---:|---|
| `test_equipamentos_transferencias.py` | 4 | Listagem exige login; administrador cadastra equipamento; transferência atualiza o local atual; perfil Consulta não pode registrar transferência |
| `test_exportacao_csv.py` | 5 | Tipo e nome do arquivo; BOM UTF-8 e cabeçalho; exportação respeita filtros; fórmulas são neutralizadas; botão preserva os filtros |
| `test_interface.py` | 8 | Painel exibe cartões; histórico lista transferências; filtro por local; filtro por período; busca por texto; data inválida não quebra a página; página inexistente retorna 404; arquivos estáticos existem |
| `test_pessoa3.py` | 6 | Nome de categoria obrigatório; categoria não se repete ignorando maiúsculas; local único por unidade; campos obrigatórios de local; categoria vinculada não pode ser excluída; local com equipamento não pode ser excluído |

O arquivo `test_pessoa3.py` testa os **serviços** de categorias e locais com um banco isolado, substituindo a conexão por um objeto de teste. Os demais testes usam a aplicação completa.

### 14.4 Resultado atual

Todos os **23 testes passam** na versão corrigida.

Nas versões anteriores, dois testes de filtro (`test_filtro_por_local` e `test_filtro_por_periodo`) falhavam. A causa era a verificação do nome do equipamento na página inteira: o `<select>` do formulário de nova transferência lista todos os equipamentos, então o texto aparecia mesmo com a tabela filtrada corretamente. A correção restringe a verificação ao corpo da tabela (`<tbody>`), por meio do auxiliar `_corpo_tabela()` em `tests/test_interface.py`.

---

## 15. Segurança

### 15.1 Medidas implementadas

| Medida | Onde está |
|---|---|
| Senhas com hash (nunca em texto puro) | `werkzeug.security` em `auth/services.py` |
| Proteção CSRF em todos os formulários POST | `CSRFProtect` em `app/__init__.py` |
| Consultas SQL parametrizadas (contra injeção de SQL) | Todos os arquivos `repository.py` usam `?` |
| Ordenação com lista fixa (sem SQL vindo do usuário) | `ORDENACOES_PERMITIDAS` em `equipamentos/repository.py` |
| Cookie de sessão inacessível ao JavaScript | `SESSION_COOKIE_HTTPONLY = True` |
| Cookie com `SameSite=Lax` | `SESSION_COOKIE_SAMESITE = "Lax"` |
| Controle de acesso por perfil em cada rota | Decoradores `login_required`, `admin_required` e `perfil_requerido` |
| Sincronização de perfil a cada requisição | `login_required` em `app/utils.py` |
| Proteção contra injeção de fórmulas no CSV | `_celula_segura()` em `ui/routes.py` |
| Validação de dados no servidor (não apenas no HTML) | Serviços de cada módulo |
| Restrições de integridade no próprio banco | `CHECK`, `UNIQUE` e `FOREIGN KEY` em `schema.sql` |
| Dados de login não são revelados na mensagem de erro | Mensagem genérica "E-mail ou senha inválidos" |

### 15.2 Recomendações para produção

Antes de publicar o sistema fora do ambiente de desenvolvimento:

1. **Defina uma `SECRET_KEY` forte** por variável de ambiente. Nunca use o valor padrão do código.
2. **Não use `debug=True`.** Execute a aplicação com um servidor WSGI, como **Gunicorn** (Linux) ou **Waitress** (Windows).
3. **Use HTTPS** e defina `SESSION_COOKIE_SECURE=1`.
4. **Faça backup regular** do arquivo `instance/patrimonio.db`.
5. **Não versione o banco de dados.** A pasta `instance/` deve ficar fora do controle de versão, pois contém dados reais e hashes de senha.
6. **Limite tentativas de login** (ver limitações, seção 17).

---

## 16. Documentação complementar

A pasta `docs/` reúne documentos que complementam este README:

| Documento | Conteúdo |
|---|---|
| `docs/manual-usuario.md` | Passo a passo para o usuário final: painel, histórico, filtros, exportação e problemas comuns |
| `docs/arquitetura-interface.md` | Resumo das decisões da camada de interface: renderização, blueprint `ui`, CSS e JS |
| `docs/contrato-integracao.md` | Funções que a interface consome do banco e regras compartilhadas entre os módulos |
| `docs/diagramas.md` | Diagramas Mermaid de componentes, sequência da exportação CSV e navegação |
| `docs/adr/0001-flask-jinja-renderizacao-servidor.md` | Decisão: Flask com Jinja2 e renderização no servidor (status: Proposto) |
| `docs/adr/0002-css-js-puros.md` | Decisão: CSS e JavaScript sem framework (status: Proposto) |
| `docs/adr/0003-exportacao-csv-excel.md` | Decisão: CSV com `;`, UTF-8 com BOM e neutralização de fórmulas (status: Aceito) |
| `docs/adr/0004-banco-sqlite.md` | Decisão: SQLite como banco de dados (status: Rascunho) |
| `docs/adr/modelo.md` | Modelo para novos registros de decisão (ADR) |

Os diagramas do arquivo `docs/diagramas.md` são escritos em Mermaid e renderizados automaticamente no GitHub.

---

## 17. Limitações conhecidas

Este projeto é acadêmico e foi desenvolvido em prazo curto. As limitações abaixo são conhecidas e estão listadas para transparência:

1. **Código de patrimônio pode ser reaproveitado.** O código é gerado com `MAX(id) + 1`, e não com um contador independente. Se o último equipamento for excluído, o próximo cadastro reutilizará o mesmo código. Para registros físicos (etiquetas), isso pode gerar confusão.
2. **Limite de 99.999 códigos.** A restrição do banco aceita apenas `PAT-00001` a `PAT-99999`.
3. **Exclusão de equipamento apaga o histórico.** As transferências são removidas em cascata. Para preservar a rastreabilidade, o ideal seria bloquear a exclusão de equipamentos com histórico, ou usar um estado de baixa.
4. **Campo `observacoes` não é utilizado.** A coluna existe em `equipamentos`, mas o formulário não a lê nem a grava.
5. **`atualizado_em` só muda nas transferências.** Editar os dados de um equipamento não atualiza essa data.
6. **A ficha do equipamento não mostra o histórico de transferências.** O histórico só aparece na tela de transferências, com filtro por texto, período ou local.
7. **Sem limite de tentativas de login.** Não há bloqueio nem atraso após falhas sucessivas de senha.
8. **Formato de valor limitado.** O campo aceita `1234,50` ou `1234.50`, mas não aceita separador de milhar (`1.234,50`).
9. **Histórico não é paginado.** A tela de transferências exibe todos os registros que atendem aos filtros. Para bancos grandes, isso pode ficar lento.
10. **Sem exclusão de transferência.** Um registro de transferência incorreto não pode ser removido ou corrigido pela interface.
11. **Comando `criar-admin` não confirma a sobrescrita.** Se o e-mail já existir, o comando apenas informa o erro.
12. **Nomes históricos.** O arquivo `dados_demo.py` contém consultas reais, mas o nome sugere dados fictícios.
13. **Servidor de desenvolvimento.** O `run.py` usa `debug=True` e o servidor embutido do Flask, que não é adequado para produção.
14. **Chave secreta padrão no código.** Se `SECRET_KEY` não for definida, é usado um valor fixo conhecido. Isso é aceitável apenas em desenvolvimento.
15. **ADRs ainda como propostas.** Três dos quatro registros de decisão estão com status "Proposto" ou "Rascunho".

---

## 18. Possíveis melhorias futuras

- Gerar o código de patrimônio com uma sequência própria (tabela de contadores ou `AUTOINCREMENT` em tabela separada), para nunca reaproveitar códigos.
- Mostrar o histórico de transferências na ficha do equipamento.
- Registrar o histórico de edições (quem alterou, quando e o quê).
- Preservar o histórico ao excluir equipamentos, ou trocar a exclusão por "Baixa" com motivo.
- Permitir correção ou estorno de transferências, com registro da correção.
- Limitar tentativas de login por IP ou por e-mail.
- Paginar o histórico de transferências.
- Aceitar formato de moeda brasileiro (`1.234,50`) no cadastro de valor.
- Usar o campo `observacoes` no formulário de equipamento, ou removê-lo do schema.
- Gerar relatórios em PDF e exportação em Excel (`.xlsx`).
- Adicionar testes de permissão para cada rota (matriz completa de perfis).
- Criar um arquivo `.env.example` com as variáveis documentadas na seção 13.
- Configurar integração contínua para executar os testes a cada alteração.

---

## 19. Solução de problemas

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Política de execução do PowerShell | Execute `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e ative o ambiente novamente |
| `ModuleNotFoundError: No module named 'flask'` | Ambiente virtual não ativado | Ative o `.venv` antes de executar `python run.py` |
| Página não abre em `127.0.0.1:5000` | Porta ocupada ou servidor não iniciado | Verifique a mensagem do terminal; feche outros programas que usem a porta 5000 |
| Login não funciona após criar o administrador | E-mail ou senha digitados diferente do cadastro | Execute `criar-admin` novamente com outro e-mail, ou redefina a senha por outro administrador |
| `Não é possível excluir...` ao excluir categoria ou local | Há equipamentos ou transferências vinculados | Mova os equipamentos para outra categoria ou local, ou troque o estado para Baixado |
| Erro "Não foi possível salvar" no cadastro | Número de série repetido ou dado inválido | Verifique se o número de série já existe em outro equipamento |
| Acentos incorretos no CSV | Programa de planilha abrindo com outra codificação | Abra o arquivo diretamente no Excel ou LibreOffice (o arquivo já tem BOM UTF-8) |
| Lista de transferências vazia | Filtros ativos | Clique em **Limpar** e confira o período e o local |
| Erro de CSRF ("The CSRF token is missing") | Sessão expirada ou formulário antigo | Atualize a página e envie o formulário novamente |
| Banco "travado" (`database is locked`) | Acesso simultâneo intenso ao arquivo | Aguarde alguns segundos; a aplicação espera até 5 segundos antes de falhar |
| Quero recomeçar do zero | Dados de teste ou de demonstração | Pare o servidor e apague o arquivo `instance/patrimonio.db`; ele será recriado vazio na próxima execução (depois, crie o administrador novamente) |

---

*Documento elaborado a partir da análise do código-fonte, do schema SQL, dos testes e da documentação do projeto Vértice Patrimônio.*
