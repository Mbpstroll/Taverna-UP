"""Categorias das receitas (B-27): criar, renomear, apagar e as até 3 de cada receita.

As que vêm com o app (padrao=1) podem ser renomeadas, mas não apagadas.
Apagar uma categoria criada leva as receitas dela pra outra, escolhida na hora.
"""
from ..util.texto import sem_acento
from .constantes import TIPOS

MAX_POR_RECEITA = 3
MAX_NOME = 30


def _limpar_nome(nome):
    nome = " ".join((nome or "").split())
    if not nome:
        raise ValueError("A categoria precisa de um nome.")
    if len(nome) > MAX_NOME:
        raise ValueError(f"Nome de categoria até {MAX_NOME} letras.")
    return nome


class Categorias:
    def __init__(self, banco):
        self.con = banco.con

    # ---------- leitura ----------
    def listar(self, tipo):
        """As do app primeiro, na ordem de sempre; depois as criadas, na ordem em que foram criadas."""
        linhas = self.con.execute(
            """SELECT c.*, (SELECT COUNT(*) FROM receita_tags t WHERE t.categoria_id = c.id) AS receitas
               FROM receita_categorias c WHERE c.tipo=? ORDER BY c.padrao DESC, c.ordem, c.id""", (tipo,))
        return [{"id": r["id"], "nome": r["nome"], "padrao": bool(r["padrao"]), "receitas": r["receitas"]}
                for r in linhas]

    def _linha(self, categoria_id):
        r = self.con.execute("SELECT * FROM receita_categorias WHERE id=?", (categoria_id,)).fetchone()
        if r is None:
            raise ValueError("Categoria não encontrada.")
        return r

    def por_nome(self, tipo, nome):
        """Acha pelo nome atual ou, nas do app, pelo nome de fábrica (a importação usa esse). 0 se não achar."""
        chave = sem_acento(nome or "")
        linhas = self.con.execute("SELECT id, chave, original, padrao FROM receita_categorias WHERE tipo=?",
                                  (tipo,)).fetchall()
        for r in linhas:
            if r["chave"] == chave:
                return r["id"]
        for r in linhas:
            if r["padrao"] and r["original"] and sem_acento(r["original"]) == chave:
                return r["id"]
        return 0

    def da_receita(self, receita_id):
        linhas = self.con.execute(
            """SELECT c.id, c.nome FROM receita_tags t JOIN receita_categorias c ON c.id = t.categoria_id
               WHERE t.receita_id=? ORDER BY t.ordem""", (receita_id,))
        return [{"id": r["id"], "nome": r["nome"]} for r in linhas]

    # ---------- escrita ----------
    def _conferir_livre(self, tipo, nome, ignorar_id=0):
        r = self.con.execute("SELECT id, nome FROM receita_categorias WHERE tipo=? AND chave=? AND id<>?",
                             (tipo, sem_acento(nome), ignorar_id)).fetchone()
        if r:
            raise ValueError(f"Já existe a categoria \"{r['nome']}\".")

    def criar(self, tipo, nome):
        if tipo not in TIPOS:
            raise ValueError("Tipo de receita inválido.")
        nome = _limpar_nome(nome)
        self._conferir_livre(tipo, nome)
        ordem = self.con.execute("SELECT COALESCE(MAX(ordem),0)+1 FROM receita_categorias WHERE tipo=?",
                                 (tipo,)).fetchone()[0]
        cur = self.con.execute("INSERT INTO receita_categorias(tipo,nome,chave,padrao,ordem) VALUES (?,?,?,0,?)",
                               (tipo, nome, sem_acento(nome), ordem))
        self.con.commit()
        return cur.lastrowid

    def renomear(self, categoria_id, nome):
        c = self._linha(categoria_id)
        nome = _limpar_nome(nome)
        self._conferir_livre(c["tipo"], nome, categoria_id)
        self.con.execute("UPDATE receita_categorias SET nome=?, chave=? WHERE id=?", (nome, sem_acento(nome), categoria_id))
        self._copiar_nomes()
        self.con.commit()

    def apagar(self, categoria_id, destino_id=0):
        """Só as criadas. As receitas dela vão pra destino (se ainda não tinham); precisa de destino se tiver receita."""
        c = self._linha(categoria_id)
        if c["padrao"]:
            raise ValueError("As categorias que vêm com o app não podem ser apagadas, só renomeadas.")
        receitas = [r[0] for r in self.con.execute("SELECT receita_id FROM receita_tags WHERE categoria_id=?",
                                                   (categoria_id,))]
        if receitas:
            if not destino_id or destino_id == categoria_id:
                raise ValueError("Escolha pra qual categoria vão as receitas dela.")
            if self._linha(destino_id)["tipo"] != c["tipo"]:
                raise ValueError("Categoria de destino inválida.")
            for receita_id in receitas:
                ja_tem = self.con.execute("SELECT 1 FROM receita_tags WHERE receita_id=? AND categoria_id=?",
                                          (receita_id, destino_id)).fetchone()
                if ja_tem:
                    self.con.execute("DELETE FROM receita_tags WHERE receita_id=? AND categoria_id=?",
                                     (receita_id, categoria_id))
                else:
                    self.con.execute("UPDATE receita_tags SET categoria_id=? WHERE receita_id=? AND categoria_id=?",
                                     (destino_id, receita_id, categoria_id))
        self.con.execute("DELETE FROM receita_categorias WHERE id=?", (categoria_id,))
        self._copiar_nomes()
        self.con.commit()

    def ids_validos(self, tipo, ids=None, nome=""):
        """Confere as categorias de uma receita: 1 a 3, do mesmo tipo, sem repetir.
        Sem ids, usa o nome (importação e dados antigos); sem nada, a primeira do app."""
        if ids:
            limpos = []
            for i in ids:
                if isinstance(i, str) and not i.strip().isdigit():  # veio o nome (ex: dados do obter)
                    i = self.por_nome(tipo, i) or -1
                i = int(i)
                if i not in limpos:
                    limpos.append(i)
            if len(limpos) > MAX_POR_RECEITA:
                raise ValueError(f"Até {MAX_POR_RECEITA} categorias por receita.")
            for i in limpos:
                r = self.con.execute("SELECT tipo FROM receita_categorias WHERE id=?", (i,)).fetchone()
                if r is None or r["tipo"] != tipo:
                    raise ValueError("Categoria inválida.")
            return limpos
        if nome:
            achada = self.por_nome(tipo, nome)
            if not achada:
                raise ValueError("Categoria inválida.")
            return [achada]
        return [self.listar(tipo)[0]["id"]]

    def definir(self, receita_id, ids):
        """Troca as categorias da receita (sem commit: quem chama salva junto)."""
        self.con.execute("DELETE FROM receita_tags WHERE receita_id=?", (receita_id,))
        for ordem, categoria_id in enumerate(ids):
            self.con.execute("INSERT INTO receita_tags(receita_id,categoria_id,ordem) VALUES (?,?,?)",
                             (receita_id, categoria_id, ordem))
        self._copiar_nomes(receita_id)

    def _copiar_nomes(self, receita_id=None):
        """Mantém receitas.categoria (coluna antiga, obrigatória) com o nome da primeira categoria."""
        sql = """UPDATE receitas SET categoria = COALESCE((SELECT c.nome FROM receita_tags t
                 JOIN receita_categorias c ON c.id = t.categoria_id WHERE t.receita_id = receitas.id
                 ORDER BY t.ordem LIMIT 1), categoria)"""
        if receita_id:
            self.con.execute(sql + " WHERE id=?", (receita_id,))
        else:
            self.con.execute(sql)
