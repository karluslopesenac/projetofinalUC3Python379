# Vértice Patrimônio

Sistema web de gestão de patrimônio desenvolvido com Python, Flask, SQLite e templates Jinja.

## Requisitos

- Python 3.10 ou superior
- pip
- Windows, Linux ou macOS

## Instalação no Windows (PowerShell)

Abra o terminal dentro da pasta `projetofinalUC3Python379-main` e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, execute nesta janela:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Criar o primeiro administrador

O banco SQLite e as tabelas são criados automaticamente na primeira inicialização. Para cadastrar o primeiro administrador:

```powershell
python -m flask --app run.py criar-admin
```

Informe nome, e-mail e uma senha com pelo menos 8 caracteres. Não existe senha padrão embutida no projeto.

## Executar

```powershell
python run.py
```

Acesse `http://127.0.0.1:5000` no navegador e entre com o usuário administrador criado.

## Testes automatizados

Instale as dependências e execute:

```powershell
pip install pytest
python -m pytest -q
```

## Funcionalidades

- Login, logout e perfis Administrador e Consulta.
- Cadastro, edição, consulta, pesquisa, filtros e paginação de equipamentos.
- Cadastro e manutenção de categorias e locais, com proteção contra exclusão de itens vinculados.
- Painel com indicadores calculados a partir do banco.
- Registro de transferência com atualização do local atual do equipamento.
- Histórico com filtros por texto, período e local.
- Exportação CSV em UTF-8 com BOM e proteção contra fórmulas de planilha.

## Estrutura

- `app/blueprints/auth`: autenticação e usuários.
- `app/blueprints/equipamentos`: cadastro e regras dos equipamentos.
- `app/blueprints/categorias`: categorias.
- `app/blueprints/locais`: locais.
- `app/ui`: painel, transferências e exportação.
- `app/templates`: páginas HTML.
- `app/static`: CSS e JavaScript.
- `schema.sql`: estrutura do banco SQLite.
- `tests`: testes automatizados.

## Configurações opcionais

Crie um arquivo `.env` baseado em `.env.example` para definir `SECRET_KEY` e `DATABASE`. Em produção, use uma chave secreta própria e um servidor WSGI; não use `debug=True`.
