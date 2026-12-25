"""Procura canos e fios que batem em pilar, viga, porta, janela ou em outro tubo. Uso: python choques.py projeto.json
projeto['tubos']: [{"n": "esgoto da pia", "s": "esgoto", "dn": 50, "p": [[x, d, y], ...]}]  (dn em mm, y = eixo do tubo). s: esgoto, chuva, fria, quente, dreno, fio...
projeto['estrutura']: [{"n": "V3", "tipo": "viga", "c": [x0, d0, x1, d1, y0, y1]}]  (tipo: pilar, viga ou sapata)
projeto['furos']: [["esgoto da pia", "V3", "motivo"]]  = passagens aceitas, para o engenheiro aprovar. Tubos do mesmo sistema 's' podem se tocar (são ramais).
Também confere o caimento do esgoto, da chuva e do dreno: o tubo nunca sobe no sentido da água (o primeiro ponto é a peça, o último é a saída). Sai com erro se houver choque."""
import json, math, sys
def pontos(a, b, passo=.02):
    n = max(1, math.ceil(math.dist(a, b) / passo)); return [[a[i] + (b[i] - a[i]) * k / n for i in range(3)] for k in range(n + 1)]
def na_caixa(p, c, r): return math.dist(p, [min(max(p[0], c[0]), c[2]), min(max(p[1], c[1]), c[3]), min(max(p[2], c[4]), c[5])]) < r
def seg(p1, q1, p2, q2):
    """Menor distância entre dois segmentos."""
    s = lambda a, b: [x - y for x, y in zip(a, b)]; e = lambda a, b: sum(x * y for x, y in zip(a, b)); u, v, w = s(q1, p1), s(q2, p2), s(p1, p2); a, b, c, d, f = e(u, u), e(u, v), e(v, v), e(u, w), e(v, w); D = a * c - b * b; cl = lambda t: min(1, max(0, t)); S = cl((b * f - c * d) / D) if D > 1e-9 else 0; T = cl((b * S + f) / c) if c else 0; S = cl((b * T - d) / a) if a else 0
    return math.dist([p1[i] + S * u[i] for i in range(3)], [p2[i] + T * v[i] for i in range(3)])
def confere(P):
    T, ruim, ok = P.get('tubos', []), set(), {(a, b) for a, b, *_ in P.get('furos', [])}; caixas = [(e['n'], e['c']) for e in P.get('estrutura', [])]
    for q in P['pisos']:
        for w in q.get('cad', []):
            x0, d0, x1, d1 = w['c']; ao_x = x1 - x0 > d1 - d0
            for u, v, ya, yb, t in w['vaos']: caixas.append((f"{t.split(':')[0]} em {'x' if ao_x else 'd'} {u:g}", [*((u, d0, v, d1) if ao_x else (x0, u, x1, v)), q.get('y', 0) + ya + .001, q.get('y', 0) + yb - .001]))
    for i, t in enumerate(T):
        r = t['dn'] / 2000; S = list(zip(t['p'], t['p'][1:]))
        for n, c in caixas:
            if (t['n'], n) not in ok and any(na_caixa(p, c, r) for a, b in S for p in pontos(a, b)): ruim.add((t['n'], n))
        for o in T[:i]:
            if o['s'] != t['s'] and (t['n'], o['n']) not in ok and (o['n'], t['n']) not in ok and any(seg(a, b, c, d) < r + o['dn'] / 2000 for a, b in S for c, d in zip(o['p'], o['p'][1:])): ruim.add((t['n'], o['n']))
        if t['s'] in ('esgoto', 'chuva', 'dreno') and any(b[2] > a[2] + .001 for a, b in S): ruim.add((t['n'], 'SOBE no sentido da água'))
        if t['s'] in ('esgoto', 'chuva', 'dreno') and any(math.dist(a[:2], b[:2]) > .3 and (a[2] - b[2]) / math.dist(a[:2], b[:2]) < .0095 for a, b in S): ruim.add((t['n'], 'caimento abaixo de 1 %'))
    return sorted(ruim)
if __name__ == '__main__':
    P = json.load(open(sys.argv[1], encoding='utf-8')); r = confere(P); assert P.get('tubos'), "projeto sem 'tubos': nada foi conferido"
    for a, b in r: print('CHOQUE', a, '×', b)
    m = {}
    for t in P['tubos']: m[t['s']] = m.get(t['s'], 0) + sum(math.dist(a, b) for a, b in zip(t['p'], t['p'][1:]))
    print('METROS', {k: round(v, 1) for k, v in m.items()}, 'FUROS A APROVAR', len(P.get('furos', []))); print('CHOQUES', len(r)); sys.exit(bool(r))
