# Taverna UP

Estoque de casa (comida, bebida e remédios) com validade, e livro de receitas de comida e drinks, tudo dentro de uma taverna medieval clicável.

App desktop pessoal pra Linux (feito no Linux Mint), 100% offline. A internet só é usada na hora de importar receitas.

Versão atual: veja o arquivo `VERSION` e o `CHANGELOG.md`.

## O que tem na taverna

A tela principal é a taverna vista de cima, com câmera fixa. Passar o mouse acende o contorno do objeto e mostra o nome; clicar abre o modal dele.

| Objeto | O que guarda |
|---|---|
| Geladeira mágica | Comida e bebida que precisam de frio |
| Despensa | Comida seca e bebidas fechadas |
| Botica | Remédios, com catálogo da CMED, "abri", busca por sintoma e alforjes de viagem |
| Barman | Receitas de drinks (com e sem álcool, e as categorias que você criar) |
| Cozinheiro | Receitas de comida (entrada, prato principal, sobremesa, lanche, e as que você criar) |
| Quadro de avisos | O que venceu, o que vence logo, o que está sem data, alforjes, o relatório do boticário e o resumo das listas de compras (só informa) |
| Cesta do mercador | Listas de compras |
| Livro de registros | Lista central de todos os itens do app |

## O que dá pra fazer

**Estoque (geladeira, despensa e botica)**
- Cadastro rápido com autocompletar da lista central e etiqueta "item novo"
- Validade digitada só com números (as barras entram sozinhas). Aceita data antiga de propósito, pra perceber na hora se comprou algo vencido
- Cores: vermelho = vencido, amarelo = vence em até 3 dias, verde = ok. O objeto da taverna pulsa quando tem algo vencido ou vencendo
- Ver em lista ou em blocos, com a escolha guardada por local
- Busca sem acento, filtros por cor e − quantidade + direto na linha
- Aviso ao ligar o PC com o que venceu ou vence nos próximos dias
- Busca rápida com Ctrl+K em qualquer tela: acha o item em qualquer local e abre ele piscando

**Listas de compras (na Cesta do mercador)**
- Várias listas com nome, montadas com calma; "✓ Comprei" guarda no estoque e risca, com desfazer
- "Faltando em casa": os itens do "sempre ter em casa" entram sozinhos quando ficam abaixo do mínimo (somando os locais; vencido não conta)
- Lista concluída vai pro histórico ("Usar de novo" cria outra igual)
- Nas receitas, "Pôr o que falta na lista" escolhe a lista

**Botica**
- Autocompletar com o catálogo de remédios da CMED/ANVISA (offline), princípio ativo e apresentação opcional
- Remédio sem data fica como "? conferir a data"
- Foto da caixa e da cartela
- Botão "Abri": sugere quanto tempo o remédio dura depois de aberto e passa a valer a validade que vencer primeiro
- "Pra que serve" em cada remédio e busca por "O que você está sentindo?" (só um lembrete seu, não é orientação médica)
- Relatório do boticário: nos primeiros dias do mês, o quadro mostra o que vence até o fim do mês seguinte e o que está parado há 6 meses ou mais
- Alforjes: kits de viagem que tiram os remédios da botica e devolvem do jeito que saíram, com aviso do que vence antes da volta

**Receitas (barman e cozinheiro)**
- Cadastro manual com foto, ingredientes e modo de preparo
- Importação da TheCocktailDB e da TheMealDB: vem foto, nome, ingredientes e foto de cada ingrediente, traduzidos pro português e com as medidas convertidas (ml, g, xícara, colher). O modo de preparo é você quem escreve
- Até 3 categorias por receita; dá pra criar, renomear e apagar categorias
- Ingredientes do editor em blocos ou em lista
- Favoritas com estrela, busca por nome ou ingrediente
- Dá pra fazer com o que tem em casa? ✓ ou ✕ em cada receita, filtro "Dá pra fazer", cada ingrediente marcado (tem, confira, pouco, falta) e "Pôr o que falta na lista"

**Livro de registros (lista central de itens)**
- Todo item do app fica numa lista só, sem repetir. Nome e foto editados ali mudam em todo o app
- "Limão" e "limões" são o mesmo item; "Limão" e "Limão-siciliano" ficam separados
- Renomear guarda o nome antigo, pra não criar duplicata depois
- Juntar dois itens escolhendo nome e foto que ficam; apagar só item sem uso
- "Sempre ter em casa": mínimo de cada item, que alimenta a lista de compras
- "Fiz essa receita" tira os ingredientes do estoque depois de você conferir (primeiro o que vence antes)
- Nas receitas: "Tenho sempre, não precisa cadastrar" (água, gelo, sal) e "Pode usar no lugar" (Suco de limão pode usar Limão)

## Instalar

Precisa de Python 3 e PySide6 6.5 ou mais novo. Se o PySide6 já estiver no sistema (o mesmo do Level UP), o instalador usa ele. Se não, cria um ambiente próprio e baixa uma vez (pode pedir `sudo apt install python3-venv`).

Pelo repositório:

```bash
git clone https://github.com/Mbpstroll/Taverna-UP.git
cd Taverna-UP
./install.sh
```

Pra atualizar depois:

```bash
cd ~/Taverna-UP && git pull && ./install.sh
```

Ou baixe o `.tar.gz` da versão na aba [Releases](https://github.com/Mbpstroll/Taverna-UP/releases), descompacte e rode `./install.sh` dentro da pasta.

Depois é só abrir "Taverna UP" no menu, ou rodar `taverna-up` no terminal.

### Onde ficam as coisas

- Dados: `~/.local/share/taverna-up/taverna.db` e fotos em `~/.local/share/taverna-up/fotos` (reinstalar não apaga)
- Cópias de segurança: `~/.local/share/taverna-up/taverna-backup-*.db`, feitas antes de cada atualização do banco (ficam as 3 últimas)
- Aviso ao ligar o PC: `~/.config/autostart/taverna-up-avisos.desktop` (20 s depois do login)
- Testar o aviso agora: `taverna-up --avisar`
- Desinstalar: `./uninstall.sh` (mantém os dados) ou `./uninstall.sh --apagar-dados`

Os avisos de `dbind` e `qt.qpa.services` que às vezes aparecem no terminal são normais e não afetam o app.

## Código

Stack: PySide6 + QML + SQLite.

- Mapa do projeto e regras: `docs/ESTRUTURA.md` (ler antes de mexer)
- Regras principais: Python decide, QML mostra; um assunto por pasta; banco só muda por migração; regra nova ganha teste
- Testes: `python3 -m unittest discover -s tests -t .` (os de interface pulam se não tiver PySide6)
- Atualizar o catálogo de remédios: `python3 ferramentas/catalogo_remedios.py planilha.xlsx` (planilha de preços da CMED; precisa do `python3-openpyxl`)
- Releases: criados pelo workflow "Criar release" do GitHub Actions, a partir do `VERSION` e do `CHANGELOG.md`

## Trocar a arte do cenário

Tudo do cenário fica em `assets/scene/`:
- `taverna.png`: a imagem
- `hotspots.json`: o contorno clicável de cada objeto, em pixels da imagem

O resto do app (modais e banco) não depende da arte, então dá pra trocar a imagem (e no futuro pelo cenário 3D) sem mexer em mais nada.

## Próximos passos

- Etapa 3 (em andamento): "dá pra fazer" e "falta" e "Fiz essa receita" já entraram; falta "vence logo, usa numa dessas"
- Etapa 4: o resto da lista de compras (a versão simples já existe), vídeos de tutorial salvos localmente e empacotamento em AppImage
- Depois: cenário 3D animado no mesmo ângulo de câmera

## Créditos

- Receitas: [TheCocktailDB](https://www.thecocktaildb.com) e [TheMealDB](https://www.themealdb.com)
- Catálogo de remédios: lista de preços da CMED (ANVISA)
