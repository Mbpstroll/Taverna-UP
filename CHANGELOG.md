# Changelog

## v0.3.3 (2026-12-27): fiz essa receita
- "Fiz essa receita", na receita aberta: mostra o que sai de cada entrada do estoque (local, validade e quanto tem), dá pra ajustar, e só tira quando você confirma. Sai primeiro o que vence antes, só da geladeira e da despensa. Se algo não der, avisa e não tira nada
- "A gosto" e medidas que não convertem (colher x kg) vêm com 0, pra você digitar em g, ml ou na unidade do item. "Tenho sempre" não mexe no estoque. Item ligado ("Pode usar no lugar") sai do item ligado
- Quantidades aparecem com até 3 casas (0,955 L). Antes arredondava pra 2, e editar o item gravava o número arredondado
- Correção: dois ingredientes ligados ao mesmo item não contam mais o mesmo estoque em dobro no "dá pra fazer"
- Correção: o aviso de item salvo (ex: "Vodka atualizado.") empurrava o "+ Guardar item novo" pra fora da janela. Agora ele aparece flutuando no rodapé e some sozinho

## v0.3.2 (2026-12-13): botões que piscavam
- Correção: os botões sem fundo ("Retirar", "Mandar pra lista…" e outros do mesmo tipo) piscavam ao passar o mouse e o destaque sumia com o mouse parado. O destaque agora é um tom mais escuro que o das linhas e aparece aos poucos, sem passar por cinza
- O ✕ de fechar das janelas tinha a mesma piscada na animação e foi corrigido junto

## v0.3.1 (2026-12-13): listas de compras salvas e quadro só de avisos
- Listas de compras salvas, na Cesta do mercador (mesa da direita, perto da porta): crie listas com nome (ex: "Churrasco de sábado"), monte com calma e use na hora da compra. A cesta pulsa quando falta algo em casa
- "Faltando em casa": lista fixa com os itens do "sempre ter em casa" (entram e saem sozinhos) e o que você põe à mão. A lista de compras antiga virou ela, sem perder nada. "Mandar pra lista…" copia um item pra uma lista com nome
- "✓ Comprei" guarda o item direto no local dele (sem validade, fica "? conferir a data") e deixa riscado na lista, com "Desfazer". "Retirar" tira da lista sem comprar
- Quando o último item é comprado, a lista vai pro histórico ("Lista concluída · Desfazer" por alguns segundos). Se tudo for retirado sem comprar nada, ela é apagada
- Histórico: ver, "Usar de novo" (lista nova com os mesmos itens) e apagar
- Receitas: "Pôr o que falta na lista" pergunta em qual lista, lembrando a última escolhida, e oferece "+ Nova lista" com o nome da receita
- Item numa lista aberta não pode ser apagado do livro (o histórico não conta)
- Todo item sem validade, em qualquer local, fica "? conferir a data" até ganhar a data ou ser marcado "Não tem validade" (botão novo no cadastro)
- Quadro de avisos só informa: sem "Abrir" e sem "Jogar fora"; item sem data aparece como "não tem validade"; as listas aparecem só como resumo
- Geladeira e despensa: o campo Buscar encolhe quando a linha aperta e o filtro "? Conferir" só aparece quando tem item pra conferir
- Correção: editar um item aberto (o "abri" da botica) salvava a data da abertura no lugar da validade da caixa
- Banco: esquemas 10 e 11 (cópia de segurança automática antes)

## v0.3.0 (2026-12-13): dá pra fazer com o que tem em casa
- Início da Etapa 3 (estoque x receitas). Conta como "tem em casa" o que está na geladeira e na despensa, com quantidade e não vencido. Botica e alforjes não contam
- Lista de receitas: cada cartão mostra ✓ verde (dá pra fazer) ou ✕ vermelho (falta algo) na foto. Filtro novo "✓ Dá pra fazer", que combina com categoria e busca
- Receita aberta: cada ingrediente ganha uma marca (✓ tem, ? confira, ! pouco, ✕ falta) e o motivo ("tem 30 de 60 ml", "usa Limão", "confira a quantidade", "tenho sempre"). Faixa "Dá pra fazer" ou "Faltam N" com o botão "Pôr o que falta na lista"
- "Pôr o que falta na lista" põe na lista de compras o que falta, com a quantidade quando dá (xícara e colher entram sem quantidade). O que já está na lista é pulado
- Livro de registros, seção "Nas receitas": "Tenho sempre, não precisa cadastrar" (água, gelo, sal contam sempre como tem) e "Pode usar no lugar" (ex: Suco de limão pode usar Limão, num sentido só)
- Pitada, pingo, "pra decorar" e "completar" contam como "a gosto" (basta ter algum). "Suco de 1 limão" conta como 1 limão. Unidade que não converte (colher x kg) fica como "confira", sem bloquear
- O mesmo item não conta em dobro numa receita, nem via item ligado
- A lista de receitas se atualiza sozinha quando o estoque ou o livro mudam, e a cada 5 minutos (virada do dia)
- Banco: esquema 9 (cópia de segurança automática antes)

## v0.2.19 (2026-12-13): lista de compras e busca rápida
- "Sempre ter em casa" (B-02): no livro de registros, cada item pode ter um mínimo (quantidade e unidade). O app soma o que tem em todos os locais; vencido não conta, e os alforjes também não
- Lista de compras no quadro de avisos: o que fica abaixo do mínimo entra sozinho e sai sozinho quando você repõe. Dá pra pôr item à mão (com quantidade, se quiser)
- "Guardar" na lista abre o local com o cadastro já preenchido (nome, quantidade e unidade), com o cursor na validade. Item posto à mão sai da lista quando você guarda ele no estoque, ou com "✓ Comprei"
- O subtítulo do quadro mostra quantos itens estão na lista de compras
- Busca rápida (B-04): Ctrl+K em qualquer tela acha um item da geladeira, da despensa ou da botica (sem acento, e pelo princípio ativo nos remédios). ↑ ↓ escolhe e Enter abre o local filtrado pelo nome, com o item piscando
- Juntar dois itens no livro leva junto o mínimo e o lugar na lista de compras
- Banco: esquema 8 (cópia de segurança automática antes)

## v0.2.18 (2026-12-13): categorias de receita e ingredientes em blocos
- Categorias de receita (B-27), em drinks e comidas: cada receita pode ter até 3 categorias, marcadas como etiquetas no editor
- "+ Nova categoria" direto no editor, já marcada na receita
- Botão "✎ Categorias" na lista de receitas: criar, renomear e apagar. As que vêm com o app podem ser renomeadas, mas não apagadas. Ao apagar uma categoria com receitas, você escolhe pra qual elas vão
- Filtros da lista com as suas categorias; o cartão e a receita aberta mostram todas as categorias da receita
- A importação continua caindo na categoria certa mesmo depois de renomear as do app
- Editor de receita: ingredientes em ▦ blocos (padrão) ou ☰ lista, com a escolha guardada. No bloco aparece a foto do item quando ele já existe no livro de registros
- Banco: esquema 7 (cópia de segurança automática antes); as receitas antigas ficam na mesma categoria

## v0.2.17 (2026-12-12): relatório do boticário
- Relatório do boticário (B-24): nos primeiros 7 dias de cada mês, o quadro de avisos abre com um resumo da botica. Mostra o que vence até o fim do mês seguinte (fora o que já aparece em "Vencidos" e "Vencendo") e os remédios parados há 6 meses ou mais, sem nenhuma mudança
- Botão "Visto" esconde o relatório até o mês seguinte. Se não tiver nada pra mostrar, ele nem aparece
- Remédios que estão nos alforjes ficam de fora, porque já têm o aviso de "vence antes da volta"
- "Abrir" em cada remédio leva direto pra ele na botica
- README reescrito com tudo o que o app faz hoje

## v0.2.16 (2026-12-12): lista ou blocos por local
- A escolha entre lista e blocos agora é de cada local: mudar a geladeira não muda a despensa nem a botica. Cada uma fica guardada
- O padrão passou a ser blocos nos três (inclusive pra quem já tinha escolhido na v0.2.15, porque a preferência antiga valia pra tudo)

## v0.2.15 (2026-12-12): estoque em lista ou em blocos
- Geladeira, despensa e botica ganharam duas formas de ver os itens: ☰ lista (como antes) e ▦ blocos, no estilo dos cartões de drinks e comidas. Os botões ficam na linha dos filtros, e o nome aparece ao passar o mouse
- Cada bloco mostra a foto do item (ou a inicial), o nome, a categoria (ou o princípio ativo), o prazo, a faixa de cor da validade e a quantidade em destaque com − e +. Na botica tem também o "Abri". Clicar no bloco abre a edição, e clicar na foto amplia
- A escolha fica guardada: o app abre do jeito que você deixou da última vez
- O − [quantidade] + virou um componente só (ControleQuantidade), igual na lista e nos blocos

## v0.2.14 (2026-12-12): cadastro numa linha só
- Validade foi pra mesma linha de Nome, Qtd., Unidade e Categoria (o Nome ficou mais estreito pra caber)
- Saíram os atalhos de validade (+3 dias, +7 dias... e "Sem validade"): é só digitar a data. Campo vazio continua sendo "sem validade"
- O prazo ("Vence em 3 meses") aparece embaixo, ao lado de "Enter guarda", enquanto você digita a data

## v0.2.13 (2026-12-12): botão de cadastro no lugar certo
- "+ Guardar item novo" saiu da fileira própria: na geladeira e na despensa fica na linha do Buscar e dos filtros, à direita; na botica fica na linha das abas Armário/Alforjes (a linha dos filtros já tem um a mais, o "? Conferir")
- Correção: o nome do item às vezes aparecia cortado com "…" (ex: "Dipiro…") por causa de arredondamento da largura; agora arredonda pra cima
- Teste novo: nenhum nome cortado na geladeira e na botica

## v0.2.12 (2026-12-12): quantidade em destaque
- A quantidade de cada item fica num quadrado branco entre o "−" e o "+", com o número grande e a unidade embaixo (2 / cartelas). Ela saiu da linha de baixo, que ficou só com a categoria ou o princípio ativo
- Correção: com um item aberto pra editar, usar o "−"/"+" da linha não atualizava a quantidade do formulário, e salvar voltava ao número antigo. Agora o formulário acompanha
- O nome do item passou a usar um layout que não depende da largura do pai, pra não sumir quando a lista é redesenhada depois de filtros ou de mudar quantidades
- Teste novo: filtros e +/− em todos os itens, conferindo que o campo Buscar e os nomes continuam na tela

## v0.2.11 (2026-12-12): lista em primeiro lugar
- O "Guardar item novo" começa recolhido na geladeira, na despensa e na botica: o foco é a lista. O botão "+ Guardar item novo" abre o formulário, e "Recolher" fecha
- Clicar num item pra editar abre o formulário sozinho; salvar ou cancelar a edição recolhe de novo e mostra o aviso ("Dipirona atualizado.") em cima da lista
- Guardar um item novo deixa o formulário aberto, pra cadastrar o próximo em seguida

## v0.2.10 (2026-12-12): alforjes na botica
- Alforjes (B-21): aba nova dentro da botica pra montar kits de viagem, mochila ou carro, com nome e datas de ida e volta (opcionais)
- Pegar um remédio da botica tira a quantidade de lá ("+1" ou "Pegar tudo"), porque ele foi pra mala. "Devolver" põe de volta na mesma caixa, do jeito que saiu (inclusive aberto)
- "Usei 1" tira do alforje sem voltar pra botica; "Desmontar" devolve tudo e apaga o alforje
- Aviso quando um remédio vence antes da volta: no próprio alforje, na lista de alforjes e no quadro de avisos (seção "Alforjes: vencem antes da volta", só enquanto a viagem não acabou). O "Abrir" do quadro vai direto pro alforje
- Remédio que está num alforje aparece no "onde é usado" do livro de registros e não pode ser apagado

## v0.2.9 (2026-12-12): busca por sintoma na botica
- "Pra que serve" em cada remédio (B-18): etiquetas que você escreve (dor de cabeça, febre, enjoo...), no cadastro da botica e no item aberto do livro de registros. Ficam no remédio da lista central, então valem pra todas as caixas dele
- O cadastro sugere as etiquetas que você já usou e preenche sozinho quando o remédio já tem etiquetas
- Campo "O que você está sentindo?" na botica: mostra só os remédios em casa marcados com aquilo (ignora acento e maiúscula), com o texto fixo "só um lembrete seu, não é orientação médica"
- Juntar dois remédios soma as etiquetas sem repetir

## v0.2.8 (2026-12-12): "abri" na botica
- Botão "Abri" na linha de cada remédio (B-19): pergunta quantos dias ele dura depois de aberto e já sugere um prazo comum pela apresentação (colírio 28 dias, suspensão oral 7, xarope e gotas 30, pomada ou creme 90), sempre com o aviso pra conferir a bula. Tudo editável
- A validade que vale passa a ser a que vencer primeiro: a da caixa ou a da abertura mais o prazo. A linha mostra "aberto dd/mm · até ...", e o remédio aberto entra nos avisos e no pulsar da botica como qualquer outro item
- O prazo que você escolher fica guardado no remédio e vem preenchido da próxima vez
- Remédio já aberto: dá pra trocar o prazo (mantendo a data em que abriu) ou desfazer a abertura
- A regra é a mesma pra qualquer local: ligar o "abri" na geladeira e na despensa (B-01) é só mudar LOCAIS_ABRIR

## v0.2.7 (2026-12-12): botica, remédio sem data e foto da cartela
- Remédio sem data (B-20): na botica, item sem validade fica com "? conferir a data" até você digitar a data da caixa. Tem filtro próprio ("? Conferir") e aparece no quadro de avisos numa seção "Remédios pra conferir a data", sem cor de alerta e sem fazer a botica pulsar. Fora da botica, item sem validade continua contando como ok
- Foto da caixa e da cartela (B-22): remédio ganha uma segunda foto, da cartela, no livro de registros. A foto que já existia passa a ser a da caixa. As duas aparecem em miniatura na linha da botica, e o clique amplia
- Juntar dois itens mantém uma foto de cartela; apagar o item apaga as duas fotos
- Banco: migração 6 (foto da cartela, campos do "abri", etiquetas de uso e alforjes, pras próximas versões)

## v0.2.6 (2026-12-12): correção do catálogo de remédios
- O arquivo do catálogo de remédios não tinha entrado no pacote da v0.2.5 (o projeto ignorava todo arquivo .db); agora ele vem junto

## v0.2.5 (2026-12-12): catálogo de remédios na botica
- Botica com catálogo de remédios offline: cerca de 3.600 remédios de farmácia da lista oficial de preços da CMED/ANVISA (09/12/2026), já dentro do app
- Autocompletar da botica: primeiro o que você já tem ou já teve, depois o catálogo (com a etiqueta "catálogo"), mostrando o princípio ativo
- Busca pelo princípio ativo: "dipirona" acha Novalgina, Anador, Dorflex... no autocompletar, na lista da botica e no livro de registros
- Apresentação opcional (500 mg, gotas, caixa com 20...): aparece depois de escolher um remédio do catálogo e fica na linha do item
- Remédios que já estavam na botica ganham o princípio ativo sozinhos quando o nome bate com o catálogo
- Fora do catálogo continua igual: dá pra cadastrar qualquer nome à mão
- Catálogo filtrado antes de entrar no app: sem uso hospitalar, sem o que não foi vendido em 2025, sem preços e sem repetir (ferramentas/catalogo_remedios.py pra atualizar)
- Banco: migração 5 (princípio ativo no item e apresentação na entrada do estoque)

## v0.2.4 (2026-12-12): lista central de itens
- Livro de registros na janela do fundo: todos os itens do app num lugar só
- Estoque e receitas apontam pro mesmo item: renomear ou trocar a foto muda em todo o app
- Não duplica: ignora acento, maiúscula e plural; nomes diferentes ("Limão" e "Limão-siciliano") continuam separados
- Outros nomes: o nome em inglês da API e os nomes antigos continuam achando o item (renomear e depois importar não duplica)
- Juntar dois itens (escolhendo nome e foto que ficam) e apagar item sem uso
- Foto escolhida por você nunca é trocada pela da internet
- Filtros: sem foto, sem uso, por local; resumo de quanto tem em casa e em quantas receitas aparece; onde é usado
- Padrões do item (categoria, local, unidade, tipo de medida) e tipo de medida guardado pra Etapa 3
- Autocompletar da lista central no estoque e no editor de receitas, com etiqueta "item novo"
- Cópia de segurança automática do banco antes de qualquer atualização (guarda as 3 últimas)
- Banco: migração 4 (dados antigos entram na lista sozinhos)

## v0.2.3 (2026-12-12)
- Fotos dos ingredientes: baixadas na importação (só as que ainda não existem) e guardadas no computador
- Receitas feitas à mão usam as fotos já baixadas, comparando o nome em português (sem acento, singular ou plural)
- Ingrediente sem foto continua com o círculo da inicial
- Banco: migração 3 (tabela de fotos dos ingredientes e nome original em inglês)

## v0.2.2 (2026-12-12)
- Tiradas as setas de anterior/próxima da receita aberta

## v0.2.1 (2026-12-12)
- Receita aberta reorganizada: nome e foto à esquerda, ingredientes em grade à direita (inicial no lugar da foto do ingrediente), modo de preparo embaixo ocupando a largura toda
- Setas de anterior e próxima pra passar pelas receitas da lista, respeitando o filtro ativo

## v0.2.0 (2026-12-12): Etapa 2, receitas
- Barman (drinks) e cozinheiro (comidas) abrem o livro de receitas
- Categorias (drinks: com e sem álcool; comidas: entrada, prato principal, sobremesa, lanche) e favoritas
- Busca por nome ou ingrediente
- Receita com foto, ingredientes e modo de preparo; aviso "falta o preparo" quando está vazio
- Cadastro e edição manual, com foto escolhida no computador (JPG/PNG, até 3 MB)
- Importação da TheCocktailDB e da TheMealDB com prévia: só foto, nome e ingredientes
  - ingredientes traduzidos pro português e medidas convertidas (oz -> ml, cup -> xícara, lb -> g...)
  - modo de preparo da API é descartado; o campo fica pra você
  - não duplica receita já importada; mostra o crédito da fonte
- Segurança: só HTTPS e só os sites das APIs, tempo e tamanho limitados, foto conferida pelos bytes, texto sempre puro
- 57 testes automáticos

## v0.1.3 (2026-12-12)
- Projeto reorganizado por assunto: `taverna/banco`, `taverna/estoque`, `taverna/ponte`; `qml/estoque`, `qml/quadro`
- Modal de estoque dividido em peças menores (formulário, campo de nome, campo de validade, atalhos, filtros)
- Banco com migrações numeradas (dados antigos continuam funcionando)
- Mensagens do barman e do cozinheiro saíram do código e foram pro `hotspots.json`
- Testes automáticos em `tests/` (30 testes, incluindo a interface) e `ferramentas/` pra capturar telas
- Mapa do projeto em `docs/ESTRUTURA.md`
- Nada muda pra quem usa

## v0.1.2 (2026-12-12)
- Validade com barras automáticas: digitar 20122026 vira 20/12/2026 enquanto digita
- Validade aceita só números: ddmmaaaa, ddmmaa e ddmm
- Lista de sugestões do nome fecha sozinha ao sair do campo

## v0.1.1 (2026-12-12)
- Regras saíram da tela e foram pro Python: texto do prazo, filtro e busca da lista, contagem por status e estado dos objetos do cenário
- Busca ignora acento ("acucar" acha Açúcar)
- Campo de busca agora limpa ao reabrir um local

## v0.1.0 (2026-12-12)
- Cenário provisório com a imagem da taverna e 6 objetos clicáveis (brilho no hover, plaquinha com o nome)
- Geladeira mágica, despensa e botica: cadastro rápido com autocompletar, atalhos de validade, editar, +/- quantidade, excluir, busca e filtros por cor
- Objetos do cenário avisam sozinhos: contorno pulsando vermelho (vencido) ou amarelo (vencendo) com o número de itens
- Quadro de avisos com vencidos e vencendo nos próximos 3 dias, com atalho pra abrir o local ou jogar fora
- Barman e cozinheiro clicáveis, com "em breve"
- Aviso de vencimento ao ligar o PC
- Instalador e desinstalador
