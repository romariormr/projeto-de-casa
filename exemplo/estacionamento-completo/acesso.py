"""Entrada, volta interna e saída: caminho do carro pela rua, área varrida, conflito entre quem entra e quem sai, fila na cancela. Uso: venv/python codigo/acesso.py patio.json"""
import json, math, sys
import numpy as np, manobra as M
from shapely.geometry import box
from shapely.ops import unary_union
P = json.load(open(sys.argv[1], encoding='utf-8')); Q = P['patio']; L, F = P['lote']; e, s = Q['faixas']['entrada'], Q['faixas']['saida']; ru0, ru1 = Q['rua']; ok = True
fix = unary_union([M.fixos(P)] + [M.parado(v) for v in P['vagas']]); calc = [box(-20, ru1, s[0] - .5, -.0), box(s[1] + .5, ru1, e[0] - .5, 0), box(e[1] + .5, ru1, L + 20, 0)]      # rebaixo com abas de 0,50 m
meio = (ru0 + ru1) / 2; contra = box(-30, ru0 - 5, L + 30, meio)      # não pode invadir a outra mão
ob = unary_union([fix, *calc, contra]); PI = math.pi; vias = {}
xe, xs, yr = sum(e) / 2, sum(s) / 2, (meio + ru1) / 2; ce, cs = Q['cancelas']['entrada'], Q['cancelas']['saida']
for carro in M.CAR:
    M.usa(carro); f = M.C - M.TR
    def ida(ini, alvo, az, tol, nome):
        r = M.busca(ini, lambda x, y, t: M.dt(t, az) < math.radians(8) and abs(x - alvo[0]) < tol[0] and abs(y - alvo[1]) < tol[1], ob, alvo, 80000, True, az)
        if r is None: print(carro, nome, 'NÃO PASSA só para a frente'); return None
        b = M.corpo(*np.array([a[:3] for a in r]).T); print(carro, nome, 'passa sem ré; menor folga %.2f m' % min(ob.distance(q) for q in b)); vias[carro, nome] = M.varre(r); return r
    ida((xe + 12, yr, PI), (xe, ce - .3 - f), PI / 2, (.6, .5), 'rua -> cancela de entrada')
    ida((xe, ce - .3 - f, PI / 2), (27, 30), PI / 2, (.8, .6), 'cancela -> corredor')
    ida((27, 33, PI / 2), (18, 40.7), PI, (1, .9), 'corredor de entrada -> travessia'); ida((20, 40.7, PI), (9, 30), -PI / 2, (.9, 1), 'travessia -> corredor de saída')
    ida((9, 20, -PI / 2), (xs, cs + .3 + f), -PI / 2, (.6, .5), 'corredor -> cancela de saída'); ida((xs, cs - f, -PI / 2), (xs - 9, yr), PI, (1, .5), 'saída -> rua (à direita)')
    a, b = vias.get((carro, 'rua -> cancela de entrada')), vias.get((carro, 'saída -> rua (à direita)'))
    if a and b: print(carro, 'área comum entre quem entra e quem sai: %.2f m²; distância %.1f m' % (a.intersection(b).area, a.distance(b)))
# fila na cancela: chegada ao acaso (M/M/1)
vg = len(P['vagas']); C = 4.75; cabe = int((ce - .3 + .8) // (C + .8)); print('carros que esperam dentro do lote, antes da cancela:', cabe)
for nome, hora in (('comum, 40 % das vagas por hora', .4 * vg), ('pico, 100 % por hora', vg), ('evento, tudo em 30 min', 2 * vg)):
    for t in (8, 15): r = hora * t / 3600; print(f'{nome}: {hora:.0f} carros/h, {t} s na cancela: uso {r:.0%}, fila na calçada em {r ** (cabe + 1):.1%} do tempo')
