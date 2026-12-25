"""cena.py da skill com o que falta para pátio: carros com forma de carro, motos, números no chão e rua escura. Mesmos argumentos da cena.py."""
import os, sys
from pathlib import Path
SK = str(Path(os.environ.get('SKILL') or Path(__file__).resolve().parents[2]) / 'scripts' / 'cena.py'); s = open(SK, encoding='utf-8').read()
def troca(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
troca("def material(n):\n", """MAT.update(c_branco=((.72, .72, .70), .18, 0, None, 1), c_prata=((.42, .43, .45), .22, .7, None, 1), c_cinza=((.12, .13, .14), .2, .6, None, 1), c_preto=((.012, .012, .014), .12, .2, None, 1), c_vermelho=((.35, .015, .012), .16, .1, None, 1), c_azulc=((.02, .06, .18), .16, .3, None, 1), vcarro=((.012, .015, .018), .04, 0, None, 1), pneu=((.015, .015, .015), .8, 0, None, 1), roda=((.35, .35, .36), .25, .9, None, 1), farol=((.8, .8, .82), .1, 0, None, 1), lanterna=((.35, .01, .01), .15, 0, None, 1), placa=((.7, .7, .7), .4, 0, None, 1))
def material(n):
""")
troca("for p in P['pisos']:\n    for b in p['blocos']:\n        if not (", "for p in P['pisos']:\n    for b in p['blocos']:\n        if b.get('parte') in ('carro', 'moto'): continue\n        if not (")
troca("caixa((-40, -8.5, L + 40, -1.5, -.25, -.12), 'asfalto', 0)", "extras()"); troca("caixa((-40, -1.5, L + 40, 0, -.24, -.10), 'calcada', 0)", "pass")
troca("cache = {}\n", '''
def mm(n): mats.setdefault(n, None) or mats.update({n: material(n)}); return mats[n]
def malha(nome, vs, fs, m, chanfro=0, seg=3):
    me = bpy.data.meshes.new(nome); me.from_pydata(vs, [], fs); me.materials.append(mm(m)); me.update(); me.validate()
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return me
def carro_malhas(suv):
    """Carro olhando para -Y, centro na origem. Lataria em seções ao longo do comprimento."""
    H = 1.66 if suv else 1.46; cint = 1.02 if suv else .92; ch = .24 if suv else .18; A, B = -2.2, 2.2
    # (y, meia largura, baixo, alto)
    sec = [(-2.2, .72, ch + .16, .60), (-2.12, .82, ch + .06, .74), (-1.8, .89, ch, cint - .14), (-1.0, .91, ch, cint - .04), (-.2, .91, ch, cint), (1.0, .91, ch, cint + .03), (1.8, .88, ch, cint + .04), (2.12, .83, ch + .08, cint + .0), (2.2, .76, ch + .18, cint - .12)]
    vs, fs = [], []
    for y, w, lo, hi in sec: vs += [(-w * .94, y, lo), (-w, y, lo + .14), (-w, y, lo + (hi - lo) * .62), (-w * .90, y, hi - .03), (-w * .70, y, hi), (w * .70, y, hi), (w * .90, y, hi - .03), (w, y, lo + (hi - lo) * .62), (w, y, lo + .14), (w * .94, y, lo)]
    n = 10
    for i in range(len(sec) - 1): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    fs += [tuple(range(n)), tuple(range((len(sec) - 1) * n, len(sec) * n))]
    r = [('lat', malha('lat', vs, fs, 'c_branco'), 'cor', 1)]
    y0, y1, t0, t1 = (-1.12, 2.02, -.42, 1.62) if suv else (-1.05, 1.72, -.28, .98); b = cint - .06
    def cab(e, z): return [(-.82 - e, y0 - e, b), (.82 + e, y0 - e, b), (.82 + e, y1 + e, b), (-.82 - e, y1 + e, b), (-.62 - e, t0 - e, z), (.62 + e, t0 - e, z), (.62 + e, t1 + e, z), (-.62 - e, t1 + e, z)]
    cx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    r.append(('vid', malha('vid', cab(0, H - .04), cx, 'vcarro'), None, .02)); r.append(('col', malha('col', cab(.012, H - .02), cx, 'c_branco'), 'cor', 'arame'))
    r.append(('teto', malha('teto', [(-.64, t0 - .02, H - .05), (.64, t0 - .02, H - .05), (.64, t1 + .04, H - .05), (-.64, t1 + .04, H - .05), (-.58, t0 + .06, H), (.58, t0 + .06, H), (.58, t1 - .06, H), (-.58, t1 - .06, H)], cx, 'c_branco'), 'cor', .03))
    bx = lambda x0, x1, q0, q1, z0, z1: ([(x, y, z) for x in (x0, x1) for y in (q0, q1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    for sx in (-1, 1):
        q = sorted((sx * .50, sx * .80)); r.append(('far', malha('far', *bx(*q, -2.17, -1.95, .60, .74), 'farol'), None, .02)); q = sorted((sx * .56, sx * .82)); r.append(('lan', malha('lan', *bx(*q, 2.05, 2.19, .74, .90), 'lanterna'), None, .02)); q = sorted((sx * .84, sx * 1.02)); r.append(('ret', malha('ret', *bx(*q, -.86, -.70, cint, cint + .15), 'c_branco'), 'cor', .03))
    r.append(('gra', malha('gra', *bx(-.45, .45, -2.215, -2.1, .42, .60), 'pneu'), None, .01)); r.append(('pl1', malha('pl1', *bx(-.2, .2, -2.225, -2.2, .44, .57), 'placa'), None, 0)); r.append(('pl2', malha('pl2', *bx(-.2, .2, 2.19, 2.215, .62, .75), 'placa'), None, 0))
    R = .35 if suv else .32
    for y in (-1.38, 1.30):
        for sx in (-1, 1):
            for nome, ra, e0, e1, m in (('arco', R + .06, .70, .915, 'pneu'), ('pneu', R, .70, .93, 'pneu'), ('roda', R * .66, .90, .94, 'roda')):
                N_ = 32; v = [(sx * e, y + ra * math.cos(2 * math.pi * k / N_), R + ra * math.sin(2 * math.pi * k / N_)) for e in (e0, e1) for k in range(N_)]; f = [(k, (k + 1) % N_, N_ + (k + 1) % N_, N_ + k) for k in range(N_)] + [tuple(range(N_)), tuple(range(N_, 2 * N_))]; r.append((nome, malha(nome, v, f, m), None, 0))
    return r
def poe(me, T, cor=None, mod=0, liso=False):
    o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); o.matrix_world = T
    if cor and not a.cinza: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mm(cor)
    if mod == 'arame': w_ = o.modifiers.new('w', 'WIREFRAME'); w_.thickness = .09; w_.offset = 0
    elif mod == 1: q_ = o.modifiers.new('s', 'SUBSURF'); q_.levels = q_.render_levels = 2
    elif mod: b_ = o.modifiers.new('b', 'BEVEL'); b_.width = mod; b_.segments = 3
    return o
def extras():
    Q = P['patio']; kit = {k: carro_malhas(k) for k in (False, True)}
    for ms_ in kit.values():
        for n_, me, _, md in ms_:
            if md == 1:
                for f_ in me.polygons: f_.use_smooth = True
    for c in Q['carros']:
        T = Matrix.Translation((c['x'], c['d'], 0)) @ Matrix.Rotation(math.radians(c['giro']), 4, 'Z')
        for n_, me, cor, md in kit[c['suv']]: poe(me, T, 'c_' + c['cor'] if cor else None, md)
    for r_ in Q['motos']:                                   # moto simples: duas rodas, tanque, banco, guidão
        x0, d0, x1, d1 = r_; yc = (d0 + d1) / 2; xm = (x0 + x1) / 2
        for x in (xm - .65, xm + .65):
            bpy.ops.mesh.primitive_torus_add(major_radius=.25, minor_radius=.055, location=(x, yc, .30), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(mm('pneu'))
        for q_, m_ in (((xm - .35, yc - .13, xm + .25, yc + .13, .32, .62), 'metal'), ((xm + .0, yc - .14, xm + .42, yc + .14, .66, .88), 'c_vermelho'), ((xm - .65, yc - .12, xm + .02, yc + .12, .68, .78), 'pneu'), ((xm + .45, yc - .36, xm + .49, yc + .36, .98, 1.02), 'metal'), ((xm + .48, yc - .03, xm + .55, yc + .03, .3, 1.0), 'metal')): caixa(q_, m_, .03)
    # vizinhança genérica e a letra da placa: só cenário, não é o entorno real
    for q_, m_ in (((-16, 3, -1.5, 19, -.3, 6.5), 'externa'), ((-14, 24, -2, 40, -.3, 3.6), 'muro'), ((39, 30, 54, 47, -.3, 7), 'externa'), ((2, 53, 16, 66, -.3, 9.5), 'muro'), ((20, 54, 35, 64, -.3, 4.2), 'externa')): caixa(q_, m_, .05)
    for x_, d_ in ((-3, 45), (18, 52.5), (37.5, 27), (-5, 21)): modelo('jacaranda_tree', x_, d_, -.2, 40, alt=7) if a.ativos and not a.cinza else None
    cu = bpy.data.curves.new('P', 'FONT'); cu.body = 'P'; cu.size = 1.05; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .01; cu.materials.append(mm('pintura')); o = bpy.data.objects.new('P', cu); o.location = (23.28, 1.0, 3.0); o.rotation_euler = (math.radians(90), 0, 0); sc.collection.objects.link(o)
    for t in Q['textos']:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t['t']; cu.size = t['h'] * 1.3; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .001; cu.materials.append(mm('pintura')); o = bpy.data.objects.new('t', cu); o.location = (t['x'], t['d'], .009); o.rotation_euler = (0, 0, math.radians(t['giro'])); sc.collection.objects.link(o)
cache = {}
''')
sys.path.insert(0, os.path.dirname(SK))
exec(compile(s, SK, 'exec'), dict(__name__='__main__', __file__=SK))
