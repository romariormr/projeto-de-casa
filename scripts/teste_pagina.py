"""Abre a página do dia no Chrome e confere: sem erro, todo dia e toda chuva funcionam, ninguém atravessa parede, nada estoura no celular.
Uso: python teste_pagina.py pagina.html pasta_das_capturas   (precisa de playwright e Chrome)"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
U = Path(sys.argv[1]).resolve().as_uri(); S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); err = []; pg = b.new_page(viewport=dict(width=1280, height=1000)); sem = []; pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
    pg.goto(U); pg.wait_for_function('()=>window.PRONTO'); sem = pg.evaluate('D.sem_passagem||[]'); n = pg.locator('#dias button').count(); fora = []
    for i in range(n):
        pg.locator('#dias button').nth(i).click()
        fora += pg.evaluate("""()=>{const r=[];for(let k=0;k<1440;k+=1){m=k;for(const n in G()){const w=onde(n),p=D.pisos.find(p=>p.id==w.piso);if(!w.anda)continue;if(w.rota.some(s=>s.piso=='escada'))continue;for(const q of p.paredes)if(w.x>q[0]+.02&&w.x<q[2]-.02&&w.d>q[1]+.02&&w.d<q[3]-.02)r.push([dia,n,k,w.x,w.d])}}m=1115;quadro();return r}""")
        pg.wait_for_timeout(80); pg.screenshot(path=S / f'dia{i}.png')
    for i in range(pg.locator('#trs button').count()): pg.locator('#trs button').nth(i).click()
    pg.locator('#ap').click(); pg.locator('summary').click(); pg.locator('#play').click(); a = pg.evaluate('m'); pg.wait_for_timeout(400); assert pg.evaluate('m') > a, 'não toca'; pg.locator('#play').click(); pg.screenshot(path=S / 'inteira.png', full_page=True)
    c = b.new_context(viewport=dict(width=390, height=800), is_mobile=True, has_touch=True, color_scheme='dark').new_page(); c.goto(U); c.wait_for_function('()=>window.PRONTO'); lg = c.evaluate('document.documentElement.scrollWidth'); c.screenshot(path=S / 'celular.png'); b.close()
assert not sem, ('alguém não consegue chegar', sem); assert not err, err[:3]; assert not fora, ('atravessou parede', len(fora), fora[:5]); assert lg <= 392, ('largo no celular', lg); print('PÁGINA OK', n, 'dias')
