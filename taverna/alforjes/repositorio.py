"""Alforjes (B-21): kits de viagem montados com remédios da botica.

Colocar um remédio no kit tira a quantidade da botica (foi pra mala); devolver ou desmontar o kit põe de volta.
O kit avisa quando algum remédio vence antes da data de volta."""
from datetime import date, datetime

from ..estoque.abertura import validade_efetiva
from ..estoque.formatar import quantidade as texto_quantidade
from ..estoque.validade import status_validade, texto_prazo

LOCAL_ORIGEM = "botica"
# colunas que vão e voltam junto com o remédio (pra devolver do jeito que saiu)
CAMPOS = ("item_id", "categoria", "unidade", "validade", "apresentacao", "aberto_em", "prazo_aberto", "sem_validade")


def _agora():
    return datetime.now().isoformat(timespec="seconds")


def _data(texto, campo):
    if not texto:
        return None
    try:
        return date.fromisoformat(texto).isoformat()
    except ValueError:
        raise ValueError(f"Não entendi a data de {campo}.")


def vence_antes_da_volta(validade, volta):
    """Vence antes de voltar pra casa? (no dia da volta ainda vale)"""
    return bool(validade and volta and validade < volta)


class Alforjes:
    def __init__(self, banco):
        self.con = banco.con

    # ---------- kits ----------
    def _validar(self, nome, ida, volta):
        nome = " ".join((nome or "").split())
        if not nome:
            raise ValueError("Dê um nome pro alforje (ex: Viagem pra SC).")
        ida, volta = _data(ida, "ida"), _data(volta, "volta")
        if ida and volta and volta < ida:
            raise ValueError("A volta não pode ser antes da ida.")
        return nome, ida, volta

    def criar(self, nome, ida=None, volta=None):
        nome, ida, volta = self._validar(nome, ida, volta)
        cur = self.con.execute("INSERT INTO kits(nome, ida, volta, criado_em) VALUES (?,?,?,?)",
                               (nome, ida, volta, _agora()))
        self.con.commit()
        return cur.lastrowid

    def editar(self, kit_id, nome, ida=None, volta=None):
        self._kit(kit_id)
        nome, ida, volta = self._validar(nome, ida, volta)
        self.con.execute("UPDATE kits SET nome=?, ida=?, volta=? WHERE id=?", (nome, ida, volta, kit_id))
        self.con.commit()

    def _kit(self, kit_id):
        r = self.con.execute("SELECT * FROM kits WHERE id=?", (kit_id,)).fetchone()
        if r is None:
            raise ValueError("Alforje não encontrado.")
        return r

    def _itens(self, kit):
        linhas = self.con.execute(
            """SELECT k.*, c.nome AS nome FROM kit_itens k JOIN catalogo c ON c.id = k.item_id
               WHERE k.kit_id=? ORDER BY c.nome COLLATE NOCASE""", (kit["id"],)).fetchall()
        saida = []
        for r in linhas:
            validade, motivo = validade_efetiva(r["validade"], r["aberto_em"], r["prazo_aberto"])
            status, dias = status_validade(validade)
            saida.append({
                "id": r["id"], "itemId": r["item_id"], "nome": r["nome"], "quantidade": r["quantidade"],
                "unidade": r["unidade"] or "un", "quantidadeTexto": texto_quantidade(r["quantidade"], r["unidade"] or "un"),
                "apresentacao": r["apresentacao"] or "", "validade": validade or "", "pelaAbertura": motivo == "abertura",
                "status": status, "prazo": texto_prazo(status, dias),
                "venceAntes": vence_antes_da_volta(validade, kit["volta"]),
            })
        return saida

    def _resumo(self, kit, itens):
        avisos = [i for i in itens if i["venceAntes"] or i["status"] == "vencido"]
        return {"id": kit["id"], "nome": kit["nome"], "ida": kit["ida"] or "", "volta": kit["volta"] or "",
                "quantos": len(itens), "avisos": len(avisos)}

    def listar(self):
        """Kits com a volta mais próxima primeiro; sem data no fim."""
        kits = self.con.execute("SELECT * FROM kits ORDER BY volta IS NULL, volta, nome COLLATE NOCASE").fetchall()
        return [self._resumo(k, self._itens(k)) for k in kits]

    def obter(self, kit_id):
        kit = self._kit(kit_id)
        itens = self._itens(kit)
        return dict(self._resumo(kit, itens), itens=itens)

    def pendencias(self, hoje=None):
        """Pro quadro de avisos: remédios em alforjes de viagens que ainda não acabaram e que vencem antes da volta."""
        hoje = (hoje or date.today()).isoformat()
        saida = []
        for kit in self.con.execute("SELECT * FROM kits WHERE volta IS NULL OR volta >= ?", (hoje,)):
            for i in self._itens(kit):
                if i["venceAntes"] or i["status"] == "vencido":
                    saida.append(dict(i, kit=kit["nome"], kitId=kit["id"], volta=kit["volta"] or "",
                                      local=LOCAL_ORIGEM, localNome="Alforje: " + kit["nome"]))
        return saida

    # ---------- mover remédios ----------
    def disponiveis(self):
        """Remédios da botica que dá pra pôr num alforje."""
        linhas = self.con.execute(
            """SELECT i.*, c.nome AS nome FROM itens i JOIN catalogo c ON c.id=i.item_id
               WHERE i.local=? AND i.quantidade > 0 ORDER BY c.nome COLLATE NOCASE, i.validade""", (LOCAL_ORIGEM,))
        return [{"id": r["id"], "nome": r["nome"], "quantidade": r["quantidade"],
                 "quantidadeTexto": texto_quantidade(r["quantidade"], r["unidade"]),
                 "apresentacao": r["apresentacao"] or "",
                 "validade": validade_efetiva(r["validade"], r["aberto_em"], r["prazo_aberto"])[0] or ""}
                for r in linhas]

    def colocar(self, kit_id, entrada_id, quantidade=None):
        """Tira da botica e põe no kit. quantidade None = tudo."""
        self._kit(kit_id)
        e = self.con.execute("SELECT * FROM itens WHERE id=? AND local=?", (entrada_id, LOCAL_ORIGEM)).fetchone()
        if e is None:
            raise ValueError("Esse remédio não está na botica.")
        qtd = e["quantidade"] if quantidade is None else float(quantidade)
        if qtd <= 0 or qtd > e["quantidade"]:
            raise ValueError("Quantidade inválida pra esse remédio.")
        valores = [e[c] for c in CAMPOS]
        igual = self.con.execute(
            "SELECT id FROM kit_itens WHERE kit_id=? AND " + " AND ".join(f"{c} IS ?" for c in CAMPOS),
            [kit_id] + valores).fetchone()
        if igual:
            self.con.execute("UPDATE kit_itens SET quantidade = quantidade + ? WHERE id=?", (qtd, igual["id"]))
        else:
            self.con.execute(f"INSERT INTO kit_itens(kit_id, quantidade, {', '.join(CAMPOS)}) VALUES (?,?,{','.join('?' * len(CAMPOS))})",
                             [kit_id, qtd] + valores)
        if qtd >= e["quantidade"]:
            self.con.execute("DELETE FROM itens WHERE id=?", (entrada_id,))  # foi tudo pra mala
        else:
            self.con.execute("UPDATE itens SET quantidade = quantidade - ?, atualizado_em=? WHERE id=?",
                             (qtd, _agora(), entrada_id))
        self.con.commit()

    def devolver(self, kit_item_id, quantidade=None, commit=True):
        """Volta pra botica do jeito que saiu (junta com a mesma caixa se ela ainda estiver lá)."""
        k = self.con.execute("SELECT * FROM kit_itens WHERE id=?", (kit_item_id,)).fetchone()
        if k is None:
            raise ValueError("Esse remédio não está no alforje.")
        qtd = k["quantidade"] if quantidade is None else float(quantidade)
        if qtd <= 0 or qtd > k["quantidade"]:
            raise ValueError("Quantidade inválida.")
        valores = [k[c] for c in CAMPOS]
        igual = self.con.execute(
            "SELECT id FROM itens WHERE local=? AND " + " AND ".join(f"{c} IS ?" for c in CAMPOS),
            [LOCAL_ORIGEM] + valores).fetchone()
        agora = _agora()
        if igual:
            self.con.execute("UPDATE itens SET quantidade = quantidade + ?, atualizado_em=? WHERE id=?",
                             (qtd, agora, igual["id"]))
        else:
            self.con.execute(
                f"""INSERT INTO itens(local, quantidade, criado_em, atualizado_em, {', '.join(CAMPOS)})
                    VALUES (?,?,?,?,{','.join('?' * len(CAMPOS))})""",
                [LOCAL_ORIGEM, qtd, agora, agora] + valores)
        self._baixar(k, qtd)
        if commit:
            self.con.commit()

    def usar(self, kit_item_id, quantidade=1):
        """Usei na viagem: some do alforje sem voltar pra botica."""
        k = self.con.execute("SELECT * FROM kit_itens WHERE id=?", (kit_item_id,)).fetchone()
        if k is None:
            raise ValueError("Esse remédio não está no alforje.")
        self._baixar(k, min(float(quantidade), k["quantidade"]))
        self.con.commit()

    def _baixar(self, k, qtd):
        if qtd >= k["quantidade"]:
            self.con.execute("DELETE FROM kit_itens WHERE id=?", (k["id"],))
        else:
            self.con.execute("UPDATE kit_itens SET quantidade = quantidade - ? WHERE id=?", (qtd, k["id"]))

    def desmontar(self, kit_id):
        """Devolve tudo pra botica e apaga o alforje."""
        self._kit(kit_id)
        for (kit_item_id,) in self.con.execute("SELECT id FROM kit_itens WHERE kit_id=?", (kit_id,)).fetchall():
            self.devolver(kit_item_id, commit=False)
        self.con.execute("DELETE FROM kits WHERE id=?", (kit_id,))
        self.con.commit()
