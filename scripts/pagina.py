"""Junta projeto e resultado da simulação numa página única, que abre com dois cliques e não usa internet.
Uso: python pagina.py projeto.json simulacao.json saida.html"""
import json, sys
from pathlib import Path
P, R = (json.load(open(a, encoding='utf-8')) for a in sys.argv[1:3]); usados = {e['lugar'] for g in R['gente'].values() for p in g['pessoas'].values() for e in p['passos']}
mov = lambda q: [s for s in q.get('moveis', q['solidos']) if (s[2] - s[0]) * (s[3] - s[1]) > .02 and s[2] <= P['lote'][0] + .2]
D = dict(lote=P['lote'], pisos=[dict(id=q['id'], nome=q['nome'], paredes=q['paredes'], moveis=mov(q)) for q in P['pisos']], comodos=P['comodos'], lugares={k: v for k, v in P['lugares'].items() if k in usados}, zonas={k: dict(nome=v['nome'], mostra=v.get('mostra', True)) for k, v in P['zonas'].items()}, bateria=P['bateria']['kwh'] if P.get('bateria') else 0, laje_cm=P['chuva']['telhado'].get('laje_kg_m2', 100) / 10, sem_passagem=R['sem_passagem'], apertos=[a for a in R['apertos'] if a['larg'] < .6], **{k: R[k] for k in ('ano', 'variantes', 'dias', 'gente', 'chuva')})
h = (Path(__file__).resolve().parent / 'modelo_dia.html').read_text(encoding='utf-8'); h = h.replace('__TITULO__', P['nome'] + ': um dia na casa').replace('__SUB__', P.get('subtitulo', 'Simulação de estudo. Mostra quem está onde, a temperatura, a água e a energia de 5 em 5 minutos.')).replace('__FONTE__', P.get('fontes', '')).replace('__DADOS__', json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
Path(sys.argv[3]).write_text(h, encoding='utf-8'); print('página', sys.argv[3], round(len(h) / 1e6, 2), 'MB')
