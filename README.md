# Vértice Patrimônio — Pessoa 1

Parte de autenticação, estrutura Flask e banco SQLite3.

## Requisitos
- Python 3.10 ou superior
- Flask, Flask-WTF e python-dotenv

## Instalação no Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite `.env` e substitua `SECRET_KEY` por uma chave aleatória forte.

## Criar o banco

```powershell
flask --app run.py init-db
```

O banco será criado em `instance/patrimonio.db`.

## Executar

```powershell
flask --app run.py run --debug
```

Acesse http://127.0.0.1:5000/auth/login

## Primeiro administrador

O projeto não possui autocadastro, conforme a solicitação. Depois de inicializar o banco,
crie o primeiro administrador uma única vez pelo terminal:

```powershell
flask --app run.py shell
```

No shell Python:

```python
from app.db import get_db
from werkzeug.security import generate_password_hash
db = get_db()
db.execute(
    "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
    ("Administrador", "admin@vertice.local",
     generate_password_hash("TroqueEstaSenha123!"), "admin")
)
db.commit()
```

Entre com `admin@vertice.local` e a senha definida acima. Troque a senha de teste.

## Limite desta entrega

Este pacote implementa a estrutura, autenticação, perfis, permissões e gerenciamento de usuários.
Os módulos de equipamentos, categorias, locais e painel pertencem aos demais integrantes.
O `schema.sql` contém as tabelas compartilhadas para integração do grupo.
