# Taverna UP v0.2.4

Estoque de casa (comida, bebida e remédios) com validade e livro de receitas, numa taverna clicável.

## Instalar (Linux Mint)

```bash
tar xzf taverna-up-v0.2.4.tar.gz
cd taverna-up
./install.sh
```

Depois é só abrir "Taverna UP" no menu, ou rodar `taverna-up` no terminal.
Se o PySide6 já estiver instalado (o mesmo do Level UP), o instalador usa ele. Se não, cria um ambiente próprio e baixa o PySide6 uma vez.

- Dados: `~/.local/share/taverna-up/taverna.db` e fotos em `~/.local/share/taverna-up/fotos` (reinstalar não apaga)
- Aviso ao ligar o PC: `~/.config/autostart/taverna-up-avisos.desktop` (20 s depois do login)
- Testar o aviso agora: `taverna-up --avisar`
- Cópias de segurança: `~/.local/share/taverna-up/taverna-backup-*.db` (feitas antes de cada atualização do banco)
- Desinstalar: `./uninstall.sh` (mantém os dados) ou `./uninstall.sh --apagar-dados`

## Código

O mapa do projeto e as regras estão em `docs/ESTRUTURA.md`.
Testes: `python3 -m unittest discover -s tests -t .`

## Trocar a arte do cenário

Tudo do cenário fica em `assets/scene/`:
- `taverna.png`: a imagem
- `hotspots.json`: o contorno clicável de cada objeto, em pixels da imagem

O resto do app (modais e banco) não depende da arte.
