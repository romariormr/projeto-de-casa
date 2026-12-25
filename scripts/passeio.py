"""Junta as fotos 360 numa página que abre com dois cliques, sem internet.
1) blender -b --factory-startup -P cena.py -- projeto.json PASTA_360 360 --largura 4096 --amostras 32 [--ativos ativos]
2) python passeio.py projeto.json PASTA_360 PASTA_SAIDA   ->  PASTA_SAIDA/index.html e fotos/
Pontos em projeto['passeio']: nome curto -> nome, piso, pos [x, d], olhar [x, d, altura], vai [[ponto, x, d, altura], ...], expo. Confere: toda ida tem volta e nenhum ponto está dentro de parede ou móvel."""
import base64, json, sys
from pathlib import Path
P = json.load(open(sys.argv[1], encoding='utf-8')); E, S = Path(sys.argv[2]), Path(sys.argv[3]); (S / 'fotos').mkdir(parents=True, exist_ok=True); Z = P['passeio']; G = {q['id']: q for q in P['pisos']}; ids = list(G)
for k, p in Z.items():
    for v in p['vai']: assert v[0] in Z and any(w[0] == k for w in Z[v[0]]['vai']), ('ida sem volta', k, v[0])
    for r in G[p['piso']]['solidos']: assert not (r[0] < p['pos'][0] < r[2] and r[1] < p['pos'][1] < r[3]), ('ponto dentro de parede ou móvel', k, r)
    (S / 'fotos' / f'{k}.js').write_text(f"FOTO360('{k}','data:image/jpeg;base64,{base64.b64encode((E / f'{k}.jpg').read_bytes()).decode()}')", encoding='ascii')
D = dict(titulo=P['nome'], lote=P['lote'], andares=[q['nome'] for q in P['pisos']], plantas=[q['paredes'] for q in P['pisos']], pontos={k: dict(nome=p['nome'], pos=p['pos'], andar=ids.index(p['piso']), piso=G[p['piso']].get('y', 0), olhar=p['olhar'], vai=p['vai']) for k, p in Z.items()})
h = (Path(__file__).resolve().parent / 'modelo_360.html').read_text(encoding='utf-8'); assert h.count('/*DADOS*/null') == 1; (S / 'index.html').write_text(h.replace('/*DADOS*/null', json.dumps(D, ensure_ascii=False).replace('</', '<\\/')), encoding='utf-8'); print('PASSEIO', len(Z), 'pontos', round(sum(f.stat().st_size for f in S.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
