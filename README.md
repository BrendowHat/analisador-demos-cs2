# Analisador de demos CS2

Site em que você solta uma demo de CS2 (`.dem`) e recebe replay 2D, granadas com `setpos`, mapa de calor, tabelas de jogadores e análise por time e lado.

**Abrir:** https://brendowhat.github.io/analisador-demos-cs2/

A demo é lida no próprio navegador e não é enviada para nenhum servidor. As partidas analisadas ficam salvas só no navegador de quem usa.

## Mapas com radar

Ancient, Anubis, Cache, Dust2, Inferno, Mirage, Nuke, Overpass, Train e Vertigo.

O botão "Não tenho demo, ver um exemplo" abre `exemplo.bin`, a análise da Dust2 de FURIA x NAVI (final do PGL Major Singapore 2026), gerada da demo pública da HLTV.

## Para alterar

O site é o `index.html`, gerado a partir da pasta `fonte`:

- `modelo.html`: estrutura e estilo da página
- `tela.js`: replay, filtros e interação
- `motor.js`: cálculos sobre a demo
- `trab.js`: leitura em segundo plano
- `som.js`: sons do replay 2D e do round em 3D, com os áudios de `busca/sons.bin`, tirados do CS2 pelos scripts de `fonte/sons`
- `hud.js`: o que o 2D e o 3D mostram igual (kit dos jogadores, lances e linha do tempo), copiado nas duas páginas
- `janelas.js`: janelas soltas por cima da partida (mover, mudar o tamanho, guardar o lugar). A tela do jogador, o mapa 2D e as mortes usam isso em `tela.js` (`D3`)
- `teclas.js`: troca de teclas, no início e nos Lineups. Os comandos continuam lendo a tecla de fábrica; este arquivo traduz a tecla apertada. Atalho novo entra na lista `G` dele
- `icones2.json`: ícones de armas e granadas, do CS2
- `busca/sala.js`: treino em grupo, até 5 pessoas. Os navegadores se ligam direto, cada um com todos os outros (WebRTC), e o servidor público do [PeerJS](https://peerjs.com) só apresenta cada par, com a biblioteca dele (`busca/peerjs.min.js`, licença MIT em `fonte/busca/LICENSE-peerjs`). Vai o corpo, o que a mão faz e a conta de cada arremesso; o voo, a smoke e o fogo são calculados iguais em todos. Bang, HE e fogo quem conta é quem levou; tiro e faca, quem deu. Outras telas usam a mesma ligação por `SALA.canal`. Se mudar o formato das mensagens, suba `VER`
- `busca/equipe.js`: o que a sala faz junta: bonecos iguais para todos, mostrar um lineup, marcar um ponto e a execução em equipe com contagem e replay
- `tatica.js`: leitura tática dos rounds, por regras fixas
- `estat.js`: estatísticas dos jogadores
- `guia.js`: combos de granadas e treinos no formato de anotações do CS2
- `vetor/`: transforma os radares do jogo em desenho vetorial (`mapas/*.json`), nítido em qualquer zoom
- `leitor/`: leitor de demos compilado para o navegador. `monta.py` o grava em `leitor.bin`, que a página baixa depois de abrir; ao trocar o leitor, suba o `?v=` em `tela.js`
- `melhores/`: junta (`junta.mjs`), separa (`separa.mjs`) e confere (`escolhe.mjs`) nas demos de profissionais as granadas mais usadas, e acha as smokes que saem direto do spawn (`busca/melhores/<mapa>.json`)
- `estrategias/`: o mapa 2D dos Lineups como base: selecionar, desenhar, pôr granada e texto, montar estratégias por passos e mexer nelas com amigos ao vivo. Vira `busca/quadro.js`. Para montar, rode `python3 fonte/estrategias/monta.py`

A malha completa (`.vis`), as texturas (`.tex`) e a luz detalhada (`.lum`) dos mapas 3D ficam em outro repositório, [analisador-demos-cs2-mapas](https://github.com/BrendowHat/analisador-demos-cs2-mapas), porque o GitHub Pages aceita até 1 GB por site. O endereço está em `LONGE`, em `fonte/busca/busca.js`. O resto de cada mapa (sondas de luz, céu, cenário, reflexos e versão leve) continua em `busca`. Os scripts de `fonte/busca/mapa_fiel` que leem um `.vis`, `.tex` ou `.lum` pronto precisam desses arquivos copiados de lá.

Depois de mudar algo, rode `python3 monta.py` dentro de `fonte`.

## Créditos

- Diretrizes de interface: [skills de Emil Kowalski](https://github.com/emilkowalski/skills) e [web-design-engineer, de ConardLi](https://github.com/ConardLi/garden-skills), licença MIT.
- Leitura das demos: [demoparser](https://github.com/LaihoE/demoparser), de LaihoE, licença MIT (cópia em `fonte/leitor/LICENSE-demoparser`), com adaptação para o navegador.
- Smoke e fogo do round em 3D: vêm do que o servidor gravou na demo (`m_VoxelFrameData` e `m_firePositions`), lidos por `efeitos` em `fonte/leitor/lib.rs`. A ideia de repetir o acaso do próprio jogo veio de [lorem, do setpos.gg](https://x.com/lorem_sh).
- Mapas 3D, luz e cores: arquivos do jogo lidos com o [Source 2 Viewer / ValveResourceFormat](https://github.com/ValveResourceFormat/ValveResourceFormat), licença MIT (cópia em `fonte/busca/LICENSE-ValveResourceFormat`). A curva de cor e a leitura das sondas de luz em `busca3l.js` seguem o código dele.
- Densidade da borda da smoke: medida do [nades-sandbox](https://github.com/nu-sync/nades-sandbox), licença MIT (cópia em `fonte/busca/LICENSE-nades-sandbox`).
- Bonecos, armas e animações saem dos arquivos do jogo pelos scripts de `fonte/busca/bonecos/cs2`
- Skins, facas e luvas de cada jogador: a demo diz a pintura, o desgaste e o padrão (`motor.js`); `fonte/busca/pintura.js` pinta a arma na hora, com a conta do jogo, e as luvas já vêm prontas em três desgastes. Os arquivos de `busca/skins` saem dos scripts de `fonte/busca/skins`
- Texturas, céus e malhas dos mapas, bonecos e armas são da Valve, reduzidos, para um site gratuito de fã. Não use em nada comercial.
- A ideia de levar a smoke a este nível veio da [comparação feita por watti](https://x.com/n3c1k/status/2136805069714538502).
- Radares, ícones, sons e Counter-Strike 2: propriedade da Valve. Este projeto não tem ligação com a Valve.

Fonte embutida: [Figtree](https://github.com/erikdkennedy/figtree), sob a licença SIL Open Font License 1.1 (https://openfontlicense.org).

Os mapas 2D de Ancient, Anubis, Cache, Dust2, Inferno, Mirage e Nuke são do [setpos.gg](https://github.com/setposgg/cs2-minimaps), com licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mudança feita aqui: as letras A e B nos bombs.
