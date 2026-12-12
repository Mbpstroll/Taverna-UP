"""Regras de validade: status, texto do prazo, atalhos e leitura de datas digitadas."""
import re
from datetime import date, timedelta

from .constantes import DIAS_VENCENDO

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def status_validade(validade, hoje=None):
    """Retorna (status, dias). status: vencido | vencendo | ok | sem."""
    if not validade:
        return "sem", None
    hoje = hoje or date.today()
    try:
        dia = date.fromisoformat(validade)
    except ValueError:
        return "sem", None
    dias = (dia - hoje).days
    if dias < 0:
        return "vencido", dias
    if dias <= DIAS_VENCENDO:
        return "vencendo", dias
    return "ok", dias


def texto_prazo(status, dias):
    if status == "sem":
        return "sem validade"
    if dias < -1:
        return f"venceu há {-dias} dias"
    if dias == -1:
        return "venceu ontem"
    if dias == 0:
        return "vence hoje"
    if dias == 1:
        return "vence amanhã"
    if dias < 60:
        return f"vence em {dias} dias"
    return f"vence em {round(dias / 30)} meses"


def prazo_de(iso):
    status, dias = status_validade(iso or None)
    return texto_prazo(status, dias)


def somar_validade(atalho, hoje=None):
    """Atalhos: d3, d7, m1, m3, a1. Conta a partir de hoje. Retorna ISO ou ''."""
    hoje = hoje or date.today()
    if not atalho:
        return ""
    tipo, n = atalho[0], int(atalho[1:])
    if tipo == "d":
        return (hoje + timedelta(days=n)).isoformat()
    if tipo == "m":
        ano = hoje.year + (hoje.month - 1 + n) // 12
        mes = (hoje.month - 1 + n) % 12 + 1
        for dia in (hoje.day, 30, 29, 28):  # último dia válido do mês de destino
            try:
                return date(ano, mes, dia).isoformat()
            except ValueError:
                continue
    if tipo == "a":
        try:
            return date(hoje.year + n, hoje.month, hoje.day).isoformat()
        except ValueError:
            return date(hoje.year + n, hoje.month, 28).isoformat()
    return ""


def ler_data(texto, hoje=None):
    """Aceita dd/mm/aaaa, dd/mm/aa, dd/mm, só números (ddmmaaaa, ddmmaa, ddmm) e aaaa-mm-dd.
    Sem ano: usa o ano atual, ou o próximo se a data já passou há mais de 60 dias.
    Retorna ISO ou '' se não der pra entender."""
    t = (texto or "").strip()
    if not t:
        return ""
    try:
        return date.fromisoformat(t).isoformat()
    except ValueError:
        pass
    if re.fullmatch(r"\d{4}|\d{6}|\d{8}", t):
        dia, mes, ano = int(t[0:2]), int(t[2:4]), (t[4:] or None)
    else:
        m = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})(?:[/\-.](\d{2}|\d{4}))?", t)
        if not m:
            return ""
        dia, mes, ano = int(m.group(1)), int(m.group(2)), m.group(3)
    hoje = hoje or date.today()
    try:
        if ano is None:
            d = date(hoje.year, mes, dia)
            if (d - hoje).days < -60:
                d = date(hoje.year + 1, mes, dia)
            return d.isoformat()
        ano = int(ano)
        if ano < 100:
            ano += 2000
        return date(ano, mes, dia).isoformat()
    except ValueError:
        return ""


def data_curta(iso):
    """2026-12-20 -> 20/12/2026"""
    try:
        return date.fromisoformat(iso).strftime("%d/%m/%Y") if iso else ""
    except ValueError:
        return ""


def data_bonita(iso):
    """2026-12-20 -> 20 dez 2026"""
    try:
        d = date.fromisoformat(iso) if iso else None
    except ValueError:
        return ""
    return f"{d.day:02d} {MESES[d.month - 1]} {d.year}" if d else ""
