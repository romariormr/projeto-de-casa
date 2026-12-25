"""Planta do pátio: roda o planta.py da skill e soma vagas numeradas, setas, zebras, drenagem e cotas. Uso: planta-venv/python codigo/planta_patio.py patio.json cad"""
import json, math, os, subprocess, sys
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
SK = Path(os.environ.get('SKILL') or Path(__file__).resolve().parents[2]) / 'scripts'; S = Path(sys.argv[2]); P = json.load(open(sys.argv[1], encoding='utf-8')); Q = P['patio']; L, F = P['lote']
print(subprocess.run([sys.executable, '-X', 'utf8', str(SK / 'planta.py'), sys.argv[1], str(S)], capture_output=True, text=True, encoding='utf-8').stdout[-500:])
doc = ezdxf.readfile(S / 'planta.dxf'); ms = doc.modelspace()
for n, c, w in (('VAGA', 7, 25), ('PINTURA', 5, 13), ('JARDIM', 3, 18), ('BLOCO-VAZADO', 8, 5), ('DRENAGEM', 5, 35), ('ELETRICA', 1, 18), ('ARVORE', 3, 18), ('RUA', 8, 25), ('NUMERO', 7, 25)): l_ = doc.layers.get(n) if n in doc.layers else doc.layers.add(n); l_.dxf.color, l_.dxf.lineweight = c, w
for e in list(ms):                                    # tira o que foi feito para casa: textos miúdos e rodapé em cima da calçada
    if e.dxf.layer == 'VAGA': ms.delete_entity(e)      # aqui as vagas ganham número, tipo e piso próprios
    elif e.dxftype() == 'TEXT' and (e.dxf.insert.y < 0 or e.dxf.insert.y > F or (e.dxf.height < .2 and not (19.8 < (e.dxf.align_point if e.dxf.hasattr('align_point') else e.dxf.insert).x < 23.2 and 4.6 < (e.dxf.align_point if e.dxf.hasattr('align_point') else e.dxf.insert).y < 8.2))): ms.delete_entity(e) if e.dxf.text != 'N' else None
    elif e.dxftype() == 'DIMENSION': ms.delete_entity(e)
ds = doc.dimstyles.duplicate_entry('CASA', 'PATIO'); ds.dxf.discard('dimrnd'); ds.dxf.dimtxt = .38; ds.dxf.dimasz = .22; ds.dxf.dimexe = .12
def ret(r, l): ms.add_lwpolyline([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], close=True, dxfattribs=dict(layer=l))
def hach(r, l, pad=None, esc=1, cor=256):
    h = ms.add_hatch(color=cor, dxfattribs=dict(layer=l)); h.paths.add_polyline_path([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], is_closed=True)
    if pad: h.set_pattern_fill(pad, scale=esc, color=cor)
def txt(s, x, y, h=.3, rot=0, l='TEXTO', a=TA.MIDDLE_CENTER): ms.add_text(s, height=h, rotation=rot, dxfattribs=dict(layer=l, style='T')).set_placement((x, y), align=a)
def cota(p, q, b, ang): ms.add_linear_dim(base=b, p1=p, p2=q, angle=ang, dimstyle='PATIO', dxfattribs=dict(layer='COTA')).render()
for r in Q['verde']: hach(r, 'JARDIM', None, 1, 0) if 0 else None; h = ms.add_hatch(dxfattribs=dict(layer='JARDIM')); h.rgb = (222, 238, 212); h.paths.add_polyline_path([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], is_closed=True); ret(r, 'JARDIM')
for r in Q['bloco']: hach(r, 'BLOCO-VAZADO', 'ANSI37', .12, 8)
for v in P['vagas']:
    r = v['ret']; ret(r, 'VAGA'); x, d = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; t = {'pcd': 'PCD', 'idoso': 'IDOSO', 'eletrico': 'ELÉTRICO'}.get(v['tipo']); a = {'x-': (r[2] - .9, d), 'x+': (r[0] + .9, d), 'd+': (x, r[1] + .8)}[v['nariz']]
    h = ms.add_hatch(dxfattribs=dict(layer='NUMERO')); h.rgb = (255, 255, 255); h.paths.add_edge_path().add_ellipse(a, (.52, 0), 1); ms.add_circle(a, .52, dxfattribs=dict(layer='NUMERO')); txt(str(v['n']), *a, .48, l='NUMERO')
    if t: txt(t, x - (.5 if v['nariz'] == 'x-' else -.9 if v['nariz'] == 'x+' else 0), d, .4, l='PINTURA')
hach(Q['faixa_pcd'], 'PINTURA', 'ANSI31', .15, 5); ret(Q['faixa_pcd'], 'PINTURA')
for i, r in enumerate(P['motos']): ret(r, 'VAGA'); txt(f'M{i + 1}', (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, .3, l='NUMERO')
for z in Q['zebras']:
    k = 0
    while k < max(z[2] - z[0], z[3] - z[1]) - .3: hach((z[0] + k, z[1], z[0] + k + .45, z[3]) if z[2] - z[0] > z[3] - z[1] else (z[0], z[1] + k, z[2], z[1] + k + .45), 'PINTURA', None, 1, 8); k += .9
for x, d, s, t in Q['setas']:
    ux, uy = {'d+': (0, 1), 'd-': (0, -1), 'x-': (-1, 0)}[s]; ms.add_line((x - ux * t / 2, d - uy * t / 2), (x + ux * t / 2, d + uy * t / 2), dxfattribs=dict(layer='PINTURA')); ms.add_solid([(x + ux * t / 2, d + uy * t / 2), (x + ux * .5 - uy * .4, d + uy * .5 + ux * .4), (x + ux * .5 + uy * .4, d + uy * .5 - ux * .4)], dxfattribs=dict(layer='PINTURA'))
for x, d in Q['arvores']: ms.add_circle((x, d), 1.7, dxfattribs=dict(layer='ARVORE')); ms.add_circle((x, d), .12, dxfattribs=dict(layer='ARVORE'))
for x, d, n in Q['postes']: ms.add_circle((x, d), .22, dxfattribs=dict(layer='ELETRICA')); ms.add_line((x - .35, d), (x + .35, d), dxfattribs=dict(layer='ELETRICA')); ms.add_line((x, d - .35), (x, d + .35), dxfattribs=dict(layer='ELETRICA'))
doc.linetypes.add('TRACO', [.6, .4, -.2]) if 'TRACO' not in doc.linetypes else None
for t in P['tubos']:
    l = 'DRENAGEM' if t['s'] == 'chuva' else 'ELETRICA'; ms.add_lwpolyline([p[:2] for p in t['p']], dxfattribs=dict(layer=l, linetype='TRACO' if l == 'ELETRICA' else 'CONTINUOUS'))
ret(Q['caixa'], 'DRENAGEM'); c = Q['caixa']; txt('CAIXA DE RETENÇÃO', (c[0] + c[2]) / 2, 7.3, .26, l='DRENAGEM'); txt('(enterrada)', (c[0] + c[2]) / 2, 6.8, .22, l='DRENAGEM')
for k, x in (('entrada', 23.72), ('saida', 12.0)): d = Q['cancelas'][k]; ms.add_line((x, d), (x + (4 if k == 'entrada' else -3.8), d), dxfattribs=dict(layer='AVISO')); txt('cancela', x + (2 if k == 'entrada' else -1.9), d - .35, .22, l='AVISO')
for d in Q['rua']: ms.add_line((-3, d), (L + 3, d), dxfattribs=dict(layer='RUA'))
txt('RUA (mão dupla, suposta com 9 m)', L / 2, -8.6, .55, l='RUA'); txt('calçada', 5, -1.6, .35, l='RUA'); txt('ENTRADA', 26, .8, .5); txt('SAÍDA', 10, .8, .5)
W_ = Q['rua'][1]; ms.add_solid([(27.2, -4.25), (28.2, -3.9), (28.2, -4.6)], dxfattribs=dict(layer='RUA')); ms.add_line((28.2, -4.25), (32, -4.25), dxfattribs=dict(layer='RUA'))
# cotas do pátio: em cima, larguras; à direita, comprimentos
xs = [0, 1, 6, 12, 17, 19, 24, 30, 35, 36]
for a, b in zip(xs, xs[1:]): cota((a, F), (b, F), (0, F + 1.6), 0)
cota((0, F), (L, F), (0, F + 2.6), 0)
D = sorted({0, F} | {v for k in P['vagas'] if k['ret'][0] >= 30 for v in (k['ret'][1], k['ret'][3])} | {37.7, 43.7, 48.7})
for a, b in zip(D, D[1:]): cota((L, a), (L, b), (L + 1.6, 0), 90)
cota((L, 0), (L, F), (L + 3, 0), 90); cota((LS := Q['faixas']['saida'][0], -.3), (Q['faixas']['saida'][1], -.3), (0, -3.4), 0); cota((24, -.3), (28, -.3), (0, -3.4), 0)
A = P['areas']; q = {}
for v in P['vagas']: q[v['tipo']] = q.get(v['tipo'], 0) + 1
v_ = lambda n, c=1: f'{n:.{c}f}'.replace('.', ',')
lin = ['QUADRO', f"Vagas de carro: {len(P['vagas'])}", f"  comuns {q['comum']}, PCD {q['pcd']}, idoso {q['idoso']}, elétrico {q['eletrico']}", f"Motos {len(P['motos'])}, bicicletas {P['bicicletas']}", 'Vaga 2,50 x 5,00 m a 90 graus', 'Corredor 6,00 m, mão única', '', f"Lote {A['total']} m²", f"Jardim {v_(A['verde'])} m²", f"Bloco vazado {v_(A['bloco_vazado'])} m²", f"Piso duro {v_(A['duro'])} m²", f"Permeável {v_(P['permeavel'] * 100)} % (bloco vale 50 %, SUPOSTO)", '', 'LEGENDA', 'azul contínuo: canaleta e tubo de chuva', 'vermelho tracejado: eletroduto', 'xadrez: bloco vazado com grama', 'círculo verde: copa; cruz vermelha: poste', '', 'Norte, medidas do lote e regras: SUPOSTOS']
for i, s in enumerate(lin): txt(s, L + 5, F - 1 - i * .85, .5 if s.isupper() else .42, a=TA.LEFT)
for t, x, d, r in (('Corredor de saída (desce) 6,00 m', 7.2, 30, 90), ('Corredor de entrada (sobe) 6,00 m', 28.8, 19.5, 90), ('Travessia 6,00 m', 24.5, 42.6, 0), ('Jardim de chuva', 3, 43.8, 0), ('Pedestre 2,00 m', 18.5, 30, 90), ('MOTOS', 31.6, 43, 90), ('Bicicletas', 14.5, 3.6, 0)): txt(t, x, d, .4, r)
for i, t in enumerate([P['nome'], 'Medidas em metros. ESTUDO gerado do modelo 3D: não é projeto aprovado e não serve para obra.', 'Arquiteto e engenheiro precisam conferir, assinar e emitir ART ou RRT.']): txt(t, 0, -13 - i * .8, .45, l='AVISO' if i else 'TEXTO', a=TA.LEFT)
# textos claros por cima dos hachurados
doc.saveas(S / 'planta.dxf'); r = ezdxf.readfile(S / 'planta.dxf'); er = r.audit().errors; assert not er, er[:3]
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f = plt.figure(figsize=(23.4, 23.4)); a = f.add_axes([0, 0, 1, 1]); Frontend(RenderContext(doc), MatplotlibBackend(a), config=Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR)).draw_layout(ms, finalize=True)
x0, x1 = a.get_xlim(); y0, y1 = a.get_ylim(); w, h = x1 - x0, y1 - y0; f.set_size_inches(*((23.4, 23.4 * h / w) if w > h else (23.4 * w / h, 23.4))); f.savefig(S / 'planta.pdf'); f.savefig(S / 'planta.png', dpi=100); print('PLANTA PÁTIO OK', len(list(ms)), 'itens')
