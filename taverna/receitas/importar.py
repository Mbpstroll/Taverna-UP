"""Fluxo da importação, dividido em duas partes:
- rede (pode rodar em segundo plano): buscar_rede, baixar_foto
- banco (roda na thread principal): marcar_importadas, salvar_importada
O SQLite só pode ser usado na thread que abriu a conexão, por isso a divisão."""
import os
import tempfile

from .. import fotos
from ..fotos import FOTO_MAX_BYTES, PREVIA_MAX_BYTES
from .importadores import POR_TIPO
from .importadores.rede import ErroRede, baixar


class Importador:
    def __init__(self, receitas):
        self.receitas = receitas
        self.pasta_previas = tempfile.mkdtemp(prefix="taverna-previas-")

    # ---------- rede (segundo plano) ----------
    def buscar_rede(self, tipo, termo):
        """Lista de prévias com miniatura local em 'previa'. Lança ErroRede."""
        if not (termo or "").strip():
            return []
        resultados = POR_TIPO[tipo].buscar(termo)
        for r in resultados:
            r["previa"] = self._miniatura(r)
        return resultados

    def _miniatura(self, r):
        """Baixa a foto pequena. Se falhar, a prévia fica sem foto."""
        if not r["fotoUrl"]:
            return ""
        for url in (r["fotoUrl"] + "/small", r["fotoUrl"]):
            try:
                dados = baixar(url, PREVIA_MAX_BYTES)
            except ErroRede:
                continue
            ext = fotos.tipo_imagem(dados)
            if ext:
                caminho = os.path.join(self.pasta_previas, f"{r['fonte']}-{r['idExterno']}.{ext}")
                with open(caminho, "wb") as f:
                    f.write(dados)
                return caminho
        return ""

    @staticmethod
    def baixar_foto(previa):
        """Bytes da foto grande, ou None se não der (sem foto não impede a importação)."""
        if not previa.get("fotoUrl"):
            return None
        try:
            dados = baixar(previa["fotoUrl"], FOTO_MAX_BYTES)
        except ErroRede:
            return None
        return dados if fotos.tipo_imagem(dados) else None

    @staticmethod
    def baixar_fotos_ingredientes(faltando):
        """{nome: bytes} das fotos que deu pra baixar. As que falharem ficam com a inicial."""
        baixadas = {}
        for ing in faltando:
            try:
                dados = baixar(ing["fotoUrl"], PREVIA_MAX_BYTES)
            except ErroRede:
                continue
            if fotos.tipo_imagem(dados):
                baixadas[ing["nome"]] = (ing["nomeOriginal"], dados)
        return baixadas

    # ---------- banco (thread principal) ----------
    def ingredientes_sem_foto(self, previa):
        """Ingredientes da prévia cujo item ainda não existe ou não tem foto (um por nome)."""
        catalogo = self.receitas.catalogo
        vistos, faltando = set(), []
        for ing in previa["ingredientes"]:
            if not ing.get("fotoUrl") or ing["nome"] in vistos:
                continue
            vistos.add(ing["nome"])
            item_id = catalogo.achar(ing.get("nomeOriginal") or "") or catalogo.achar(ing["nome"])
            if not item_id or catalogo.sem_foto(item_id):
                faltando.append({"nome": ing["nome"], "nomeOriginal": ing.get("nomeOriginal", ""), "fotoUrl": ing["fotoUrl"]})
        return faltando

    def marcar_importadas(self, resultados):
        for r in resultados:
            r["jaImportada"] = self.receitas.ja_importada(r["fonte"], r["idExterno"])
        return resultados

    def salvar_importada(self, tipo, previa, foto_bytes, fotos_ingredientes=None):
        """Salva a receita (sem modo de preparo) e as fotos novas dos itens. Retorna o id.
        Foto de item que já tem foto (sua ou de outra importação) não é trocada."""
        receita_id = self.receitas.ja_importada(previa["fonte"], previa["idExterno"])
        if not receita_id:
            foto = None
            if foto_bytes:
                try:
                    foto = fotos.guardar_bytes(foto_bytes)
                except ValueError:
                    foto = None
            receita_id = self.receitas.salvar({
                "id": 0, "tipo": tipo, "nome": previa["nome"], "categoria": previa["categoria"],
                "foto": foto, "preparo": "", "ingredientes": previa["ingredientes"],
                "fonte": previa["fonte"], "idExterno": previa["idExterno"],
            })
        catalogo = self.receitas.catalogo
        for nome, (original, dados) in (fotos_ingredientes or {}).items():
            item_id = catalogo.achar(original or "") or catalogo.achar(nome)
            if item_id:
                try:
                    catalogo.foto_da_api(item_id, dados)
                except ValueError:
                    pass
        self.receitas.con.commit()
        return receita_id

    def fechar(self):
        fotos.limpar_temporarias(self.pasta_previas)
