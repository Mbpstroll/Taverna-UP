"""Aviso ao ligar o PC: mostra o que está vencido ou vencendo (main.py --avisar)."""
import os
import shutil
import subprocess

from .banco import Banco
from .estoque import Estoque

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONE = os.path.join(APP_DIR, "assets", "icon.png")


def montar_mensagem(estoque):
    """Retorna (título, corpo) ou None se não tem nada pra avisar."""
    vencidos, vencendo = estoque.alertas()
    if not vencidos and not vencendo:
        return None
    partes = []
    if vencidos:
        partes.append(f"{len(vencidos)} vencido" + ("s" if len(vencidos) > 1 else ""))
    if vencendo:
        partes.append(f"{len(vencendo)} vencendo")
    titulo = "Taverna UP: " + " e ".join(partes)
    linhas = [f"• {i['nome']} ({i['localNome']}): {i['prazo']}" for i in (vencidos + vencendo)[:6]]
    resto = len(vencidos) + len(vencendo) - len(linhas)
    if resto > 0:
        linhas.append(f"…e mais {resto} no quadro de avisos")
    return titulo, "\n".join(linhas)


def avisar():
    banco = Banco()
    try:
        msg = montar_mensagem(Estoque(banco))
    finally:
        banco.fechar()
    if msg is None:
        return 0
    titulo, corpo = msg
    if shutil.which("notify-send"):
        cmd = ["notify-send", "--app-name=Taverna UP", "-u", "normal"]
        if os.path.exists(ICONE):
            cmd += ["-i", ICONE]
        subprocess.run(cmd + [titulo, corpo], check=False)
    else:
        print(titulo)
        print(corpo)
    return 0
