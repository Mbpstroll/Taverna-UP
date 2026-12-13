"""Lista de compras simples (B-02) e o "sempre ter em casa".

- Item com mínimo (no livro de registros) entra sozinho na lista quando o que tem em casa fica abaixo dele.
  Somando todos os locais; vencido não conta (vai pro lixo) e alforjes não contam (estão fora de casa).
  Sai sozinho quando volta ao mínimo.
- Dá pra pôr item à mão. Sai com "Comprei" ou sozinho quando você guarda esse item no estoque.
"""
from datetime import datetime

from .. import fotos
from ..estoque.abertura import validade_efetiva
from ..estoque.constantes import LOCAIS, UNIDADES
from ..estoque.validade import status_validade
from ..estoque.formatar import ler_numero, numero, quantidade as texto_quantidade
from .medidas import somar

PASTA_FOTOS = "ingredientes"
LOCAL_PADRAO = "despensa"


def tirar_da_lista(con, item_id):
    """Chamado pelo estoque ao guardar um item: o que estava na lista à mão sai. Sem commit."""
    con.execute("DELETE FROM compras WHERE item_id=?", (item_id,))


def _agora():
    return datetime.now().isoformat(timespec="seconds")


class Compras:
    def __init__(self, banco, catalogo=None):
        from ..itens import Catalogo  # import aqui pra evitar ciclo
        self.con = banco.con
        self.catalogo = catalogo or Catalogo(banco)

    # ---------- sempre ter em casa ----------
    def definir_minimo(self, item_id, quantidade, unidade):
        """Quantidade vazia ou 0 desliga o "sempre ter em casa"."""
        if not self.con.execute("SELECT 1 FROM catalogo WHERE id=?", (item_id,)).fetchone():
            raise ValueError("Item não encontrado.")
        qtd = ler_numero(quantidade) if quantidade not in (None, "") else 0
        if qtd is None or qtd < 0:
            raise ValueError("Quantidade mínima inválida.")
        if qtd == 0:
            self.con.execute("UPDATE catalogo SET minimo=NULL, minimo_unidade=NULL WHERE id=?", (item_id,))
        else:
            if unidade not in UNIDADES:
                raise ValueError("Escolha a unidade do mínimo.")
            self.con.execute("UPDATE catalogo SET minimo=?, minimo_unidade=? WHERE id=?", (qtd, unidade, item_id))
        self.con.commit()

    def contar(self, item_id, unidade):
        """(o que tem bom, o que tem vencido), somando os locais, na unidade pedida."""
        bons, vencidos = [], []
        for r in self.con.execute("SELECT * FROM itens WHERE item_id=?", (item_id,)):
            validade, _ = validade_efetiva(r["validade"], r["aberto_em"], r["prazo_aberto"])
            (vencidos if status_validade(validade)[0] == "vencido" else bons).append((r["quantidade"], r["unidade"]))
        return somar(bons, unidade), somar(vencidos, unidade)

    def em_casa(self, item_id, unidade):
        """Quanto tem em casa, somando os locais, na unidade pedida. O vencido não conta."""
        return self.contar(item_id, unidade)[0]

    def situacao(self, item_id):
        """{'ligado', 'minimo', 'unidade', 'tem', 'falta', 'texto'} pra mostrar no livro."""
        r = self.con.execute("SELECT minimo, minimo_unidade, unidade FROM catalogo WHERE id=?", (item_id,)).fetchone()
        if r is None:
            return {"ligado": False}
        if r["minimo"] is None:
            return {"ligado": False, "unidade": r["unidade"] or "un"}
        un = r["minimo_unidade"]
        tem, vencido = self.contar(item_id, un)
        falta = max(0.0, r["minimo"] - tem)
        texto = f"tem {numero(tem)} de {texto_quantidade(r['minimo'], un)}"
        if vencido > 1e-9:
            texto += f" (fora {texto_quantidade(vencido, un)} vencido, que não conta)"
        return {"ligado": True, "minimo": r["minimo"], "unidade": un, "tem": tem, "falta": falta, "texto": texto}

    # ---------- lista ----------
    def _local(self, item_id, padrao):
        if padrao in LOCAIS:
            return padrao
        r = self.con.execute("SELECT local FROM itens WHERE item_id=? ORDER BY atualizado_em DESC LIMIT 1",
                             (item_id,)).fetchone()
        return r[0] if r else LOCAL_PADRAO

    def _base(self, r):
        local = self._local(r["id"], r["local"])
        return {"itemId": r["id"], "nome": r["nome"], "foto": fotos.caminho(r["foto"], PASTA_FOTOS),
                "local": local, "localNome": LOCAIS[local]}

    def abaixo_do_minimo(self):
        itens = []
        for r in self.con.execute("SELECT * FROM catalogo WHERE minimo IS NOT NULL ORDER BY chave"):
            un = r["minimo_unidade"]
            tem, vencido = self.contar(r["id"], un)
            if tem >= r["minimo"] - 1e-9:
                continue
            falta = r["minimo"] - tem
            minimo = texto_quantidade(r["minimo"], un)
            if tem > 1e-9:
                texto = f"tem {numero(tem)} de {minimo}"
            elif vencido > 1e-9:
                texto = f"só tem vencido · mínimo {minimo}"
            else:
                texto = f"acabou · mínimo {minimo}"
            itens.append(dict(self._base(r), automatico=True, quantidade=falta, unidade=un,
                              acabou=tem <= 1e-9, texto=texto))
        return itens

    def listar(self):
        """{'itens': [automáticos primeiro, depois os que você pôs], 'total': n}"""
        automaticos = self.abaixo_do_minimo()
        ids = {i["itemId"] for i in automaticos}
        manuais = []
        for r in self.con.execute(
                """SELECT c.*, k.quantidade AS qtd, k.unidade AS un FROM compras k JOIN catalogo c ON c.id = k.item_id
                   ORDER BY k.criado_em, c.chave"""):
            if r["id"] in ids:
                continue  # já está na lista pelo mínimo
            texto = texto_quantidade(r["qtd"], r["un"] or "un") if r["qtd"] else ""
            manuais.append(dict(self._base(r), automatico=False, quantidade=r["qtd"] or 0,
                                unidade=r["un"] or "", acabou=False, texto=texto))
        itens = automaticos + manuais
        return {"itens": itens, "total": len(itens)}

    def adicionar(self, nome, quantidade=None, unidade=None):
        """Põe um item à mão (cria na lista central se for novo). Retorna o id do item."""
        qtd = ler_numero(quantidade) if quantidade not in (None, "") else None
        if qtd is not None and qtd <= 0:
            raise ValueError("Quantidade inválida.")
        if unidade and unidade not in UNIDADES:
            raise ValueError("Unidade inválida.")
        item_id = self.catalogo.resolver(nome, unidade=unidade or None)
        nome_item = self.con.execute("SELECT nome FROM catalogo WHERE id=?", (item_id,)).fetchone()[0]
        na_lista = self.con.execute("SELECT 1 FROM compras WHERE item_id=?", (item_id,)).fetchone() or \
            any(i["itemId"] == item_id for i in self.abaixo_do_minimo())
        if na_lista:
            self.con.rollback()
            raise ValueError(f"{nome_item} já está na lista.")
        self.con.execute("INSERT INTO compras(item_id,quantidade,unidade,criado_em) VALUES (?,?,?,?)",
                         (item_id, qtd, (unidade or None) if qtd else None, _agora()))
        self.con.commit()
        return item_id

    def adicionar_itens(self, itens):
        """Vários de uma vez pelo id (Etapa 3, "Pôr o que falta na lista"): [(item_id, quantidade ou None, unidade)].
        Pula sem erro o que já está na lista (à mão ou pelo mínimo); um repetido não desfaz os outros.
        Unidade que não é do estoque (xícara, colher) entra sem quantidade. Retorna quantos entraram."""
        na_lista = {r[0] for r in self.con.execute("SELECT item_id FROM compras")}
        na_lista |= {i["itemId"] for i in self.abaixo_do_minimo()}
        agora, entraram = _agora(), 0
        for item_id, qtd, unidade in itens:
            if item_id in na_lista:
                continue
            if not qtd or qtd <= 0 or unidade not in UNIDADES:
                qtd, unidade = None, None
            self.con.execute("INSERT INTO compras(item_id,quantidade,unidade,criado_em) VALUES (?,?,?,?)",
                             (item_id, qtd, unidade, agora))
            na_lista.add(item_id)
            entraram += 1
        self.con.commit()
        return entraram

    def comprei(self, item_id):
        """Tira da lista o que foi posto à mão (o automático sai quando o estoque volta ao mínimo)."""
        self.con.execute("DELETE FROM compras WHERE item_id=?", (item_id,))
        self.con.commit()
