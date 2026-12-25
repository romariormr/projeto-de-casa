"""Anda pela casa 3D no computador e num celular simulado. Uso: python teste_andar.py andar.html pasta_das_capturas   (Playwright e Chrome)"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
U = Path(sys.argv[1]).resolve().as_uri(); S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True); EST = '[CASA.E.x,CASA.E.d,CASA.E.yaw,CASA.E.pit]'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--use-angle=d3d11'] if sys.platform == 'win32' else []); err = []; pg = b.new_page(viewport=dict(width=1280, height=760)); pg.on('pageerror', lambda e: err.append(str(e))); pg.goto(U); pg.wait_for_function('()=>window.CASA?.pronto'); n = pg.evaluate('DADOS.inicio.length')
    for i in range(n): pg.evaluate('i=>CASA.vai(i)', i); assert not pg.evaluate('CASA.bate(CASA.E.x,CASA.E.d)'), ('começa dentro de algo', i); pg.wait_for_timeout(250); pg.screenshot(path=S / f'{i}.png')
    pg.evaluate('CASA.vai(0)'); a = pg.evaluate(EST); pg.keyboard.down('KeyW'); pg.wait_for_timeout(700); pg.keyboard.up('KeyW'); c = pg.evaluate(EST); assert abs(c[0] - a[0]) + abs(c[1] - a[1]) > .5, 'teclado não anda'
    pg.evaluate("i=>{CASA.vai(i);CASA.K.ShiftLeft=1;CASA.K.KeyW=1}", 1)
    for k in range(24): pg.evaluate('k=>{CASA.E.yaw=k*.8}', k); pg.wait_for_timeout(130); assert not pg.evaluate('CASA.bate(CASA.E.x,CASA.E.d)'), 'atravessou parede'
    ctx = b.new_context(viewport=dict(width=390, height=844), has_touch=True, is_mobile=True, device_scale_factor=2); m = ctx.new_page(); m.on('pageerror', lambda e: err.append(str(e))); m.goto(U); m.wait_for_function('()=>window.CASA?.pronto'); q = ctx.new_cdp_session(m); t = lambda y, *f: q.send('Input.dispatchTouchEvent', dict(type=y, touchPoints=[dict(x=x, y=z, id=i) for i, x, z in f]))
    def arrasta(x0, y0, x1, y1):
        t('touchStart', (0, x0, y0))
        for i in range(1, 7): t('touchMove', (0, x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * i / 6)); m.wait_for_timeout(16)
        m.wait_for_timeout(400); t('touchEnd'); m.wait_for_timeout(120)
    m.evaluate('CASA.vai(0)'); a = m.evaluate(EST); arrasta(240, 400, 340, 400); c = m.evaluate(EST); assert c[2] < a[2] - .3, 'arrastar para a direita tem de olhar para a direita'; arrasta(300, 400, 300, 330); assert m.evaluate(EST)[3] > c[3] + .1, 'arrastar para cima tem de olhar para cima'
    m.evaluate('CASA.vai(0)'); a = m.evaluate(EST); arrasta(80, 620, 80, 560); c = m.evaluate(EST); assert abs(c[0] - a[0]) + abs(c[1] - a[1]) > .3, 'círculo não anda'
    m.evaluate('CASA.vai(1);CASA.E.pit=-.5'); m.wait_for_timeout(200); a = m.evaluate(EST); m.touchscreen.tap(195, 500); m.wait_for_timeout(100); m.screenshot(path=S / 'celular.png'); m.wait_for_function('()=>!CASA.E.alvo', timeout=15000); c = m.evaluate(EST); assert abs(c[0] - a[0]) + abs(c[1] - a[1]) > .15, 'tocar no chão não anda'; assert m.evaluate('document.documentElement.scrollWidth') <= 392; b.close()
assert not err, err[:3]; print('ANDAR OK', n, 'lugares')
