"""Manobra por cálculo: carro como modelo de bicicleta, busca A* com marcha à frente e ré, pátio lotado. Uso: venv/python codigo/manobra.py patio.json [saida.json]
Sai de dentro da vaga (posição exata) até o corredor; entrar é o mesmo caminho ao contrário."""
import heapq, json, math, sys, time
import numpy as np, shapely
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union
CAR = dict(utilitario=(4.75, 1.90, 2.75, .95, 5.7), hatch=(4.00, 1.75, 2.55, .65, 5.2))      # comprimento, largura, entre-eixos, balanço traseiro, raio de giro na roda de fora: SUPOSTOS
def usa(n):
    global C, W, EE, TR, RMIN
    C, W, EE, TR, RG = CAR[n]; RMIN = math.sqrt(RG ** 2 - EE ** 2) - .8     # raio no meio do eixo traseiro
usa('utilitario')
FOLGA = .12
def corpo(x, y, t, f=0):
    x, y, t = map(np.asarray, (x, y, t)); c, s = np.cos(t), np.sin(t); u = [(-TR - f, -W / 2 - f), (C - TR + f, -W / 2 - f), (C - TR + f, W / 2 + f), (-TR - f, W / 2 + f)]
    return shapely.polygons(np.stack([np.stack([x + a * c - b * s, y + a * s + b * c], -1) for a, b in u], -2))
def busca(ini, fim, obst, dica, lim=60000, frente_so=False, az=None):
    """fim(x, y, t) -> bool; dica = ponto para a estimativa. Devolve lista (x, y, t, sentido)."""
    shapely.prepare(obst); ch = lambda x, y, t, g: (round(x / .15), round(y / .15), round(t / math.radians(4)) % 90, g); h = lambda x, y, t: max(math.hypot(x - dica[0], y - dica[1]), RMIN * (dt(t, az) - .17) if az is not None else 0)
    fila = [(h(*ini), 0, 0, ini, 0, None)]; visto = {}; cnt = 1; ps = .4; ks = [0, 1 / RMIN, -1 / RMIN, .5 / RMIN, -.5 / RMIN]; pais = []
    while fila and len(visto) < lim:
        f, _, g, (x, y, t), sen, pai = heapq.heappop(fila); k = ch(x, y, t, sen)
        if k in visto: continue
        visto[k] = 1; pais.append((x, y, t, sen, pai)); eu = len(pais) - 1
        if fim(x, y, t):
            r = []; i = eu
            while i is not None: r.append(pais[i][:4]); i = pais[i][4]
            return r[::-1]
        suc = []
        for s in ((1,) if frente_so else (1, -1)):
            for kk in ks:
                q = []; 
                for u in (.5, 1):
                    d = s * ps * u
                    q.append((x + d * math.cos(t), y + d * math.sin(t), t) if kk == 0 else (x + (math.sin(t + kk * d) - math.sin(t)) / kk, y - (math.cos(t + kk * d) - math.cos(t)) / kk, t + kk * d))
                suc.append((q, s, kk))
        pts = np.array([a for q, _, _ in suc for a in q]); ruim = shapely.intersects(obst, corpo(*pts.T, FOLGA)).reshape(-1, 2).any(1)
        for (q, s, kk), r in zip(suc, ruim):
            if r: continue
            g2 = g + ps * (1 if s == 1 else 1.1) + (4 if sen and s != sen else 0) + (.05 if kk else 0); heapq.heappush(fila, (g2 + h(*q[1]), cnt, g2, q[1], s, eu)); cnt += 1
    return None
trocas = lambda r: sum(1 for a, b in zip(r[1:], r[2:]) if a[3] != b[3])
varre = lambda r: unary_union(list(corpo(*np.array([a[:3] for a in r]).T)))
dt = lambda a, b: abs((a - b + math.pi) % (2 * math.pi) - math.pi)
NAR = {'x-': math.pi, 'x+': 0, 'd+': math.pi / 2}
def na_vaga(r, nariz, folga=.25):                      # pose do eixo traseiro com o carro parado de frente para o batente
    x0, y0, x1, y1 = r; f = C - TR
    return {'x-': (x0 + folga + f, (y0 + y1) / 2), 'x+': (x1 - folga - f, (y0 + y1) / 2), 'd+': ((x0 + x1) / 2, y1 - folga - f)}[nariz] + (NAR[nariz],)
def de_re(r, nariz, folga=.55):                        # traseira para o batente
    x0, y0, x1, y1 = r; return {'x-': (x0 + folga + TR, (y0 + y1) / 2), 'x+': (x1 - folga - TR, (y0 + y1) / 2), 'd+': ((x0 + x1) / 2, y1 - folga - TR)}[nariz] + (NAR[nariz] + math.pi,)
def parado(v): x, y, t = na_vaga(v['ret'], v['nariz']); return corpo(x, y, t)

SENT = dict(cima=math.pi / 2, baixo=-math.pi / 2, esq=math.pi)
def testa(ret, nariz, ob, az, eixo, mid, desvio=None):
    """Quatro manobras: entrar de frente ou de ré, e sair. Trocas = quantas vezes muda entre frente e ré."""
    cx, cy = (ret[0] + ret[2]) / 2, (ret[1] + ret[3]) / 2; s = (math.cos(az), math.sin(az)); r = {}
    for modo, ini in (('frente', na_vaga(ret, nariz)), ('re', de_re(ret, nariz))):
        for nome, sn in (('entrar', -1), ('sair', 1)):
            def fim(x, y, t):
                if desvio and sn > 0 and dt(t, -math.pi / 2) < math.radians(10) and desvio[0] + 1.2 < x < desvio[1] - 1.2 and y < desvio[2]: return True      # fundo: sair já virando para o corredor de saída
                return dt(t, az) < math.radians(10) and abs((y if eixo == 'x' else x) - mid) < 1.8 and ((x - cx) * s[0] + (y - cy) * s[1]) * sn > .3
            c = busca(ini, fim, ob, (cx + s[0] * sn * 3 if eixo == 'x' else mid, mid if eixo == 'x' else cy + s[1] * sn * 3), 70000, az=None if desvio and sn > 0 else az)
            r[f'{nome} de {modo}' if nome == 'entrar' else f'sair ({modo})'] = None if c is None else dict(trocas=trocas(c), folga=round(min(ob.distance(b) for b in corpo(*np.array([a[:3] for a in c]).T)), 2), m=round(.4 * (len(c) - 1), 1), caminho=[[round(q, 2) for q in a] for a in c])
    return r
def fixos(P):
    L, F = P['lote']; Q = P['patio']
    return unary_union([box(*r) for r in Q['verde']] + [box(*r) for r in P['motos']] + [box(*Q['guarita'])] + [box(x - .1, d - .1, x + .1, d + .1) for x, d, _ in Q['postes']] + [box(-1, 0, 0, F), box(L, 0, L + 1, F), box(0, F, L, F + 1), box(17, 0, 19, Q['corredores']['travessia'][2])])
def uma(a):
    P, i, carro_ = a; usa(carro_); VG = P['vagas']; v = VG[i]; K = P['patio']['corredores']; ob = unary_union([fixos(P)] + [parado(q) for q in VG if q['n'] != v['n']]); cx = (v['ret'][0] + v['ret'][2]) / 2
    q = (math.pi, 'x', sum(K['travessia'][2:]) / 2) if v['nariz'] == 'd+' else (math.pi / 2, 'd', sum(K['entrada'][:2]) / 2) if cx > 18 else (-math.pi / 2, 'd', sum(K['saida'][:2]) / 2)
    return dict(n=v['n'], tipo=v['tipo'], carro=carro_, **testa(v['ret'], v['nariz'], ob, *q, *([(*K['saida'][:2], 41.5)] if v['nariz'] == 'd+' and v['ret'][0] < 12 else [])))
def generica(a):
    A, lv, carro_ = a; usa(carro_); ob = unary_union([parado(dict(ret=(A + 0, k * lv, A + 5, (k + 1) * lv), nariz='x+')) for k in range(-4, 5) if k] + [parado(dict(ret=(-5, k * lv, 0, (k + 1) * lv), nariz='x-')) for k in range(-4, 5)] + [box(-6, -30, -5, 30), box(A + 5, -30, A + 6, 30)])
    return a, testa((A, 0, A + 5, lv), 'x+', ob, math.pi / 2, 'd', A / 2)
if __name__ == '__main__':
    from multiprocessing import Pool
    T0 = time.time(); curto = lambda r: {k: (w['trocas'], w['folga']) if w else None for k, w in r.items() if isinstance(w, dict) or w is None}
    with Pool(max(2, __import__('os').cpu_count() - 3)) as pool:
        if sys.argv[1] == 'tabela':
            for a, r in pool.imap(generica, [(A, lv, c) for c in CAR for lv in (2.4, 2.5, 2.7) for A in (5.0, 5.5, 6.0, 6.5)]): print(a, curto(r), flush=True)
        else:
            P = json.load(open(sys.argv[1], encoding='utf-8')); R = []
            for r in pool.imap(uma, [(P, i, c) for c in CAR for i in range(len(P['vagas']))]): R.append(r); print(r['n'], r['tipo'], r['carro'], curto({k: w for k, w in r.items() if ' ' in k}), flush=True)
            json.dump(R, open(sys.argv[2], 'w'))
            for c in CAR:
                for k in [k for k in R[0] if ' ' in k]: n = [str(r[k]['trocas']) if r[k] else 'NÃO' for r in R if r['carro'] == c]; print(c, '|', k, {t: n.count(t) for t in sorted(set(n))}, '| menor folga', min(r[k]['folga'] for r in R if r['carro'] == c and r[k]))
    print('%.0fs' % (time.time() - T0))
