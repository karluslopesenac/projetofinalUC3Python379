# Contrato de integração da interface

A interface (Pessoa 4) consome dados por **3 funções** em `app/ui/dados_demo.py`.
No dia 4, as Pessoas 1–3 substituem o corpo delas por consultas ao banco,
**sem mudar assinaturas nem chaves**. Os templates não precisam ser alterados.

| Função | Retorno |
|---|---|
| `listar_locais()` | `list[str]` com os nomes dos locais |
| `resumo()` | `dict` com `total`, `em_uso`, `disponiveis`, `manutencao`, `transferencias` |
| `listar_transferencias(q, inicio, fim, local)` | `list[dict]`, mais recentes primeiro |

Cada transferência é um `dict` com:

| Chave | Tipo | Observação |
|---|---|---|
| `id` | int | |
| `data` | `datetime` | data/hora da transferência |
| `equipamento` | str | nome do equipamento |
| `origem` / `destino` | str | nome do local |
| `responsavel` | str | |
| `observacao` | str | pode ser vazio |

Filtros: `q` (texto livre), `inicio`/`fim` (`datetime.date`), `local` (casa com origem **ou** destino). Todos opcionais (`None`).

## Como plugar
1. Crie o módulo real (ex.: `app/servicos/transferencias.py`) com as mesmas 3 funções.
2. Em `app/ui/routes.py`, troque `from . import dados_demo as dados` pelo módulo real.
3. Rode `pytest`. Os testes usam a fonte de dados demo; ajuste as fixtures se necessário.
4. Adicione os links de menu das demais telas em `app/templates/base.html`.
