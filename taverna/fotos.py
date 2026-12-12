"""Fotos (receitas e itens): conferir formato e tamanho, guardar na pasta de dados."""
import os
import shutil
import uuid

from .banco import pasta_dados

# Limites de segurança
FOTO_MAX_BYTES = 3 * 1024 * 1024
PREVIA_MAX_BYTES = 600 * 1024


def pasta_fotos(sub=""):
    """Fotos das receitas em fotos/; fotos dos ingredientes em fotos/ingredientes/."""
    pasta = os.path.join(pasta_dados(), "fotos", sub) if sub else os.path.join(pasta_dados(), "fotos")
    os.makedirs(pasta, exist_ok=True)
    return pasta


def tipo_imagem(dados):
    """Confere pelos primeiros bytes (não pela extensão). Retorna 'jpg', 'png' ou None."""
    if dados[:3] == b"\xff\xd8\xff":
        return "jpg"
    if dados[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    return None


def guardar_bytes(dados, sub=""):
    """Salva a imagem com nome aleatório. Retorna o nome do arquivo. ValueError se não for JPG/PNG ou for grande."""
    if len(dados) > FOTO_MAX_BYTES:
        raise ValueError("A foto é grande demais (máximo 3 MB).")
    ext = tipo_imagem(dados)
    if ext is None:
        raise ValueError("A foto precisa ser JPG ou PNG.")
    nome = f"{uuid.uuid4().hex}.{ext}"
    with open(os.path.join(pasta_fotos(sub), nome), "wb") as f:
        f.write(dados)
    return nome


def guardar_arquivo(caminho, sub=""):
    """Copia uma foto escolhida no computador (com as mesmas conferências)."""
    if os.path.getsize(caminho) > FOTO_MAX_BYTES:
        raise ValueError("A foto é grande demais (máximo 3 MB).")
    with open(caminho, "rb") as f:
        return guardar_bytes(f.read(), sub)


def caminho(nome, sub=""):
    """Caminho completo de uma foto salva, ou '' se não existir. Só aceita nomes simples."""
    if not nome or os.path.basename(nome) != nome:
        return ""
    c = os.path.join(pasta_fotos(sub), nome)
    return c if os.path.exists(c) else ""


def apagar(nome, sub=""):
    c = caminho(nome, sub)
    if c:
        os.remove(c)


def limpar_temporarias(pasta):
    shutil.rmtree(pasta, ignore_errors=True)
