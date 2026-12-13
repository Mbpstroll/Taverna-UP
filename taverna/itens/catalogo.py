"""Lista central de itens: achar sem duplicar, criar, sugerir, listar e mostrar onde é usado."""
from datetime import datetime

from ..estoque.constantes import LOCAIS
from ..estoque.formatar import quantidade as texto_quantidade
from .. import fotos
from .edicao import Edicao
from .etiquetas import Etiquetas
from .ligacoes import Ligacoes
from .nomes import chave, limpar, tipo_medida, variacoes

PASTA_FOTOS = "ingredientes"  # fotos dos itens (nome antigo da pasta mantido)


def agora():
    return datetime.now().isoformat(timespec="seconds")


class Catalogo(Edicao, Etiquetas, Ligacoes):
    def __init__(self, banco):
        self.con = banco.con

    # ---------- achar ----------
    def achar(self, nome):
        """Id do item com esse nome (ou um dos outros nomes, ignorando acento e plural). 0 se não tem."""
        for c in variacoes(nome):
            r = self.con.execute("SELECT id FROM catalogo WHERE chave=?", (c,)).fetchone()
            if r:
                return r[0]
            r = self.con.execute("SELECT item_id FROM catalogo_nomes WHERE chave=?", (c,)).fetchone()
            if r:
                return r[0]
        return 0

    def existe(self, nome):
        return bool(self.achar(nome))

    def resolver(self, nome, nome_original=None, categoria=None, local=None, unidade=None, principio_ativo=None):
        """Acha o item ou cria um novo. Na importação, procura primeiro pelo nome em inglês da API.
        Não faz commit: quem chama decide."""
        nome = limpar(nome)
        if not nome:
            raise ValueError("O item precisa de um nome.")
        item_id = (self.achar(nome_original) if nome_original else 0) or self.achar(nome)
        if item_id:
            # completa só o que estiver vazio (o que você ajustou no livro não é sobrescrito)
            self.con.execute(
                """UPDATE catalogo SET categoria=COALESCE(categoria,?), local=COALESCE(local,?),
                   unidade=COALESCE(unidade,?), tipo_medida=COALESCE(tipo_medida,?),
                   principio_ativo=COALESCE(principio_ativo,?) WHERE id=?""",
                (categoria, local, unidade, tipo_medida(unidade), principio_ativo, item_id),
            )
        else:
            item_id = self.con.execute(
                """INSERT INTO catalogo(nome,chave,categoria,local,unidade,tipo_medida,principio_ativo,usos,
                   criado_em,atualizado_em) VALUES (?,?,?,?,?,?,?,0,?,?)""",
                (nome, chave(nome), categoria, local, unidade, tipo_medida(unidade), principio_ativo, agora(), agora()),
            ).lastrowid
        if nome_original:
            self.adicionar_nome(item_id, nome_original, "api")
        return item_id

    def adicionar_nome(self, item_id, nome, origem):
        """Guarda um outro nome do item, se ele não for de outro item."""
        c = chave(nome)
        if not c:
            return
        dono = self.con.execute("SELECT id FROM catalogo WHERE chave=?", (c,)).fetchone()
        if dono:
            return  # é o nome principal de algum item (dele mesmo ou de outro)
        self.con.execute("INSERT OR IGNORE INTO catalogo_nomes(chave,item_id,nome,origem) VALUES (?,?,?,?)",
                         (c, item_id, limpar(nome), origem))

    def contar_uso(self, item_id):
        self.con.execute("UPDATE catalogo SET usos = usos + 1 WHERE id=?", (item_id,))

    # ---------- autocompletar ----------
    def sugestoes(self, texto, local=None, limite=6):
        """Começa com o texto > alguma palavra começa > contém. Mesmo local e mais usados primeiro.
        Outros nomes e o princípio ativo também acham o item (mostrando o nome principal)."""
        alvo = chave(texto)
        if not alvo:
            return []
        linhas = self.con.execute(
            """SELECT c.*, c.chave AS achado FROM catalogo c
               UNION ALL SELECT c.*, n.chave AS achado FROM catalogo_nomes n JOIN catalogo c ON c.id = n.item_id
               UNION ALL SELECT c.*, '~' || c.principio_ativo AS achado FROM catalogo c
                 WHERE c.principio_ativo IS NOT NULL"""
        ).fetchall()
        melhores = {}
        for r in linhas:
            k = r["achado"]
            if k.startswith("~"):  # princípio ativo: só conta como "contém" (vem depois dos nomes)
                k = chave(k[1:])
                if alvo not in k:
                    continue
                peso = 2
            elif k.startswith(alvo):
                peso = 0
            elif any(p.startswith(alvo) for p in k.split()):
                peso = 1
            elif alvo in k:
                peso = 2
            else:
                continue
            ordem = (peso, 0 if (local and r["local"] == local) else 1, -r["usos"], r["nome"].lower())
            if r["id"] not in melhores or ordem < melhores[r["id"]][0]:
                melhores[r["id"]] = (ordem, r)
        escolhidos = sorted(melhores.values(), key=lambda t: t[0])[:limite]
        return [{"id": r["id"], "nome": r["nome"], "categoria": r["categoria"] or "",
                 "local": r["local"] or "", "unidade": r["unidade"] or "un",
                 "principio": r["principio_ativo"] or ""} for _, r in escolhidos]

    # ---------- listar e mostrar ----------
    def _em_casa(self, item_id):
        linhas = self.con.execute(
            "SELECT unidade, SUM(quantidade) AS total FROM itens WHERE item_id=? GROUP BY unidade", (item_id,))
        return ", ".join(texto_quantidade(r["total"], r["unidade"]) for r in linhas)

    def foto(self, item_id):
        r = self.con.execute("SELECT foto FROM catalogo WHERE id=?", (item_id,)).fetchone()
        return fotos.caminho(r["foto"], PASTA_FOTOS) if r else ""

    def listar(self, filtro="todos", busca="", local=""):
        """filtro: todos | sem_foto | sem_uso. local: só itens daquele local (no estoque ou como padrão)."""
        linhas = self.con.execute(
            """SELECT c.*,
                 (SELECT COUNT(*) FROM itens i WHERE i.item_id=c.id) AS no_estoque,
                 (SELECT COUNT(DISTINCT receita_id) FROM receita_ingredientes ri WHERE ri.item_id=c.id) AS receitas,
                 (SELECT GROUP_CONCAT(DISTINCT local) FROM itens i WHERE i.item_id=c.id) AS locais
               FROM catalogo c ORDER BY c.chave""").fetchall()  # chave = sem acento: "Açúcar" fica junto dos "A"
        alvo = chave(busca)
        contagem = {"total": len(linhas), "sem_foto": 0, "sem_uso": 0}
        itens = []
        for r in linhas:
            sem_uso = r["no_estoque"] == 0 and r["receitas"] == 0
            contagem["sem_foto"] += 0 if r["foto"] else 1
            contagem["sem_uso"] += 1 if sem_uso else 0
            if filtro == "sem_foto" and r["foto"] or filtro == "sem_uso" and not sem_uso:
                continue
            locais = (r["locais"] or "").split(",") if r["locais"] else []
            if local and local not in locais and r["local"] != local:
                continue
            if (alvo and alvo not in r["chave"] and alvo not in chave(r["principio_ativo"])
                    and not self._nome_alternativo_tem(r["id"], alvo)):
                continue
            itens.append({"id": r["id"], "nome": r["nome"], "foto": fotos.caminho(r["foto"], PASTA_FOTOS),
                          "emCasa": self._em_casa(r["id"]), "receitas": r["receitas"], "semUso": sem_uso})
        return {"itens": itens, "contagem": contagem}

    def _nome_alternativo_tem(self, item_id, alvo):
        return any(alvo in r[0] for r in self.con.execute("SELECT chave FROM catalogo_nomes WHERE item_id=?", (item_id,)))

    def obter(self, item_id):
        r = self.con.execute("SELECT * FROM catalogo WHERE id=?", (item_id,)).fetchone()
        if r is None:
            return None
        estoque = [{"id": e["id"], "local": e["local"], "localNome": LOCAIS.get(e["local"], e["local"]),
                    "quantidade": texto_quantidade(e["quantidade"], e["unidade"]), "validade": e["validade"] or ""}
                   for e in self.con.execute("SELECT * FROM itens WHERE item_id=? ORDER BY local, validade", (item_id,))]
        estoque += [{"id": 0, "local": "alforje", "localNome": "Alforje: " + k["nome"],
                     "quantidade": texto_quantidade(k["quantidade"], k["unidade"] or "un"), "validade": k["validade"] or ""}
                    for k in self.con.execute(
                        """SELECT ki.*, kt.nome AS nome FROM kit_itens ki JOIN kits kt ON kt.id = ki.kit_id
                           WHERE ki.item_id=? ORDER BY kt.nome""", (item_id,))]
        receitas = [{"id": x["id"], "nome": x["nome"], "tipo": x["tipo"]} for x in self.con.execute(
            """SELECT DISTINCT r.id, r.nome, r.tipo FROM receitas r JOIN receita_ingredientes ri ON ri.receita_id=r.id
               WHERE ri.item_id=? ORDER BY r.nome COLLATE NOCASE""", (item_id,))]
        nomes = [{"chave": n["chave"], "nome": n["nome"], "origem": n["origem"]} for n in self.con.execute(
            "SELECT * FROM catalogo_nomes WHERE item_id=? ORDER BY origem, nome", (item_id,))]
        return {
            "id": r["id"], "nome": r["nome"], "foto": fotos.caminho(r["foto"], PASTA_FOTOS),
            "fotoMinha": r["foto_origem"] == "manual", "categoria": r["categoria"] or "", "local": r["local"] or "",
            "unidade": r["unidade"] or "", "tipoMedida": r["tipo_medida"] or "", "outrosNomes": nomes,
            "principio": r["principio_ativo"] or "",
            "minimo": r["minimo"] or 0, "minimoUnidade": r["minimo_unidade"] or "",
            "sempreTem": bool(r["sempre_tem"]), "podeUsar": self.pode_usar(item_id),
            "fotoCartela": fotos.caminho(r["foto_cartela"], PASTA_FOTOS),
            "etiquetas": self.etiquetas(item_id),
            "remedio": r["local"] == "botica" or bool(r["principio_ativo"]) or any(e["local"] == "botica" for e in estoque),
            "estoque": estoque, "receitas": receitas, "emUso": bool(estoque or receitas),
        }
