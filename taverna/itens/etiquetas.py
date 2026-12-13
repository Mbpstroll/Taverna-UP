"""Etiquetas "pra que serve" dos remédios (B-18): escritas pelo Miguel, ficam no item da lista central.

São só um lembrete pessoal do que cada remédio faz; o app não sugere nem recomenda nada sozinho."""
from ..util.texto import sem_acento

MAX_ETIQUETAS = 20
MAX_LETRAS = 40


def separar(texto):
    """'dor de cabeça, febre; Febre' -> ['dor de cabeça', 'febre'] (sem repetir, na ordem digitada)."""
    vistas, saida = set(), []
    for parte in (texto or "").replace(";", ",").replace("\n", ",").split(","):
        etiqueta = " ".join(parte.split())[:MAX_LETRAS]
        chave = sem_acento(etiqueta)
        if chave and chave not in vistas:
            vistas.add(chave)
            saida.append(etiqueta)
    return saida[:MAX_ETIQUETAS]


class Etiquetas:
    """Usada como base da classe Catalogo (precisa de self.con e self._linha)."""

    def etiquetas(self, item_id):
        return [r["etiqueta"] for r in self.con.execute(
            "SELECT etiqueta FROM catalogo_etiquetas WHERE item_id=? ORDER BY rowid", (item_id,))]

    def definir_etiquetas(self, item_id, texto_ou_lista):
        """Troca todas as etiquetas do item. Aceita texto separado por vírgula ou lista."""
        self._linha(item_id)
        lista = separar(", ".join(texto_ou_lista) if isinstance(texto_ou_lista, (list, tuple)) else texto_ou_lista)
        self.con.execute("DELETE FROM catalogo_etiquetas WHERE item_id=?", (item_id,))
        self.con.executemany("INSERT INTO catalogo_etiquetas(item_id, etiqueta, chave) VALUES (?,?,?)",
                             [(item_id, e, sem_acento(e)) for e in lista])
        self.con.commit()
        return lista

    def etiquetas_usadas(self, texto="", limite=8):
        """Etiquetas que você já escreveu (pro autocompletar), as mais usadas primeiro."""
        termo = sem_acento(texto)
        linhas = self.con.execute(
            """SELECT MIN(etiqueta) AS etiqueta, chave, COUNT(*) AS n FROM catalogo_etiquetas
               GROUP BY chave ORDER BY n DESC, chave""").fetchall()
        return [r["etiqueta"] for r in linhas if not termo or termo in r["chave"]][:limite]
