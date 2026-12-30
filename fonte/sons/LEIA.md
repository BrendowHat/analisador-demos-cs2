# Sons do CS2

Gera `busca/sons.bin` a partir de cópias dos `.vpk` do jogo (só leitura). Precisa de `pip install keyvalues3`, `npm i meshoptimizer` e `ffmpeg`. Os caminhos no começo dos scripts são os da máquina onde foram usados.

1. `eventos.py`: eventos de som (`weapons.json`, `footsteps.json`, `player.json`)
2. `cl.py`: instante de cada som nas animações de arma (`clipes.json`)
3. `chao.mjs`: materiais do chão de cada mapa 3D (`chao_bruto.json`)
4. `sup.py`: tipo de passo de cada material (`chaomat.json`)
5. `chao.py`: grade do chão, em células de 32 unidades (`chao.pk`)
6. `sons.py`: junta tudo em `sons.bin`
7. `impacto.py`: acrescenta os sons da bala na parede, no corpo e da cápsula no chão

`pak.py`, `kv.py`, `quer.py`, `sel.py` e `pre.py` são usados pelos outros.

Formato: u32 versão, u32 tamanho do cabeçalho, cabeçalho JSON em gzip, grade do chão em gzip (`gz` bytes) e os mp3. Ao trocar o arquivo, suba o `?v=` em `fonte/som.js`, `index.html` e `lineups.html`.
