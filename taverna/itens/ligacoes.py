"""Etapa 3, no livro de registros:
- "Pode usar no lugar": "Suco de limão" pode usar "Limão" (num sentido só; Limão não usa Suco de limão)
- "Tenho sempre, não precisa cadastrar": água, gelo, sal contam sempre como "tem" nas receitas

Usada como base da classe Catalogo (precisa de self.con e self.achar)."""


class Ligacoes:
    def pode_usar(self, item_id):
        """[{id, nome}] dos itens que este pode usar no lugar."""
        return [{"id": r[0], "nome": r[1]} for r in self.con.execute(
            """SELECT c.id, c.nome FROM catalogo_pode_usar p JOIN catalogo c ON c.id = p.usa_id
               WHERE p.item_id=? ORDER BY c.chave""", (item_id,))]

    def ligar(self, item_id, nome):
        """Liga pelo nome de um item que já existe no livro. Retorna o id ligado."""
        if not self.con.execute("SELECT 1 FROM catalogo WHERE id=?", (item_id,)).fetchone():
            raise ValueError("Item não encontrado.")
        usa_id = self.achar(nome or "")
        if not usa_id:
            raise ValueError(f"\"{(nome or '').strip()}\" não está no livro de registros.")
        if usa_id == item_id:
            raise ValueError("Um item não pode usar ele mesmo.")
        self.con.execute("INSERT OR IGNORE INTO catalogo_pode_usar(item_id, usa_id) VALUES (?,?)", (item_id, usa_id))
        self.con.commit()
        return usa_id

    def desligar(self, item_id, usa_id):
        self.con.execute("DELETE FROM catalogo_pode_usar WHERE item_id=? AND usa_id=?", (item_id, usa_id))
        self.con.commit()

    def definir_sempre_tem(self, item_id, ligado):
        self.con.execute("UPDATE catalogo SET sempre_tem=? WHERE id=?", (1 if ligado else 0, item_id))
        self.con.commit()

    def _juntar_ligacoes(self, fica_id, sai_id):
        """Juntar: as ligações de quem sai passam pra quem fica. A que viraria "ligado a si mesmo"
        é recusada pelo CHECK (OR IGNORE pula) e some junto com quem sai (ON DELETE CASCADE). Sem commit."""
        self.con.execute("UPDATE OR IGNORE catalogo_pode_usar SET item_id=? WHERE item_id=?", (fica_id, sai_id))
        self.con.execute("UPDATE OR IGNORE catalogo_pode_usar SET usa_id=? WHERE usa_id=?", (fica_id, sai_id))
        self.con.execute("DELETE FROM catalogo_pode_usar WHERE item_id = usa_id")
        self.con.execute("""UPDATE catalogo SET sempre_tem = MAX(sempre_tem, (SELECT sempre_tem FROM catalogo WHERE id=?))
                            WHERE id=?""", (sai_id, fica_id))
