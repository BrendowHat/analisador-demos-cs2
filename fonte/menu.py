# menu igual em todas as páginas; a marca leva ao início
import re
import os
CSS=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'menu.css')).read().strip()
def menu(cur=None):
    c=lambda k:' aria-current="page"' if k==cur else ''
    return f'<nav class="mnu" aria-label="Site"><a class="casa" href="./"{c("casa")} aria-label="Analisador CS2, início"><svg viewBox="0 0 26 26" aria-hidden="true"><path fill="#ffe100" d="M0 0h26v26H0z"/><path d="M13 4v6M13 16v6M4 13h6M16 13h6" stroke="#0b0b0d" stroke-width="3" fill="none"/></svg><span>Analisador CS2</span></a><a href="./#demos"{c("demos")}>Demos</a><a href="lineups.html"{c("lineups")}>Lineups</a><a href="estrategias.html"{c("estrategias")}>Estratégias</a><a href="cs2.html"{c("cs2")}><span class="lg">Ligar com o </span>CS2</a></nav>'
def poe(h):
    h=h.replace('@@MENUCSS@@',CSS);return re.sub(r'@@MENU:(\w+)@@',lambda m:menu(m[1]),h)
