# Diagramas

Os diagramas usam Mermaid (renderizado automaticamente no GitHub).

## 1. Componentes

```mermaid
flowchart LR
    U[Navegador] -->|HTTP| R[Blueprint ui<br/>routes.py]
    R --> T[Templates Jinja2]
    T --> S[CSS / JS estáticos]
    R -->|3 funções do contrato| D[(Camada de dados<br/>Pessoas 1-3)]
```

## 2. Exportação CSV com filtros

```mermaid
sequenceDiagram
    actor Usuário
    participant Página as /transferencias
    participant Rota as /transferencias/exportar.csv
    participant Dados as listar_transferencias()
    Usuário->>Página: aplica filtros (local, datas, busca)
    Página-->>Usuário: tabela + botão "Exportar CSV" (com a mesma query string)
    Usuário->>Rota: clica em exportar
    Rota->>Dados: mesmos filtros
    Dados-->>Rota: lista de transferências
    Rota-->>Usuário: arquivo .csv (UTF-8 com BOM, separador ;)
```

## 3. Navegação

```mermaid
flowchart TD
    A[Painel inicial] -->|Ver histórico completo| B[Histórico de transferências]
    B -->|Filtrar / Limpar| B
    B -->|Exportar CSV| C[(Arquivo .csv)]
    A --- M[Menu superior]
    B --- M
```
