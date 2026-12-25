"""Casa em 3D para andar por dentro, num arquivo só, que abre com dois cliques. Volumes e cores simples, com sol e sombra na hora escolhida; não é a imagem realista do Blender.
Uso: python andar.py projeto.json andar.html [--dia 172]"""
import json, math, sys
from pathlib import Path
from sol import sol
A = Path(__file__).resolve().parent / 'andar'; P = json.load(open(sys.argv[1], encoding='utf-8')); dia = int(sys.argv[sys.argv.index('--dia') + 1]) if '--dia' in sys.argv else 172; lo = P['local']; ids = [q['id'] for q in P['pisos']]; SOL = []
for m in range(5 * 60, 19 * 60 + 1, 30):
    az, al = sol(lo['lat'], lo['lon'], lo['fuso'], dia, m / 60)
    if al > 4: t, h = math.radians(az - lo['frente'] - 180), math.radians(al); SOL.append(dict(h=f'{m // 60}.{m % 60:02d}', v=[round(v, 4) for v in (math.sin(t) * math.cos(h), math.cos(t) * math.cos(h), math.sin(h))]))
D = dict(lote=P['lote'], pisos=[dict(y=q.get('y', 0), solidos=q['solidos'], blocos=q['blocos'], chao=[b['c'][:4] for b in q['blocos'] if b['m'] == 'laje']) for q in P['pisos']], comodos=[dict(nome=c['nome'], n=ids.index(c['piso']), ret=c['ret']) for c in P.get('comodos', [])], sol=SOL, inicio=[dict(nome=p['nome'], n=ids.index(p['piso']), pos=p['pos'], olhar=p['olhar']) for p in P['passeio'].values()])
h = (A / 'modelo_andar.html').read_text(encoding='utf-8'); js = (A / 'andar.min.js').read_text(encoding='utf-8').replace('</script', '<\\/script'); h = h.replace('pela casa', 'pelo pátio').replace('da casa em 3D', 'do pátio em 3D') if P.get('tipo') == 'pátio' else h; h = h.replace('__TITULO__', P['nome']).replace('__DADOS__', json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('__CODIGO__', js); Path(sys.argv[2]).write_text(h, encoding='utf-8'); print('ANDAR', sys.argv[2], round(len(h) / 1e6, 2), 'MB,', len(D['inicio']), 'lugares')
