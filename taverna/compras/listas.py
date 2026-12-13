"""Listas de compras salvas (plano em claude/plano-listas-de-compras.md).

- "Faltando em casa" (fixa): os itens do "sempre ter em casa" entram e saem sozinhos (calculados na hora,
  não ficam no banco) e dá pra pôr item à mão. Nunca conclui. Comprar um item dela tira ele da lista.
- Listas com nome: de uso único. "✓ Comprei" guarda no estoque e deixa o item riscado. Quando o último item
  sai (comprado ou retirado), a lista vai pro histórico; se nada foi comprado, ela é apagada.
- O mesmo item pode estar em várias listas; cada uma anda sozinha.
- O local de cada item é o de sempre (padrão do livro, senão o último local, senão despensa).
"""
import json
from datetime import date, datetime

from .. import fotos
from ..estoque.constantes import LOCAIS, UNIDADES
from ..estoque.formatar import ler_numero, quantidade as texto_quantidade

PASTA_FOTOS = "ingredientes"
NOME_FIXA = "Faltando em casa"
MAX_NOME = 40
CHAVE_ULTIMA = "lista_ultima_escolhida"  # na tabela meta: a última lista escolhida no "Pôr o que falta na lista"


def _agora():
    return datetime.now().isoformat(timespec="seconds")


def tirar_da_lista(con, item_id):
    """Chamado pelo estoque ao guardar um item. Só mexe nos itens à mão da "Faltando em casa" que ainda não
    foram comprados: as listas com nome não perdem nada (guardar pela geladeira não risca o "Churrasco"). Sem commit."""
    con.execute("""DELETE FROM lista_itens WHERE item_id=? AND comprado_em IS NULL
                   AND lista_id IN (SELECT id FROM listas WHERE fixa=1)""", (item_id,))


def juntar_itens(con, fica_id, sai_id):
    """Juntar dois itens no livro. Se a mesma lista tem os dois: fica o que falta comprar
    (somando a quantidade quando a unidade é a mesma); o resto sai. Sem commit."""
    con.execute("UPDATE OR IGNORE lista_itens SET item_id=? WHERE item_id=?", (fica_id, sai_id))
    for sobra in con.execute("SELECT * FROM lista_itens WHERE item_id=?", (sai_id,)).fetchall():
        outro = con.execute("SELECT * FROM lista_itens WHERE lista_id=? AND item_id=?",
                            (sobra["lista_id"], fica_id)).fetchone()
        if outro["comprado_em"] and not sobra["comprado_em"]:
            con.execute("DELETE FROM lista_itens WHERE id=?", (outro["id"],))
            con.execute("UPDATE lista_itens SET item_id=? WHERE id=?", (fica_id, sobra["id"]))
            continue
        if not outro["comprado_em"] and not sobra["comprado_em"] and sobra["quantidade"] and outro["quantidade"] \
                and (sobra["unidade"] or "") == (outro["unidade"] or ""):
            con.execute("UPDATE lista_itens SET quantidade=? WHERE id=?",
                        (outro["quantidade"] + sobra["quantidade"], outro["id"]))
        con.execute("DELETE FROM lista_itens WHERE id=?", (sobra["id"],))


def em_lista_aberta(con, item_id):
    """Item numa lista aberta conta como uso (não pode ser apagado do livro). O histórico não conta."""
    return con.execute("""SELECT COUNT(*) FROM lista_itens li JOIN listas l ON l.id = li.lista_id
                          WHERE li.item_id=? AND l.concluida_em IS NULL""", (item_id,)).fetchone()[0]


def _data(iso):
    return date.fromisoformat(iso[:10]).strftime("%d/%m/%Y") if iso else ""


class Listas:
    def __init__(self, banco, catalogo=None, compras=None):
        from .repositorio import Compras
        self.con = banco.con
        self.compras = compras or Compras(banco, catalogo)
        self.catalogo = self.compras.catalogo

    # ---------- listas ----------
    def fixa_id(self):
        r = self.con.execute("SELECT id FROM listas WHERE fixa=1").fetchone()
        if r:
            return r[0]
        cur = self.con.execute("INSERT INTO listas(nome, fixa, criada_em) VALUES (?,1,?)", (NOME_FIXA, _agora()))
        self.con.commit()
        return cur.lastrowid

    def _lista(self, lista_id):
        r = self.con.execute("SELECT * FROM listas WHERE id=?", (lista_id,)).fetchone()
        if r is None:
            raise ValueError("Lista não encontrada.")
        return r

    def _aberta(self, lista_id):
        r = self._lista(lista_id)
        if r["concluida_em"]:
            raise ValueError("Essa lista já foi concluída.")
        return r

    def _nomes_abertos(self, menos=None):
        return {r[0].strip().lower() for r in self.con.execute(
            "SELECT nome FROM listas WHERE concluida_em IS NULL AND id != ?", (menos or 0,))}

    def nome_livre(self, nome):
        """'Caipirinha' -> 'Caipirinha 2' se já tem uma lista aberta com esse nome."""
        base = " ".join((nome or "").split())[:MAX_NOME] or "Lista"
        usados = self._nomes_abertos()
        if base.lower() not in usados:
            return base
        n = 2
        while f"{base} {n}".lower() in usados:
            n += 1
        return f"{base} {n}"

    def _validar_nome(self, nome, menos=None):
        nome = " ".join((nome or "").split())
        if not nome:
            raise ValueError("A lista precisa de um nome.")
        if len(nome) > MAX_NOME:
            raise ValueError(f"Nome muito grande (até {MAX_NOME} letras).")
        if nome.lower() in self._nomes_abertos(menos):
            raise ValueError(f"Já tem uma lista \"{nome}\". Que tal \"{self.nome_livre(nome)}\"?")
        return nome

    def criar(self, nome):
        nome = self._validar_nome(nome)
        cur = self.con.execute("INSERT INTO listas(nome, criada_em) VALUES (?,?)", (nome, _agora()))
        self.con.commit()
        return cur.lastrowid

    def renomear(self, lista_id, nome):
        if self._lista(lista_id)["fixa"]:
            raise ValueError("A \"Faltando em casa\" não muda de nome.")
        self.con.execute("UPDATE listas SET nome=? WHERE id=?", (self._validar_nome(nome, lista_id), lista_id))
        self.con.commit()

    def apagar(self, lista_id):
        """Apaga a lista (aberta ou do histórico). O que já foi comprado continua no estoque."""
        if self._lista(lista_id)["fixa"]:
            raise ValueError("A \"Faltando em casa\" não pode ser apagada.")
        self.con.execute("DELETE FROM listas WHERE id=?", (lista_id,))
        self.con.commit()

    def abertas(self):
        """Listas abertas (a "Faltando em casa" primeiro) com o resumo: pendentes, comprados, total."""
        automaticos = {i["itemId"] for i in self.compras.abaixo_do_minimo()}
        saida = []
        for r in self.con.execute("SELECT * FROM listas WHERE concluida_em IS NULL ORDER BY fixa DESC, criada_em, id"):
            pendentes, comprados = 0, 0
            for li in self.con.execute("SELECT item_id, comprado_em FROM lista_itens WHERE lista_id=?", (r["id"],)):
                if li["comprado_em"]:
                    comprados += 1
                elif not (r["fixa"] and li["item_id"] in automaticos):
                    pendentes += 1
            if r["fixa"]:
                pendentes += len(automaticos)
            total = pendentes + comprados
            if r["fixa"]:
                resumo = "nada faltando" if not pendentes else (f"{pendentes} item" if pendentes == 1 else f"{pendentes} itens")
            else:
                resumo = "vazia" if not total else f"{comprados} de {total} comprados"
            saida.append({"id": r["id"], "nome": r["nome"], "fixa": bool(r["fixa"]), "pendentes": pendentes,
                          "comprados": comprados, "total": total, "resumo": resumo})
        return saida

    def historico(self):
        return [{"id": r["id"], "nome": r["nome"], "concluidaEm": _data(r["concluida_em"]), "comprados": r["n"]}
                for r in self.con.execute(
                    """SELECT l.*, (SELECT COUNT(*) FROM lista_itens WHERE lista_id=l.id) AS n FROM listas l
                       WHERE l.concluida_em IS NOT NULL ORDER BY l.concluida_em DESC, l.id DESC""")]

    # ---------- itens ----------
    def _linha(self, r):
        nome = r["nome"] or r["nome_salvo"]
        local = self.compras.local_do(r["item_id"], r["local"]) if r["item_id"] else "despensa"
        d = {"linhaId": r["id"], "itemId": r["item_id"] or 0, "nome": nome,
             "foto": fotos.caminho(r["foto"], PASTA_FOTOS) if r["item_id"] else "",
             "quantidade": r["quantidade"] or 0, "unidade": r["unidade"] or "",
             "texto": texto_quantidade(r["quantidade"], r["unidade"] or "un") if r["quantidade"] else "",
             "local": local, "localNome": LOCAIS[local], "automatico": False, "acabou": False,
             "comprado": bool(r["comprado_em"]), "textoComprado": ""}
        if r["comprado_em"]:
            onde = LOCAIS.get(r["local_comprado"], "")
            d["textoComprado"] = f"guardou {texto_quantidade(r['qtd_comprada'], r['un_comprada'])}" + (f" em {onde}" if onde else "")
        return d

    def itens(self, lista_id):
        """{'lista', 'pendentes', 'comprados'}. Na "Faltando em casa", os automáticos vêm primeiro."""
        lista = self._lista(lista_id)
        pendentes, comprados = [], []
        automaticos = self.compras.abaixo_do_minimo() if lista["fixa"] else []
        ids_auto = {i["itemId"] for i in automaticos}
        for i in automaticos:
            pendentes.append(dict(i, linhaId=0, comprado=False, textoComprado=""))
        for r in self.con.execute(
                """SELECT li.*, c.nome, c.foto, c.local FROM lista_itens li LEFT JOIN catalogo c ON c.id = li.item_id
                   WHERE li.lista_id=? ORDER BY li.comprado_em IS NOT NULL, li.comprado_em, li.criado_em, li.id""",
                (lista_id,)):
            if lista["fixa"] and r["item_id"] in ids_auto and not r["comprado_em"]:
                continue  # já aparece pelo mínimo
            (comprados if r["comprado_em"] else pendentes).append(self._linha(r))
        return {"lista": {"id": lista["id"], "nome": lista["nome"], "fixa": bool(lista["fixa"]),
                          "concluida": bool(lista["concluida_em"]), "concluidaEm": _data(lista["concluida_em"])},
                "pendentes": pendentes, "comprados": comprados}

    def _ja_tem(self, lista, item_id):
        """'pendente', 'comprado' ou None."""
        r = self.con.execute("SELECT comprado_em FROM lista_itens WHERE lista_id=? AND item_id=?",
                             (lista["id"], item_id)).fetchone()
        if r:
            return "comprado" if r[0] else "pendente"
        if lista["fixa"] and any(i["itemId"] == item_id for i in self.compras.abaixo_do_minimo()):
            return "pendente"
        return None

    def adicionar(self, lista_id, nome, quantidade=None, unidade=None):
        """Põe um item à mão (cria no livro se for novo). Retorna o id do item."""
        lista = self._aberta(lista_id)
        qtd = ler_numero(quantidade) if quantidade not in (None, "") else None
        if qtd is not None and qtd <= 0:
            raise ValueError("Quantidade inválida.")
        if unidade and unidade not in UNIDADES:
            raise ValueError("Unidade inválida.")
        item_id = self.catalogo.resolver(nome, unidade=unidade or None)
        nome_item = self.con.execute("SELECT nome FROM catalogo WHERE id=?", (item_id,)).fetchone()[0]
        ja = self._ja_tem(lista, item_id)
        if ja:
            self.con.rollback()
            raise ValueError(f"{nome_item} já foi comprado nesta lista." if ja == "comprado"
                             else f"{nome_item} já está na lista.")
        self._inserir(lista_id, item_id, nome_item, qtd, unidade if qtd else None)
        self.con.commit()
        return item_id

    def _inserir(self, lista_id, item_id, nome, qtd, unidade):
        self.con.execute("""INSERT INTO lista_itens(lista_id, item_id, nome_salvo, quantidade, unidade, criado_em)
                            VALUES (?,?,?,?,?,?)""", (lista_id, item_id, nome, qtd, unidade, _agora()))

    def adicionar_itens(self, lista_id, itens):
        """Vários de uma vez pelo id: [(item_id, quantidade ou None, unidade)]. Pula sem erro o que já está na lista;
        um repetido não desfaz os outros. Unidade que não é do estoque (xícara, colher) entra sem quantidade."""
        lista = self._aberta(lista_id)
        entraram = 0
        for item_id, qtd, unidade in itens:
            if self._ja_tem(lista, item_id):
                continue
            if not qtd or qtd <= 0 or unidade not in UNIDADES:
                qtd, unidade = None, None
            nome = self.con.execute("SELECT nome FROM catalogo WHERE id=?", (item_id,)).fetchone()
            if nome is None:
                continue
            self._inserir(lista_id, item_id, nome[0], qtd, unidade)
            entraram += 1
        self.con.commit()
        return entraram

    def mandar_pra_lista(self, destino_id, item_id, quantidade=None, unidade=None):
        """"Mandar pra lista..." da "Faltando em casa": copia o item (ele continua lá)."""
        lista = self._aberta(destino_id)
        ja = self._ja_tem(lista, item_id)
        if ja:
            raise ValueError("Esse item já está nessa lista.")
        return self.adicionar_itens(destino_id, [(item_id, quantidade, unidade)])

    def _linha_banco(self, linha_id):
        r = self.con.execute("SELECT * FROM lista_itens WHERE id=?", (linha_id,)).fetchone()
        if r is None:
            raise ValueError("Item não está mais na lista.")
        return r

    def retirar(self, linha_id):
        """Tira da lista sem comprar. Retorna 'concluida', 'apagada' ou ''."""
        r = self._linha_banco(linha_id)
        if r["comprado_em"]:
            raise ValueError("Esse item já foi comprado. Use \"Desfazer\".")
        self.con.execute("DELETE FROM lista_itens WHERE id=?", (linha_id,))
        return self._fechar_se_acabou(r["lista_id"])

    def comprei(self, linha_id, estoque):
        """Guarda no estoque (sem validade) e risca. Toque duplo não guarda duas vezes (confere no banco).
        Na "Faltando em casa" o item sai da lista (guardar tira ele de lá). Retorna 'concluida', 'apagada' ou ''."""
        r = self._linha_banco(linha_id)
        if r["comprado_em"]:
            return ""
        lista = self._aberta(r["lista_id"])
        item_id = r["item_id"] or self.catalogo.resolver(r["nome_salvo"])
        local = self.compras.local_do(item_id)
        entrada = estoque.comprei(item_id, r["quantidade"] or 0, r["unidade"] or "", local)
        if lista["fixa"]:
            self.con.execute("DELETE FROM lista_itens WHERE id=?", (linha_id,))  # já saiu ao guardar
            self.con.commit()
            return ""
        e = self.con.execute("SELECT * FROM itens WHERE id=?", (entrada,)).fetchone()
        self.con.execute(
            """UPDATE lista_itens SET comprado_em=?, qtd_comprada=?, un_comprada=?, local_comprado=?,
               entrada_id=?, marca_entrada=?, item_id=? WHERE id=?""",
            (_agora(), e["quantidade"], e["unidade"], e["local"], entrada, self._marca(e), item_id, linha_id))
        return self._fechar_se_acabou(r["lista_id"])

    def comprei_automatico(self, item_id, estoque):
        """"✓ Comprei" num item do "sempre ter em casa": guarda o que falta. Sai sozinho da lista."""
        falta = next((i for i in self.compras.abaixo_do_minimo() if i["itemId"] == item_id), None)
        if falta is None:
            return
        estoque.comprei(item_id, falta["quantidade"], falta["unidade"], falta["local"])

    @staticmethod
    def _marca(e):
        return json.dumps([e["quantidade"], e["unidade"], e["local"], e["atualizado_em"], e["validade"]])

    def desfazer(self, linha_id):
        """Volta o item pra lista. Tira do estoque a entrada que o Comprei criou só se ela ainda está igual;
        senão o estoque não é mexido. Reabre a lista se ela tinha ido pro histórico.
        Retorna {'estoque': True se tirou do estoque}."""
        r = self._linha_banco(linha_id)
        if not r["comprado_em"]:
            return {"estoque": False}
        tirou = False
        if r["entrada_id"]:
            e = self.con.execute("SELECT * FROM itens WHERE id=?", (r["entrada_id"],)).fetchone()
            if e is not None and self._marca(e) == r["marca_entrada"]:
                self.con.execute("DELETE FROM itens WHERE id=?", (r["entrada_id"],))
                tirou = True
        self.con.execute("""UPDATE lista_itens SET comprado_em=NULL, qtd_comprada=NULL, un_comprada=NULL,
                            local_comprado=NULL, entrada_id=NULL, marca_entrada=NULL WHERE id=?""", (linha_id,))
        self.con.execute("UPDATE listas SET concluida_em=NULL WHERE id=?", (r["lista_id"],))
        self.con.commit()
        return {"estoque": tirou}

    def _fechar_se_acabou(self, lista_id):
        """Depois de um Comprei ou Retirar: sem nada pra comprar, a lista vai pro histórico (se comprou algo)
        ou é apagada (se tudo foi retirado). A "Faltando em casa" nunca fecha. Faz o commit."""
        lista = self._lista(lista_id)
        resultado = ""
        if not lista["fixa"]:
            pend = self.con.execute("SELECT COUNT(*) FROM lista_itens WHERE lista_id=? AND comprado_em IS NULL",
                                    (lista_id,)).fetchone()[0]
            if pend == 0:
                comprados = self.con.execute("SELECT COUNT(*) FROM lista_itens WHERE lista_id=?", (lista_id,)).fetchone()[0]
                if comprados:
                    self.con.execute("UPDATE listas SET concluida_em=? WHERE id=?", (_agora(), lista_id))
                    resultado = "concluida"
                else:
                    self.con.execute("DELETE FROM listas WHERE id=?", (lista_id,))
                    resultado = "apagada"
        self.con.commit()
        return resultado

    # ---------- histórico ----------
    def usar_de_novo(self, lista_id):
        """Lista nova com o mesmo nome + data e os mesmos itens, tudo desmarcado. Item apagado do livro volta
        pelo nome salvo (como item novo). Retorna o id da lista nova."""
        antiga = self._lista(lista_id)
        nova = self.criar(self.nome_livre(f"{antiga['nome']} {date.today().strftime('%d/%m')}"))
        for r in self.con.execute("SELECT * FROM lista_itens WHERE lista_id=? ORDER BY criado_em, id", (lista_id,)).fetchall():
            item_id = r["item_id"] or self.catalogo.resolver(r["nome_salvo"])
            if self.con.execute("SELECT 1 FROM lista_itens WHERE lista_id=? AND item_id=?", (nova, item_id)).fetchone():
                continue
            self._inserir(nova, item_id, r["nome_salvo"], r["quantidade"], r["unidade"])
        self.con.commit()
        return nova

    # ---------- última escolhida (receitas) ----------
    def ultima_escolhida(self):
        r = self.con.execute("SELECT valor FROM meta WHERE chave=?", (CHAVE_ULTIMA,)).fetchone()
        if r:
            existe = self.con.execute("SELECT 1 FROM listas WHERE id=? AND concluida_em IS NULL",
                                      (int(r[0]),)).fetchone()
            if existe:
                return int(r[0])
        return self.fixa_id()

    def lembrar_escolhida(self, lista_id):
        self.con.execute("INSERT OR REPLACE INTO meta(chave, valor) VALUES (?,?)", (CHAVE_ULTIMA, str(lista_id)))
        self.con.commit()
