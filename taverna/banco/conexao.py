"""Conexão com o SQLite e criação das tabelas. Não tem regra de negócio aqui."""
import glob
import os
import sqlite3
from datetime import date

from . import esquema


def pasta_dados():
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    pasta = os.path.join(base, "taverna-up")
    os.makedirs(pasta, exist_ok=True)
    return pasta


def caminho_banco():
    # TAVERNA_DB permite usar outro arquivo (testes)
    return os.environ.get("TAVERNA_DB") or os.path.join(pasta_dados(), "taverna.db")


class Banco:
    def __init__(self, caminho=None):
        self.caminho = caminho or caminho_banco()
        self.con = sqlite3.connect(self.caminho)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        atual = esquema.versao_atual(self.con)
        if 0 < atual < esquema.VERSAO_FINAL:
            self.copia_de_seguranca(atual)
        esquema.preparar(self.con)

    def copia_de_seguranca(self, versao, manter=3):
        """Copia o banco antes de atualizar o esquema. Guarda as `manter` mais recentes."""
        if self.caminho == ":memory:":
            return None
        pasta = os.path.dirname(os.path.abspath(self.caminho))
        destino = os.path.join(pasta, f"taverna-backup-v{versao}-{date.today().isoformat()}.db")
        copia = sqlite3.connect(destino)
        with copia:
            self.con.backup(copia)
        copia.close()
        antigas = sorted(glob.glob(os.path.join(pasta, "taverna-backup-*.db")), key=os.path.getmtime)
        for velha in antigas[:-manter]:
            os.remove(velha)
        return destino

    def fechar(self):
        self.con.close()
