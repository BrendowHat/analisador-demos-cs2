# Como gerar `busca/skins`

Os scripts leem cópias dos paks do CS2 e usam pastas de trabalho em `/root/w` (gx: arquivos crus, kv: textos, sk: saída).

1. `P.cs`, `G.cs` e `S.cs` formam o programa `vt` (biblioteca ValveResourceFormat): textos kv3, imagens, malhas glb e shaders.
2. Armas e facas: `receita.py` (receita de cada pintura), `pacote.py` (um pacote por arma, `w/<arma>.n.bin` no desenho novo e `.l.bin` no antigo), `imagens.py tudo` (`t/`) e `lista.py` (`lista.json`).
   Nome de imagem terminado em `~` na lista tem a transparência à parte, em `<nome>_a.webp`.
3. Luvas: `luvas_malha.py` (`l/<modelo>.bin`), `luvas_lista.py`, `luvas_pinta.py`, `luvas_roda.js` e `luvas_junta.py` (`l/p<pintura>_<desgaste>.bin`). A conta é o próprio shader do jogo, convertido para WebGL2 por `luvas_shader.py`. Depois rode `luvas_espelho.py`: na mão direita a imagem se repete (u+1), não se espelha (|u|). O pano e a etiqueta das Faixas e a placa das De especialista são exceção.
4. Menu Meu personagem: `nomes.py` (`nomes.json`: nome, raridade, desgaste possível e endereço da foto na Steam), a partir do `skins.json` em inglês do projeto [CSGO-API](https://github.com/ByMykel/CSGO-API). Skin nova no jogo só aparece no menu se também estiver em `lista.json`.

Mudou o conteúdo de um arquivo já publicado? Use outro nome, porque o navegador guarda o antigo.
