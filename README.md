# Analisador de demos CS2

Site em que você solta uma demo de CS2 (`.dem`) e recebe replay 2D, granadas com `setpos`, mapa de calor, tabelas de jogadores e análise por time e lado.

**Abrir:** https://brendowhat.github.io/analisador-demos-cs2/

A demo é lida no próprio navegador e não é enviada para nenhum servidor. As partidas analisadas ficam salvas só no navegador de quem usa.

## Mapas com radar

Ancient, Anubis, Cache, Dust2, Inferno, Mirage, Nuke, Overpass, Train e Vertigo.

## Para alterar

O site é o `index.html`, gerado a partir da pasta `fonte`:

- `modelo.html`: tela
- `motor.js`: cálculos sobre a demo
- `trab.js`: leitura em segundo plano
- `leitor/`: leitor de demos compilado para o navegador

Depois de mudar algo, rode `python3 monta.py` dentro de `fonte`.

## Créditos

- Leitura das demos: [demoparser](https://github.com/LaihoE/demoparser), de LaihoE, licença MIT (cópia em `fonte/leitor/LICENSE-demoparser`), com adaptação para o navegador.
- Radares dos mapas e Counter-Strike 2: propriedade da Valve. Este projeto não tem ligação com a Valve.
