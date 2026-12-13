"""Item aberto (B-19, pronto pra B-01): a validade passa a contar da abertura.

A validade que vale é a que vencer primeiro: a da caixa ou a data em que abriu + o prazo depois de aberto.
A sugestão de prazo é só um ponto de partida: o app sempre pede pra conferir a bula, e tudo é editável."""
from datetime import date, timedelta

from ..util.texto import sem_acento

# (o que procurar, dias, nome do tipo). Procura na apresentação da CMED (abreviada) e no nome do remédio.
# A primeira regra que bater vale.
SUGESTOES = (
    (("SOL OFT", "SUS OFT", "COLIRIO"), 28, "colírio"),
    (("PO P/ SUS", "PO SUS", "SUS OR"), 7, "suspensão oral"),
    (("XPE", "XAROPE"), 30, "xarope"),
    (("GOT",), 30, "gotas"),
    (("POM ", "CREM ", "GEL DERM", "POMADA", "CREME"), 90, "pomada ou creme"),
)

PRAZO_MAXIMO = 3650  # 10 anos: mais que isso é erro de digitação


def sugerir_prazo(apresentacao="", nome="", ultimo=None):
    """{'dias': int|None, 'tipo': str, 'origem': 'seu'|'comum'|''}. O prazo que você já usou vem primeiro."""
    if ultimo:
        return {"dias": int(ultimo), "tipo": "", "origem": "seu"}
    texto = " " + sem_acento(f"{apresentacao or ''} {nome or ''}").upper() + " "
    for chaves, dias, tipo in SUGESTOES:
        if any(" " + c in texto for c in chaves):
            return {"dias": dias, "tipo": tipo, "origem": "comum"}
    return {"dias": None, "tipo": "", "origem": ""}


def validar_prazo(dias):
    try:
        dias = int(dias)
    except (TypeError, ValueError):
        raise ValueError("Diga quantos dias dura depois de aberto.")
    if dias < 1 or dias > PRAZO_MAXIMO:
        raise ValueError("O prazo depois de aberto precisa ser de 1 a 3650 dias.")
    return dias


def fim_da_abertura(aberto_em, prazo):
    """Último dia de uso depois de aberto (ISO) ou None."""
    if not aberto_em or not prazo:
        return None
    try:
        return (date.fromisoformat(aberto_em) + timedelta(days=int(prazo))).isoformat()
    except (TypeError, ValueError):
        return None


def validade_efetiva(validade, aberto_em=None, prazo=None):
    """(validade que vale, motivo): motivo 'abertura' quando a data da abertura vence antes da caixa."""
    fim = fim_da_abertura(aberto_em, prazo)
    if fim and (not validade or fim < validade):
        return fim, "abertura"
    return validade or None, "caixa"
