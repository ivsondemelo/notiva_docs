import re

def email_valido(email):
    if not email:
        return False

    email = email.strip()

    if len(email) > 254:
        return False

    padrao = r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$"

    if not re.fullmatch(padrao, email):
        return False

    parte_local, dominio = email.rsplit("@", 1)

    if len(parte_local) > 64:
        return False

    if ".." in parte_local or parte_local.startswith(".") or parte_local.endswith("."):
        return False

    extensao = dominio.rsplit(".", 1)[-1]

    if len(extensao) < 2 or not extensao.isalpha():
        return False

    return True

TRANSICOES_STATUS_ORCAMENTO = {
    "rascunho": ["enviado", "cancelado"],
    "enviado": ["aprovado", "recusado", "cancelado"],
    "aprovado": ["cancelado"],
    "recusado": ["cancelado"],
    "cancelado": []
}

def status_orcamento_permitido(status_atual, novo_status):
    status_permitidos = TRANSICOES_STATUS_ORCAMENTO.get(status_atual, [])

    return novo_status in status_permitidos