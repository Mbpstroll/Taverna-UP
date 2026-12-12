"""Consulta ao catálogo de remédios (assets/remedios/catalogo.db) pra botica.

O autocompletar mostra um nome por remédio ("Novalgina · Dipirona Monoidratada"); as apresentações
(500 mg, gotas...) só aparecem depois de escolher o nome. Sem o arquivo, tudo devolve vazio.
"""
import os
import sqlite3

from ..itens.nomes import chave
from .arquivo import CAMINHO_PADRAO

LIMITE_SUGESTOES = 8


class Remedios:
    def __init__(self, caminho=CAMINHO_PADRAO):
        self.con = None
        self.nomes = []      # um por remédio: {nome, chave, principio, chavePrincipio, tipo}
        self._por_chave = {}
        if caminho and os.path.exists(caminho):
            self.con = sqlite3.connect(f"file:{caminho}?mode=ro", uri=True, check_same_thread=False)
            for nome, c, principio, cp, tipo in self.con.execute(
                    """SELECT nome, chave, principio_ativo, chave_principio, tipo FROM remedios
                       GROUP BY chave ORDER BY chave"""):
                r = {"nome": nome, "chave": c, "principio": principio, "chavePrincipio": cp, "tipo": tipo}
                self.nomes.append(r)
                self._por_chave[c] = r

    @property
    def disponivel(self):
        return bool(self.nomes)

    def buscar(self, texto, limite=LIMITE_SUGESTOES):
        """Nome começa com o texto > alguma palavra do nome começa > princípio ativo tem a palavra
        (B-23: "dipirona" acha Novalgina, Anador...) > nome contém."""
        alvo = chave(texto)
        if len(alvo) < 2:
            return []
        achados = []
        for r in self.nomes:
            c, cp = r["chave"], r["chavePrincipio"]
            if c.startswith(alvo):
                peso = 0
            elif any(p.startswith(alvo) for p in c.split()):
                peso = 1
            elif any(p.startswith(alvo) for p in cp.split()):
                peso = 2
            elif alvo in c or alvo in cp:
                peso = 3
            else:
                continue
            achados.append((peso, len(c), c, r))
        achados.sort(key=lambda t: t[:3])
        return [dict(t[3]) for t in achados[:limite]]

    def principio(self, nome):
        """Princípio ativo pelo nome comercial. Se o nome já é um princípio ativo, devolve ele mesmo."""
        c = chave(nome)
        if not c:
            return None
        r = self._por_chave.get(c)
        if r:
            return r["principio"]
        if self.con:
            p = self.con.execute("SELECT principio_ativo FROM remedios WHERE chave_principio=? LIMIT 1",
                                 (c,)).fetchone()
            if p:
                return p[0]
        return None

    def apresentacoes(self, nome):
        if not self.con:
            return []
        return [a for (a,) in self.con.execute(
            "SELECT apresentacao FROM remedios WHERE chave=? ORDER BY apresentacao", (chave(nome),))]

    def fechar(self):
        if self.con:
            self.con.close()
            self.con = None


def juntar_sugestoes(proprias, do_catalogo, limite=LIMITE_SUGESTOES):
    """Primeiro o que você já tem ou já teve (lista central), depois o catálogo, sem repetir nome."""
    vistos = {chave(s["nome"]) for s in proprias}
    saida = [dict(s, doCatalogo=False) for s in proprias]
    for r in do_catalogo:
        if len(saida) >= limite:
            break
        if r["chave"] in vistos:
            continue
        vistos.add(r["chave"])
        saida.append({"id": 0, "nome": r["nome"], "categoria": "Remédios", "local": "botica",
                      "unidade": "caixa", "principio": r["principio"], "doCatalogo": True})
    return saida


def preencher_principios(con, remedios):
    """Itens da lista que estão (ou já estiveram) na botica e ainda não têm princípio ativo."""
    if not remedios.disponivel:
        return 0
    linhas = con.execute(
        """SELECT id, nome FROM catalogo WHERE principio_ativo IS NULL
           AND (local='botica' OR id IN (SELECT item_id FROM itens WHERE local='botica'))""").fetchall()
    feitos = 0
    for item_id, nome in linhas:
        p = remedios.principio(nome)
        if p:
            con.execute("UPDATE catalogo SET principio_ativo=? WHERE id=?", (p, item_id))
            feitos += 1
    con.commit()
    return feitos
