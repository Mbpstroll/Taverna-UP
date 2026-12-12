"""Acesso à internet com as travas de segurança: só HTTPS, só os sites das APIs,
tempo limite e tamanho máximo."""
import json
import ssl
import urllib.error
import urllib.request
from urllib.parse import urlparse

HOSTS_PERMITIDOS = {"www.thecocktaildb.com", "thecocktaildb.com", "www.themealdb.com", "themealdb.com"}
TEMPO_LIMITE = 12
JSON_MAX_BYTES = 2 * 1024 * 1024


class ErroRede(Exception):
    """Erro com mensagem pronta pra mostrar."""


def _conferir_url(url):
    p = urlparse(url or "")
    if p.scheme != "https" or p.hostname not in HOSTS_PERMITIDOS:
        raise ErroRede("Endereço não permitido.")


def baixar(url, limite):
    """Baixa até `limite` bytes. Recusa se passar disso ou se for redirecionado pra outro site."""
    _conferir_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": "TavernaUP/0.2"})
    try:
        with urllib.request.urlopen(req, timeout=TEMPO_LIMITE, context=ssl.create_default_context()) as resp:
            _conferir_url(resp.geturl())
            dados = resp.read(limite + 1)
    except urllib.error.HTTPError as e:
        raise ErroRede(f"O site respondeu com erro ({e.code}).") from e
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ErroRede("Sem conexão com a internet, ou o site não respondeu.") from e
    if len(dados) > limite:
        raise ErroRede("A resposta veio grande demais.")
    return dados


def baixar_json(url):
    try:
        return json.loads(baixar(url, JSON_MAX_BYTES).decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        raise ErroRede("O site mandou uma resposta que não deu pra ler.") from e
