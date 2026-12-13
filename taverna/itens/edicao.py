"""Edição da lista central: renomear, juntar, apagar, fotos, padrões e outros nomes.
Tudo aqui muda o item em todos os lugares do app (estoque e receitas apontam pro item)."""
from datetime import datetime

from .. import fotos
from .nomes import chave, limpar

PASTA_FOTOS = "ingredientes"
TIPOS_MEDIDA = ("peso", "volume", "unidade")


def _agora():
    return datetime.now().isoformat(timespec="seconds")


class Edicao:
    """Usada como base da classe Catalogo (precisa de self.con e self.achar)."""

    def _linha(self, item_id):
        r = self.con.execute("SELECT * FROM catalogo WHERE id=?", (item_id,)).fetchone()
        if r is None:
            raise ValueError("Item não encontrado.")
        return r

    def renomear(self, item_id, novo):
        """Retorna {'ok': True} ou {'ok': False, 'conflito': id, 'conflitoNome': nome} se o nome já é de outro item."""
        antigo = self._linha(item_id)
        novo = limpar(novo)
        if not novo:
            raise ValueError("O item precisa de um nome.")
        dono = self.achar(novo)
        if dono and dono != item_id:
            return {"ok": False, "conflito": dono, "conflitoNome": self._linha(dono)["nome"]}
        nova_chave = chave(novo)
        self.con.execute("DELETE FROM catalogo_nomes WHERE chave=?", (nova_chave,))
        self.con.execute("UPDATE catalogo SET nome=?, chave=?, atualizado_em=? WHERE id=?",
                         (novo, nova_chave, _agora(), item_id))
        if antigo["chave"] != nova_chave:
            self.adicionar_nome(item_id, antigo["nome"], "antigo")  # importação e autocompletar continuam achando
        self.con.commit()
        return {"ok": True}

    def juntar(self, fica_id, sai_id, nome_de_id, foto_de_id):
        """Junta dois itens: tudo que usava `sai` passa a usar `fica`. O nome e a foto vêm de quem você escolher."""
        if fica_id == sai_id:
            raise ValueError("Escolha dois itens diferentes.")
        fica, sai = self._linha(fica_id), self._linha(sai_id)
        self.con.execute("UPDATE itens SET item_id=? WHERE item_id=?", (fica_id, sai_id))
        self.con.execute("UPDATE receita_ingredientes SET item_id=? WHERE item_id=?", (fica_id, sai_id))
        self.con.execute("UPDATE catalogo_nomes SET item_id=? WHERE item_id=?", (fica_id, sai_id))
        self.con.execute("UPDATE kit_itens SET item_id=? WHERE item_id=?", (fica_id, sai_id))
        self._juntar_ligacoes(fica_id, sai_id)  # Etapa 3: "pode usar" e "tenho sempre"
        # B-02: lista de compras (se os dois estavam, fica um) e mínimo (vale o de quem fica; se não tiver, o do outro)
        from ..compras.listas import juntar_itens  # import aqui pra evitar ciclo
        juntar_itens(self.con, fica_id, sai_id)
        if fica["minimo"] is None and sai["minimo"] is not None:
            self.con.execute("UPDATE catalogo SET minimo=?, minimo_unidade=? WHERE id=?",
                             (sai["minimo"], sai["minimo_unidade"], fica_id))
        self.con.execute("""INSERT OR IGNORE INTO catalogo_etiquetas(item_id, etiqueta, chave)
                            SELECT ?, etiqueta, chave FROM catalogo_etiquetas WHERE item_id=?""", (fica_id, sai_id))
        # cartela: fica a de quem deu a foto da caixa; se ela não tiver, a do outro
        dono, outro = (sai, fica) if foto_de_id == sai_id else (fica, sai)
        cartela = dono["foto_cartela"] or outro["foto_cartela"]
        cartela_descartada = outro["foto_cartela"] if cartela != outro["foto_cartela"] else dono["foto_cartela"]

        foto, origem = (sai["foto"], sai["foto_origem"]) if foto_de_id == sai_id else (fica["foto"], fica["foto_origem"])
        descartada = fica["foto"] if foto_de_id == sai_id else sai["foto"]
        nome_final = sai["nome"] if nome_de_id == sai_id else fica["nome"]
        nome_perdido = fica["nome"] if nome_de_id == sai_id else sai["nome"]

        self.con.execute("DELETE FROM catalogo WHERE id=?", (sai_id,))
        self.con.execute(
            """UPDATE catalogo SET nome=?, chave=?, foto=?, foto_origem=?, foto_cartela=?,
                 categoria=COALESCE(categoria,?), local=COALESCE(local,?), unidade=COALESCE(unidade,?),
                 tipo_medida=COALESCE(tipo_medida,?), principio_ativo=COALESCE(principio_ativo,?),
                 prazo_aberto=COALESCE(prazo_aberto,?), usos=usos+?, atualizado_em=? WHERE id=?""",
            (nome_final, chave(nome_final), foto, origem, cartela, sai["categoria"], sai["local"], sai["unidade"],
             sai["tipo_medida"], sai["principio_ativo"], sai["prazo_aberto"], sai["usos"], _agora(), fica_id),
        )
        self.con.execute("DELETE FROM catalogo_nomes WHERE chave=?", (chave(nome_final),))
        self.adicionar_nome(fica_id, nome_perdido, "antigo")
        self.con.commit()
        if descartada and descartada != foto:
            fotos.apagar(descartada, PASTA_FOTOS)
        if cartela_descartada and cartela_descartada != cartela:
            fotos.apagar(cartela_descartada, PASTA_FOTOS)

    def apagar(self, item_id):
        """Só apaga item sem uso."""
        r = self._linha(item_id)
        usos = self.con.execute(
            """SELECT (SELECT COUNT(*) FROM itens WHERE item_id=?) + (SELECT COUNT(*) FROM receita_ingredientes WHERE item_id=?)
                      + (SELECT COUNT(*) FROM kit_itens WHERE item_id=?)""",
            (item_id, item_id, item_id)).fetchone()[0]
        if usos:
            raise ValueError("Esse item está sendo usado. Tire ele do estoque e das receitas antes de apagar.")
        from ..compras.listas import em_lista_aberta  # lista aberta conta como uso; o histórico não
        if em_lista_aberta(self.con, item_id):
            raise ValueError("Esse item está numa lista de compras aberta. Tire ele da lista antes de apagar.")
        self.con.execute("DELETE FROM catalogo WHERE id=?", (item_id,))
        self.con.commit()
        for arquivo in (r["foto"], r["foto_cartela"]):
            if arquivo:
                fotos.apagar(arquivo, PASTA_FOTOS)

    # ---------- fotos ----------
    def definir_foto(self, item_id, arquivo, origem="manual"):
        """Troca a foto (arquivo já guardado em fotos/ingredientes). '' tira a foto."""
        r = self._linha(item_id)
        self.con.execute("UPDATE catalogo SET foto=?, foto_origem=?, atualizado_em=? WHERE id=?",
                         (arquivo or None, origem if arquivo else None, _agora(), item_id))
        self.con.commit()
        if r["foto"] and r["foto"] != arquivo:
            fotos.apagar(r["foto"], PASTA_FOTOS)

    def guardar_foto_arquivo(self, item_id, caminho):
        """Foto escolhida no computador: conferida (JPG/PNG, tamanho) e marcada como sua."""
        self._linha(item_id)
        self.definir_foto(item_id, fotos.guardar_arquivo(caminho, PASTA_FOTOS), "manual")

    def foto_da_api(self, item_id, dados):
        """Foto baixada na importação: só entra se o item ainda não tiver foto. Sem commit."""
        r = self._linha(item_id)
        if r["foto"]:
            return False
        arquivo = fotos.guardar_bytes(dados, PASTA_FOTOS)
        self.con.execute("UPDATE catalogo SET foto=?, foto_origem='api' WHERE id=?", (arquivo, item_id))
        return True

    def definir_cartela(self, item_id, arquivo):
        """Segunda foto dos remédios (a primeira é a da caixa). '' tira."""
        r = self._linha(item_id)
        self.con.execute("UPDATE catalogo SET foto_cartela=?, atualizado_em=? WHERE id=?",
                         (arquivo or None, _agora(), item_id))
        self.con.commit()
        if r["foto_cartela"] and r["foto_cartela"] != arquivo:
            fotos.apagar(r["foto_cartela"], PASTA_FOTOS)

    def guardar_cartela_arquivo(self, item_id, caminho):
        self._linha(item_id)
        self.definir_cartela(item_id, fotos.guardar_arquivo(caminho, PASTA_FOTOS))

    def sem_foto(self, item_id):
        return not self._linha(item_id)["foto"]

    # ---------- padrões e outros nomes ----------
    def salvar_padroes(self, item_id, categoria, local, unidade, tipo_medida):
        self._linha(item_id)
        if tipo_medida and tipo_medida not in TIPOS_MEDIDA:
            raise ValueError("Tipo de medida inválido.")
        self.con.execute(
            "UPDATE catalogo SET categoria=?, local=?, unidade=?, tipo_medida=?, atualizado_em=? WHERE id=?",
            (categoria or None, local or None, unidade or None, tipo_medida or None, _agora(), item_id))
        self.con.commit()

    def remover_nome(self, item_id, chave_nome):
        self.con.execute("DELETE FROM catalogo_nomes WHERE item_id=? AND chave=?", (item_id, chave_nome))
        self.con.commit()
