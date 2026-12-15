"""Regras de negócio do cadastro de equipamentos.

O serviço decide e valida; o repositório só executa o SQL.
Regras aplicadas aqui: RN01 (código PAT-00001), RN07 (valor >= 0 e data
não futura), RN08 (número de série único).
"""
import math
import sqlite3
from datetime import date

from app.db import transacao
from . import repository as repo


class ErroDeServico(Exception):
    """Erro de regra de negócio. A mensagem é mostrada ao usuário."""


ESTADOS = ("Em uso", "Em estoque", "Em manutenção", "Baixado")
POR_PAGINA = 10


def _inteiro_ou_none(valor):
    try:
        return int(valor) if valor not in (None, "") else None
    except (TypeError, ValueError):
        return None


def ler_formulario(form):
    """Converte os campos do formulário em um dicionário tipado."""
    try:
        valor = float(form.get("valor", "").replace(",", "."))
    except (AttributeError, TypeError, ValueError):
        raise ErroDeServico("Valor inválido.")

    return {
        "nome": form.get("nome", "").strip(),
        "marca": form.get("marca", "").strip(),
        "modelo": form.get("modelo", "").strip(),
        "numero_serie": form.get("numero_serie", "").strip(),
        "data_aquisicao": form.get("data_aquisicao", "").strip(),
        "valor": valor,
        "estado": form.get("estado", ""),
        "categoria_id": _inteiro_ou_none(form.get("categoria_id")),
        "local_id": _inteiro_ou_none(form.get("local_id")),
    }


def validar(dados, id_atual=None):
    if not dados["nome"]:
        raise ErroDeServico("O nome é obrigatório.")
    if not dados["numero_serie"]:
        raise ErroDeServico("O número de série é obrigatório.")
    if dados["categoria_id"] is None:
        raise ErroDeServico("Escolha uma categoria.")
    if dados["local_id"] is None:
        raise ErroDeServico("Escolha um local.")
    if not math.isfinite(dados["valor"]):
        raise ErroDeServico("Informe um valor válido.")
    if dados["valor"] < 0:  # RN07
        raise ErroDeServico("O valor não pode ser negativo.")

    try:
        data = date.fromisoformat(dados["data_aquisicao"])
    except (TypeError, ValueError):
        raise ErroDeServico("Data de aquisição inválida.")
    if data > date.today():  # RN07
        raise ErroDeServico("A data de aquisição não pode ser futura.")

    if dados["estado"] not in ESTADOS:
        raise ErroDeServico("Estado inválido.")

    if repo.existe_numero_serie(dados["numero_serie"], ignorar_id=id_atual):  # RN08
        raise ErroDeServico("Já existe equipamento com este número de série.")


def listar(busca="", categoria_id=None, local_id=None, estado=None,
           ordem="codigo", pagina=1):
    """Retorna uma página de equipamentos e os dados de paginação."""
    if ordem not in repo.ORDENACOES_PERMITIDAS:
        ordem = "codigo"
    pagina = max(pagina, 1)
    filtros = {
        "busca": busca.strip() if busca else None,
        "categoria_id": categoria_id,
        "local_id": local_id,
        "estado": estado if estado in ESTADOS else None,
    }

    itens = repo.listar(ordem=ordem, pagina=pagina, por_pagina=POR_PAGINA, **filtros)
    total = repo.contar(**filtros)
    total_paginas = max(-(-total // POR_PAGINA), 1)  # arredonda para cima

    return {
        "itens": itens,
        "total": total,
        "total_paginas": total_paginas,
        "pagina": pagina,
    }


def cadastrar(dados):
    """Cadastra um equipamento e devolve o código gerado (PAT-00001)."""
    validar(dados)
    try:
        with transacao():
            codigo = f"PAT-{repo.proximo_id():05d}"  # RN01
            repo.inserir(dados, codigo)
        return codigo
    except sqlite3.IntegrityError:
        raise ErroDeServico("Não foi possível salvar. Verifique os dados informados.")


def editar(equipamento_id, dados):
    if repo.buscar_por_id(equipamento_id) is None:
        raise ErroDeServico("Equipamento não encontrado.")
    validar(dados, id_atual=equipamento_id)
    try:
        with transacao():
            repo.atualizar(equipamento_id, dados)
    except sqlite3.IntegrityError:
        raise ErroDeServico("Não foi possível salvar. Verifique os dados informados.")


def excluir(equipamento_id):
    if repo.buscar_por_id(equipamento_id) is None:
        raise ErroDeServico("Equipamento não encontrado.")
    with transacao():
        repo.excluir(equipamento_id)
