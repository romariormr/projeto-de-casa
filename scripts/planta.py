"""Planta técnica para o arquiteto, direto do projeto.json: DXF (abre no AutoCAD, LibreCAD, QCAD, FreeCAD), PDF e PNG.
Uso: python planta.py projeto.json PASTA   (precisa de ezdxf e matplotlib) -> PASTA/planta.dxf, planta.pdf, planta.png
Lê pisos[].cad (paredes com vãos), comodos e lote. Confere se cada vão coube na parede, soma as áreas e relê o DXF."""
import json, sys, math
from pathlib import Path
import ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment as TA
P = json.load(open(sys.argv[1], encoding='utf-8')); S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True); L, F = P['lote']; v_ = lambda n, c=2: f'{n:.{c}f}'.replace('.', ',')
doc = ezdxf.new('R2013', setup=True); doc.units = ezdxf.units.M; ms = doc.modelspace(); doc.styles.add('T', font='arial.ttf')
for n, c, w in (('PAREDE', 7, 35), ('HACHURA', 8, 5), ('PORTA', 3, 18), ('JANELA', 5, 18), ('COTA', 1, 13), ('TEXTO', 7, 18), ('LOTE', 6, 35), ('ESCADA', 4, 13), ('MOVEL', 30, 13), ('AVISO', 1, 18), ('VAGA', 5, 18)): doc.layers.add(n, color=c, lineweight=w)
ds = doc.dimstyles.duplicate_entry('EZDXF', 'CASA')
for k, w in dict(dimtxt=.16, dimasz=.08, dimexe=.06, dimexo=.06, dimdec=2, dimtad=1, dimlfac=1, dimtxsty='T', dimzin=0, dimdsep=ord(','), dimclrd=1, dimclre=1, dimclrt=1, dimlwd=9, dimlwe=9).items(): ds.set_dxf_attrib(k, w)
def txt(s, x, y, h=.17, a=TA.MIDDLE_CENTER, l='TEXTO', rot=0): ms.add_text(s, height=h, rotation=rot, dxfattribs=dict(layer=l, style='T')).set_placement((x, y), align=a)
def ret(r, l, dx): ms.add_lwpolyline([(dx + r[0], r[1]), (dx + r[2], r[1]), (dx + r[2], r[3]), (dx + r[0], r[3])], close=True, dxfattribs=dict(layer=l))
def cadeia(vals, base, ang, dx):
    vals = sorted(set(round(v, 2) for v in vals))
    for a, b in zip(vals, vals[1:]):
        if b - a < .10: continue
        p, q, o = ((dx + a, 0), (dx + b, 0), (dx, base)) if ang == 0 else ((dx, a), (dx, b), (dx + base, 0)); ms.add_linear_dim(base=o, p1=p, p2=q, angle=ang, dimstyle='CASA', dxfattribs=dict(layer='COTA')).render()
quadro, conta = [], dict(paredes=0, portas=0, janelas=0)
for i, q in enumerate(P['pisos']):
    dx = i * (L + 5); W = q.get('cad'); assert W, f"o piso {q['id']} não tem 'cad': gere o projeto.json com a classe Planta de premodelo.py"; ret((0, 0, L, F), 'LOTE', dx); xs, dd = [0, L], [0, F]
    for m in q['moveis']: ret(m, 'MOVEL', dx)
    for w in W:
        x0, d0, x1, d1 = w['c']; ao_x = x1 - x0 > d1 - d0; a, b = (x0, x1) if ao_x else (d0, d1); r = lambda u, v: (u, d0, v, d1) if ao_x else (x0, u, x1, v); k = a; conta['paredes'] += 1
        if w['m'] != 'muro': xs += [x0, x1]; dd += [d0, d1]
        for u, v, ya, yb, t in [*sorted(w['vaos']), (b, b, 0, 0, '')]:
            assert a - .001 <= u <= v <= b + .001, ('vão fora da parede', w)
            if u > k: h = ms.add_hatch(color=8, dxfattribs=dict(layer='HACHURA')); z = r(k, u); h.paths.add_polyline_path([(dx + z[0], z[1]), (dx + z[2], z[1]), (dx + z[2], z[3]), (dx + z[0], z[3])], is_closed=True); ret(z, 'PAREDE', dx)
            k = v; c, g = ((d0 + d1) / 2 if ao_x else (x0 + x1) / 2), v - u; pt = lambda s, o: (dx + s, c + o) if ao_x else (dx + c + o, s)
            if t == 'janela':
                conta['janelas'] += 1
                for o in (-.04, 0, .04): ms.add_line(pt(u, o), pt(v, o), dxfattribs=dict(layer='JANELA'))
                txt(f'{v_(g)}x{v_(yb - ya)} p{v_(ya)}', *pt((u + v) / 2, .24), h=.10, l='JANELA', rot=0 if ao_x else 90)
            elif t == 'correr':
                conta['portas'] += 1; ms.add_line(pt(u, -.03), pt((u + v) / 2 + .05, -.03), dxfattribs=dict(layer='PORTA')); ms.add_line(pt((u + v) / 2 - .05, .03), pt(v, .03), dxfattribs=dict(layer='PORTA')); txt(v_(g), *pt((u + v) / 2, -.2), h=.10, l='PORTA')
            elif t.split(':')[0] == 'porta':
                conta['portas'] += 1; e, sn = (v, u) if ':b' in t else (u, v), -1 if t.endswith('-') else 1; o, fo, fe_ = pt(e[0], 0), pt(e[0], sn * g), pt(e[1], 0); an = lambda q: math.degrees(math.atan2(q[1] - o[1], q[0] - o[0])); i0, i1 = an(fo), an(fe_); i0, i1 = (i0, i1) if (i1 - i0) % 360 < 180 else (i1, i0); ms.add_line(o, fo, dxfattribs=dict(layer='PORTA')); ms.add_arc(o, g, i0, i1, dxfattribs=dict(layer='PORTA')); txt(v_(g), *pt((u + v) / 2, -.2), h=.10, l='PORTA')
    if i == 0:
        for j, g in enumerate(P.get('vagas', []), 1):
            z = g['ret']; ret(z, 'VAGA', dx); x, y = dx + (z[0] + z[2]) / 2, (z[1] + z[3]) / 2; conta['vagas'] = j; txt(str(j) + (' PCD' if g.get('acessivel') else ''), x, y + .2, .3, l='VAGA'); txt(f'{v_(z[2] - z[0])} x {v_(z[3] - z[1])}', x, y - .3, .16, l='VAGA')
            if g.get('faixa'): f_ = g['faixa']; ret(f_, 'VAGA', dx); [ms.add_line((dx + f_[0] + k * .5, f_[1]), (dx + f_[0] + k * .5 + .4, f_[3]), dxfattribs=dict(layer='VAGA')) for k in range(int((f_[2] - f_[0] - .4) / .5) + 1)]
    for c in P.get('comodos', []):
        if c['piso'] != q['id']: continue
        x0, d0, x1, d1 = c['ret']; ar = (x1 - x0) * (d1 - d0); x, y = dx + (x0 + x1) / 2, (d0 + d1) / 2; h = min(.17, (x1 - x0) / (len(c['nome']) * .75)); quadro.append((q['nome'], c['nome'], ar)); txt(c['nome'], x, y + h, h); txt(f'{v_(x1 - x0)} x {v_(d1 - d0)}', x, y - h * .5, h * .75); txt(f'{v_(ar, 1)} m²', x, y - h * 1.8, h * .75)
    if P.get('escada'):
        (xa, da), (xb, db) = P['escada']['linha']; ms.add_line((dx + xa, da), (dx + xb, db), dxfattribs=dict(layer='ESCADA')); txt('sobe' if i == 0 else 'desce', dx + xa, da + .3, .11, l='ESCADA')
    cadeia(xs, -.45, 0, dx); cadeia([0, L], -.95, 0, dx); cadeia(dd, -.45, 90, dx); cadeia([0, F], -.95, 90, dx); txt('RUA', dx + L / 2, -1.4, .2); txt(q['nome'].upper(), dx + L / 2, F + .6, .32)
fe = P['local'].get('frente'); t = math.radians(180 - fe) if fe is not None else 0; X, Y = -2.6, F - .8      # norte: a frente da casa (para baixo no desenho) olha para 'frente' graus
if fe is not None: s, c = math.sin(t), math.cos(t); ms.add_line((X - .6 * s, Y - .6 * c), (X + .6 * s, Y + .6 * c), dxfattribs=dict(layer='TEXTO')); ms.add_solid([(X + .75 * s, Y + .75 * c), (X + .35 * s - .15 * c, Y + .35 * c + .15 * s), (X + .35 * s + .15 * c, Y + .35 * c - .15 * s)], dxfattribs=dict(layer='TEXTO')); txt('N', X + 1.0 * s, Y + 1.0 * c, .25)
for k, s in enumerate([P['nome'], 'Medidas em metros. ESTUDO gerado do modelo 3D: não é projeto aprovado e não serve para obra.', 'Arquiteto e engenheiro precisam conferir, assinar e emitir ART ou RRT.']): txt(s, 0, -2.2 - k * .4, .2, TA.LEFT, 'TEXTO' if k == 0 else 'AVISO')
doc.saveas(S / 'planta.dxf'); r = ezdxf.readfile(S / 'planta.dxf'); er = r.audit().errors; assert not er, er[:3]
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
e = bbox.extents(ms); w, h = e.size.x, e.size.y; f = plt.figure(figsize=(16.5, 16.5)); a = f.add_axes([0, 0, 1, 1]); Frontend(RenderContext(doc), MatplotlibBackend(a), config=Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR)).draw_layout(ms, finalize=True); f.set_size_inches(*((16.5, 16.5 * h / w) if w > h else (16.5 * w / h, 16.5))); f.savefig(S / 'planta.pdf'); f.savefig(S / 'planta.png', dpi=110); plt.close(f)
for a_, b_, c_ in quadro: print(f'{a_:16} {b_:20} {c_:6.1f} m²')
print('PLANTA OK', conta, len(list(r.modelspace())), 'itens no DXF')
