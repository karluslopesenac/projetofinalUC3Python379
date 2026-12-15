import sqlite3
from . import repository


def salvar_categoria(nome, descricao="", categoria_id=None):
    """Valida e cria/atualiza uma categoria. Retorna (sucesso, mensagem)."""
    nome = (nome or "").strip()
    descricao = (descricao or "").strip()

    if not nome:
        return False, "O nome da categoria é obrigatório."

    try:
        if categoria_id is None:
            repository.criar(nome, descricao)
            return True, "Categoria cadastrada com sucesso."

        repository.atualizar(categoria_id, nome, descricao)
        return True, "Categoria atualizada com sucesso."

    except sqlite3.IntegrityError:
        return False, "Já existe uma categoria com esse nome."


def excluir_categoria(categoria_id):
    """A FK RESTRICT do schema impede excluir categoria referenciada."""
    try:
        repository.excluir(categoria_id)
        return True, "Categoria excluída com sucesso."
    except sqlite3.IntegrityError:
        return (
            False,
            "Não é possível excluir esta categoria: existem equipamentos "
            "ou registros de transferência vinculados a ela."
        )
