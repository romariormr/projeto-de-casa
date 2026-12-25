"""Baixa texturas, modelos e céus livres (CC0) do Poly Haven, direto da origem, com conferência do arquivo.
Uso: python ativos.py PASTA t:leafy_grass t:oak_veneer_01 m:sofa_02 c:kloofendal_48d_partly_cloudy_puresky
t = textura (PASTA/texturas), m = modelo glTF (PASTA/modelos), c = céu HDR (PASTA/ceu). Sem itens: as texturas e os móveis que a cena.py e os pré-modelos usam.
Veja e escolha em https://polyhaven.com. Baixe só o que for usar."""
import hashlib, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
PADRAO = 'laminate_floor_02 asphalt_02 interlocking_concrete_pavers grass_concrete_pavement concrete_pavers leafy_grass oak_veneer_01 rough_linen marble_01'.split()
MOVEIS = 'sofa_02 dining_chair_02 wooden_bowl_01 potted_plant_02 covered_car jacaranda_tree'.split()
def abre(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'blender-script'}), timeout=120).read()
def salva(f, p):
    if p.exists() and p.stat().st_size == f['size']: return
    b = abre(f['url']); assert hashlib.md5(b).hexdigest() == f['md5'], ('arquivo veio errado', p); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
def um(D, item):
    t, n = item.split(':')
    try:
        j = json.loads(abre('https://api.polyhaven.com/files/' + n))
        if t == 'm':
            g = j['gltf']['1k']['gltf']; B = (D / 'modelos' / n).resolve(); salva(g, B / f'{n}.gltf')
            for k, f in g['include'].items(): q = (B / k).resolve(); assert q.is_relative_to(B), ('caminho estranho', k); salva(f, q)
        elif t == 't':
            for s, nomes in (('cor', ('Diffuse', 'Color', 'diff')), ('rug', ('Rough', 'rough'))): salva(next(j[k] for k in nomes if k in j)['2k']['jpg'], D / 'texturas' / f'{n}_{s}.jpg')
        else: salva(j['hdri']['2k']['hdr'], D / 'ceu' / f'{n}.hdr')
        return True, n
    except Exception as e: return False, f'{n}: {type(e).__name__} {e}'
if __name__ == '__main__':
    D = Path(sys.argv[1]); it = sys.argv[2:] or ['t:' + n for n in PADRAO] + ['m:' + n for n in MOVEIS]
    with ThreadPoolExecutor(4) as ex: r = list(ex.map(lambda i: um(D, i), it))
    print('baixados', sum(o for o, _ in r), 'de', len(r)); [print('FALHOU', n) for o, n in r if not o]; sys.exit(any(not o for o, _ in r))
