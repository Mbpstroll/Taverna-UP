"""Grava e lê o catálogo de remédios (um SQLite pequeno que vai junto com o app).

Separado do banco do Miguel: é só leitura e é trocado inteiro quando atualizar.
"""
import datetime
import os
import sqlite3

from ..itens.nomes import chave

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAMINHO_PADRAO = os.path.join(RAIZ, "assets", "remedios", "catalogo.db")
FONTE = "CMED / ANVISA (lista de preços de medicamentos)"


def gravar(remedios, caminho=CAMINHO_PADRAO, planilha=""):
    """Escreve num arquivo novo e só troca o antigo no fim (se algo der errado, o antigo fica)."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    temporario = caminho + ".novo"
    if os.path.exists(temporario):
        os.remove(temporario)
    con = sqlite3.connect(temporario)
    try:
        con.executescript("""
            CREATE TABLE remedios (
                id INTEGER PRIMARY KEY,
                nome TEXT NOT NULL,
                chave TEXT NOT NULL,
                principio_ativo TEXT NOT NULL,
                chave_principio TEXT NOT NULL,
                apresentacao TEXT NOT NULL,
                tipo TEXT NOT NULL
            );
            CREATE INDEX remedios_chave ON remedios(chave);
            CREATE INDEX remedios_principio ON remedios(chave_principio);
            CREATE TABLE info (campo TEXT PRIMARY KEY, valor TEXT);
        """)
        con.executemany(
            "INSERT INTO remedios (nome, chave, principio_ativo, chave_principio, apresentacao, tipo)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            [(r["nome"], chave(r["nome"]), r["principio_ativo"], chave(r["principio_ativo"]),
              r["apresentacao"], r["tipo"]) for r in remedios])
        con.executemany("INSERT INTO info VALUES (?, ?)", [
            ("fonte", FONTE),
            ("planilha", os.path.basename(planilha)),
            ("gerado_em", datetime.date.today().isoformat()),
            ("total", str(len(remedios))),
        ])
        con.commit()
        con.execute("VACUUM")
    finally:
        con.close()
    os.replace(temporario, caminho)
    return caminho


def info(caminho=CAMINHO_PADRAO):
    con = sqlite3.connect(f"file:{caminho}?mode=ro", uri=True)
    try:
        return dict(con.execute("SELECT campo, valor FROM info"))
    finally:
        con.close()
