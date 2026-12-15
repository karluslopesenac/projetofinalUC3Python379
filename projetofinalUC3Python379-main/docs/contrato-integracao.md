# Integração da aplicação

A aplicação está integrada diretamente ao SQLite. A camada `app/ui/dados_demo.py` mantém o nome histórico do módulo, mas atualmente contém consultas reais ao banco e não utiliza dados fictícios.

## Consultas do painel e histórico

- `listar_locais()`: retorna os nomes dos locais cadastrados.
- `resumo()`: calcula totais de equipamentos por estado e total de transferências.
- `listar_transferencias(q, inicio, fim, local)`: consulta o histórico com filtros opcionais e ordenação mais recente primeiro.

## Registro de transferência

A rota `POST /transferencias/nova` exige perfil Administrador. Ela valida o equipamento e o local de destino, grava origem/destino/usuário/observação no histórico e atualiza o local atual do equipamento dentro da mesma transação SQLite.

## Regras compartilhadas

- Os perfis persistidos são `admin` e `consulta`.
- Os estados de equipamento devem corresponder aos valores do `schema.sql`: `Em uso`, `Em estoque`, `Em manutenção` e `Baixado`.
- O código de patrimônio segue o padrão `PAT-00001`.
- Os módulos devem acessar o banco por `app.db.get_db()` e abrir operações atômicas com `app.db.transacao()`.
