"""Autoteste da skill, uns 5 s, só com Python: python teste.py . Rodar depois de instalar e depois de mexer nos scripts."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sol import sol, na_parede
from caminho import Piso
import chuva as CH, simular as S
E = Path(__file__).resolve().parents[1] / 'exemplo'; J = lambda n: json.load(open(E / n, encoding='utf-8'))
# sol: no equinócio, ao meio-dia solar, altura = 90 - latitude; de tarde vem do oeste
alt = max(sol(-16.7, -45, -3, 80, h / 20)[1] for h in range(480)); assert abs(alt - 73.3) < 1, alt
az, _ = sol(-16.7, -45, -3, 172, 16); assert 270 < az < 330, az; assert na_parede(az, 20, 800, 0, 0, 90)[0] == 0
az, _ = sol(-16.7, -45, -3, 172, 12); assert az > 350 or az < 10, ('em junho, no Brasil, o sol do meio-dia fica ao norte', az)
# chuva: a tempestade soma o total da tabela, o pior trecho fica no meio, a água não some
alt = {5: 10, 10: 18, 15: 24, 30: 36, 60: 48}; ch = CH.tempestade(alt); assert abs(sum(ch) - 48) < .01 and 25 < ch.index(max(ch)) < 35
t = CH.cobertura(ch, 50, 50, [], 0); assert abs(t['max_cm'] - 4.8) < .11, t['max_cm']; assert CH.cobertura(ch, 50, 50, [.1], 900)['max_cm'] < 4
# caminho: contorna a parede e mede a porta de 80 cm
p = Piso(4, 4, [[0, 1.95, 1.6, 2.05], [2.4, 1.95, 4, 2.05]]); r = p.rota([.5, .5], [.5, 3.5]); assert r and r['m'] > 3.3 and abs(r['aperto'] - .8) < .03, r
for v in (.7, .9, 1.2): r = Piso(4, 4, [[0, 1.95, 2 - v / 2, 2.05], [2 + v / 2, 1.95, 4, 2.05]]).rota([.5, .5], [.5, 3.5]); assert abs(r['aperto'] - v) < .03, ('largura errada', v, r['aperto'])
assert Piso(4, 4, [[0, 1.99, 4, 2.01]]).rota([.5, .5], [.5, 3.5]) is None, 'atravessou vidro fino'
assert Piso(4, 4, [[0, 1.95, 4, 2.05]]).rota([.5, .5], [.5, 3.5]) is None
C = J('clima-exemplo.json')
# relógio: o centro do dia do sol no motor bate com o da posição do sol
P = J('terrea.json'); c = S.Casa(P, C); A = B = X = Y = 0
for d in range(0, 365, 5):
    for k in range(S.N): g = c.clima(d, k)[1]; w = max(0, math.sin(math.radians(sol(P['local']['lat'], P['local']['lon'], -3, d + 1, k / 12)[1]))); A += g; B += g * k / 12; X += w; Y += w * k / 12
assert abs(B / A - Y / X) < .3, ('sol fora de hora', B / A, Y / X)
assert CH.terreno(ch, 0, 40, 5)['max_cm'] > 0
for n in ('terrea', 'sobrado'):
    P = J(n + '.json'); c = S.Casa(P, C); e = c.novo()
    for d in range(3): c.dia(e, d)
    a = e['soc']; x = c.dia(e, 3, guarda=True); s = x['S']; h = S.DT / 60; perda = 0; soc = a
    for k in range(S.N):                                   # cada passo: placas + rede - casa = o que entrou na bateria (com perda)
        b = s['placas'][k] + s['rede'][k] - s['carga'][k]; ds = (s['bat'][k] - soc) / h; soc = s['bat'][k]
        if -.02 < b < .02: continue
        perda = max(perda, abs(ds - b * (.92 ** .5 if b > 0 else 1 / .92 ** .5)))
    assert perda < .25, ('energia não fecha', n, perda)
    assert all(10 < v < 45 for z in s['T'].values() for v in z), 'temperatura impossível'
    g, ap, sem = S.pessoas(c); assert not sem, ('sem passagem', sem); assert ap; print(n, 'ok:', round(x['kwh'], 1), 'kWh no dia,', round(x['agua']), 'L, ponto mais apertado', ap[0]['larg'], 'm')
    for q in P['pisos']:
        for b in q['blocos']: x0, d0, x1, d1, y0, y1 = b['c']; assert x1 > x0 and d1 > d0 and y1 > y0, ('bloco vazio', b)
# canos: acha viga, porta, outro tubo e tubo que sobe; aceita furo registrado
from choques import confere
T = lambda n, s, *p, dn=50: dict(n=n, s=s, dn=dn, p=[list(q) for q in p]); Q = dict(pisos=[dict(cad=[dict(c=[0, 5, 4, 5.15], vaos=[[1, 2, 0, 2.1, 'porta']])])], estrutura=[dict(n='V1', tipo='viga', c=[0, 2, 4, 2.15, 2.4, 2.8])], tubos=[T('a', 'esgoto', (1, 1, 2.6), (1, 3, 2.56)), T('b', 'fria', (.5, 1.5, 2.6), (1.5, 1.5, 2.6)), T('c', 'fria', (1.5, 4, 1), (1.5, 6, 1)), T('e', 'dreno', (3, 3, 1), (3, 4, 1.2)), T('f', 'quente', (3.5, .5, 1), (3.5, 1, 1))])
assert confere(Q) == [('a', 'V1'), ('b', 'a'), ('c', 'porta em x 1'), ('e', 'SOBE no sentido da água'), ('e', 'caimento abaixo de 1 %')], confere(Q); Q['furos'] = [['a', 'V1', 'x']]; assert ('a', 'V1') not in confere(Q)
for n in ('terrea', 'sobrado'):                            # toda parede tem desenho para o CAD e todo ponto do passeio tem volta
    P = J(n + '.json'); assert all(q['cad'] for q in P['pisos']); assert all(any(w[0] == k for w in P['passeio'][v[0]]['vai']) for k, p in P['passeio'].items() for v in p['vai'])
Et = J('estacionamento.json'); assert len(Et['vagas']) == 19 and Et['comodos'] and Et['passeio'] and all(v['ret'][3] <= Et['lote'][1] for v in Et['vagas'])
for p_ in ('terrea', 'sobrado'): assert all(v[4].split(':')[0] in ('janela', 'livre', 'correr', 'porta') for q in J(p_ + '.json')['pisos'] for w in q['cad'] for v in w['vaos']), p_
print('TESTE OK')
