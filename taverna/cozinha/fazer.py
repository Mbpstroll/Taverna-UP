"""Etapa 3: "Fiz essa receita". Monta o plano (o que sai de cada entrada do estoque) e aplica depois do Confirmar.

O plano usa a mesma conta do "dá pra fazer": tira primeiro o que vence antes, só da geladeira e da despensa.
"A gosto" e unidade que não converte vêm com 0, pra você digitar. "Tenho sempre" não tira nada."""
import math
from datetime import datetime

from ..estoque.abertura import validade_efetiva
from ..estoque.constantes import LOCAIS
from ..estoque.formatar import numero, quantidade
from ..estoque.validade import prazo_de, status_validade
from ..receitas import medidas
from .constantes import FOLGA, LOCAIS_RECEITA
from .unidades import na_unidade

SOBRA_MINIMA = 0.001  # o campo mostra 3 casas: diferença menor que isso é arredondamento


class Fazer:
    def __init__(self, banco, disponibilidade):
        self.con = banco.con
        self.disponibilidade = disponibilidade

    def plano(self, receita_id):
        """{blocos: [{itemId, nome, pede, aviso, saidas: [{id, local, prazo, status, tem, sai, unidade}]}],
        ficam: [{nome, texto}]}. Um bloco por item do estoque (o mesmo item duas vezes, ou via ligado, vai junto)."""
        resultado, reserva = self.disponibilidade.avaliar_receita(receita_id)
        grupos, ficam = {}, []
        for i in resultado["ingredientes"]:
            if i["usaId"] is None:
                ficam.append({"nome": i["nome"], "texto": i["texto"] if i["estado"] == "tem" else "não tem em casa"})
            else:
                grupos.setdefault(i["usaId"], []).append(i)
        return {"blocos": [self._bloco(item_id, ings, reserva) for item_id, ings in grupos.items()], "ficam": ficam}

    def _bloco(self, item_id, ingredientes, reserva):
        nome = self.con.execute("SELECT nome FROM catalogo WHERE id=?", (item_id,)).fetchone()[0]
        pede = []
        for i in ingredientes:
            texto = medidas.texto(i["quantidade"], i["unidade"]) or "a gosto"
            pede.append(texto if i["itemId"] == item_id else f"{texto} de {i['nome']}")
        saidas = []
        for antes, depois in zip(reserva.ctx.estoque[item_id], reserva.entradas(item_id)):
            tem, un, entrada_id, local, validade = antes
            # o campo fica na unidade da receita quando converte ("60 ml" em vez de "0,06 L");
            # quando não converte, kg vira g e L vira ml, que é mais fácil de digitar
            un_campo = next((i["un"] for i in ingredientes
                             if i["qtd"] is not None and na_unidade(1, i["un"], un) is not None),
                            {"kg": "g", "L": "ml"}.get(un, un))
            saidas.append({"id": entrada_id, "local": LOCAIS[local],
                           "prazo": prazo_de(validade) if validade else "", "status": status_validade(validade or None)[0],
                           "tem": quantidade(tem, un), "sai": numero(na_unidade(tem - depois[0], un, un_campo)),
                           "unidade": un_campo})
        aviso = ""
        if all(i["saiu"] <= FOLGA for i in ingredientes):
            aviso = ("digite só se quiser tirar" if all(i["qtd"] is None for i in ingredientes)
                     else "não dá pra converter: digite quanto usou")
        elif any(i["qtd"] is None or i["saiu"] < i["qtd"] - FOLGA for i in ingredientes):
            aviso = "confira a quantidade" if reserva.tem_algum(item_id) else "tem menos do que a receita pede"
        return {"itemId": item_id, "nome": nome, "pede": " + ".join(pede), "aviso": aviso, "saidas": saidas}

    def aplicar(self, saidas):
        """saidas: [{id, itemId, quantidade (texto do campo), unidade}]. Confere tudo com o estoque de agora
        e só então grava: tudo ou nada. Retorna quantos itens diferentes saíram."""
        novas, itens = [], set()
        for s in saidas:
            usado = self._ler(s["quantidade"])
            if usado <= FOLGA:
                continue
            r = self.con.execute("SELECT i.*, c.nome FROM itens i JOIN catalogo c ON c.id = i.item_id WHERE i.id=?",
                                 (s["id"],)).fetchone()
            sai = na_unidade(usado, s["unidade"], r["unidade"]) if r else None
            if (sai is None or r["item_id"] != s["itemId"] or r["local"] not in LOCAIS_RECEITA
                    or status_validade(validade_efetiva(r["validade"], r["aberto_em"], r["prazo_aberto"])[0])[0] == "vencido"):
                raise ValueError("O estoque mudou. Volte e abra de novo pra conferir. Nada foi tirado.")
            sobra = na_unidade(r["quantidade"] - sai, r["unidade"], s["unidade"])
            if sobra <= -SOBRA_MINIMA:
                raise ValueError(f"{r['nome']}: só tem {quantidade(r['quantidade'], r['unidade'])}. Nada foi tirado.")
            nova = 0.0 if sobra < SOBRA_MINIMA else round(r["quantidade"] - sai, 6)
            novas.append((nova, datetime.now().isoformat(timespec="seconds"), r["id"]))
            itens.add(r["item_id"])
        if not novas:
            raise ValueError("Digite a quantidade de pelo menos um item.")
        with self.con:  # grava tudo ou nada
            self.con.executemany("UPDATE itens SET quantidade=?, atualizado_em=? WHERE id=?", novas)
        return len(itens)

    @staticmethod
    def _ler(texto):
        try:
            valor = medidas.ler_quantidade(texto) or 0
        except ValueError:
            valor = -1
        if valor < 0 or not math.isfinite(valor):
            raise ValueError(f"Quantidade inválida: {texto}. Nada foi tirado.")
        return valor
