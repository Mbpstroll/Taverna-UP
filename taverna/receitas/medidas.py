"""Converte as medidas das APIs (americanas/inglesas) pra medidas daqui.

converter("1 1/2 oz", "drink") -> (45.0, "ml")
converter("1/2 cup", "comida") -> (0.5, "xícara")
converter("Pinch", "comida")   -> (1.0, "pitada")
converter("to taste", ...)     -> (None, "a gosto")
"""
import re

FRACOES = {"½": " 1/2", "¼": " 1/4", "¾": " 3/4", "⅓": " 1/3", "⅔": " 2/3", "⅛": " 1/8"}

NUMERO = r"(\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?)"

# unidade em inglês -> (unidade daqui, fator). fator None = mantém a quantidade
UNIDADES = {
    # volume
    "ml": ("ml", 1), "cl": ("ml", 10), "dl": ("ml", 100), "l": ("L", 1), "liter": ("L", 1), "litre": ("L", 1),
    "shot": ("ml", 45), "jigger": ("ml", 45), "pint": ("ml", 473), "quart": ("ml", 946), "gallon": ("L", 3.8),
    "fl oz": ("ml", 30), "cup": ("xícara", 1), "mug": ("xícara", 1),
    "tbsp": ("colher (sopa)", 1), "tblsp": ("colher (sopa)", 1), "tbs": ("colher (sopa)", 1), "tablespoon": ("colher (sopa)", 1),
    "tsp": ("colher (chá)", 1), "teaspoon": ("colher (chá)", 1), "dessertspoon": ("colher (sobremesa)", 1),
    # peso
    "g": ("g", 1), "gr": ("g", 1), "gram": ("g", 1), "kg": ("kg", 1), "kilogram": ("kg", 1),
    "lb": ("g", 454), "lbs": ("g", 454), "pound": ("g", 454),
    # contagem e afins
    "dash": ("pingo", 1), "drop": ("gota", 1), "splash": ("pingo", 1), "pinch": ("pitada", 1),
    "slice": ("fatia", 1), "wedge": ("gomo", 1), "twist": ("casca", 1), "sprig": ("ramo", 1), "leaf": ("folha", 1),
    "leave": ("folha", 1), "cube": ("cubo", 1), "piece": ("pedaço", 1), "can": ("lata", 1), "tin": ("lata", 1),
    "bottle": ("garrafa", 1), "glass": ("copo", 1), "clove": ("dente", 1), "part": ("parte", 1),
    "handful": ("punhado", 1), "bunch": ("maço", 1), "stick": ("pau", 1), "scoop": ("bola", 1), "packet": ("pacote", 1),
    "large": ("un", 1), "medium": ("un", 1), "small": ("un", 1), "whole": ("un", 1),
}

# medidas sem número
SEM_NUMERO = {
    "to taste": "a gosto", "taste": "a gosto", "garnish": "pra decorar", "to garnish": "pra decorar", "to serve": "pra servir",
    "top up": "completar", "top": "completar", "fill": "completar", "fill with": "completar", "sprinkling": "a gosto",
    "sprinkle": "a gosto", "drizzle": "um fio", "dusting": "a gosto", "dash": "pingo", "splash": "pingo", "pinch": "pitada",
}


def _numero(txt):
    txt = txt.strip().replace(",", ".")
    if " " in txt:
        inteiro, frac = txt.split(None, 1)
        return float(inteiro) + _numero(frac)
    if "/" in txt:
        a, b = txt.split("/")
        return float(a) / float(b) if float(b) else 0.0
    return float(txt)


def _arredondar(valor, unidade):
    if unidade in ("ml", "g"):
        return float(round(valor / 5) * 5) if valor >= 20 else float(round(valor))
    return round(valor, 2)


def _achar_unidade(resto, tipo):
    palavras = resto.replace(".", " ").split()
    candidatos = []
    if len(palavras) >= 2:
        candidatos.append(" ".join(palavras[:2]))
    if palavras:
        candidatos.append(palavras[0])
    for c in candidatos:
        for chave in (c, c[:-1] if c.endswith("s") else c, c[:-2] if c.endswith("es") else c):
            if chave == "oz":
                # oz em drink é volume (ml); em comida é peso (g)
                return ("ml", 30) if tipo == "drink" else ("g", 28)
            if chave in UNIDADES:
                return UNIDADES[chave]
    return None


def converter(medida, tipo="drink"):
    """Retorna (quantidade ou None, unidade em português)."""
    s = (medida or "").strip().lower()
    for f, t in FRACOES.items():
        s = s.replace(f, t)
    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        return None, ""

    # "juice of 1" -> 1 un (só o suco)
    m = re.fullmatch(r"juice of " + NUMERO, s)
    if m:
        return _numero(m.group(1)), "un (só o suco)"

    # número, opcionalmente faixa "2-3"
    m = re.match(NUMERO + r"(?:\s*-\s*" + NUMERO + r")?\s*(.*)", s)
    if not m:
        for chave, pt in SEM_NUMERO.items():
            if s == chave or s.startswith(chave + " "):
                return (1.0 if pt in ("pingo", "pitada") else None), pt
        un = _achar_unidade(s, tipo)
        return (1.0, un[0]) if un else (None, s)

    valor = _numero(m.group(1))
    if m.group(2):
        valor = (valor + _numero(m.group(2))) / 2
    resto = m.group(3).strip()
    if resto.startswith("of "):
        resto = resto[3:]
    if not resto:
        return _arredondar(valor, "un"), "un"

    un = _achar_unidade(resto, tipo)
    if un is None:
        return _arredondar(valor, "un"), resto  # unidade desconhecida fica como veio
    unidade, fator = un
    valor *= fator
    if unidade == "ml" and valor >= 1000:
        unidade, valor = "L", valor / 1000
    if unidade == "g" and valor >= 1000:
        unidade, valor = "kg", valor / 1000
    return _arredondar(valor, unidade), unidade


def ler_quantidade(valor):
    """Quantidade digitada no editor: 2 | '2' | '2,5' | '1/2' | '1 1/2' | '' -> float ou None."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    t = str(valor).strip()
    for f, r in FRACOES.items():
        t = t.replace(f, r)
    t = t.strip()
    if not t:
        return None
    if not re.fullmatch(NUMERO, t.replace(",", ".") if "/" not in t else t):
        raise ValueError(f"Não entendi a quantidade \"{valor}\". Use números como 2, 0,5 ou 1/2.")
    return _numero(t)


# ---------- texto pra mostrar ----------
PLURAIS = {
    "xícara": "xícaras", "colher (sopa)": "colheres (sopa)", "colher (chá)": "colheres (chá)",
    "colher (sobremesa)": "colheres (sobremesa)", "pitada": "pitadas", "pingo": "pingos", "gota": "gotas",
    "fatia": "fatias", "gomo": "gomos", "casca": "cascas", "ramo": "ramos", "folha": "folhas", "cubo": "cubos",
    "pedaço": "pedaços", "lata": "latas", "garrafa": "garrafas", "copo": "copos", "dente": "dentes", "parte": "partes",
    "punhado": "punhados", "maço": "maços", "pau": "paus", "bola": "bolas", "pacote": "pacotes",
}
FRACOES_TEXTO = {0.25: "1/4", 0.33: "1/3", 0.5: "1/2", 0.67: "2/3", 0.75: "3/4"}


def _numero_texto(q, unidade):
    inteiro = int(q)
    resto = round(q - inteiro, 2)
    usa_fracao = unidade not in ("ml", "g", "kg", "L")
    if usa_fracao and resto in FRACOES_TEXTO:
        return (f"{inteiro} " if inteiro else "") + FRACOES_TEXTO[resto]
    if abs(q - round(q)) < 1e-9:
        return str(int(round(q)))
    return f"{q:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def editavel(quantidade, unidade):
    """Quantidade como texto pro campo do editor: None -> '', 0.5 xícara -> '1/2', 2.5 ml -> '2,5'."""
    return "" if quantidade is None else _numero_texto(quantidade, unidade or "")


def texto(quantidade, unidade):
    """(45, 'ml') -> '45 ml'; (2, 'xícara') -> '2 xícaras'; (None, 'a gosto') -> 'a gosto'"""
    unidade = unidade or ""
    if quantidade is None:
        return unidade
    un = PLURAIS.get(unidade, unidade) if quantidade > 1 else unidade
    return f"{_numero_texto(quantidade, unidade)} {un}".strip()
