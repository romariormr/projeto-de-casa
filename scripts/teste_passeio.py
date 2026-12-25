"""Percorre o passeio 360 inteiro pelas bolinhas, no computador e num celular simulado. Uso: python teste_passeio.py PASTA_SAIDA pasta_das_capturas   (Playwright e Chrome)"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
U = (Path(sys.argv[1]) / 'index.html').resolve().as_uri(); S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True); PR = "k=>PASSEIO.estado().pronto&&(!k||PASSEIO.estado().atual===k)"
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); err = []; pg = b.new_page(viewport=dict(width=1280, height=760)); pg.on('pageerror', lambda e: err.append(str(e))); pg.goto(U); pg.wait_for_function(PR, arg=''); Z = pg.evaluate('D.pontos'); k0 = pg.evaluate('PASSEIO.estado().atual'); visto, fila = {k0}, [k0]
    while fila:
        k = fila.pop(0)
        for i, v in enumerate(Z[k]['vai']):
            if v[0] in visto: continue
            pg.evaluate('k=>PASSEIO.ir(k)', k); pg.wait_for_function(PR, arg=k); pg.locator('#pontos button').nth(i).evaluate('b=>b.click()'); pg.wait_for_function(PR, arg=v[0]); visto.add(v[0]); fila.append(v[0]); pg.wait_for_timeout(120); pg.screenshot(path=S / f'{v[0]}.png')
    assert visto == set(Z), ('sem caminho até', set(Z) - visto); y = pg.evaluate('PASSEIO.estado().yaw'); pg.mouse.move(500, 400); pg.mouse.down(); pg.mouse.move(700, 420, steps=4); pg.mouse.up(); assert pg.evaluate('PASSEIO.estado().yaw') < y, 'arrastar não gira'
    m = b.new_context(viewport=dict(width=390, height=800), has_touch=True, is_mobile=True).new_page(); m.goto(U); m.wait_for_function(PR, arg=''); m.screenshot(path=S / 'celular.png'); assert m.evaluate('document.documentElement.scrollWidth') <= 392; b.close()
assert not err, err[:3]; print('PASSEIO OK', len(visto), 'pontos')
