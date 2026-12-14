"""Fonte de dados DE DEMONSTRAÇÃO da interface.

Serve para a interface funcionar sozinha antes da integração (dia 4).
Na integração, troque as implementações destas 3 funções por consultas
ao banco (Pessoas 1-3), mantendo as assinaturas e as chaves dos
dicionários descritas em docs/contrato-integracao.md.
"""
from datetime import datetime

LOCAIS = [
    "Almoxarifado",
    "Biblioteca",
    "Laboratório 1",
    "Laboratório 2",
    "Sala dos Professores",
]

_EQUIPAMENTOS = [
    {"id": 1, "nome": "Notebook Dell 01", "status": "Em uso"},
    {"id": 2, "nome": "Projetor Epson X7", "status": "Disponível"},
    {"id": 3, "nome": "Impressora HP 402", "status": "Em manutenção"},
    {"id": 4, "nome": "Notebook Dell 02", "status": "Disponível"},
    {"id": 5, "nome": "Roteador TP-Link", "status": "Em uso"},
    {"id": 6, "nome": "Monitor LG 24", "status": "Disponível"},
    {"id": 7, "nome": "Switch Cisco 8p", "status": "Em manutenção"},
    {"id": 8, "nome": "Caixa de Som JBL", "status": "Em uso"},
]

_TRANSFERENCIAS = [
    (1, datetime(2026, 12, 1, 8, 30), "Notebook Dell 01", "Almoxarifado", "Laboratório 1", "Ana Souza", "Aula de redes"),
    (2, datetime(2026, 12, 2, 10, 15), "Projetor Epson X7", "Sala dos Professores", "Almoxarifado", "Carlos Lima", ""),
    (3, datetime(2026, 12, 3, 14, 0), "Impressora HP 402", "Biblioteca", "Almoxarifado", "Marina Alves", "Defeito no rolo"),
    (4, datetime(2026, 12, 4, 9, 45), "Roteador TP-Link", "Almoxarifado", "Laboratório 2", "Ana Souza", ""),
    (5, datetime(2026, 12, 7, 11, 20), "Switch Cisco 8p", "Laboratório 2", "Almoxarifado", "João Pereira", "=Enviado para reparo"),
    (6, datetime(2026, 12, 8, 13, 10), "Caixa de Som JBL", "Almoxarifado", "Biblioteca", "Marina Alves", "Evento de sexta"),
    (7, datetime(2026, 12, 9, 16, 5), "Monitor LG 24", "Laboratório 1", "Sala dos Professores", "Carlos Lima", ""),
    (8, datetime(2026, 12, 10, 8, 0), "Notebook Dell 02", "Almoxarifado", "Laboratório 1", "João Pereira", "Reposição"),
]


def listar_locais():
    return list(LOCAIS)


def resumo():
    """Totais para os cartões do painel."""
    total = len(_EQUIPAMENTOS)
    por_status = {}
    for e in _EQUIPAMENTOS:
        por_status[e["status"]] = por_status.get(e["status"], 0) + 1
    return {
        "total": total,
        "em_uso": por_status.get("Em uso", 0),
        "disponiveis": por_status.get("Disponível", 0),
        "manutencao": por_status.get("Em manutenção", 0),
        "transferencias": len(_TRANSFERENCIAS),
    }


def listar_transferencias(q=None, inicio=None, fim=None, local=None):
    """Mais recentes primeiro. `inicio` e `fim` são objetos `date`."""
    itens = [
        {
            "id": i,
            "data": data,
            "equipamento": equip,
            "origem": origem,
            "destino": destino,
            "responsavel": resp,
            "observacao": obs,
        }
        for (i, data, equip, origem, destino, resp, obs) in _TRANSFERENCIAS
    ]
    if q:
        termo = q.lower()
        itens = [
            t for t in itens
            if termo in " ".join(
                [t["equipamento"], t["origem"], t["destino"], t["responsavel"], t["observacao"]]
            ).lower()
        ]
    if inicio:
        itens = [t for t in itens if t["data"].date() >= inicio]
    if fim:
        itens = [t for t in itens if t["data"].date() <= fim]
    if local:
        itens = [t for t in itens if local in (t["origem"], t["destino"])]
    return sorted(itens, key=lambda t: t["data"], reverse=True)
