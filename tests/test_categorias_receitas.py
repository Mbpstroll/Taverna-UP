"""Categorias das receitas (B-27): criar, renomear, apagar e até 3 por receita."""
import unittest

from tests import base


class TestCategorias(unittest.TestCase):
    def setUp(self):
        self.r = base.receitas_vazias()
        self.c = self.r.categorias

    def tearDown(self):
        base.fechar_tudo()

    def nomes(self, tipo="drink"):
        return [c["nome"] for c in self.c.listar(tipo)]

    def receita(self, nome, categorias=None, categoria="Com álcool", tipo="drink"):
        dados = {"id": 0, "tipo": tipo, "nome": nome, "categoria": categoria}
        if categorias:
            dados["categorias"] = categorias
        return self.r.salvar(dados)

    def test_vem_com_as_do_app(self):
        self.assertEqual(self.nomes("drink"), ["Com álcool", "Sem álcool"])
        self.assertEqual(self.nomes("comida"), ["Entrada", "Prato principal", "Sobremesa", "Lanche"])
        self.assertTrue(all(c["padrao"] for c in self.c.listar("drink")))

    def test_criar_vai_pro_fim_e_nao_repete(self):
        self.c.criar("drink", "  Tropicais ")
        self.assertEqual(self.nomes(), ["Com álcool", "Sem álcool", "Tropicais"])
        with self.assertRaises(ValueError):
            self.c.criar("drink", "tropicais")
        with self.assertRaises(ValueError):
            self.c.criar("drink", "COM ALCOOL")
        self.c.criar("comida", "Tropicais")  # outro tipo, pode
        with self.assertRaises(ValueError):
            self.c.criar("drink", "")
        with self.assertRaises(ValueError):
            self.c.criar("drink", "x" * 31)

    def test_ate_3_por_receita(self):
        ids = [self.c.criar("drink", n) for n in ("Tropicais", "Clássicos", "Festa")]
        rid = self.receita("Caipirinha", ids[:2] + [ids[0]])  # repetida conta uma vez
        self.assertEqual(self.r.obter(rid)["categorias"], ["Tropicais", "Clássicos"])
        self.assertEqual(self.r.obter(rid)["categoria"], "Tropicais · Clássicos")
        with self.assertRaises(ValueError):
            self.receita("Mojito", ids + [self.c.por_nome("drink", "Com álcool")])
        comida = self.c.por_nome("comida", "Sobremesa")
        with self.assertRaises(ValueError):
            self.receita("Mojito", [comida])

    def test_aceita_nomes_como_no_obter(self):
        trop = self.c.criar("drink", "Tropicais")
        rid = self.receita("Piña colada", [trop])
        self.r.salvar(dict(self.r.obter(rid), foto=""))  # obter devolve os nomes em "categorias"
        self.assertEqual(self.r.obter(rid)["categorias"], ["Tropicais"])

    def test_filtro_e_contagem_por_categoria(self):
        trop = self.c.criar("drink", "Tropicais")
        alc = self.c.por_nome("drink", "Com álcool")
        self.receita("Caipirinha", [alc, trop])
        self.receita("Mojito", [alc])
        lista = self.r.listar("drink", trop)
        self.assertEqual([i["nome"] for i in lista["itens"]], ["Caipirinha"])
        self.assertEqual(lista["contagem"][str(alc)], 2)
        self.assertEqual(lista["contagem"][str(trop)], 1)
        self.assertEqual(lista["contagem"]["total"], 2)

    def test_renomear_vale_em_todo_lugar(self):
        alc = self.c.por_nome("drink", "Com álcool")
        rid = self.receita("Mojito")
        self.c.renomear(alc, "Alcoólicos")
        self.assertEqual(self.r.obter(rid)["categorias"], ["Alcoólicos"])
        # a importação ainda manda "Com álcool": cai na mesma categoria renomeada
        self.assertEqual(self.c.por_nome("drink", "Com álcool"), alc)
        self.assertEqual(self.r.obter(self.receita("Daiquiri"))["categorias"], ["Alcoólicos"])
        with self.assertRaises(ValueError):
            self.c.renomear(alc, "sem alcool")

    def test_do_app_nao_apaga(self):
        with self.assertRaises(ValueError):
            self.c.apagar(self.c.por_nome("drink", "Sem álcool"))

    def test_apagar_leva_as_receitas_pra_outra(self):
        trop = self.c.criar("drink", "Tropicais")
        festa = self.c.criar("drink", "Festa")
        alc = self.c.por_nome("drink", "Com álcool")
        so_trop = self.receita("Piña colada", [trop])
        as_duas = self.receita("Caipirinha", [festa, trop])
        with self.assertRaises(ValueError):
            self.c.apagar(trop)  # tem receita: precisa dizer pra onde vão
        self.c.apagar(trop, festa)
        self.assertEqual(self.r.obter(so_trop)["categorias"], ["Festa"])
        self.assertEqual(self.r.obter(as_duas)["categorias"], ["Festa"])  # já tinha, não repete
        self.assertNotIn("Tropicais", self.nomes())
        vazia = self.c.criar("drink", "Vazia")
        self.c.apagar(vazia)  # sem receita, apaga direto
        with self.assertRaises(ValueError):
            self.c.apagar(festa, self.c.por_nome("comida", "Lanche"))
        self.c.apagar(festa, alc)
        self.assertEqual(self.r.obter(as_duas)["categorias"], ["Com álcool"])

    def test_apagar_receita_solta_as_categorias(self):
        trop = self.c.criar("drink", "Tropicais")
        rid = self.receita("Piña colada", [trop])
        self.r.remover(rid)
        self.c.apagar(trop)


if __name__ == "__main__":
    unittest.main()
