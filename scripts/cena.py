"""Imagem realista a partir do projeto.json (os 'blocos' de cada andar). Sol no lugar, dia e hora certos.
Uso: blender -b --factory-startup -P cena.py -- projeto.json saida.jpg VISTA [--dia 172] [--hora 15.5] [--amostras 64] [--largura 1280] [--ativos PASTA] [--cinza]
VISTA = 360: saida.jpg passa a ser uma pasta, com uma foto 360 por ponto de projeto['passeio'] (depois, passeio.py).
VISTA = nome em projeto['cameras'] (posição, alvo, lente, exposição). 'aerea' esconde o telhado. --ativos = pasta de ativos.py (texturas CC0).
--cinza = maquete de argila: serve para aprovar volume e luz antes de discutir cor."""
import bpy, json, math, sys, argparse, time
from pathlib import Path
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent)); from sol import sol
q = argparse.ArgumentParser(); [q.add_argument(n) for n in ('projeto', 'saida', 'vista')]
for n, t, v in (('dia', int, 172), ('hora', float, 15.5), ('amostras', int, 64), ('largura', int, 1280), ('ativos', str, '')): q.add_argument('--' + n, type=t, default=v)
q.add_argument('--cinza', action='store_true'); a = q.parse_args(sys.argv[sys.argv.index('--') + 1:]); a.ativos = str(Path(a.ativos).resolve()) if a.ativos else ''; P = json.load(open(a.projeto, encoding='utf-8')); T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
# cor linear, rugosidade, metal, textura do Poly Haven, metros que a textura cobre, (tinta que multiplica a textura, saturação)
MAT = dict(parede=((.80, .77, .71), .9, 0, None, 1), externa=((.78, .74, .67), .9, 0, None, 1), muro=((.62, .59, .54), .92, 0, None, 1), laje=((.8, .78, .74), .9, 0, None, 1), teto=((.72, .70, .66), .9, 0, None, 1), piso=((.52, .47, .40), .35, 0, 'laminate_floor_02', 1.8, (.9, .84, .78), .55), calcada=((.45, .44, .42), .85, 0, 'interlocking_concrete_pavers', 2, (1.15, 1.12, 1.08), .35), concreto=((.42, .41, .39), .85, 0, 'concrete_pavers', 2), grama=((.09, .16, .04), .95, 0, 'leafy_grass', 1.6, (.55, .95, .35), .9), folha=((.05, .12, .03), .9, 0, None, 1), porta=((.44, .30, .18), .45, 0, 'oak_veneer_01', 1.4), madeira=((.36, .23, .13), .5, 0, 'oak_veneer_01', 1.4), tecido=((.52, .48, .42), .95, 0, 'rough_linen', .6, (1.25, 1.18, 1.05), .08), bancada=((.62, .60, .57), .2, 0, 'marble_01', 1.8), louca=((.85, .85, .84), .1, 0, None, 1), inox=((.6, .6, .61), .28, 1, None, 1), preto=((.01, .01, .012), .15, 0, None, 1), caixilho=((.03, .03, .032), .4, .4, None, 1), carro=((.25, .27, .30), .22, .6, None, 1), pintura=((.85, .85, .8), .7, 0, None, 1), vidro=None,
    asfalto=((.055, .055, .058), .9, 0, 'asphalt_02', 4, (.62, .62, .64), .3), concregrama=((.25, .28, .18), .9, 0, 'grass_concrete_pavement', 2.2, (.95, 1, .85), .9), guia=((.5, .49, .47), .85, 0, None, 1), azul=((.02, .09, .42), .6, 0, None, 1), verdet=((.03, .30, .10), .6, 0, None, 1), amarelo=((.75, .45, .02), .5, 0, None, 1), vermelho=((.6, .03, .02), .4, 0, None, 1), metal=((.32, .33, .34), .4, .8, None, 1), tronco=((.12, .08, .05), .9, 0, None, 1), luz=((.9, .9, .85), .4, 0, None, 1), grelha=((.03, .03, .03), .6, .5, None, 1))
def material(n):
    if n not in MAT: print('MATERIAL DESCONHECIDO', n, '- sai cinza. Existem:', ', '.join(MAT))
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new
    if n == 'vidro':                                      # transparente + reflexo de Schlick: não vira espelho nem escurece a sala
        nt.nodes.clear(); o, mx, t, g, lw = (N('ShaderNode' + k) for k in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfGlossy', 'LayerWeight')); t.inputs[0].default_value = (.93, .97, .96, 1); g.inputs['Roughness'].default_value = .01
        ge, dt, ab, um, po, f = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), *(N('ShaderNodeMath') for _ in range(4)); dt.operation = 'DOT_PRODUCT'; ab.operation, um.operation, po.operation, f.operation = 'ABSOLUTE', 'SUBTRACT', 'POWER', 'MULTIPLY_ADD'; um.inputs[0].default_value = 1; po.inputs[1].default_value = 5; f.inputs[1].default_value, f.inputs[2].default_value = .96, .04; nt.nodes.remove(lw)
        for u, v in ((ge.outputs['Normal'], dt.inputs[0]), (ge.outputs['Incoming'], dt.inputs[1]), (dt.outputs['Value'], ab.inputs[0]), (ab.outputs[0], um.inputs[1]), (um.outputs[0], po.inputs[0]), (po.outputs[0], f.inputs[0]), (f.outputs[0], mx.inputs[0]), (t.outputs[0], mx.inputs[1]), (g.outputs[0], mx.inputs[2]), (mx.outputs[0], o.inputs[0])): K(u, v)
        return m
    cor, rug, met, tex, metros, *tinta = MAT.get(n) or ((.6, .6, .6), .7, 0, None, 1); b = nt.nodes['Principled BSDF']
    if a.cinza: cor, rug, met, tex = (.62, .62, .62), .9, 0, None
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; g = N('ShaderNodeNewGeometry'); alt = None
    arq = Path(a.ativos) / 'texturas' / f'{tex}_cor.jpg' if tex and a.ativos else None
    if arq and arq.exists():                              # projeção em caixa, no tamanho real: sem costura e sem esticar
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / metros,) * 3; K(g.outputs['Position'], mp.inputs[0])
        def img(s):
            t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(arq).replace('_cor.', f'_{s}.')); t.projection = 'BOX'; t.projection_blend = .15; K(mp.outputs[0], t.inputs[0])
            if s != 'cor': t.image.colorspace_settings.name = 'Non-Color'
            return t
        c = img('cor'); fim = c.outputs[0]
        if tinta: hs, mx = N('ShaderNodeHueSaturation'), N('ShaderNodeMix'); hs.inputs['Saturation'].default_value = tinta[1]; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*tinta[0], 1); K(fim, hs.inputs['Color']); K(hs.outputs[0], mx.inputs[6]); fim = mx.outputs[2]
        K(fim, b.inputs['Base Color']); K(img('rug').outputs[0], b.inputs['Roughness']); alt = c.outputs[0]
    elif rug > .8: r = N('ShaderNodeTexNoise'); r.inputs['Scale'].default_value = 140; r.inputs['Detail'].default_value = 8; K(g.outputs['Position'], r.inputs['Vector']); alt = r.outputs[0]
    if alt: bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .2; bp.inputs['Distance'].default_value = .003; K(alt, bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    return m
mats = {}
def caixa(c, m, r=.004):
    x0, d0, x1, d1, y0, y1 = c; assert x1 > x0 and d1 > d0 and y1 > y0, ('bloco vazio', c, m); mats.setdefault(m, None) or mats.update({m: material(m)}); me = bpy.data.meshes.new(m); me.from_pydata([(x, d, y) for x in (x0, x1) for d in (d0, d1) for y in (y0, y1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(mats[m]); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o)
    if min(x1 - x0, d1 - d0, y1 - y0) > .03: b = o.modifiers.new('b', 'BEVEL'); b.width = .05 if m in ('tecido', 'carro') else r; b.segments = 4 if m in ('tecido', 'carro') else 2      # canto vivo é o que mais denuncia imagem falsa
for p in P['pisos']:
    for b in p['blocos']:
        if not (b.get('troca') and a.ativos and not a.cinza and (Path(a.ativos) / 'modelos' / b['troca'] / f"{b['troca']}.gltf").exists()) and not (a.vista.startswith('aerea') and b.get('parte') == 'telhado'): caixa(b['c'], b['m'])
cache = {}
def modelo(n, x, d, y, giro, larg=None, alt=None):
    """Modelo glTF centrado em (x, d), base em y, na medida pedida. A malha é compartilhada: dez cadeiras pesam como uma."""
    if n not in cache:
        antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str((Path(a.ativos) / 'modelos' / n / f'{n}.gltf').resolve())); novos = [o for o in bpy.data.objects if o not in antes]; bpy.context.view_layer.update(); ms = [(o.data, o.matrix_world.copy()) for o in novos if o.type == 'MESH']; vs = [w @ v.co for me, w in ms for v in me.vertices]; cache[n] = (ms, [min(v[k] for v in vs) for k in range(3)], [max(v[k] for v in vs) for k in range(3)])
        for o in novos: bpy.data.objects.remove(o)
    ms, lo, hi = cache[n]; e = larg / max(hi[0] - lo[0], hi[1] - lo[1]) if larg else alt / (hi[2] - lo[2]) if alt else 1; T = Matrix.Translation((x, d, y)) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(e, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    for me, w in ms: o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.matrix_world = T @ w
if a.ativos and not a.cinza:
    for p in P['pisos']:
        for q_ in p.get('modelos', []):
            if (Path(a.ativos) / 'modelos' / q_['n'] / f"{q_['n']}.gltf").exists(): modelo(**q_)
            else: print('SEM MODELO', q_['n'], '(baixe com ativos.py m:' + q_['n'] + ')')
L, F = P['lote']; caixa((-40, -8.5, L + 40, -1.5, -.25, -.12), 'asfalto', 0); caixa((-900, -900, 900, 900, -.4, -.205), 'grama', 0); caixa((-40, -1.5, L + 40, 0, -.24, -.10), 'calcada', 0)      # rua, terreno em volta e calçada
if a.vista != 'frente' and not a.vista.startswith('aerea'):      # luz de teto suave em cada cômodo, fora da imagem e do reflexo
    tetos = [b['c'] for p in P['pisos'] for b in p['blocos'] if b['m'] in ('laje', 'teto')]; piso_y = {p['id']: p.get('y', 0) for p in P['pisos']}
    for q in P.get('comodos', []):
        x0, d0, x1, d1 = q['ret']; mx, md = (x0 + x1) / 2, (d0 + d1) / 2; em_cima = [c[4] for c in tetos if c[0] < mx < c[2] and c[1] < md < c[3] and c[4] > piso_y[q['piso']] + 1.8]
        if em_cima and q.get('luz', True): l = bpy.data.lights.new('teto', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = (x1 - x0) * .6, (d1 - d0) * .6; l.energy = 9 * (x1 - x0) * (d1 - d0); l.color = (1, .86, .70); o = bpy.data.objects.new('teto', l); o.location = ((x0 + x1) / 2, (d0 + d1) / 2, min(em_cima) - .06); o.visible_camera = o.visible_glossy = False; sc.collection.objects.link(o)
# sol: azimute do lugar, dia e hora, girado para os eixos do lote
lo = P['local']; az, al = sol(lo['lat'], lo['lon'], lo['fuso'], a.dia, a.hora); assert al > 0, 'sol abaixo do horizonte: escolha outra hora'
t = math.radians(az - lo['frente'] - 180); ha = math.radians(al); S = Vector((math.sin(t) * math.cos(ha), math.cos(t) * math.cos(ha), math.sin(ha))); l = bpy.data.lights.new('sol', 'SUN'); l.energy = 4.5 * min(1, .35 + al / 60); l.angle = math.radians(.8); l.color = (1, .93 - .10 * max(0, 1 - al / 35), .85 - .25 * max(0, 1 - al / 35)); o = bpy.data.objects.new('sol', l); o.rotation_euler = S.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; ce = nt.nodes.new('ShaderNodeTexSky')
for k in ('MULTIPLE_SCATTERING', 'NISHITA', 'HOSEK_WILKIE'):
    try: ce.sky_type = k; break
    except TypeError: pass
if hasattr(ce, 'sun_disc'): ce.sun_disc = False; ce.sun_elevation = ha; ce.sun_rotation = math.atan2(S.x, S.y)      # sem o disco: o sol já é a luz de cima, senão a sombra sai dupla
nt.links.new(ce.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .12 if ce.sky_type != 'HOSEK_WILKIE' else 1
Z = P['passeio'] if a.vista == '360' else {}; pos, alvo, lente, expo = P['cameras'][a.vista] if not Z else ((0, 0, 0), (0, 1, 0), 20, 0); v3 = lambda p: Vector((p[0], p[1], p[2])); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); o.location = v3(pos); o.rotation_euler = (v3(alvo) - v3(pos)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lente; c.clip_start = .03; sc.collection.objects.link(o); sc.camera = o
sc.render.engine = 'CYCLES'; cy = sc.cycles; pr = bpy.context.preferences.addons['cycles'].preferences; cy.device = 'CPU'
for tipo in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
    try: pr.compute_device_type = tipo; pr.refresh_devices()
    except TypeError: continue
    ds = [d for d in pr.devices if d.type == tipo]
    if ds:
        for d in pr.devices: d.use = d.type == tipo
        cy.device = 'GPU'; break
cy.samples = a.amostras; cy.adaptive_threshold = .025; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 10; cy.diffuse_bounces = 5; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 6; cy.texture_limit_render = '2048'
r = sc.render; r.resolution_x, r.resolution_y = a.largura, int(a.largura * .625); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = expo; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.filepath = str(Path(a.saida).resolve())
if Z:                                                 # câmera esférica com o meio da foto virado para o fundo do lote: é o que modelo_360.html espera
    Path(a.saida).mkdir(parents=True, exist_ok=True); r.resolution_y = a.largura // 2; r.image_settings.quality = 88; c.type = 'PANO'; (c if hasattr(c, 'panorama_type') else c.cycles).panorama_type = 'EQUIRECTANGULAR'; o.rotation_euler = (math.radians(90), 0, 0); alt = {p['id']: p.get('y', 0) for p in P['pisos']}
    for k, p in Z.items(): o.location = (*p['pos'], alt[p['piso']] + 1.55); sc.view_settings.exposure = p.get('expo', .5); r.filepath = str((Path(a.saida) / f'{k}.jpg').resolve()); bpy.ops.render.render(write_still=True); print('360', k, '%.0fs' % (time.time() - T0))
else: bpy.ops.render.render(write_still=True)
print('FIM', a.vista, cy.device, 'sol az %.0f alt %.0f' % (az, al), '%.0fs' % (time.time() - T0))
