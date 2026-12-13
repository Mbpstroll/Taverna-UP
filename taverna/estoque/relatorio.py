"""Relatório do boticário (B-24): uma vez por mês no quadro de avisos.

Aparece nos primeiros dias do mês, até o Miguel marcar "Visto". Mostra:
- o que vence até o fim do mês seguinte (fora o que já está em "vencidos" e "vencendo")
- o que está parado há muito tempo (sem nenhuma mudança: quantidade, edição, abertura)
Remédios dos alforjes ficam de fora, porque já têm o aviso de "vence antes da volta".
"""
from datetime import date, datetime

from .validade import status_validade

# Dias do começo do mês em que o relatório aparece
DIAS_JANELA = 7
# Meses sem nenhuma mudança pra contar como "parado"
MESES_PARADO = 6
# Chave na tabela meta com o último mês marcado como visto (AAAA-MM)
CHAVE_VISTO = "relatorio_boticario_visto"

MESES_NOME = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
              "agosto", "setembro", "outubro", "novembro", "dezembro"]


def hoje_():
    """Dia de hoje (função própria pra os testes poderem trocar)."""
    return date.today()


def mes_seguinte(hoje):
    """(ano, mês) do mês seguinte."""
    return (hoje.year + 1, 1) if hoje.month == 12 else (hoje.year, hoje.month + 1)


def fim_do_mes_seguinte(hoje):
    ano, mes = mes_seguinte(hoje)
    ano2, mes2 = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    return date.fromordinal(date(ano2, mes2, 1).toordinal() - 1)


def menos_meses(hoje, meses):
    """Mesma data N meses antes (dia ajustado pro fim do mês quando não existe)."""
    total = hoje.year * 12 + hoje.month - 1 - meses
    ano, mes = divmod(total, 12)
    mes += 1
    for dia in (hoje.day, 30, 29, 28):
        try:
            return date(ano, mes, dia)
        except ValueError:
            continue
    return date(ano, mes, 28)


def chave_mes(hoje):
    return f"{hoje.year:04d}-{hoje.month:02d}"


def _dia(texto):
    try:
        return datetime.fromisoformat(texto).date()
    except (TypeError, ValueError):
        return None


def texto_parado(desde, hoje):
    meses = (hoje.year - desde.year) * 12 + hoje.month - desde.month - (1 if hoje.day < desde.day else 0)
    if meses >= 12:
        anos = meses // 12
        return "parado há 1 ano" if anos == 1 else f"parado há {anos} anos"
    return f"parado há {meses} meses"


def montar(itens_botica, hoje=None):
    """itens_botica: linhas do Estoque (com 'validade' que vale e 'atualizadoEm')."""
    hoje = hoje or hoje_()
    limite = fim_do_mes_seguinte(hoje)
    corte = menos_meses(hoje, MESES_PARADO)
    vencem, parados = [], []
    for item in itens_botica:
        validade = _dia(item.get("validade"))
        if validade and validade <= limite and status_validade(validade.isoformat(), hoje)[0] == "ok":
            vencem.append(item)
        desde = _dia(item.get("atualizadoEm"))
        if desde and desde <= corte:
            parados.append(dict(item, prazo=texto_parado(desde, hoje), paradoDesde=desde.isoformat()))
    parados.sort(key=lambda i: i["paradoDesde"])
    ano, mes = mes_seguinte(hoje)
    return {
        "mes": MESES_NOME[hoje.month - 1],
        "mesSeguinte": MESES_NOME[mes - 1],
        "vencem": vencem,
        "parados": parados,
        "mesesParado": MESES_PARADO,
    }


def deve_mostrar(relatorio, visto, hoje=None):
    """Só nos primeiros DIAS_JANELA dias, se ainda não foi visto neste mês e se tem o que mostrar."""
    hoje = hoje or hoje_()
    if hoje.day > DIAS_JANELA or visto == chave_mes(hoje):
        return False
    return bool(relatorio["vencem"] or relatorio["parados"])
