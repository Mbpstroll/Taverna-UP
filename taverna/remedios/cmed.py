"""Lê a tabela de preços da CMED e filtra só o que interessa pra casa.

Fica: nome comercial, princípio ativo, apresentação e tipo (genérico, similar...).
Sai: uso hospitalar, o que não foi comercializado, colunas de preço e linhas repetidas.
"""
import csv

from ..itens.nomes import chave, limpar
from ..util.texto import sem_acento

# coluna da planilha -> nosso campo (comparado sem acento e pelo começo do título)
COLUNAS = {
    "substancia": "principio_ativo",
    "produto": "nome",
    "apresentacao": "apresentacao",
    "tipo de produto": "tipo",
    "restricao hospitalar": "hospitalar",
    "comercializacao": "comercializado",
}
OBRIGATORIAS = ("principio_ativo", "nome", "apresentacao")
PALAVRAS_MINUSCULAS = {"de", "da", "do", "das", "dos", "e", "com", "em"}


class PlanilhaInvalida(Exception):
    pass


def _titulo(celula):
    t = sem_acento(limpar(str(celula or "")))
    for prefixo, campo in COLUNAS.items():
        if t.startswith(prefixo):
            return campo
    return None


def achar_cabecalho(linhas):
    """Acha a linha de títulos (a CMED põe várias linhas de aviso antes dela).
    Devolve (índice da linha, {campo: coluna})."""
    for i, linha in enumerate(linhas):
        mapa = {}
        for col, celula in enumerate(linha):
            campo = _titulo(celula)
            if campo and campo not in mapa:
                mapa[campo] = col
        if all(c in mapa for c in OBRIGATORIAS):
            return i, mapa
    raise PlanilhaInvalida(
        "Não achei as colunas SUBSTÂNCIA, PRODUTO e APRESENTAÇÃO. "
        "Confira se é a lista de preços de medicamentos da CMED.")


def capitalizar(texto):
    """'DIPIRONA MONOIDRATADA' -> 'Dipirona Monoidratada'; 'de', 'e'... ficam minúsculas."""
    palavras = limpar(texto).lower().split(" ")
    saida = []
    for n, p in enumerate(palavras):
        if n and p in PALAVRAS_MINUSCULAS:
            saida.append(p)
        else:
            saida.append("-".join(s[:1].upper() + s[1:] for s in p.split("-")))
    return " ".join(saida)


def principio_ativo(texto):
    """'PARACETAMOL;CAFEÍNA' -> 'Paracetamol + Cafeína'"""
    partes = [capitalizar(p) for p in str(texto or "").replace(" + ", ";").split(";")]
    return " + ".join(p for p in partes if p)


def _sim(valor):
    return sem_acento(str(valor or "")).startswith("sim")


def _nao(valor):
    return sem_acento(str(valor or "")).startswith("nao")


def filtrar(linhas):
    """Recebe todas as linhas da planilha e devolve os remédios de farmácia, sem repetir."""
    linhas = list(linhas)
    inicio, mapa = achar_cabecalho(linhas)

    def campo(linha, nome):
        col = mapa.get(nome)
        return linha[col] if col is not None and col < len(linha) else None

    vistos, saida = set(), []
    for linha in linhas[inicio + 1:]:
        nome = limpar(str(campo(linha, "nome") or ""))
        if not nome:
            continue
        if _sim(campo(linha, "hospitalar")) or _nao(campo(linha, "comercializado")):
            continue
        apresentacao = limpar(str(campo(linha, "apresentacao") or ""))
        id_ = (chave(nome), chave(apresentacao))
        if id_ in vistos:
            continue
        vistos.add(id_)
        tipo = limpar(str(campo(linha, "tipo") or ""))
        saida.append({
            "nome": capitalizar(nome),
            "principio_ativo": principio_ativo(campo(linha, "principio_ativo")),
            "apresentacao": apresentacao,
            "tipo": tipo.capitalize() if tipo and tipo != "-" else "",
        })
    saida.sort(key=lambda r: (chave(r["nome"]), chave(r["apresentacao"])))
    return saida


def ler_planilha(caminho):
    """Linhas de um .xlsx ou .csv (o .xls antigo precisa ser salvo como .xlsx antes)."""
    baixo = caminho.lower()
    if baixo.endswith(".xlsx"):
        try:
            import openpyxl
        except ImportError as e:
            raise PlanilhaInvalida("Pra ler .xlsx instale o openpyxl: pip install openpyxl") from e
        livro = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
        try:
            # a CMED põe as explicações numa aba e a tabela em outra: usa a que tem o cabeçalho
            for aba in livro.worksheets:
                inicio = [list(l) for _, l in zip(range(60), aba.iter_rows(values_only=True))]
                try:
                    achar_cabecalho(inicio)
                except PlanilhaInvalida:
                    continue
                return [list(l) for l in aba.iter_rows(values_only=True)]
            raise PlanilhaInvalida(
                "Nenhuma aba tem as colunas SUBSTÂNCIA, PRODUTO e APRESENTAÇÃO. "
                "Confira se é a lista de preços de medicamentos da CMED.")
        finally:
            livro.close()
    if baixo.endswith(".csv"):
        for codificacao in ("utf-8-sig", "latin-1"):
            try:
                with open(caminho, newline="", encoding=codificacao) as f:
                    texto = f.read()
                break
            except UnicodeDecodeError:
                continue
        separador = ";" if texto.count(";") > texto.count(",") else ","
        return list(csv.reader(texto.splitlines(), delimiter=separador))
    if baixo.endswith(".xls"):
        raise PlanilhaInvalida(
            "Esse é o formato .xls antigo. Abra no LibreOffice e salve como .xlsx, "
            "ou baixe a versão .xlsx no site da CMED.")
    raise PlanilhaInvalida("Use um arquivo .xlsx ou .csv.")
