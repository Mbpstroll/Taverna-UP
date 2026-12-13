"""Receitas guardadas: listar, filtrar, salvar, favoritar, apagar."""
from datetime import datetime

from ..util.texto import sem_acento
from .. import fotos
from . import medidas
from .categorias import Categorias
from .constantes import FONTES, TIPOS


def _agora():
    return datetime.now().isoformat(timespec="seconds")


class Receitas:
    def __init__(self, banco, catalogo=None):
        from ..itens import Catalogo  # import aqui pra evitar ciclo
        self.con = banco.con
        self.catalogo = catalogo or Catalogo(banco)
        self.categorias = Categorias(banco)

    # ---------- leitura ----------
    def _ingredientes(self, receita_id):
        linhas = self.con.execute(
            """SELECT ri.item_id, c.nome, ri.quantidade, ri.unidade FROM receita_ingredientes ri
               JOIN catalogo c ON c.id = ri.item_id WHERE ri.receita_id=? ORDER BY ri.ordem""",
            (receita_id,),
        )
        return [
            {"nome": r["nome"], "quantidade": r["quantidade"], "unidade": r["unidade"],
             "texto": medidas.texto(r["quantidade"], r["unidade"]),
             "qtdEditavel": medidas.editavel(r["quantidade"], r["unidade"]),
             "foto": self.catalogo.foto(r["item_id"]),
             "itemId": r["item_id"]}
            for r in linhas
        ]

    def _resumo(self, r):
        cats = self.categorias.da_receita(r["id"])
        return {
            "id": r["id"],
            "tipo": r["tipo"],
            "nome": r["nome"],
            "categoria": " · ".join(c["nome"] for c in cats) or r["categoria"],
            "categorias": [c["nome"] for c in cats],
            "categoriaIds": [c["id"] for c in cats],
            "foto": fotos.caminho(r["foto"]),
            "favorita": bool(r["favorita"]),
            "fonte": r["fonte"],
            "fonteNome": FONTES.get(r["fonte"], ""),
            "temPreparo": bool((r["preparo"] or "").strip()),
        }

    def listar(self, tipo, categoria=0, busca="", so_favoritas=False, estados=None, so_da_pra_fazer=False):
        """Lista resumida (sem ingredientes) + contagem por categoria (chave = id em texto).
        categoria: id (ou nome, pra quem chama de fora da tela); 0/"" = todas.
        estados (Etapa 3): {receita_id: {estado, faltam}} vindo da cozinha; vai no resumo como "disponivel"
        e alimenta o filtro e a contagem "daPraFazer"."""
        if isinstance(categoria, str):
            categoria = int(categoria) if categoria.isdigit() else (self.categorias.por_nome(tipo, categoria) if categoria else 0)
        linhas = self.con.execute("SELECT * FROM receitas WHERE tipo=? ORDER BY nome COLLATE NOCASE", (tipo,)).fetchall()
        contagem = {str(c["id"]): 0 for c in self.categorias.listar(tipo)}
        contagem["favoritas"] = 0
        contagem["daPraFazer"] = 0
        estados = estados or {}
        termo = sem_acento(busca)
        itens = []
        for r in linhas:
            resumo = self._resumo(r)
            resumo["disponivel"] = estados.get(r["id"], {"estado": "vazia", "faltam": 0})
            da_pra_fazer = resumo["disponivel"]["estado"] == "da"
            contagem["daPraFazer"] += 1 if da_pra_fazer else 0
            for cid in resumo["categoriaIds"]:
                contagem[str(cid)] = contagem.get(str(cid), 0) + 1
            contagem["favoritas"] += 1 if r["favorita"] else 0
            if categoria and categoria not in resumo["categoriaIds"]:
                continue
            if so_favoritas and not r["favorita"]:
                continue
            if so_da_pra_fazer and not da_pra_fazer:
                continue
            if termo and termo not in sem_acento(r["nome"]) and not self._tem_ingrediente(r["id"], termo):
                continue
            itens.append(resumo)
        contagem["total"] = len(linhas)
        return {"itens": itens, "contagem": contagem}

    def _tem_ingrediente(self, receita_id, termo):
        for (nome,) in self.con.execute(
                "SELECT c.chave FROM receita_ingredientes ri JOIN catalogo c ON c.id = ri.item_id WHERE ri.receita_id=?",
                (receita_id,)):
            if termo in sem_acento(nome):
                return True
        return False

    def obter(self, receita_id):
        r = self.con.execute("SELECT * FROM receitas WHERE id=?", (receita_id,)).fetchone()
        if r is None:
            return None
        d = self._resumo(r)
        d["preparo"] = r["preparo"] or ""
        d["ingredientes"] = self._ingredientes(receita_id)
        d["idExterno"] = r["id_externo"] or ""
        return d

    def ja_importada(self, fonte, id_externo):
        r = self.con.execute("SELECT id FROM receitas WHERE fonte=? AND id_externo=?", (fonte, str(id_externo))).fetchone()
        return r["id"] if r else 0

    # ---------- escrita ----------
    def salvar(self, dados):
        """dados: id (0 = nova), tipo, nome, categoria, preparo, foto (nome do arquivo), ingredientes,
        fonte e idExterno (só na importação). Retorna o id."""
        tipo = dados.get("tipo")
        if tipo not in TIPOS:
            raise ValueError("Tipo de receita inválido.")
        nome = (dados.get("nome") or "").strip()
        if not nome:
            raise ValueError("A receita precisa de um nome.")
        ids_categorias = self.categorias.ids_validos(tipo, dados.get("categorias"), dados.get("categoria") or "")
        categoria = self.con.execute("SELECT nome FROM receita_categorias WHERE id=?", (ids_categorias[0],)).fetchone()[0]
        ingredientes = [dict(i) for i in (dados.get("ingredientes") or []) if (i.get("nome") or "").strip()]
        for ing in ingredientes:  # confere tudo antes de gravar
            ing["quantidade"] = medidas.ler_quantidade(ing.get("quantidade"))
        preparo = (dados.get("preparo") or "").strip()
        foto = dados.get("foto") or None
        agora = _agora()
        receita_id = int(dados.get("id") or 0)

        if receita_id:
            antiga = self.con.execute("SELECT foto FROM receitas WHERE id=?", (receita_id,)).fetchone()
            if antiga is None:
                raise ValueError("Receita não encontrada.")
            self.con.execute(
                "UPDATE receitas SET nome=?, categoria=?, foto=?, preparo=?, atualizado_em=? WHERE id=?",
                (nome, categoria, foto, preparo, agora, receita_id),
            )
            if antiga["foto"] and antiga["foto"] != foto:
                fotos.apagar(antiga["foto"])
            self.con.execute("DELETE FROM receita_ingredientes WHERE receita_id=?", (receita_id,))
        else:
            cur = self.con.execute(
                """INSERT INTO receitas(tipo,nome,categoria,foto,preparo,favorita,fonte,id_externo,criado_em,atualizado_em)
                   VALUES (?,?,?,?,?,0,?,?,?,?)""",
                (tipo, nome, categoria, foto, preparo, dados.get("fonte") or "manual",
                 dados.get("idExterno") or None, agora, agora),
            )
            receita_id = cur.lastrowid

        self.categorias.definir(receita_id, ids_categorias)
        for ordem, ing in enumerate(ingredientes):
            qtd = medidas.ler_quantidade(ing.get("quantidade"))
            unidade = (ing.get("unidade") or "").strip()
            item_id = self.catalogo.resolver(ing["nome"], ing.get("nomeOriginal") or None, unidade=unidade or None)
            self.con.execute(
                "INSERT INTO receita_ingredientes(receita_id,ordem,item_id,quantidade,unidade) VALUES (?,?,?,?,?)",
                (receita_id, ordem, item_id, qtd, unidade),
            )
        self.con.commit()
        return receita_id

    def alternar_favorita(self, receita_id):
        self.con.execute("UPDATE receitas SET favorita = 1 - favorita WHERE id=?", (receita_id,))
        self.con.commit()

    def remover(self, receita_id):
        r = self.con.execute("SELECT foto FROM receitas WHERE id=?", (receita_id,)).fetchone()
        self.con.execute("DELETE FROM receitas WHERE id=?", (receita_id,))
        self.con.commit()
        if r and r["foto"]:
            fotos.apagar(r["foto"])
