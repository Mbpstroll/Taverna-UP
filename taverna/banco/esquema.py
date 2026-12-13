"""Tabelas do banco e migrações. Cada versão nova do esquema entra em MIGRACOES."""
from ..util.texto import sem_acento
from .dados_iniciais import SUGESTOES_INICIAIS

TABELAS = """
CREATE TABLE IF NOT EXISTS meta (chave TEXT PRIMARY KEY, valor TEXT);
CREATE TABLE IF NOT EXISTS itens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    categoria TEXT NOT NULL DEFAULT 'Outros',
    quantidade REAL NOT NULL DEFAULT 1,
    unidade TEXT NOT NULL DEFAULT 'un',
    local TEXT NOT NULL CHECK (local IN ('geladeira','despensa','botica')),
    validade TEXT,
    criado_em TEXT NOT NULL,
    atualizado_em TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_itens_local ON itens(local);
CREATE INDEX IF NOT EXISTS idx_itens_validade ON itens(validade);
CREATE TABLE IF NOT EXISTS nomes_conhecidos (
    chave TEXT PRIMARY KEY,
    nome TEXT NOT NULL,
    categoria TEXT,
    local TEXT,
    unidade TEXT,
    usos INTEGER NOT NULL DEFAULT 0
);
"""


def _v1_sugestoes_iniciais(con):
    for nome, cat, local, un in SUGESTOES_INICIAIS:
        con.execute(
            "INSERT OR IGNORE INTO nomes_conhecidos(chave,nome,categoria,local,unidade,usos) VALUES (?,?,?,?,?,0)",
            (sem_acento(nome), nome, cat, local, un),
        )


def _v2_receitas(con):
    con.executescript("""
    CREATE TABLE IF NOT EXISTS receitas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT NOT NULL CHECK (tipo IN ('drink','comida')),
        nome TEXT NOT NULL,
        categoria TEXT NOT NULL,
        foto TEXT,
        preparo TEXT NOT NULL DEFAULT '',
        favorita INTEGER NOT NULL DEFAULT 0,
        fonte TEXT NOT NULL DEFAULT 'manual',
        id_externo TEXT,
        criado_em TEXT NOT NULL,
        atualizado_em TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_receitas_tipo ON receitas(tipo);
    CREATE TABLE IF NOT EXISTS receita_ingredientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        receita_id INTEGER NOT NULL REFERENCES receitas(id) ON DELETE CASCADE,
        ordem INTEGER NOT NULL,
        nome TEXT NOT NULL,
        quantidade REAL,
        unidade TEXT NOT NULL DEFAULT ''
    );
    CREATE INDEX IF NOT EXISTS idx_ingredientes_receita ON receita_ingredientes(receita_id);
    """)


def _v3_fotos_ingredientes(con):
    con.executescript("""
    CREATE TABLE IF NOT EXISTS ingrediente_fotos (
        chave TEXT PRIMARY KEY,      -- nome em português sem acento ("limao")
        nome_original TEXT NOT NULL, -- nome em inglês usado na API ("Lime")
        arquivo TEXT NOT NULL
    );
    """)
    colunas = [c[1] for c in con.execute("PRAGMA table_info(receita_ingredientes)")]
    if "nome_original" not in colunas:
        con.execute("ALTER TABLE receita_ingredientes ADD COLUMN nome_original TEXT")


def _v4_lista_central(con):
    """Lista central de itens. Estoque e receitas passam a apontar pro item (item_id)."""
    from datetime import datetime

    from ..itens.nomes import chave, limpar, tipo_medida, variacoes

    agora = datetime.now().isoformat(timespec="seconds")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS catalogo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        chave TEXT NOT NULL UNIQUE,
        foto TEXT,
        foto_origem TEXT,            -- 'api' ou 'manual' (foto sua nunca é trocada pela da API)
        categoria TEXT,
        local TEXT,
        unidade TEXT,
        tipo_medida TEXT,            -- peso | volume | unidade (pra Etapa 3)
        usos INTEGER NOT NULL DEFAULT 0,
        criado_em TEXT NOT NULL,
        atualizado_em TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS catalogo_nomes (
        chave TEXT PRIMARY KEY,
        item_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE CASCADE,
        nome TEXT NOT NULL,
        origem TEXT NOT NULL         -- 'api' (nome em inglês) ou 'antigo' (antes de renomear)
    );
    """)

    def achar(nome):
        for c in variacoes(nome):
            r = con.execute("SELECT id FROM catalogo WHERE chave=?", (c,)).fetchone() or \
                con.execute("SELECT item_id FROM catalogo_nomes WHERE chave=?", (c,)).fetchone()
            if r:
                return r[0]
        return 0

    def resolver(nome, original=None, categoria=None, local=None, unidade=None, usos=0):
        nome = limpar(nome) or "Sem nome"
        item_id = (achar(original) if original else 0) or achar(nome)
        if not item_id:
            item_id = con.execute(
                """INSERT INTO catalogo(nome,chave,categoria,local,unidade,tipo_medida,usos,criado_em,atualizado_em)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (nome, chave(nome), categoria, local, unidade, tipo_medida(unidade), usos, agora, agora)).lastrowid
        if original and chave(original) and not con.execute(
                "SELECT 1 FROM catalogo WHERE chave=?", (chave(original),)).fetchone():
            con.execute("INSERT OR IGNORE INTO catalogo_nomes VALUES (?,?,?,'api')", (chave(original), item_id, limpar(original)))
        return item_id

    for r in con.execute("SELECT * FROM nomes_conhecidos ORDER BY usos DESC").fetchall():
        resolver(r["nome"], None, r["categoria"], r["local"], r["unidade"], r["usos"])
    mapa_itens = {r["id"]: resolver(r["nome"], None, r["categoria"], r["local"], r["unidade"])
                  for r in con.execute("SELECT * FROM itens").fetchall()}
    mapa_ing = {r["id"]: resolver(r["nome"], r["nome_original"], unidade=r["unidade"] or None)
                for r in con.execute("SELECT * FROM receita_ingredientes").fetchall()}
    for r in con.execute("SELECT * FROM ingrediente_fotos").fetchall():
        item_id = resolver(r["chave"], r["nome_original"])
        con.execute("UPDATE catalogo SET foto=COALESCE(foto,?), foto_origem=COALESCE(foto_origem,'api') WHERE id=?",
                    (r["arquivo"], item_id))

    # recria as tabelas sem o nome solto (o nome agora vem do item)
    con.executescript("""
    CREATE TABLE itens_novo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE RESTRICT,
        categoria TEXT NOT NULL DEFAULT 'Outros',
        quantidade REAL NOT NULL DEFAULT 1,
        unidade TEXT NOT NULL DEFAULT 'un',
        local TEXT NOT NULL CHECK (local IN ('geladeira','despensa','botica')),
        validade TEXT,
        criado_em TEXT NOT NULL,
        atualizado_em TEXT NOT NULL
    );
    CREATE TABLE receita_ingredientes_novo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        receita_id INTEGER NOT NULL REFERENCES receitas(id) ON DELETE CASCADE,
        ordem INTEGER NOT NULL,
        item_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE RESTRICT,
        quantidade REAL,
        unidade TEXT NOT NULL DEFAULT ''
    );
    """)
    for r in con.execute("SELECT * FROM itens").fetchall():
        con.execute("""INSERT INTO itens_novo(id,item_id,categoria,quantidade,unidade,local,validade,criado_em,atualizado_em)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (r["id"], mapa_itens[r["id"]], r["categoria"], r["quantidade"], r["unidade"], r["local"],
                     r["validade"], r["criado_em"], r["atualizado_em"]))
    for r in con.execute("SELECT * FROM receita_ingredientes").fetchall():
        con.execute("""INSERT INTO receita_ingredientes_novo(id,receita_id,ordem,item_id,quantidade,unidade)
                       VALUES (?,?,?,?,?,?)""",
                    (r["id"], r["receita_id"], r["ordem"], mapa_ing[r["id"]], r["quantidade"], r["unidade"]))
    con.executescript("""
    DROP TABLE itens;
    ALTER TABLE itens_novo RENAME TO itens;
    CREATE INDEX idx_itens_local ON itens(local);
    CREATE INDEX idx_itens_validade ON itens(validade);
    CREATE INDEX idx_itens_item ON itens(item_id);
    DROP TABLE receita_ingredientes;
    ALTER TABLE receita_ingredientes_novo RENAME TO receita_ingredientes;
    CREATE INDEX idx_ingredientes_receita ON receita_ingredientes(receita_id);
    CREATE INDEX idx_ingredientes_item ON receita_ingredientes(item_id);
    DROP TABLE nomes_conhecidos;
    DROP TABLE ingrediente_fotos;
    """)


def _v5_remedios(con):
    """Catálogo de remédios na botica: princípio ativo no item da lista e apresentação na entrada do estoque."""
    con.execute("ALTER TABLE catalogo ADD COLUMN principio_ativo TEXT")
    con.execute("ALTER TABLE itens ADD COLUMN apresentacao TEXT")


def _v6_botica(con):
    """Botica (B-18 a B-22): foto da cartela, "abri" com prazo, etiquetas de uso e alforjes (kits de viagem)."""
    con.execute("ALTER TABLE catalogo ADD COLUMN foto_cartela TEXT")
    con.execute("ALTER TABLE catalogo ADD COLUMN prazo_aberto INTEGER")
    con.execute("ALTER TABLE itens ADD COLUMN aberto_em TEXT")
    con.execute("ALTER TABLE itens ADD COLUMN prazo_aberto INTEGER")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS catalogo_etiquetas (
        item_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE CASCADE,
        etiqueta TEXT NOT NULL,
        chave TEXT NOT NULL,
        PRIMARY KEY (item_id, chave)
    );
    CREATE INDEX IF NOT EXISTS idx_etiquetas_chave ON catalogo_etiquetas(chave);
    CREATE TABLE IF NOT EXISTS kits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        ida TEXT,
        volta TEXT,
        criado_em TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS kit_itens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kit_id INTEGER NOT NULL REFERENCES kits(id) ON DELETE CASCADE,
        item_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE RESTRICT,
        categoria TEXT,
        quantidade REAL NOT NULL,
        unidade TEXT,
        validade TEXT,
        apresentacao TEXT,
        aberto_em TEXT,
        prazo_aberto INTEGER
    );
    CREATE INDEX IF NOT EXISTS idx_kit_itens_kit ON kit_itens(kit_id);
    """)


# Categorias que já vêm com o app (fixas aqui: a migração não pode mudar se as constantes mudarem)
_CATEGORIAS_V7 = {
    "drink": ["Com álcool", "Sem álcool"],
    "comida": ["Entrada", "Prato principal", "Sobremesa", "Lanche"],
}


def _v7_categorias_receitas(con):
    """B-27: categorias de receita editáveis e até 3 por receita (como etiquetas).
    receitas.categoria fica só como cópia do nome da primeira, pra bancos antigos."""
    con.executescript("""
    CREATE TABLE IF NOT EXISTS receita_categorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT NOT NULL CHECK (tipo IN ('drink','comida')),
        nome TEXT NOT NULL,
        chave TEXT NOT NULL,
        original TEXT,
        padrao INTEGER NOT NULL DEFAULT 0,
        ordem INTEGER NOT NULL DEFAULT 0,
        UNIQUE (tipo, chave)
    );
    CREATE TABLE IF NOT EXISTS receita_tags (
        receita_id INTEGER NOT NULL REFERENCES receitas(id) ON DELETE CASCADE,
        categoria_id INTEGER NOT NULL REFERENCES receita_categorias(id) ON DELETE RESTRICT,
        ordem INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (receita_id, categoria_id)
    );
    CREATE INDEX IF NOT EXISTS idx_receita_tags_categoria ON receita_tags(categoria_id);
    """)
    ids = {}
    for tipo, nomes in _CATEGORIAS_V7.items():
        for ordem, nome in enumerate(nomes):
            cur = con.execute(
                "INSERT INTO receita_categorias(tipo,nome,chave,original,padrao,ordem) VALUES (?,?,?,?,1,?)",
                (tipo, nome, sem_acento(nome), nome, ordem))
            ids[(tipo, sem_acento(nome))] = cur.lastrowid
    for r in con.execute("SELECT id, tipo, categoria FROM receitas").fetchall():
        chave = (r[1], sem_acento(r[2] or ""))
        if chave not in ids:  # categoria desconhecida num banco antigo: vira uma categoria criada
            cur = con.execute(
                "INSERT INTO receita_categorias(tipo,nome,chave,padrao,ordem) VALUES (?,?,?,0,100)",
                (r[1], r[2], chave[1]))
            ids[chave] = cur.lastrowid
        con.execute("INSERT INTO receita_tags(receita_id,categoria_id,ordem) VALUES (?,?,0)", (r[0], ids[chave]))


def _v8_compras(con):
    """B-02: "sempre ter em casa" (mínimo no item da lista central) e a lista de compras simples.
    Os itens abaixo do mínimo não são guardados aqui: são calculados na hora. Aqui ficam só os que você pôs à mão."""
    con.execute("ALTER TABLE catalogo ADD COLUMN minimo REAL")
    con.execute("ALTER TABLE catalogo ADD COLUMN minimo_unidade TEXT")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS compras (
        item_id INTEGER PRIMARY KEY REFERENCES catalogo(id) ON DELETE CASCADE,
        quantidade REAL,
        unidade TEXT,
        criado_em TEXT NOT NULL
    );
    """)


def _v9_cozinha(con):
    """Etapa 3: itens parecidos ligados à mão ("Suco de limão pode usar Limão", num sentido só)
    e "tenho sempre, não precisa cadastrar" (água, gelo, sal)."""
    con.execute("ALTER TABLE catalogo ADD COLUMN sempre_tem INTEGER NOT NULL DEFAULT 0")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS catalogo_pode_usar (
        item_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE CASCADE,
        usa_id INTEGER NOT NULL REFERENCES catalogo(id) ON DELETE CASCADE,
        PRIMARY KEY (item_id, usa_id),
        CHECK (item_id != usa_id)
    );
    CREATE INDEX IF NOT EXISTS idx_pode_usar_usa ON catalogo_pode_usar(usa_id);
    """)


def _v10_sem_validade(con):
    """Todo item sem validade fica "? conferir a data" até ganhar a data ou ser marcado "não tem validade".
    Vale no estoque e nos alforjes (o item volta do alforje do jeito que saiu)."""
    con.execute("ALTER TABLE itens ADD COLUMN sem_validade INTEGER NOT NULL DEFAULT 0")
    con.execute("ALTER TABLE kit_itens ADD COLUMN sem_validade INTEGER NOT NULL DEFAULT 0")


def _v11_listas(con):
    """Listas de compras salvas. A lista de hoje (tabela compras) vira a "Faltando em casa" (fixa), sem perder nada.
    item_id fica NULL se o item for apagado do livro: o histórico continua mostrando nome_salvo."""
    from datetime import datetime
    agora = datetime.now().isoformat(timespec="seconds")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS listas (
        id INTEGER PRIMARY KEY,
        nome TEXT NOT NULL,
        fixa INTEGER NOT NULL DEFAULT 0,
        criada_em TEXT NOT NULL,
        concluida_em TEXT
    );
    CREATE TABLE IF NOT EXISTS lista_itens (
        id INTEGER PRIMARY KEY,
        lista_id INTEGER NOT NULL REFERENCES listas(id) ON DELETE CASCADE,
        item_id INTEGER REFERENCES catalogo(id) ON DELETE SET NULL,
        nome_salvo TEXT NOT NULL,
        quantidade REAL,
        unidade TEXT,
        criado_em TEXT NOT NULL,
        comprado_em TEXT,
        qtd_comprada REAL,
        un_comprada TEXT,
        local_comprado TEXT,
        entrada_id INTEGER,
        marca_entrada TEXT,
        UNIQUE (lista_id, item_id)
    );
    CREATE INDEX IF NOT EXISTS idx_lista_itens_item ON lista_itens(item_id);
    """)
    cur = con.execute("INSERT INTO listas(nome, fixa, criada_em) VALUES ('Faltando em casa', 1, ?)", (agora,))
    fixa = cur.lastrowid
    con.execute("""INSERT INTO lista_itens(lista_id, item_id, nome_salvo, quantidade, unidade, criado_em)
                   SELECT ?, k.item_id, c.nome, k.quantidade, k.unidade, k.criado_em
                   FROM compras k JOIN catalogo c ON c.id = k.item_id ORDER BY k.criado_em""", (fixa,))
    con.execute("DROP TABLE compras")


# (versão, função). Nunca mude uma migração já lançada: crie a próxima.
MIGRACOES = [
    (1, _v1_sugestoes_iniciais),
    (2, _v2_receitas),
    (3, _v3_fotos_ingredientes),
    (4, _v4_lista_central),
    (5, _v5_remedios),
    (6, _v6_botica),
    (7, _v7_categorias_receitas),
    (8, _v8_compras),
    (9, _v9_cozinha),
    (10, _v10_sem_validade),
    (11, _v11_listas),
]


VERSAO_FINAL = max(v for v, _ in MIGRACOES)


def versao_atual(con):
    tem_meta = con.execute("SELECT 1 FROM sqlite_master WHERE name='meta'").fetchone()
    if not tem_meta:
        return 0
    linha = con.execute("SELECT valor FROM meta WHERE chave='schema'").fetchone()
    return int(linha[0]) if linha else 0


def preparar(con):
    atual = versao_atual(con)
    if atual == 0:
        con.executescript(TABELAS)  # banco novo: tabelas da versão 1, as migrações fazem o resto
    for versao, migrar in MIGRACOES:
        if versao > atual:
            migrar(con)
            con.execute("INSERT OR REPLACE INTO meta(chave,valor) VALUES ('schema', ?)", (str(versao),))
    con.commit()
