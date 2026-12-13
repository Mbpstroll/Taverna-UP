"""Itens do estoque: ler, guardar, editar, filtrar e resumir."""
from datetime import datetime

from .. import fotos
from ..util.texto import sem_acento
from . import busca, relatorio
from .abertura import sugerir_prazo, validade_efetiva, validar_prazo
from .constantes import LOCAIS, LOCAIS_CONFERIR
from .validade import status_validade, texto_prazo


def _agora():
    return datetime.now().isoformat(timespec="seconds")


def _grupo(status):
    """Pra filtros e cores: 'sem validade' conta como ok; 'conferir' (remédio sem data) é grupo próprio."""
    return status if status in ("vencido", "vencendo", "conferir") else "ok"


class Estoque:
    def __init__(self, banco, catalogo=None, remedios=None):
        from ..itens import Catalogo  # import aqui pra evitar ciclo
        self.con = banco.con
        self.catalogo = catalogo or Catalogo(banco)
        self.remedios = remedios  # catálogo de remédios (opcional): preenche o princípio ativo na botica

    # ---------- leitura ----------
    def _linha(self, r):
        validade, motivo = validade_efetiva(r["validade"], r["aberto_em"], r["prazo_aberto"])
        status, dias = status_validade(validade)
        prazo = texto_prazo(status, dias)
        if status == "sem" and r["sem_validade"]:
            prazo = "não tem validade"  # você marcou: não fica pra conferir
        elif status == "sem" and r["local"] in LOCAIS_CONFERIR:
            status, prazo = "conferir", "conferir a data"  # sem data: "?" até pôr a data ou marcar "não tem validade"
        return {
            "id": r["id"],
            "itemId": r["item_id"],
            "nome": r["nome"],
            "categoria": r["categoria"],
            "quantidade": r["quantidade"],
            "apresentacao": r["apresentacao"] or "",
            "principio": r["principio"] or "",
            "unidade": r["unidade"],
            "local": r["local"],
            "localNome": LOCAIS.get(r["local"], r["local"]),
            "validade": validade or "",
            "validadeCaixa": r["validade"] or "",
            "abertoEm": r["aberto_em"] or "",
            "atualizadoEm": r["atualizado_em"] or "",
            "prazoAberto": r["prazo_aberto"] or 0,
            "pelaAbertura": motivo == "abertura",
            "status": status,
            "semValidade": bool(r["sem_validade"]),
            "dias": dias if dias is not None else 0,
            "temValidade": dias is not None,
            "prazo": prazo,
            "etiquetas": self.catalogo.etiquetas(r["item_id"]),
            "foto": fotos.caminho(r["foto"], "ingredientes"),
            "fotoCartela": fotos.caminho(r["foto_cartela"], "ingredientes"),
        }

    def itens(self, local=None):
        """Vencidos primeiro, depois validade mais próxima; sem validade por último."""
        sql = ("SELECT i.*, c.nome AS nome, c.principio_ativo AS principio, c.foto AS foto, c.foto_cartela AS foto_cartela "
               "FROM itens i JOIN catalogo c ON c.id = i.item_id")
        args = ()
        if local:
            sql += " WHERE i.local = ?"
            args = (local,)
        linhas = [self._linha(r) for r in self.con.execute(sql, args)]
        # a validade que vale pode vir da abertura, então a ordem é feita aqui
        linhas.sort(key=lambda i: (not i["validade"], i["validade"], i["nome"].casefold()))
        return linhas

    def listar(self, local, filtro="todos", busca="", sintoma=""):
        """Itens de um local já filtrados + contagem por status (sem filtro).
        sintoma (B-18): só os que têm uma etiqueta "pra que serve" com esse texto."""
        todos = self.itens(local)
        sintoma = sem_acento(sintoma)
        if sintoma:
            todos = [i for i in todos if any(sintoma in sem_acento(e) for e in i["etiquetas"])]
        contagem = {"total": len(todos), "vencido": 0, "vencendo": 0, "ok": 0, "conferir": 0}
        for item in todos:
            contagem[_grupo(item["status"])] += 1
        termo = sem_acento(busca)
        filtrados = [
            item for item in todos
            if (filtro == "todos" or _grupo(item["status"]) == filtro)
            and (not termo or termo in sem_acento(item["nome"]) or termo in sem_acento(item["categoria"])
                 or termo in sem_acento(item["principio"]))
        ]
        return {"itens": filtrados, "contagem": contagem}

    def busca_rapida(self, texto):
        """B-04 (Ctrl+K): itens de qualquer local que batem com o texto."""
        return busca.buscar(self.itens(), texto)

    def alertas(self):
        vencidos, vencendo = [], []
        for item in self.itens():
            if item["status"] == "vencido":
                vencidos.append(item)
            elif item["status"] == "vencendo":
                vencendo.append(item)
        return vencidos, vencendo

    def pra_conferir(self):
        """Remédios sem data (B-20): vão numa seção própria do quadro, sem cor de alerta e sem pulsar a botica."""
        return [item for item in self.itens() if item["status"] == "conferir"]

    def relatorio_boticario(self, hoje=None):
        """B-24: relatório do mês da botica, com 'mostrar' (primeiros dias do mês e ainda não visto)."""
        r = relatorio.montar(self.itens("botica"), hoje)
        linha = self.con.execute("SELECT valor FROM meta WHERE chave=?", (relatorio.CHAVE_VISTO,)).fetchone()
        r["mostrar"] = relatorio.deve_mostrar(r, linha[0] if linha else None, hoje)
        return r

    def marcar_relatorio_visto(self, hoje=None):
        self.con.execute("INSERT OR REPLACE INTO meta(chave,valor) VALUES (?,?)",
                         (relatorio.CHAVE_VISTO, relatorio.chave_mes(hoje or relatorio.hoje_())))
        self.con.commit()

    def estados_cenario(self):
        """Estado de cada objeto do cenário: {id: {status, contagem}}."""
        resumo = {k: {"vencidos": 0, "vencendo": 0} for k in LOCAIS}
        vencidos, vencendo = self.alertas()
        for item in vencidos:
            resumo[item["local"]]["vencidos"] += 1
        for item in vencendo:
            resumo[item["local"]]["vencendo"] += 1
        estados = {}
        for local, r in resumo.items():
            status = "vencido" if r["vencidos"] else ("vencendo" if r["vencendo"] else "ok")
            estados[local] = {"status": status, "contagem": r["vencidos"] or r["vencendo"]}
        estados["quadro"] = {
            "status": "vencido" if vencidos else ("vencendo" if vencendo else "ok"),
            "contagem": len(vencidos) + len(vencendo),
        }
        return estados

    # ---------- escrita ----------
    @staticmethod
    def _validar(nome, local, quantidade):
        nome = (nome or "").strip()
        if not nome:
            raise ValueError("O item precisa de um nome.")
        if local not in LOCAIS:
            raise ValueError("Local inválido.")
        if quantidade is None or quantidade < 0:
            raise ValueError("Quantidade inválida.")
        return nome

    def _principio(self, nome, local):
        if local == "botica" and self.remedios is not None:
            return self.remedios.principio(nome)
        return None

    def adicionar(self, nome, categoria, quantidade, unidade, local, validade, apresentacao=None, sem_validade=False):
        nome = self._validar(nome, local, quantidade)
        agora = _agora()
        item_id = self.catalogo.resolver(nome, categoria=categoria, local=local, unidade=unidade,
                                         principio_ativo=self._principio(nome, local))
        self.catalogo.contar_uso(item_id)
        from ..compras.repositorio import tirar_da_lista  # import aqui pra evitar ciclo
        tirar_da_lista(self.con, item_id)  # B-02: comprou e guardou, sai da lista de compras
        cur = self.con.execute(
            """INSERT INTO itens(item_id,categoria,quantidade,unidade,local,validade,apresentacao,sem_validade,
               criado_em,atualizado_em) VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (item_id, categoria or "Outros", float(quantidade), unidade or "un", local, validade or None,
             (apresentacao or "").strip() or None, 0 if validade else int(bool(sem_validade)), agora, agora),
        )
        self.con.commit()
        return cur.lastrowid

    def editar(self, item_id, nome, categoria, quantidade, unidade, local, validade, apresentacao=None, sem_validade=False):
        nome = self._validar(nome, local, quantidade)
        # mudar o nome aqui troca o item dessa entrada; renomear o item em todo lugar é no livro de registros
        catalogo_id = self.catalogo.resolver(nome, categoria=categoria, local=local, unidade=unidade,
                                             principio_ativo=self._principio(nome, local))
        self.con.execute(
            """UPDATE itens SET item_id=?,categoria=?,quantidade=?,unidade=?,local=?,validade=?,apresentacao=?,
               sem_validade=?,atualizado_em=? WHERE id=?""",
            (catalogo_id, categoria or "Outros", float(quantidade), unidade or "un", local, validade or None,
             (apresentacao or "").strip() or None, 0 if validade else int(bool(sem_validade)), _agora(), item_id),
        )
        self.con.commit()

    def marcar_sem_validade(self, entrada_id):
        """"Não tem validade": o item sai do "? conferir a data"."""
        self._entrada(entrada_id)
        self.con.execute("UPDATE itens SET sem_validade=1, atualizado_em=? WHERE id=? AND validade IS NULL",
                         (_agora(), entrada_id))
        self.con.commit()

    def comprei(self, item_id, quantidade, unidade, local):
        """"✓ Comprei" na lista de compras: guarda direto, sem validade (fica "? conferir a data").
        Sem quantidade, guarda 1 na unidade padrão do item. Guardar já tira da lista. Retorna o id da entrada."""
        from .constantes import CATEGORIAS, UNIDADES
        r = self.con.execute("SELECT nome, categoria, unidade FROM catalogo WHERE id=?", (item_id,)).fetchone()
        if r is None:
            raise ValueError("Item não encontrado.")
        if local not in LOCAIS:
            local = "despensa"
        if not quantidade or quantidade <= 0 or unidade not in UNIDADES:
            quantidade, unidade = 1, (r["unidade"] if r["unidade"] in UNIDADES else "un")
        categoria = r["categoria"] if r["categoria"] in CATEGORIAS[local] else "Outros"
        return self.adicionar(r["nome"], categoria, quantidade, unidade, local, None)

    def guardar_etiquetas(self, nome, texto):
        """Etiquetas escritas no cadastro da botica: vão pro item da lista central (valem pra todas as caixas)."""
        item_id = self.catalogo.achar(nome)
        if item_id:
            self.catalogo.definir_etiquetas(item_id, texto)

    # ---------- aberto (B-19; pronto pra B-01 em qualquer local) ----------
    def _entrada(self, item_id):
        r = self.con.execute(
            "SELECT i.*, c.nome AS nome, c.prazo_aberto AS prazo_item FROM itens i JOIN catalogo c ON c.id=i.item_id "
            "WHERE i.id=?", (item_id,)).fetchone()
        if r is None:
            raise ValueError("Item não encontrado.")
        return r

    def sugestao_abertura(self, item_id):
        r = self._entrada(item_id)
        return sugerir_prazo(r["apresentacao"], r["nome"], r["prazo_aberto"] or r["prazo_item"])

    def abrir(self, item_id, dias, aberto_em=None):
        """Marca como aberto hoje (ou na data dada). O prazo fica guardado no item pra próxima vez."""
        dias = validar_prazo(dias)
        r = self._entrada(item_id)
        quando = aberto_em or datetime.now().date().isoformat()
        self.con.execute("UPDATE itens SET aberto_em=?, prazo_aberto=?, atualizado_em=? WHERE id=?",
                         (quando, dias, _agora(), item_id))
        self.con.execute("UPDATE catalogo SET prazo_aberto=? WHERE id=?", (dias, r["item_id"]))
        self.con.commit()

    def desfazer_abertura(self, item_id):
        self._entrada(item_id)
        self.con.execute("UPDATE itens SET aberto_em=NULL, prazo_aberto=NULL, atualizado_em=? WHERE id=?",
                         (_agora(), item_id))
        self.con.commit()

    def mudar_quantidade(self, item_id, delta):
        r = self.con.execute("SELECT quantidade FROM itens WHERE id=?", (item_id,)).fetchone()
        if r is None:
            return None
        nova = max(0.0, r["quantidade"] + delta)
        self.con.execute("UPDATE itens SET quantidade=?, atualizado_em=? WHERE id=?", (nova, _agora(), item_id))
        self.con.commit()
        return nova

    def remover(self, item_id):
        self.con.execute("DELETE FROM itens WHERE id=?", (item_id,))
        self.con.commit()
