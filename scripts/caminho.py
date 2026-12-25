"""Caminho das pessoas na planta: malha de 5 cm, menor caminho que evita raspar em móvel, e o ponto mais apertado."""
import heapq, math
P = .05
class Piso:
    def __init__(s, larg, fundo, solidos):
        s.nx, s.nd = round(larg / P), round(fundo / P); INF = 9e9; g = [[INF] * s.nx for _ in range(s.nd)]
        s.sol = [q for q in solidos if q[2] > q[0] and q[3] > q[1]]
        def faixa(a, b): i, j = round(a / P), round(b / P); return (i, j) if j > i else (int((a + b) / 2 / P), int((a + b) / 2 / P) + 1)      # vidro fino também barra
        for x0, d0, x1, d1 in s.sol:
            for i in range(max(0, faixa(d0, d1)[0]), min(s.nd, faixa(d0, d1)[1])):
                for j in range(max(0, faixa(x0, x1)[0]), min(s.nx, faixa(x0, x1)[1])): g[i][j] = 0
        for i in range(s.nd):                             # distância até o obstáculo, em células (chanfro 1 e 1,41)
            for j in range(s.nx):
                for a, b, c in ((-1, 0, 1), (0, -1, 1), (-1, -1, 1.414), (-1, 1, 1.414)):
                    if 0 <= i + a and 0 <= j + b < s.nx: g[i][j] = min(g[i][j], g[i + a][j + b] + c)
        for i in range(s.nd - 1, -1, -1):
            for j in range(s.nx - 1, -1, -1):
                for a, b, c in ((1, 0, 1), (0, 1, 1), (1, 1, 1.414), (1, -1, 1.414)):
                    if i + a < s.nd and 0 <= j + b < s.nx: g[i][j] = min(g[i][j], g[i + a][j + b] + c)
        s.g = g
    def livre(s, p, raio):
        """Célula livre mais perto do ponto."""
        i0, j0 = int(p[1] / P), int(p[0] / P); m = None
        for i in range(max(0, i0 - 24), min(s.nd, i0 + 25)):
            for j in range(max(0, j0 - 24), min(s.nx, j0 + 25)):
                if s.g[i][j] * P >= raio and (m is None or (i - i0) ** 2 + (j - j0) ** 2 < m[0]): m = ((i - i0) ** 2 + (j - j0) ** 2, (i, j))
        return m and m[1]
    def largura(s, p, u):
        """Largura livre real em p para quem anda na direção u: a menor reta entre dois obstáculos, até 45 graus da perpendicular. Até 1,5 m de cada lado."""
        A = 1.5; perto = [q for q in s.sol if q[0] < p[0] + A and q[2] > p[0] - A and q[1] < p[1] + A and q[3] > p[1] - A]; w0 = math.atan2(u[1], u[0]) + math.pi / 2; m = 2 * A
        if any(q[0] < p[0] < q[2] and q[1] < p[1] < q[3] for q in perto): return None
        for k in range(-9, 10):
            v = math.cos(w0 + math.radians(5 * k)), math.sin(w0 + math.radians(5 * k)); lados = [A, A]
            for q in perto:
                t0, t1 = -9., 9.
                for e in (0, 1):
                    if abs(v[e]) < 1e-9:
                        if not q[e] < p[e] < q[e + 2]: t0, t1 = 1., 0.
                    else: a, b = sorted(((q[e] - p[e]) / v[e], (q[e + 2] - p[e]) / v[e])); t0, t1 = max(t0, a), min(t1, b)
                if t0 < t1 - 1e-9:
                    if t0 >= 0: lados[0] = min(lados[0], t0)
                    elif t1 <= 0: lados[1] = min(lados[1], -t1)
            m = min(m, sum(lados))
        return m
    def rota(s, a, b, raio=.20):
        A, B = s.livre(a, raio), s.livre(b, raio)
        if not A or not B: return None
        fila, veio, custo = [(0, A)], {A: None}, {A: 0}
        while fila:
            _, c = heapq.heappop(fila)
            if c == B: break
            for a_, b_, k in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
                n = (c[0] + a_, c[1] + b_)
                if not (0 <= n[0] < s.nd and 0 <= n[1] < s.nx) or s.g[n[0]][n[1]] * P < raio: continue
                q = custo[c] + k * (1 + max(0, .45 - s.g[n[0]][n[1]] * P) * 4)
                if q < custo.get(n, 9e9): custo[n] = q; veio[n] = c; heapq.heappush(fila, (q + math.hypot(n[0] - B[0], n[1] - B[1]), n))
        if B not in veio: return None
        r = []; c = B
        while c: r.append(c); c = veio[c]
        r.reverse(); pts = [(round((j + .5) * P, 2), round((i + .5) * P, 2)) for i, j in r]; m = 0
        for u, v in zip(r, r[1:]): m += math.hypot(u[0] - v[0], u[1] - v[1]) * P
        meio = []
        for k, ((i, j), p) in enumerate(zip(r, pts)):
            if math.dist(p, pts[0]) > .6 and math.dist(p, pts[-1]) > .6 and s.g[i][j] * P < .75: a_, b_ = pts[max(0, k - 3)], pts[min(len(pts) - 1, k + 3)]; w = s.largura(p, (b_[0] - a_[0], b_[1] - a_[1])); meio += [(w, p)] if w else []
        ap = min(meio) if meio else (None, None)
        return dict(pts=pts[::2] + ([pts[-1]] if (len(pts) - 1) % 2 else []), m=round(m, 1), aperto=ap[0] and round(ap[0], 2), onde=ap[1])
