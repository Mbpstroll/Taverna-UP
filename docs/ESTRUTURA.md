# Taverna UP: mapa do projeto

Leia isto antes de mexer no código. Serve pra achar o arquivo certo sem abrir o projeto inteiro.

## Regras
0. **Nova versão:** atualizar `VERSION` e `CHANGELOG.md`, commit no `main`, disparar o workflow de release. **Só depois do ok do Miguel:** ao terminar uma versão, parar e perguntar se pode subir. Nada vai pro GitHub sem ele autorizar.
1. **Python decide, QML mostra.** Toda regra sobre os dados (validade, filtros, contagens, avisos, conversões) fica em `taverna/`. O QML só desenha, anima e reage a clique.
2. **Ponte sem regra.** `taverna/ponte/` só recebe da tela, chama o módulo certo e devolve.
3. **Um assunto por pasta, uma função por arquivo.** Arquivo passando de ~250 linhas é sinal pra dividir.
4. **Cenário isolado.** Trocar a arte (ou pelo 3D) mexe só em `qml/cenario/` e `assets/scene/`.
5. **Banco só muda por migração.** Tabela nova ou coluna nova entra em `taverna/banco/esquema.py` (MIGRACOES), nunca editando uma migração já lançada.
6. **Teste junto.** Regra nova em Python ganha teste em `tests/`.

## Python (`taverna/`)
| Arquivo | O que faz |
|---|---|
| `banco/conexao.py` | Abre o SQLite (`~/.local/share/taverna-up/taverna.db`, ou `TAVERNA_DB`); faz cópia de segurança antes de atualizar o esquema (guarda as 3 últimas) |
| `banco/esquema.py` | Tabelas e migrações (v4 = lista central, v5 = remédios, v6 = botica: cartela, abri, etiquetas, alforjes, v7 = categorias de receita, v8 = mínimo e lista de compras, v9 = "pode usar" e "tenho sempre", v10 = "não tem validade", v11 = listas de compras salvas) |
| `banco/dados_iniciais.py` | Nomes que já vêm na lista na primeira vez |
| `itens/nomes.py` | O que conta como "o mesmo item": sem acento, maiúscula e singular/plural; tipo de medida pela unidade |
| `itens/catalogo.py` | Classe `Catalogo` (lista central): achar sem duplicar, criar, autocompletar, listar com filtros, onde é usado |
| `itens/etiquetas.py` | "Pra que serve" dos remédios (B-18): separar o texto digitado, guardar no item, etiquetas já usadas pro autocompletar |
| `itens/ligacoes.py` | Etapa 3: "pode usar no lugar" (Suco de limão pode usar Limão, num sentido só; nunca ele mesmo) e "tenho sempre, não precisa cadastrar"; o juntar leva as ligações |
| `itens/edicao.py` | Renomear (nome antigo vira outro nome), juntar, apagar (só sem uso), fotos (sua nunca é trocada pela da API; remédio tem também a da cartela), padrões |
| `estoque/constantes.py` | Locais, categorias, unidades, `DIAS_VENCENDO`, `LOCAIS_CONFERIR` (onde item sem data fica "pra conferir": todos desde a v0.3.1), `LOCAIS_ABRIR` (onde aparece o botão "abri") |
| `estoque/abertura.py` | Item aberto (B-19): sugestão de prazo pela apresentação, validade que vale (caixa ou abertura + prazo, a que vencer primeiro) |
| `estoque/relatorio.py` | Relatório do boticário (B-24): o que vence até o fim do mês seguinte, o que está parado há 6 meses, quando mostrar (primeiros 7 dias do mês, até marcar "Visto", guardado na tabela `meta`) |
| `estoque/validade.py` | Status (vencido/vencendo/ok), texto do prazo, atalhos, leitura de datas digitadas |
| `estoque/repositorio.py` | Classe `Estoque`: entradas do estoque (apontam pro item da lista), filtros, estados do cenário, alertas, `pra_conferir` (remédio sem data), abrir / desfazer abertura, filtro por sintoma, `busca_rapida`, `marcar_sem_validade` ("não tem validade" tira do "? conferir a data"), `comprei` ("✓ Comprei" da lista: guarda direto, sem validade). Guardar um item tira ele da lista de compras |
| `estoque/busca.py` | Busca rápida (B-04, Ctrl+K): todos os locais, sem acento; nome começa > palavra começa > contém > princípio ativo/categoria |
| `estoque/formatar.py` | Números e quantidades em texto ("6 latas", "2,5") |
| `receitas/constantes.py` | Tipos (drink/comida), unidades (as categorias de fábrica ficam na migração 7) |
| `receitas/categorias.py` | Classe `Categorias` (B-27): criar, renomear, apagar (só as criadas; receitas vão pra outra), até 3 por receita, achar pelo nome atual ou de fábrica (a importação usa o de fábrica) |
| `receitas/repositorio.py` | Classe `Receitas`: listar com filtros (categoria por id), obter, salvar (ingredientes apontam pro item da lista; 1 a 3 categorias), favoritar, apagar |
| `receitas/medidas.py` | Converte medidas das APIs (oz, cup, tsp...) e monta o texto ("1/2 xícara") |
| `receitas/traducao.py` | Dicionário de ingredientes inglês -> português |
| `receitas/importar.py` | Fluxo da importação (parte de rede em segundo plano, parte de banco na principal) |
| `receitas/importadores/rede.py` | Única porta pra internet: só HTTPS, só os sites das APIs, tempo e tamanho limitados |
| `receitas/importadores/cocktaildb.py`, `mealdb.py` | Lê a resposta de cada API (nome, foto, ingredientes, foto de cada ingrediente) |
| `fotos.py` | Confere JPG/PNG pelos bytes, limita tamanho; fotos das receitas em `fotos/`, dos itens em `fotos/ingredientes/` |
| `ponte/estoque.py` | Exposto pro QML como `estoque` |
| `ponte/formato.py` | Exposto pro QML como `formato` (datas, prazos, quantidades) |
| `ponte/receitas.py` | Exposto pro QML como `receitas` (busca e importação em segundo plano) |
| `ponte/itens.py` | Exposto pro QML como `itens` (livro de registros e autocompletar; na botica junta o catálogo de remédios e dá as apresentações). Quando muda, avisa estoque e receitas |
| `remedios/cmed.py` | Lê a planilha da CMED (.xlsx ou .csv), acha o cabeçalho e filtra: sem uso hospitalar, sem o que não foi comercializado, sem repetir; guarda nome, princípio ativo, apresentação e tipo |
| `remedios/consulta.py` | Classe `Remedios`: busca no catálogo (um nome por remédio; nome > palavra > princípio ativo > contém), princípio ativo pelo nome, apresentações; `juntar_sugestoes` (suas primeiro, depois o catálogo) e `preencher_principios` (itens antigos da botica, roda ao abrir o app). Sem o arquivo, tudo volta vazio |
| `remedios/arquivo.py` | Grava e lê `assets/remedios/catalogo.db` (catálogo só de leitura, separado do banco do Miguel; troca inteiro ao atualizar) |
| `compras/repositorio.py` | Classe `Compras` (B-02): "sempre ter em casa" (mínimo no item da lista central), quanto tem em casa (soma os locais; vencido e alforje não contam), lista de compras (abaixo do mínimo entra sozinho, calculado na hora; à mão fica na tabela `compras` e sai com "Comprei" ou ao guardar no estoque) |
| `cozinha/disponivel.py` | Etapa 3, classe `Disponibilidade`: estado de cada ingrediente (tem, confira, pouco, falta) e da receita (dá pra fazer / falta N); lê o estoque (geladeira e despensa, > 0, não vencido) uma vez e calcula todas as receitas juntas; reserva por item (mesmo item duas vezes ou via item ligado não conta em dobro); `que_faltam` pra lista de compras |
| `cozinha/fazer.py` | Etapa 3, classe `Fazer` ("Fiz essa receita"): `plano` (o que sai de cada entrada, a partir da reserva do `disponivel.py`, o que vence antes primeiro) e `aplicar` (confere com o estoque de agora e grava tudo ou nada; entrada zerada fica com 0) |
| `cozinha/unidades.py` + `cozinha/constantes.py` | Unidade da receita pronta pra comparar ("un (só o suco)" e vazia = un; pitada, pingo, pra decorar, completar = a gosto); `LOCAIS_RECEITA` |
| `compras/listas.py` | Classe `Listas`: listas de compras salvas. "Faltando em casa" (fixa: automáticos do mínimo + à mão; comprar tira) e listas com nome (Comprei guarda e risca; desfazer só tira do estoque se a entrada está igual; último item: histórico, ou apagada se nada foi comprado); histórico, "Usar de novo", "Mandar pra lista", última escolhida (meta). Também `tirar_da_lista` (só fixa), `juntar_itens`, `em_lista_aberta` |
| `compras/medidas.py` | Soma na unidade do mínimo: converte só g/kg e ml/L; unidades diferentes (un x caixa) não se somam |
| `alforjes/repositorio.py` | Classe `Alforjes` (B-21): kits de viagem; colocar tira da botica, devolver/desmontar põe de volta do jeito que saiu; aviso de "vence antes da volta" e pendências pro quadro |
| `ponte/compras.py` | Exposto pro QML como `compras` (mínimo do "sempre ter em casa"). Muda quando o estoque ou o livro mudam |
| `ponte/listas.py` | Exposto pro QML como `listas`. Recebe de estoque, livro, compras e cozinha; o Comprei/desfazer avisam o estoque por `estoqueMudou` (num sentido só). `estadoCenario` faz a cesta pulsar |
| `ponte/cozinha.py` | Exposto pro QML como `cozinha`: `detalhe` da receita, `porNaLista`, `planoFiz`, `confirmarFiz`. Sinal `mudou` (recebe de estoque, receitas e livro, nunca devolve), `comprasMudou` (ligado ao `listas.dadosMudaram`) e `estoqueMudou` (ligado ao `estoque.dadosMudaram`), os dois num sentido só |
| `ponte/alforjes.py` | Exposto pro QML como `alforjes`. Quando muda, avisa o estoque (a botica mudou) |
| `avisos.py` | Notificação ao ligar o PC (`main.py --avisar`) |
| `util/texto.py` | `sem_acento` |

### Banco (esquema 11)
- `catalogo`: a lista central (nome, chave sem acento, foto e de onde veio, foto da cartela, padrões, tipo de medida, princípio ativo e prazo depois de aberto dos remédios, mínimo do "sempre ter em casa" e a unidade dele)
- `catalogo.sempre_tem` e `catalogo_pode_usar` (item_id, usa_id; CHECK diferente; apaga junto com qualquer um dos dois): Etapa 3
- `listas` (nome, fixa, concluída em) e `lista_itens` (item_id que vira NULL se o item for apagado + nome_salvo, quantidade, comprado em, o que foi guardado e a marca da entrada pro desfazer; um item por lista). Os abaixo do mínimo não ficam aqui, são calculados. A tabela `compras` (v8) virou a "Faltando em casa" na v11
- `catalogo_etiquetas`: pra que serve cada remédio (B-18)
- `kits` + `kit_itens`: alforjes (B-21)
- `catalogo_nomes`: outros nomes de cada item (nome em inglês da API, nomes antigos)
- `itens`: entradas do estoque (`item_id`, quantidade, unidade, local, validade, apresentação do remédio, aberto em e prazo depois de aberto, `sem_validade` = você marcou "não tem validade"; `kit_itens` tem o mesmo)
- `receitas` + `receita_ingredientes` (`item_id`, quantidade, unidade). `receitas.categoria` virou só cópia do nome da primeira categoria
- `receita_categorias` (tipo, nome, chave, nome de fábrica, padrão do app) + `receita_tags` (até 3 por receita, em ordem) (B-27)
- Item em uso não pode ser apagado (`ON DELETE RESTRICT`)

## QML (`qml/`)
| Pasta / arquivo | O que faz |
|---|---|
| `Main.qml` | Janela, cenário, os modais e o Ctrl+K |
| `Tema.qml` | Cores, fontes, raios (singleton `Tema`) |
| `ui/` | Componentes genéricos: Modal, ModalInfo, Botao, Campo, Seletor, Chip, Rotulo, AreaTexto, Foto, FotoAmpliada |
| `ui/CampoItem.qml` | Nome de item com autocompletar da lista central (estoque e receitas usam o mesmo); mostra o princípio ativo e a etiqueta "catálogo" nos remédios |
| `ui/MarcaItem.qml`, `ui/EtiquetaNovo.qml` | Foto do item ou inicial; etiqueta "item novo" |
| `cenario/` | Imagem + contornos clicáveis (lê `assets/scene/hotspots.json`) |
| `estoque/` | ModalEstoque (visão lista ou blocos, guardada com Settings; na botica: abas Armário e Alforjes, busca por sintoma; `abrirBuscado` vem do Ctrl+K), CartaoItem (bloco; pisca quando vem da busca), ControleQuantidade (− quantidade +), FormularioItem ("Não tem validade" quando a data está vazia; na botica: apresentação opcional), CampoValidade, BarraFiltros (Buscar encolhe; "? Conferir" só quando tem item pra conferir), LinhaItem (remédio: princípio ativo, apresentação, fotos, "abri"), PainelAbrir |
| `quadro/` | Quadro de avisos (ModalQuadro, SecaoAviso, LinhaAviso): vencidos, vencendo, alforjes, remédios pra conferir; RelatorioBoticario (B-24) no topo, no começo do mês; ResumoListas no fim: só o resumo de cada lista aberta. O quadro só informa: sem botões; item sem data aparece como "não tem validade" |
| `listas/` | Cesta do mercador: ModalListas (abertas, nova lista, histórico com Ver / Usar de novo / Apagar), DetalheLista (pôr item, Retirar, ✓ Comprei, riscados com Desfazer, "Lista concluída · Desfazer", renomear, apagar), LinhaLista ("Mandar pra lista…" na fixa) |
| `receitas/EscolherLista.qml` | "Pôr o que falta na lista": menu com as listas abertas (a última escolhida com ✓) e "+ Nova lista: <receita>" |
| `busca/BuscaRapida.qml` | Ctrl+K (B-04): busca no estoque todo; Enter abre o local filtrado pelo nome, com o item piscando |
| `alforjes/` | Aba "Alforjes" da botica: PainelAlforjes (lista e montar novo) e DetalheKit (o que está dentro e pegar da botica) |
| `receitas/ModalReceitas.qml` | Livro do barman/cozinheiro; troca entre as 6 telas abaixo |
| `receitas/PainelLista.qml` + `CartaoReceita.qml` | Busca, categorias, "✓ Dá pra fazer", favoritas e os cartões (selo "dá pra fazer" / "falta N" na foto); atualiza com `cozinha.mudou` e a cada 5 minutos |
| `receitas/DetalheReceita.qml` + `BlocoIngrediente.qml` | Receita aberta: nome e foto à esquerda, ingredientes em grade à direita (foto ou inicial, marca ✓ ? ! ✕ e o texto do estado), faixa "dá pra fazer / falta N" com "Pôr o que falta na lista" e "Fiz essa receita", preparo embaixo |
| `receitas/FizReceita.qml` | "Fiz essa receita": um bloco por item do estoque, com um campo por entrada; Confirmar tira do estoque e volta pra receita |
| `receitas/EditorReceita.qml` + `EscolherCategorias.qml` | Criar/editar (foto, até 3 categorias com "+ Nova categoria", ingredientes, preparo) |
| `receitas/IngredientesEditor.qml` + `BlocoEditarIngrediente.qml` + `LinhaIngrediente.qml` + `CampoUnidade.qml` | Ingredientes do editor em ▦ blocos (padrão) ou ☰ lista, escolha guardada (Settings "receitas"); autocompletar da lista central; foto do item no bloco (`itens.fotoDoNome`) |
| `receitas/GerenciarCategorias.qml` + `LinhaCategoria.qml` | Botão "✎ Categorias" da lista: criar, renomear e apagar categorias (B-27) |
| `receitas/ImportarReceitas.qml` + `ResultadoImportacao.qml` | Busca na internet com prévia |
| `livro/ModalLivro.qml` | Livro de registros (janela do fundo); troca entre lista, item e juntar |
| `livro/PainelItens.qml` + `CartaoItem.qml` | Busca, filtros (sem foto, sem uso, local) e os itens |
| `livro/DetalheItem.qml` | Item aberto: renomear, foto (remédio: caixa e cartela), outros nomes, padrões, sempre ter em casa, onde é usado, apagar |
| `livro/PodeUsar.qml` | Etapa 3, "Nas receitas": "Tenho sempre, não precisa cadastrar" e "Pode usar no lugar" (ligar com autocompletar, ✕ desliga). Não aparece em remédio |
| `livro/SempreTer.qml` | "Sempre ter em casa" (B-02): mínimo e unidade, quanto tem agora, desligar |
| `livro/JuntarItens.qml` | Escolher o outro item, o nome e a foto que ficam |

Imports nas subpastas: `import ".."` (Tema) e `import "../ui"`.
Texto vindo da internet é sempre mostrado com `textFormat: Text.PlainText`.

## Outros
| Pasta | O que tem |
|---|---|
| `assets/remedios/catalogo.db` | Catálogo de remédios gerado da lista da CMED (só leitura; troca inteiro ao atualizar) |
| `assets/scene/` | `taverna.png` e `hotspots.json` (contornos em pixels da imagem, ação de cada objeto, mensagens) |
| `tests/` | `python3 -m unittest discover -s tests -t .` (o teste de interface pula se não tiver PySide6) |
| `tests/dados/` + `tests/rede_falsa.py` | Respostas de exemplo das APIs, pra testar a importação sem internet |
| `ferramentas/janela.py` | Abre o app sem janela com dados de exemplo (usado nos testes) |
| `ferramentas/catalogo_remedios.py` | `python3 ferramentas/catalogo_remedios.py planilha.xlsx` gera o catálogo de remédios offline a partir da lista de preços da CMED (precisa do openpyxl só pra .xlsx) |
| `ferramentas/captura.py` | `python3 ferramentas/captura.py livro saida.png` tira print de uma tela (lista no próprio arquivo; inclui compras, sempre-ter, busca e busca-aberta) |
| `.github/workflows/release.yml` | Cria o release da versão do `VERSION` (roda os testes, monta o `.tar.gz`, usa o trecho do CHANGELOG como notas). Disparar: aba Actions ou `gh api repos/Mbpstroll/Taverna-UP/actions/workflows/release.yml/dispatches -f ref=main` |
| `install.sh` / `uninstall.sh` | Instala pro usuário (menu, comando `taverna-up`, autostart do aviso) |

## Onde entra cada etapa
- **Etapa 2 (receitas):** feita na v0.2.0
- **Etapa 3 (estoque x receitas):** especificação no projeto (claude/especificacao-etapa-3.md). v0.3.0 = `taverna/cozinha/` (dá pra fazer / falta); v0.3.3 = "Fiz essa receita" (`cozinha/fazer.py`); v0.3.4 = "vence logo" (`cozinha/vence_logo.py`)
- **Etapa 4 (lista de compras):** listas salvas já existem (`taverna/compras/listas.py`, `qml/listas/`, plano em claude/plano-listas-de-compras.md)
