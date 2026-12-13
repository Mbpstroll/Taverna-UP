"""Lista de compras simples (B-02) e o "sempre ter em casa".

- Item com mínimo (no livro de registros) entra sozinho na lista quando o que tem em casa fica abaixo dele.
  Somando todos os locais; vencido não conta (vai pro lixo) e alforjes não contam (estão fora de casa).
  Sai sozinho quando volta ao mínimo.
- As listas (a "Faltando em casa" e as com nome) ficam em listas.py; aqui ficam o mínimo e o atalho pra fixa.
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


from .listas import tirar_da_lista  # noqa: E402,F401  (o estoque chama por aqui)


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
    def local_do(self, item_id, padrao=None):
        """Onde o item é guardado: padrão do livro, senão o último local usado, senão despensa."""
        if padrao is None:
            r = self.con.execute("SELECT local FROM catalogo WHERE id=?", (item_id,)).fetchone()
            padrao = r[0] if r else None
        if padrao in LOCAIS:
            return padrao
        r = self.con.execute("SELECT local FROM itens WHERE item_id=? ORDER BY atualizado_em DESC LIMIT 1",
                             (item_id,)).fetchone()
        return r[0] if r else LOCAL_PADRAO

    def _base(self, r):
        local = self.local_do(r["id"], r["local"])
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

    # ---------- "Faltando em casa" (a lista fixa; as outras ficam em listas.py) ----------
    def _listas(self):
        from .listas import Listas
        return Listas(type("B", (), {"con": self.con})(), self.catalogo, self)

    def listar(self):
        """{'itens': [automáticos primeiro, depois os que você pôs], 'total': n} da "Faltando em casa"."""
        listas = self._listas()
        itens = listas.itens(listas.fixa_id())["pendentes"]
        return {"itens": itens, "total": len(itens)}

    def adicionar(self, nome, quantidade=None, unidade=None):
        """Põe um item à mão na "Faltando em casa". Retorna o id do item."""
        listas = self._listas()
        return listas.adicionar(listas.fixa_id(), nome, quantidade, unidade)

    def adicionar_itens(self, itens):
        """Vários de uma vez na "Faltando em casa" (pula o que já está). Retorna quantos entraram."""
        listas = self._listas()
        return listas.adicionar_itens(listas.fixa_id(), itens)

    def retirar(self, item_id):
        """Tira da "Faltando em casa" o que foi posto à mão (o automático sai quando o estoque volta ao mínimo)."""
        tirar_da_lista(self.con, item_id)
        self.con.commit()
