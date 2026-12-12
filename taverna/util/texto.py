"""Ajudantes de texto."""
import unicodedata


def sem_acento(texto):
    """'Açúcar ' -> 'acucar'. Usado pra buscar e comparar nomes."""
    nfkd = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower().strip()
