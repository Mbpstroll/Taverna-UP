"""Etapa 3: o que dá pra fazer com o que tem em casa.

Estado de cada ingrediente:
- tem:     tem a quantidade (ou, "a gosto", tem algum), ou o item é "tenho sempre"
- confira: tem o item mas a quantidade não dá pra comparar (unidade não converte, só tem um item ligado,
           ou o que converte não basta mas tem outras entradas que não convertem). Não impede o "dá pra fazer"
- pouco:   tudo que tem converte e é menos do que a receita pede ("tem 200 de 500 ml")
- falta:   não tem nada (nem item ligado)

"Tem em casa" = geladeira e despensa, quantidade maior que zero, não vencido. O estoque é lido uma vez só
e todas as receitas são calculadas juntas (notebook de 8 GB)."""
from ..estoque.abertura import validade_efetiva
from ..estoque.constantes import UNIDADES as UNIDADES_ESTOQUE
from ..estoque.formatar import numero
from ..estoque.validade import status_validade
from ..receitas import medidas
from .constantes import FOLGA, LOCAIS_RECEITA
from .unidades import na_unidade, normalizar


class _Contexto:
    """Foto do que tem em casa, lida uma vez."""

    def __init__(self, con):
        # {item_id: [(quantidade, unidade, id, local, validade que vale)]}, o que vence antes primeiro, sem validade no fim
        self.estoque = {}
        marcas = ",".join("?" * len(LOCAIS_RECEITA))
        for r in con.execute(
                f"""SELECT id, item_id, local, quantidade, unidade, validade, aberto_em, prazo_aberto FROM itens
                    WHERE local IN ({marcas}) AND quantidade > ? ORDER BY id""", (*LOCAIS_RECEITA, FOLGA)):
            validade, _ = validade_efetiva(r["validade"], r["aberto_em"], r["prazo_aberto"])
            if status_validade(validade)[0] == "vencido":
                continue
            self.estoque.setdefault(r["item_id"], []).append(
                (r["quantidade"], r["unidade"], r["id"], r["local"], validade or ""))
        for entradas in self.estoque.values():
            entradas.sort(key=lambda e: (not e[4], e[4]))
        self.ligados = {}
        for r in con.execute("""SELECT p.item_id, p.usa_id, c.nome FROM catalogo_pode_usar p
                                JOIN catalogo c ON c.id = p.usa_id ORDER BY c.chave"""):
            self.ligados.setdefault(r[0], []).append((r[1], r[2]))
        self.sempre = {r[0] for r in con.execute("SELECT id FROM catalogo WHERE sempre_tem = 1")}


class _Reserva:
    """O que ainda está livre de cada item enquanto uma receita é avaliada.
    O que um ingrediente usa não fica disponível pro outro (mesmo item duas vezes, ou via item ligado)."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.livre = {}

    def entradas(self, item_id):
        if item_id not in self.livre:
            self.livre[item_id] = [list(e) for e in self.ctx.estoque.get(item_id, [])]
        return self.livre[item_id]

    def tem_algum(self, item_id):
        return any(e[0] > FOLGA for e in self.entradas(item_id))

    def consumir(self, item_id, quantidade, unidade):
        """Tira `quantidade` (na unidade da receita) das entradas que convertem, a que vence antes primeiro.
        Retorna quanto deu pra tirar."""
        resto = quantidade
        for e in self.entradas(item_id):
            if resto <= FOLGA:
                break
            disponivel = na_unidade(e[0], e[1], unidade)
            if disponivel is None or disponivel <= FOLGA:
                continue
            usado = min(disponivel, resto)
            e[0] -= na_unidade(usado, unidade, e[1])
            resto -= usado
        return quantidade - resto


def _avaliar_ingrediente(ing, reserva):
    item_id, qtd, un = ing["itemId"], ing["qtd"], ing["un"]
    ctx = reserva.ctx
    # usaId: de qual item do estoque sai (ele mesmo ou o ligado); saiu: quanto, na unidade da receita
    r = {"estado": "tem", "texto": "", "faltaQtd": None, "faltaUn": "", "usaId": None, "saiu": 0}
    if item_id in ctx.sempre:
        r["texto"] = "tenho sempre"
        return r
    if item_id in ctx.estoque:
        r["usaId"] = item_id
    if reserva.tem_algum(item_id):
        if qtd is None:
            return r
        entradas = [e for e in reserva.entradas(item_id) if e[0] > FOLGA]
        convertem = [na_unidade(e[0], e[1], un) for e in entradas]
        disponivel = sum(v for v in convertem if v is not None)
        outras = any(v is None for v in convertem)
        if disponivel >= qtd - FOLGA:
            return dict(r, saiu=reserva.consumir(item_id, qtd, un))
        r["saiu"] = reserva.consumir(item_id, disponivel, un)
        if outras:
            return dict(r, estado="confira", texto="confira a quantidade")
        return dict(r, estado="pouco", texto=f"tem {numero(disponivel)} de {medidas.texto(qtd, un)}",
                    faltaQtd=qtd - disponivel, faltaUn=un)
    for usa_id, nome in ctx.ligados.get(item_id, []):
        if reserva.tem_algum(usa_id):
            saiu = reserva.consumir(usa_id, qtd, un) if qtd is not None else 0
            return dict(r, estado="confira", texto=f"usa {nome}", usaId=usa_id, saiu=saiu)
    return dict(r, estado="falta", texto="falta", faltaQtd=qtd, faltaUn=un if qtd is not None else "")


def avaliar(ingredientes, ctx):
    """ingredientes: [{itemId, nome, quantidade, unidade}] na ordem da receita.
    Retorna ({estado: 'da'|'falta'|'vazia', faltam, ingredientes: [... com estado e texto]}, reserva).
    A reserva diz o que sobra de cada entrada (o "Fiz essa receita" tira a diferença)."""
    preparados = []
    for i in ingredientes:
        qtd, un = normalizar(i["quantidade"], i["unidade"])
        preparados.append(dict(i, qtd=qtd, un=un))
    reserva = _Reserva(ctx)
    resultado = [None] * len(preparados)

    # Ordem da conta (a da tela não muda): primeiro quem tem o próprio item, com quantidade antes do "a gosto";
    # depois quem depende de item ligado. Assim o resultado não depende da ordem dos ingredientes.
    def chave(par):
        n, ing = par
        proprio = ing["itemId"] in ctx.sempre or reserva.tem_algum(ing["itemId"])
        return (0 if proprio else 1, 1 if ing["qtd"] is None else 0, n)

    for n, ing in sorted(enumerate(preparados), key=chave):
        resultado[n] = dict(ing, **_avaliar_ingrediente(ing, reserva))
    faltam = sum(1 for r in resultado if r["estado"] in ("pouco", "falta"))
    estado = "vazia" if not resultado else ("da" if faltam == 0 else "falta")
    return {"estado": estado, "faltam": faltam, "ingredientes": resultado}, reserva


class Disponibilidade:
    def __init__(self, banco):
        self.con = banco.con

    def _ingredientes(self, filtro, args):
        por_receita = {}
        for r in self.con.execute(
                f"""SELECT ri.receita_id, ri.item_id, c.nome, ri.quantidade, ri.unidade
                    FROM receita_ingredientes ri JOIN catalogo c ON c.id = ri.item_id
                    JOIN receitas r ON r.id = ri.receita_id WHERE {filtro} ORDER BY ri.receita_id, ri.ordem""", args):
            por_receita.setdefault(r[0], []).append(
                {"itemId": r[1], "nome": r[2], "quantidade": r[3], "unidade": r[4]})
        return por_receita

    def estados(self, tipo):
        """{receita_id: {'estado', 'faltam'}} de todas as receitas do tipo, numa leitura só."""
        ctx = _Contexto(self.con)
        ids = [r[0] for r in self.con.execute("SELECT id FROM receitas WHERE tipo=?", (tipo,))]
        ingredientes = self._ingredientes("r.tipo = ?", (tipo,))
        saida = {}
        for receita_id in ids:
            a, _ = avaliar(ingredientes.get(receita_id, []), ctx)
            saida[receita_id] = {"estado": a["estado"], "faltam": a["faltam"]}
        return saida

    def avaliar_receita(self, receita_id):
        """(resultado, reserva) de uma receita com o estoque de agora."""
        return avaliar(self._ingredientes("r.id = ?", (receita_id,)).get(receita_id, []), _Contexto(self.con))

    def detalhe(self, receita_id):
        """Estado da receita e de cada ingrediente, na ordem da receita."""
        a, _ = self.avaliar_receita(receita_id)
        a["ingredientes"] = [{"itemId": i["itemId"], "nome": i["nome"], "estado": i["estado"], "texto": i["texto"],
                              "faltaQtd": i["faltaQtd"], "faltaUn": i["faltaUn"]} for i in a["ingredientes"]]
        return a

    def que_faltam(self, receita_id):
        """[(item_id, quantidade ou None, unidade ou None)] pra lista de compras: o item da receita (não o ligado)
        de cada ingrediente em "falta" ou "pouco". Quantidade só quando a unidade é do estoque (xícara não é)."""
        juntos = {}
        for i in self.detalhe(receita_id)["ingredientes"]:
            if i["estado"] not in ("pouco", "falta"):
                continue
            qtd, un = i["faltaQtd"], i["faltaUn"]
            if qtd is None or un not in UNIDADES_ESTOQUE:
                qtd, un = None, None
            if i["itemId"] in juntos:  # o mesmo item duas vezes: soma se der, senão vai sem quantidade
                antes = juntos[i["itemId"]]
                qtd, un = ((antes[0] + qtd, un) if antes[0] is not None and qtd is not None and antes[1] == un
                           else (None, None))
            juntos[i["itemId"]] = (qtd, un)
        return [(item_id, q, u) for item_id, (q, u) in juntos.items()]
