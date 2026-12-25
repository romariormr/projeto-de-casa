"""Modelo 3D aberto para o arquiteto: FreeCAD (.FCStd) e IFC (abre no Revit, ArchiCAD, BlenderBIM). Paredes com vãos, portas, janelas e lajes em peças separadas.
Uso: freecadcmd cad.py   com PROJETO=projeto.json e SAIDA=pasta no ambiente. Bash: PROJETO=casa.json SAIDA=cad freecadcmd scripts/cad.py
PowerShell: $env:PROJETO='casa.json'; $env:SAIDA='cad'; & freecadcmd scripts/cad.py . O arquivo fica em milímetros."""
import json, os, sys, traceback
import FreeCAD as App, Part, Arch
cod = 1
try:
    P = json.load(open(os.environ['PROJETO'], encoding='utf-8')); S = os.path.abspath(os.environ['SAIDA']); os.makedirs(S, exist_ok=True); K = 1000; doc = App.newDocument('Casa'); cont = {}
    cx = lambda x0, d0, x1, d1, y0, y1: Part.makeBox((x1 - x0) * K, (d1 - d0) * K, (y1 - y0) * K, App.Vector(x0 * K, d0 * K, y0 * K)); pav = []
    for q in P['pisos']:
        Y = q.get('y', 0); ps = []
        def peca(tipo, forma, ifc):
            cont[tipo] = cont.get(tipo, 0) + 1; assert forma.isValid(), tipo; f = doc.addObject('Part::Feature', 'f_%s_%d' % (tipo, cont[tipo])); f.Shape = forma; o = Arch.makeComponent(f); o.Label = '%s %02d' % (tipo, cont[tipo]); o.IfcType = ifc; ps.append(o)
        for w in q['cad']:
            x0, d0, x1, d1 = w['c']; ao_x = x1 - x0 > d1 - d0; s = cx(x0, d0, x1, d1, Y, Y + w['alt']); m = (d0 + d1) / 2 if ao_x else (x0 + x1) / 2; r = lambda u, v, a, b, t: cx(*((u, m - t, v, m + t) if ao_x else (m - t, u, m + t, v)), a, b)
            for u, v, ya, yb, t in w['vaos']:
                t = {'correr': 'porta'}.get(t, t.split(':')[0])
                s = s.cut(r(u, v, Y + ya - (.01 if ya == 0 else 0), Y + yb, .5)); j = t == 'janela'
                if t in ('janela', 'porta'): e = .03 if j else .04; peca('Janela' if j else 'Porta', r(u, v, Y + ya, Y + yb, e).cut(r(u + .045, v - .045, Y + ya + (.045 if j else -.02), Y + yb - .045, e + .01)).fuse(r(u + .045, v - .045, Y + ya + .01, Y + yb - .045, .004 if j else .02)), 'Window' if j else 'Door')
            peca('Muro' if w['m'] == 'muro' else 'Parede', s, 'Wall')
        for b in q['blocos']:
            if b['m'] in ('laje', 'teto'): peca('Laje', cx(*b['c']), 'Slab')
            elif b['m'] in ('asfalto', 'concregrama', 'calcada', 'concreto', 'guia') and b['c'][4] <= Y: peca('Pavimento', cx(*b['c']), 'Slab')
        p = Arch.makeFloor(ps); p.Label = q['nome']; pav.append(p)
    pr = Arch.makeBuilding(pav); pr.Label = P['nome'] + ' (estudo)'; doc.recompute(); doc.saveAs(S + '/casa.FCStd')
    from importers import exportIFC
    exportIFC.export([pr], S + '/casa.ifc'); import ifcopenshell
    f = ifcopenshell.open(S + '/casa.ifc'); n = {t: len(f.by_type(t)) for t in ('IfcBuildingStorey', 'IfcWall', 'IfcWindow', 'IfcDoor', 'IfcSlab')}; assert n['IfcWall'] == sum(len(q['cad']) for q in P['pisos']) and n['IfcBuildingStorey'] == len(P['pisos']), n; print('CAD OK', cont, n); cod = 0
except Exception: traceback.print_exc()
sys.stdout.flush(); sys.stderr.flush(); os._exit(cod)
