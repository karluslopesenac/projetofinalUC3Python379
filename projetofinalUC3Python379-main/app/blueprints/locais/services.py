import sqlite3
from . import repository


def salvar_local(formulario, local_id=None):
    """Valida campos obrigatórios e cria/atualiza um local."""
    nome = (formulario.get("nome") or "").strip()
    unidade = (formulario.get("unidade") or "").strip()
    tipo = (formulario.get("tipo") or "").strip()
    descricao = (formulario.get("descricao") or "").strip()
    responsavel = (formulario.get("responsavel") or "").strip()

    if not nome:
        return False, "O nome do local é obrigatório."
    if not unidade:
        return False, "A unidade do local é obrigatória."
    if not tipo:
        return False, "O tipo do local é obrigatório."

    dados = (nome, unidade, tipo, descricao, responsavel)

    try:
        if local_id is None:
            repository.criar(dados)
            return True, "Local cadastrado com sucesso."

        repository.atualizar(local_id, dados)
        return True, "Local atualizado com sucesso."

    except sqlite3.IntegrityError:
        return (
            False,
            "Já existe um local com esse nome nesta unidade."
        )


def excluir_local(local_id):
    """A FK RESTRICT impede excluir local usado em equipamento ou transferência."""
    try:
        repository.excluir(local_id)
        return True, "Local excluído com sucesso."
    except sqlite3.IntegrityError:
        return (
            False,
            "Não é possível excluir este local: existem equipamentos "
            "armazenados ou registros de transferência vinculados."
        )
