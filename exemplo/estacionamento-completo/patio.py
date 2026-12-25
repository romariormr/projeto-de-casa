"""Estacionamento rotativo inventado em Uberlândia-MG. Fonte única das medidas. Uso: python codigo/patio.py patio.json
Eixos da skill: x da divisa esquerda para a direita, d da rua para os fundos, y para cima (m). Tudo aqui é SUPOSTO, menos a equação de chuva."""
import json, os, sys, random
SK = os.path.join(os.environ.get('SKILL') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'), 'scripts'); sys.path.insert(0, SK)
from premodelo import Planta, pontos
L, F, M = 36, 50, .15
V, C = 2.5, 5.0                       # vaga
ED, EE = (24, 30), (6, 12)            # corredor de entrada (direita, sobe) e de saída (esquerda, desce)
D0, DT, DF = 11.5, 37.7, 43.7         # começo das fileiras, corredor de travessia DT..DF
LE, LS = (24, 28), (8, 12)            # faixa de entrada e de saída junto à rua
BAR_E, BAR_S = 10.9, 8.0              # cancelas
RUA = (-11.5, -2.5)                   # rua de 9 m, calçada de 2,5 m
random.seed(7); p = Planta('terreo', 'Pátio', pe=2.6); vagas, carros, textos, tubos, estr, arv = [], [], [], [], [], []
verde, grama_bloco = [], []
def piso(r, m, t=0, h=.10): p.bloco(r[0], r[1], r[2], r[3], t - h, t, m)
def jardim(*r): verde.append(list(r)); piso(r, 'grama', .06, .2); [piso(q, 'guia', .12, .25) for q in ((r[0], r[1], r[2], r[1] + .1), (r[0], r[3] - .1, r[2], r[3]), (r[0], r[1] + .1, r[0] + .1, r[3] - .1), (r[2] - .1, r[1] + .1, r[2], r[3] - .1))]
def arvore(x, d, h=5.5): p.movel(x - .1, d - .1, x + .1, d + .1, 2.4, 'tronco'); p.blocos[-1]['troca'] = 'jacaranda_tree'; p.bloco(x - 1.7, d - 1.7, x + 1.7, d + 1.7, 2.3, h - 1, 'folha', troca='jacaranda_tree'); p.modelo('jacaranda_tree', x, d, random.randrange(360), alt=h); arv.append([x, d])
def tinta(x0, d0, x1, d1, m='pintura', t=.004): p.bloco(x0, d0, x1, d1, t - .01, t, m)
def carro(v):
    x0, d0, x1, d1 = v['ret']; m = .3; w = 1.82; c = 4.4; a = dict(x=(x0 + x1) / 2, d=(d0 + d1) / 2)
    k = len(p.blocos); h = (c / 2, w / 2) if v['nariz'][0] == 'x' else (w / 2, c / 2); p.carro(a['x'] - h[0], a['d'] - h[1], a['x'] + h[0], a['d'] + h[1]); p.moveis.pop()
    for b in p.blocos[k:]: b['parte'] = 'carro'
    carros.append(dict(**a, giro={'d+': 180, 'd-': 0, 'x+': 90, 'x-': 270}[v['nariz']], cor=random.choice(['branco', 'branco', 'prata', 'prata', 'cinza', 'preto', 'vermelho', 'azulc']), suv=random.random() < .45))
def vaga(x0, d0, x1, d1, nariz, tipo='comum', eco=False):
    n = len(vagas) + 1; v = dict(n=n, x=x0, d=round(d0, 2), acessivel=tipo == 'pcd', tipo=tipo, ret=[round(q, 3) for q in (x0, d0, x1, d1)], nariz=nariz); vagas.append(v); r = v['ret']
    if eco: grama_bloco.append(r); piso(r, 'concregrama', 0)
    e = .05; cor = {'pcd': 'pintura', 'idoso': 'pintura', 'eletrico': 'verdet'}.get(tipo, 'pintura')
    ls = [(x0, d0 - e, x1, d0 + e), (x0, d1 - e, x1, d1 + e)] if nariz[0] == 'x' else [(x0 - e, d0, x0 + e, d1), (x1 - e, d0, x1 + e, d1)]
    for q in ls: tinta(*q, cor)
    b = {'x-': (x0 + .65, d0 + .4, x0 + .8, d1 - .4), 'x+': (x1 - .8, d0 + .4, x1 - .65, d1 - .4), 'd+': (x0 + .4, d1 - .8, x1 - .4, d1 - .65)}[nariz]; p.bloco(*b, 0, .1, 'amarelo')      # batente de roda
    cx, cd = {'x-': (x1 - .55, (d0 + d1) / 2), 'x+': (x0 + .55, (d0 + d1) / 2), 'd+': ((x0 + x1) / 2, d0 + .55)}[nariz]; textos.append(dict(t=str(n), x=cx, d=cd, h=.55, giro={'x-': 90, 'x+': 270, 'd+': 0}[nariz]))
    if tipo in ('pcd', 'idoso', 'eletrico'):
        m = {'pcd': 'azul', 'idoso': 'azul', 'eletrico': 'verdet'}[tipo]; mx, md = (x0 + x1) / 2, (d0 + d1) / 2; tinta(mx - .6, md - .6, mx + .6, md + .6, m, .006); textos.append(dict(t={'pcd': 'PCD', 'idoso': 'IDOSO', 'eletrico': 'EV'}[tipo], x=mx, d=md, h=.36 if tipo == 'idoso' else .5, giro={'x-': 90, 'x+': 270, 'd+': 0}[nariz]))
    return v
def seta(x, d, dir, t=2.6):
    for k in range(9):
        a = .9 * k / 9; w = .42 * (1 - k / 9); u = {'d+': (x - w, d + t / 2 - .9 + a, x + w, d + t / 2 - .8 + a), 'd-': (x - w, d - t / 2 + .8 - a, x + w, d - t / 2 + .9 - a), 'x-': (x - t / 2 + .8 - a, d - w, x - t / 2 + .9 - a, d + w)}[dir]; tinta(*u)
    q = {'d+': (x - .09, d - t / 2, x + .09, d + t / 2 - .9), 'd-': (x - .09, d - t / 2 + .9, x + .09, d + t / 2), 'x-': (x - t / 2 + .9, d - .09, x + t / 2, d + .09)}[dir]; tinta(*q); setas.append([x, d, dir, t])
setas, zebras = [], []
def zebra(x0, d0, x1, d1):
    zebras.append([x0, d0, x1, d1]); k = 0
    if x1 - x0 > d1 - d0:
        while x0 + k + .4 <= x1: tinta(x0 + k, d0, x0 + k + .45, d1); k += .9
    else:
        while d0 + k + .4 <= d1: tinta(x0, d0 + k, x1, d0 + k + .45); k += .9
# --- terreno e pisos
for q in ((0, 0, M, F), (L - M, 0, L, F), (M, F - M, L - M, F)): p.parede(*q, m='muro', alt=2.2)
ASF = [(EE[0], D0, EE[1], DF), (ED[0], D0, ED[1], DF), (EE[1], DT, ED[0], DF), (LS[0], 0, LS[1], D0), (LE[0], 0, LE[1], D0), (EE[0], D0 - 1.0, LS[0], D0), (LE[1], D0 - 1.0, ED[1], D0)]
for q in ASF: piso(q, 'asfalto')
piso((30, DT, L - M - .35, 48.7), 'asfalto')                                     # bolsão de motos
# base sob tudo, para não sobrar fresta preta
for q in ((0, 0, L, F, -.2, -.105),): p.bloco(*q, 'concreto')
for q in ((M, 0, 8, .3), (12, 0, 17, .3), (19, 0, 24, .3), (28, 0, L - M, .3)): piso(q, 'calcada', .02)
# rua, calçada
piso((-40, RUA[0], L + 40, RUA[1]), 'asfalto', -.10, .01)
for a, b in ((-40, LS[0]), (LS[1], LE[0]), (LE[1], L + 40)): piso((a, RUA[1], b, -.0), 'calcada', .02, .3)
for a, b in (LS, LE): piso((a, RUA[1], b, 0), 'calcada', -.03, .2); tinta(a, -.35, b, -.05, 'pintura', -.02)
for x in range(-36, 72, 4): p.bloco(x, -7.05, x + 2, -6.95, -.1, -.092, 'amarelo')
# fileiras
for k in range(5): vaga(1, D0 + k * V, 6, D0 + (k + 1) * V, 'x-', eco=True)
I1 = D0 + 5 * V
for k in range(5): vaga(1, I1 + 1.2 + k * V, 6, I1 + 1.2 + (k + 1) * V, 'x-', eco=True)
jardim(1, I1 + .15, 5.2, I1 + 1.05); arvore(2.6, I1 + .6)
vaga(12, D0, 17, D0 + V, 'x+', 'pcd'); vaga(12, D0 + V + 1.2, 17, D0 + 2 * V + 1.2, 'x+', 'pcd'); FX = (12, D0 + V, 17, D0 + V + 1.2)
for k in range(9): tinta(12.1 + k * .55, FX[1] + .1, 12.35 + k * .55, FX[3] - .1, 'azul')
P1 = D0 + 2 * V + 1.2
for k in range(7): vaga(12, P1 + 1.2 + k * V, 17, P1 + 1.2 + (k + 1) * V, 'x+')
P2 = P1 + 1.2 + 7 * V; jardim(12.8, P2 + .2, 17, DT - .2); arvore(14.5, (P2 + DT) / 2)
for k in range(5): vaga(19, D0 + k * V, 24, D0 + (k + 1) * V, 'x-', 'idoso' if k < 3 else 'eletrico')
for k in range(5): vaga(19, I1 + 1.2 + k * V, 24, I1 + 1.2 + (k + 1) * V, 'x-')
for k in range(5): vaga(30, D0 + k * V, 35, D0 + (k + 1) * V, 'x+', eco=True)
for k in range(5): vaga(30, I1 + 1.2 + k * V, 35, I1 + 1.2 + (k + 1) * V, 'x+', eco=True)
jardim(30.8, I1 + .15, 35, I1 + 1.05); arvore(33.4, I1 + .6)
for k in range(5): vaga(6 + k * V, DF, 6 + (k + 1) * V, DF + C, 'd+', eco=True)
XR = 6 + 5 * V; jardim(XR + .15, DF + .8, XR + 1.05, DF + C); arvore(XR + .6, DF + 3.4)
for k in range(4): vaga(XR + 1.2 + k * V, DF, XR + 1.2 + (k + 1) * V, DF + C, 'd+', eco=True)
FE = XR + 1.2 + 4 * V
piso((12, D0 - .3, 17, DT), 'asfalto'); piso((19, D0 - .3, 24, DT), 'asfalto')
for q in ((1, I1, 6, I1 + 1.2), (30, I1, 35, I1 + 1.2), (XR, DF, XR + 1.2, DF + C)): piso(q, 'calcada', .002)
# caminho de pedestre: calçada -> guarita -> meio das fileiras
for q in ((17, 0, 19, DT), (19, 4.6, 19.8, 8.2)): piso(q, 'calcada', .015, .12)
for q in ((12, P1, 17, P1 + 1.2), (19, I1, 24, I1 + 1.2)): piso(q, 'calcada', .015, .12)
zebra(6, P1, 12, P1 + 1.2); zebra(24, I1, 30, I1 + 1.2); zebra(17, DT, 19, DF)
# jardins
jardim(M, .3, 8, D0 - 1); jardim(28, .3, L - M, D0 - 1); jardim(12, .3, 17, D0 - .3); jardim(19, .3, 24, 4.5); jardim(19, 8.3, 24, D0 - .3)
jardim(M, D0 - 1, 1, DT); jardim(35, D0 - 1, L - M, DT); jardim(M, DT, 5.4, F - M); piso((5.4, DT, 6, DF + C), 'asfalto'); jardim(5.42, DF + C, 6, F - M); jardim(6, DF + C, FE, F - M); jardim(FE + .02, 48.7, L - M, F - M); jardim(35.5, DT, L - M, 48.7)
CHUVA_J = [M, DT, 5.4, F - M]
for x, d, h in ((4, 5.5, 6.5), (31.8, 4.5, 6.5), (31.8, 8.6, 5.5), (14.2, 10.6, 5.5), (3, 41, 6.5), (3, 46.5, 6)): arvore(x, d, h)
for x in (1.5, 6, 13, 19.9, 21.4, 22.9, 29.5, 34): p.modelo('shrub_03', x, 1.3, 0, larg=1.6, y=.06)
# guarita
G = (19.8, 4.6, 23.2, 8.2); W = p.parede
W(G[0], G[1], G[2], G[1] + .15, [(21, 21.6, 1.7, 2.2, 'janela')], 'externa'); W(G[0], G[3] - .15, G[2], G[3], [(20.4, 22.6, .9, 2.1, 'janela')], 'externa')
W(G[0], G[1] + .15, G[0] + .15, G[3] - .15, [(5.0, 5.8, 0, 2.1, 'porta'), (6.2, 7.0, 0, 2.1, 'porta'), (7.15, 7.95, 1, 2.1, 'janela')], 'externa'); W(G[2] - .15, G[1] + .15, G[2], G[3] - .15, [(6.4, 7.8, .9, 2.1, 'janela')], 'externa'); W(G[0] + .15, 5.95, G[2] - .15, 6.1)
piso((G[0], G[1], G[2], G[3]), 'piso', .02, .2); p.bloco(G[0] - .7, G[1] - .5, G[2] + .7, G[3] + .5, 2.6, 2.78, 'teto', 'cobertura'); p.movel(20.6, 7.45, 22.4, 8.0, .75, 'madeira'); p.movel(22.3, 5.3, 22.8, 5.9, .42, 'louca')
# placa da entrada
p.movel(23.2, 1.0, 23.35, 1.15, 2.5, 'metal'); p.bloco(22.78, 1.02, 23.78, 1.13, 2.5, 3.5, 'azul')
# cancelas, totens, postes, bicicletas, motos
def cancela(x, d, x1): p.movel(x - .18, d - .18, x + .18, d + .18, 1.05, 'amarelo'); p.bloco(x + .18, d - .04, x1, d + .04, .92, 1.02, 'vermelho'); p.solidos.append([x, d - .05, x1, d + .05])
cancela(23.72, BAR_E, 27.7); cancela(12.28 - .56 + .56, BAR_S, 12.29 + .2); p.bloco(8.2, BAR_S - .04, 12.1, BAR_S + .04, .92, 1.02, 'vermelho'); p.solidos.append([8.2, BAR_S - .05, 12.1, BAR_S + .05])
p.movel(23.55, 9.3, 23.85, 9.6, 1.35, 'metal'); p.movel(12.15, 9.2, 12.45, 9.5, 1.35, 'metal')
postes = [(17.12, 11.2, 2), (17.12, 24.6, 2), (17.12, 37.4, 2), (.6, 18, 1), (.6, 31, 1), (35.4, 18, 1), (35.4, 31, 1), (16.5, 1.0, 1)]
for i, (x, d, n) in enumerate(postes):
    p.movel(x - .06, d - .06, x + .06, d + .06, 6, 'metal'); estr.append(dict(n=f'base do poste {i + 1}', tipo='sapata', c=[x - .25, d - .25, x + .25, d + .25, -1.0, 0]))
    for s in ((-1, 1) if n == 2 else (1,) if x < 1 or x == 16.5 else (-1,)): p.bloco(*sorted((x, x + s * 1.1))[:1], d - .04, sorted((x, x + s * 1.1))[1], d + .04, 5.9, 5.97, 'metal'); p.bloco(x + s * 1.1 - .3, d - .13, x + s * 1.1 + .3, d + .13, 5.82, 5.9, 'luz')
for k in range(5): q = 12.6 + k * .8; p.solidos.append([q, 3.0, q + .05, 3.9]); p.moveis.append([q, 3.0, q + .05, 3.9]); p.bloco(q, 3.0, q + .05, 3.05, .07, .8, 'metal'); p.bloco(q, 3.85, q + .05, 3.9, .07, .8, 'metal'); p.bloco(q, 3.0, q + .05, 3.9, .75, .8, 'metal')
piso((12.3, 2.6, 16.8, 4.6), 'calcada', .07, .1)
motos = [[33.0, 38.2 + k, 35.4, 39.2 + k] for k in range(10)]
for k, r in enumerate(motos): tinta(r[0], r[1] - .04, r[2], r[1] + .04); textos.append(dict(t=f'M{k + 1}', x=r[0] + .3, d=r[1] + .5, h=.3, giro=270))
tinta(33, 48.16, 35.4, 48.24)
for s in ((27, 15, 'd+'), (27, 29.5, 'd+'), (26, 5, 'd+'), (21, 40.7, 'x-'), (12.5, 40.7, 'x-'), (9, 33, 'd-'), (9, 21.5, 'd-'), (10, 4, 'd-')): seta(*s)
tinta(8.2, 1.0, 11.8, 1.4); textos.append(dict(t='PARE', x=10, d=2.2, h=.7, giro=180))
# carros parados: cerca de 60 %
for v in vagas:
    if random.random() < .6: carro(v)
motos_cheias = [r for r in motos if random.random() < .6]
for r in motos_cheias: p.solidos.append([r[0] + .2, r[1] + .25, r[2] - .2, r[3] - .25]); p.bloco(r[0] + .3, r[1] + .4, r[2] - .3, r[3] - .4, .3, .95, 'preto', 'moto')
# drenagem: canaleta com grelha no eixo de cada corredor -> tubo -> caixa de retenção sob o jardim da frente -> galeria da rua
CX = (12.6, 4.7, 16.7, 9.6)
Y0 = -.30; y = lambda d: round(Y0 - .01 * (DF - .5 - d), 3)
for x in (9, 27): p.bloco(x - .1, 9.8 if x == 9 else 11.9, x + .1, DF - .5, -.02, .003, 'grelha')
tubos += [dict(n='canaleta esquerda', s='chuva', dn=300, p=[[9, DF - .5, y(DF - .5)], [9, 9, y(9)]]), dict(n='canaleta direita', s='chuva', dn=300, p=[[27, DF - .5, y(DF - .5)], [27, 9, y(9)]]),
          dict(n='tubo da esquerda até a caixa', s='chuva', dn=300, p=[[9, 9, y(9)], [CX[0], 8.5, y(9) - .045]]), dict(n='tubo da direita até a caixa', s='chuva', dn=300, p=[[27, 9, y(9)], [CX[2], 9.0, round(y(9) - .11, 3)]]),
          dict(n='saída da caixa para a galeria', s='chuva', dn=200, p=[[14.5, CX[1], -1.75], [14.5, -3.2, -1.86]]),
          dict(n='saída do jardim de chuva', s='chuva', dn=150, p=[[5.3, 40.7, -.25], [9, 40.7, -.32]])]
fy = float(os.environ.get('PROF_FIO', '-.95'))
qd = [22.9, 7.9, fy]
rotas = dict(meio=[[qd[0], qd[1], fy], [18.5, 8.9, fy], [18.5, 37.4, fy]], esquerda=[[18.5, 18.3, fy], [.95, 18.3, fy], [.95, 31, fy]], direita=[[18.5, 24.6, fy], [35.05, 24.6, fy], [35.05, 31, fy]], direita2=[[35.05, 24.6, fy], [35.05, 18, fy]], cancelas=[[qd[0], qd[1], fy], [23.72, 10.7, fy]], saida=[[18.5, 9.8, fy], [12.3, 9.8, fy], [12.3, 8.3, fy]])
tubos += [dict(n='eletroduto ' + k, s='fio', dn=50, p=v) for k, v in rotas.items()]
estr.append(dict(n='radier da guarita', tipo='sapata', c=[G[0], G[1], G[2], G[3], -.25, 0])); estr.append(dict(n='caixa de retenção', tipo='sapata', c=[CX[0] + .15, CX[1] + .15, CX[2] - .35, CX[3] - .15, -1.9, -.4]))
def area(rs):                                        # união de retângulos, sem contar duas vezes
    xs = sorted({r[i] for r in rs for i in (0, 2)}); ds = sorted({r[i] for r in rs for i in (1, 3)}); return sum((b - a) * (e - c) for a, b in zip(xs, xs[1:]) for c, e in zip(ds, ds[1:]) if any(r[0] <= a and r[2] >= b and r[1] <= c and r[3] >= e for r in rs))
av, ag = area(verde), area(grama_bloco); av -= 4.5 * 2.0; tot = L * F; ai = tot - av - ag
eq = round(.95 * ai + .55 * ag + .15 * av, 1)       # coeficientes de escoamento SUPOSTOS
K, B, Cc = 330.4083, .1452, .6164; alt = {f'{T} anos': {str(t): round(K * T ** B / t ** Cc * t / 60, 1) for t in (5, 10, 15, 20, 30, 45, 60)} for T in (10, 25, 100)}
c = lambda n, *r: dict(nome=n, piso='terreo', ret=list(r))
com = [c('Guarita', 19.95, 6.1, 23.05, 8.05), c('WC de serviço', 19.95, 4.75, 23.05, 5.95), c('Corredor de entrada', 24, D0, 30, DT), c('Corredor de saída', 6, D0, 12, DT), c('Travessia', 6, DT, 30, DF), c('Caminho de pedestre', 17, 0, 19, DT), c('Motos', 30, DT, 35.5, 48.7), c('Jardim de chuva', *CHUVA_J)]
o = dict(nome='Pátio Cerrado: estacionamento rotativo (cliente e terreno inventados)', subtitulo='Uberlândia-MG, lote suposto de 36 x 50 m. É estudo.', fontes='Terreno, norte, solo e regras: SUPOSTOS. Chuva: Petrucci e Oliveira, Revista Brasileira de Climatologia, equação de Uberlândia (posto 83527, 1981 a 2015).', tipo='pátio', local=dict(lat=-18.9, lon=-48.3, fuso=-3, frente=60), lote=[L, F],
    pisos=[p.dados()], vagas=vagas, motos=motos, bicicletas=10, corredor=6.0, permeavel=round((av + .5 * ag) / tot, 3), areas=dict(total=tot, verde=round(av, 1), bloco_vazado=round(ag, 1), duro=round(ai, 1), equivalente=eq), comodos=com,
    passeio=pontos('terreo', rua=('Rua', 22.5, -5.5, (19, 12, 1.5), [], 0), entrada=('Entrada', 26.2, 9.6, (26.5, 25, 1.4), [], 0), pcd=('Vagas PCD', 18, 15.6, (13, 15, 1), [], 0), caminho=('Caminho', 18, 24.6, (18, 12, 1.4), [], 0), travessia=('Travessia', 18, 40.7, (8, 38, 1.2), [], 0), motos=('Motos', 31.5, 41, (34.5, 44, .8), [], 0), saida=('Saída', 10.4, 12.5, (10, 0, 1.4), [], 0), guarita=('Guarita', 21.5, 6.8, (22.4, 9.5, 1.5), [], 0)),
    chuva=dict(alturas_mm=alt, solta_lmin=900, patio=dict(duro=round(ai, 1), bloco=round(ag, 1), verde=round(av, 1))), tubos=tubos, estrutura=estr, furos=[],
    cameras=dict(frente=[[29.5, -8.6, 1.7], [20.5, 12, 1.5], 24, .25], aerea=[[51, -17, 33], [18.3, 22.5, 0], 33, .2], pedestre=[[18.2, 13.5, 1.6], [17.6, 38, 1.2], 24, .2], topo=[[18, 24.9, 78], [18, 25, 0], 28, 0]),
    patio=dict(verde=verde, bloco=grama_bloco, asfalto=ASF, setas=setas, zebras=zebras, faixa_pcd=FX, arvores=arv, postes=postes, carros=carros, motos=motos_cheias, textos=textos, corredores=dict(entrada=[*ED, D0, DT], saida=[*EE, D0, DT], travessia=[6, 30, DT, DF]), faixas=dict(entrada=LE, saida=LS), cancelas=dict(entrada=BAR_E, saida=BAR_S), rua=RUA, caixa=CX, guarita=G))
json.dump(o, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); q = {}
for v in vagas: q[v['tipo']] = q.get(v['tipo'], 0) + 1
print(len(vagas), 'vagas', q, len(motos), 'motos', len(arv), 'árvores', len(carros), 'carros'); print('áreas', o['areas'], 'permeável', o['permeavel'], '| só verde', round(av / tot, 3)); print(alt['10 anos'])
