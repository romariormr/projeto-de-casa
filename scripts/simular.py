"""Motor da simulação da casa: gente, calor, água fria e quente, energia (rede, placas e bateria) e chuva, juntos, de 5 em 5 minutos.
Uso: python simular.py projeto.json clima.json saida.json
Formato do projeto: references/formato.md. Estudo para decidir e conversar com profissionais; não substitui projeto com ART."""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sol import sol, na_parede, vidro
from caminho import Piso
import chuva as CH
DT = 5; N = 288                                            # minutos por passo, passos por dia
MESES = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
def hm(t): h, m = t.split(':'); return (int(h) * 60 + int(m)) // DT
def mes(d): return next(k for k in range(12) if d < sum(MESES[:k + 1])) + 1
class Casa:
    def __init__(s, P, C):
        s.P, s.C = P, C; s.L = P['local']; s.Z = P['zonas']; s.A = P['atividades']; s.lug = P['lugares']; s.zl = {k: v.get('zona') for k, v in s.lug.items()}
        s.fase = P.get('fases', {}); s.ess = set(P.get('essenciais', []))
        s.ag = {t: s.agenda(t) for t in P['rotinas']}
    def agenda(s, tipo):
        """Para cada pessoa, o (lugar, atividade, começou agora) de cada passo do dia."""
        o = {}
        for p, r in s.P['rotinas'][tipo].items():
            ev = sorted((hm(a), l, v) for a, l, v in r)
            for _, l, v in ev: assert l in s.lug, ('lugar sem cadastro', l); assert v in s.A, ('atividade sem cadastro', v)
            o[p] = []
            for k in range(N):
                e = [x for x in ev if x[0] <= k] or [ev[-1]]; e = e[-1]; o[p].append((e[1], e[2], e[0] == k))
        return o
    def tipo(s, d): return 'fds' if (d + s.P.get('primeiro_dia_da_semana', 2)) % 7 >= 5 and 'fds' in s.ag else 'semana'          # 0 = segunda
    def clima(s, d, k):
        # temperatura e vento valem no instante; sol e chuva são da hora ANTERIOR ao carimbo (convenção do Open-Meteo)
        def g(a, o): t = d * 24 + k * DT / 60 + o; i = math.floor(t); f = t - i; return a[i % 8760] * (1 - f) + a[(i + 1) % 8760] * f
        return g(s.C['t'], 0), g(s.C['ghi'], .5), g(s.C['dni'], .5), g(s.C['dif'], .5), g(s.C['v'], 0), s.C['vd'][(d * 24 + k // 12) % 8760], s.C['mm'][(d * 24 + k // 12 + 1) % 8760] / 12
    def novo(s): return dict(Ta={z: 28. for z in s.Z}, Tm={z: 28. for z in s.Z}, boiler=s.P['agua_quente']['ajuste'], caixa=s.P['agua']['caixa'], soc=s.P['bateria']['kwh'] if s.P.get('bateria') else 0)
    def dia(s, e, d, tipo=None, rede=lambda k: True, extra=(), guarda=False, semana=None):
        """Um dia inteiro. e = estado (temperaturas, boiler, caixa, bateria), muda no lugar. Devolve somas e, se guarda, as séries."""
        P = s.P; tp = tipo or s.tipo(d); ag = s.ag[tp]; dow = (d + P.get('primeiro_dia_da_semana', 2)) % 7 if semana is None else semana; R = dict(kwh=0, solar=0, rede=0, inj=0, corte=0, agua=0, quente=0, ar={z: 0 for z in s.Z}, circ={}, fase={f: 0 for f in 'ABC'}, pico=0, pico_ess=0, q38=0, vazao=0, hq={z: [] for z in s.Z}, ess=[], pv=[], soc=[]); S = {k: [] for k in ('fora', 'sol', 'mm', 'carga', 'placas', 'bat', 'rede', 'boiler', 'caixa')} if guarda else None
        if guarda: S['T'] = {z: [] for z in s.Z}; S['ar'] = {z: [] for z in s.Z}
        aq, ag_, bat, sv = P['agua_quente'], P['agua'], P.get('bateria'), P.get('solar'); base = P['cargas_fixas'] + list(extra)
        for k in range(N):
            To, ghi, dni, dif, v, vd, mm = s.clima(d, k); az, al = sol(s.L['lat'], s.L['lon'], s.L['fuso'], d + 1, k * DT / 60); rd = rede(k)
            W, X, gente, calor, dorme, acord = {}, {}, {z: 0 for z in s.Z}, {z: 0 for z in s.Z}, {z: 0 for z in s.Z}, {z: 0 for z in s.Z}; fria = quente = vaz = 0
            def liga(c, w, x=None): W[c] = W.get(c, 0) + w; X[c] = X.get(c, 0) + (x or w)
            for b in base:
                if dow in b.get('dias', range(7)) and hm(b.get('de', '00:00')) <= k < (hm(b['ate']) if b.get('ate', '24:00') != '24:00' else N): liga(b['circuito'], b['w'], b.get('pico'))
            juntos = set()
            for p, a in ag.items():
                l, at, novo = a[k]; z = s.zl[l]; A = s.A[at]
                if z: gente[z] += 1; calor[z] += A.get('corpo', 100) * .6; dorme[z] += at == 'dormir'; acord[z] += at != 'dormir'
                for c, w in A.get('liga', {}).items():
                    c = c.replace('{lugar}', s.lug[l].get('tomadas', '')); w = w if isinstance(w, list) else [w, w]
                    if (c, at, z) in juntos and at in P.get('compartilha', []): continue
                    juntos.add((c, at, z)); liga(c, *w)
                    if z: calor[z] += w[0] * A.get('fica', .7)
                if novo or A.get('sempre'): 
                    fria += A.get('fria', 0); q = A.get('morna', 0); vaz += A.get('vazao', 0)
                    if q:
                        espera = s.lug[l].get('espera_l', 0); mq = q * max(0, 38 - ag_['t']) / max(1, e['boiler'] - ag_['t']); quente += min(q, mq) + espera; fria += max(0, q - mq); R['q38'] += e['boiler'] < 40 and 'banheiro' in s.lug[l]
            if al < 6 or ghi < 40:
                for z in s.Z:
                    if acord[z]:
                        lz = s.Z[z].get('luz'); 
                        if lz: liga(lz[0], lz[1]); calor[z] += lz[1]
            # calor: cada zona tem o ar e a massa (parede, laje, piso)
            for z, q in s.Z.items():
                Q = calor[z]; Qs = sum(vidro(j, az, al, dni, dif, ghi) for j in q.get('vidros', [])); G = 0; GT = 0
                for w in q.get('paredes', []): a, b = na_parede(az, al, dni, dif, ghi, w['az']); u = w.get('U', 2.3) * w['m2']; G += u; GT += u * (To + w.get('cor', .4) * (a * w.get('sol', 1) + b) / 20)
                if q.get('teto'): w = q['teto']; u = w.get('U', 1.9) * w['m2']; G += u; GT += u * (To + w.get('cor', .5) * ghi * (1 - w.get('sombra', 0)) / 20 - (3 if ghi < 5 else 0))
                ar = q.get('ar'); tm = e['Tm'][z]; ta = e['Ta'][z]; usa = ar and rd | (ar['circuito'] in s.ess) and (dorme[z] if ar['quando'] == 'dormir' else gente[z] and hm(ar['de']) <= k < hm(ar['ate'])); vt = q.get('vento'); ach = .7; vol = q['area'] * q['pe']
                if vt and not usa and To < ta + 1:
                    i = max(0, math.cos(math.radians(vd - vt['az']))); ef = 1 / math.sqrt(1 / vt['entra'] ** 2 + 1 / vt['sai'] ** 2); ach = min(25, .7 + .6 * ef * v * vt.get('bairro', .45) * math.sqrt(.2 + .8 * i) * 3600 / vol)
                gv = .335 * ach * vol; gw = sum(5.7 * j['w'] * j['h'] for j in q.get('vidros', [])); gm = 9 * q['area']; Ca = 6 * q['area'] * 1000 * q['pe'] / 2.7; Cm = q.get('massa', 260) * 1000 * q['area']; dt = DT * 60
                num = Ca / dt * ta + (gv + gw) * To + gm * tm + Q + .4 * Qs; den = Ca / dt + gv + gw + gm; ta2 = num / den; w_ar = 0
                if usa and ta2 > ar['ajuste']:
                    tira = min(ar['btu'] * .293 * .8, (ta2 - ar['ajuste']) * den); ta2 -= tira / den; w_ar = tira / .8 / ar.get('cop', 3.4); liga(ar['circuito'], w_ar, max(w_ar, ar.get('w', 0) * min(1, tira / (ar['btu'] * .293 * .8)))); R['ar'][z] += w_ar * DT / 60000
                e['Tm'][z] = tm + dt / Cm * (gm * (ta2 - tm) + GT - G * tm + .6 * Qs); e['Ta'][z] = ta2
                if gente[z]: R['hq'][z].append(((ta2 + e['Tm'][z]) / 2, gente[z], bool(usa)))
                if guarda: S['T'][z].append(round(ta2, 1)); S['ar'][z].append(round(w_ar))
            # água
            tot = fria + quente; e['caixa'] = min(ag_['caixa'], e['caixa'] - tot + (ag_['rua_lmin'] * DT if ag_.get('rua', True) else 0)); R['agua'] += tot; R['quente'] += quente; R['vazao'] = max(R['vazao'], vaz)
            if vaz and ag_.get('bomba'): liga(ag_['bomba'][0], ag_['bomba'][1] * .5, ag_['bomba'][1])
            V = aq['litros']; e['boiler'] += (quente * (ag_['t'] - e['boiler']) - aq.get('perda', 2.2) * (e['boiler'] - To) * DT / 60 * .86) / V
            hora_ok = hm(aq['de']) <= k < hm(aq['ate'])
            if rd and ((hora_ok and e['boiler'] < aq['ajuste'] - (0 if e.get('hp') else 3)) or e['boiler'] < aq.get('minimo', 45)): e['hp'] = True; w = aq['w']; liga(aq['circuito'], w, aq.get('pico', w)); e['boiler'] += w * aq['cop'] * DT * 60 / 4186 / V
            else: e['hp'] = False
            # energia
            ce = sum(w for c, w in W.items() if c in s.ess) / 1000; ct = sum(W.values()) / 1000; pv = 0 if not sv else sv['kwp'] * ghi / 1000 * sv['rend']; h = DT / 60; R['ess'].append(ce); R['pv'].append(pv)
            if rd: serve = ct
            else: serve = ce; R['corte'] += (ct - ce) * h
            falta = serve - pv; g = 0
            if bat:
                mn = bat['kwh'] * (bat['reserva'] if rd else 0); ef = bat['efic'] ** .5
                if falta < 0: x = min(-falta * h * ef, bat['kwh'] - e['soc'], bat['kw'] * h); e['soc'] += x; falta += x / ef / h
                else: x = min(falta * h / ef, max(0, e['soc'] - mn), bat['kw'] * h); e['soc'] -= x; falta -= x * ef / h
            R['soc'].append(e['soc'])
            if rd: g = falta
            elif falta > .01: R['apagao'] = R.get('apagao', 0) + h
            R['kwh'] += serve * h; R['solar'] += pv * h; R['rede'] += max(0, g) * h; R['inj'] += max(0, -g) * h
            for c, w in W.items(): R['circ'][c] = R['circ'].get(c, 0) + w * h / 1000
            f = {x: sum(w for c, w in X.items() if s.fase.get(c) == x) / P.get('volts', 220) for x in 'ABC'}
            for x in f: 
                if f[x] > R['fase'][x]: R['fase'][x] = round(f[x], 1)
            R['pico'] = max(R['pico'], sum(X.values()) / 1000); R['pico_ess'] = max(R['pico_ess'], sum(w for c, w in X.items() if c in s.ess) / 1000)
            if guarda:
                for n, x in (('fora', round(To, 1)), ('sol', round(ghi)), ('mm', round(mm * 12, 1)), ('carga', round(serve, 2)), ('placas', round(pv, 2)), ('bat', round(e['soc'], 2)), ('rede', round(g, 2)), ('boiler', round(e['boiler'], 1)), ('caixa', round(e['caixa']))): S[n].append(x)
        if guarda: R['S'] = S
        return R
def ano(c, extra=()):
    e = c.novo(); 
    for d in range(360, 365): c.dia(e, d, extra=extra)
    return [c.dia(e, d, extra=extra) for d in range(365)]
def autonomia(c, rs, hora, uso=1, reserva=None, teto=72):
    """Falta de luz começando à `hora` em cada dia do ano, só com os circuitos essenciais, partindo da carga que a bateria tinha naquele momento.
    uso = multiplica o gasto (gente gasta diferente do previsto). Devolve horas até a bateria acabar."""
    b = c.P['bateria']; ess = [x for r in rs for x in r['ess']]; pv = [x for r in rs for x in r['pv']]; sc = [x for r in rs for x in r['soc']]; o = []; ef = b['efic'] ** .5; h = DT / 60; M = len(ess)
    for d in range(365):
        i0 = d * N + hora * 12; soc = max(sc[i0 - 1], b['kwh'] * (reserva or 0)); t = 0
        while t < teto * 12:
            i = (i0 + t) % M; f = (ess[i] * uso - pv[i]) * h; soc = min(b['kwh'], soc + min(-f, b['kw'] * h) * ef) if f < 0 else soc - f / ef
            if soc < 0: break
            t += 1
        o.append(t / 12)
    return o
def pessoas(c):
    """Caminhos, distância, escada, banheiro disputado e pontos apertados."""
    P = c.P; G = {p['id']: Piso(P['lote'][0], P['lote'][1], p['solidos']) for p in P['pisos']}; esc = P.get('escada'); cache = {}; ap = {}
    def rota(a, b):
        if (a, b) in cache: return cache[a, b]
        A, B = c.lug[a], c.lug[b]
        if a == b: r = None
        elif A['piso'] == B['piso']: q = G[A['piso']].rota(A['pos'], B['pos']); r = q and dict(tr=[dict(piso=A['piso'], pts=q['pts'])], m=q['m'], esc=0); ver(a, b, A['piso'], q)
        else:
            sobe = [p['id'] for p in P['pisos']].index(B['piso']) > [p['id'] for p in P['pisos']].index(A['piso']); e0, e1 = (esc['baixo'], esc['cima']) if sobe else (esc['cima'], esc['baixo']); q, w = G[A['piso']].rota(A['pos'], e0), G[B['piso']].rota(e1, B['pos']); ver(a, 'escada', A['piso'], q); ver('escada', b, B['piso'], w)
            r = q and w and dict(tr=[dict(piso=A['piso'], pts=q['pts']), dict(piso='escada', pts=esc['linha'] if sobe else esc['linha'][::-1]), dict(piso=B['piso'], pts=w['pts'])], m=round(q['m'] + w['m'] + esc['m'], 1), esc=1)
        cache[a, b] = r; return r
    def ver(a, b, piso, q):
        if q is None: ap[f'{a} → {b}'] = dict(sem_passagem=True); return
        if q['aperto']: 
            k = (piso, round(q['onde'][0] * 2) / 2, round(q['onde'][1] * 2) / 2); v = ap.get(k)
            if not v or q['aperto'] < v['larg']: ap[k] = dict(piso=piso, onde=q['onde'], larg=q['aperto'], ex=f'{a} → {b}')
    out = {}
    for t, ag in c.ag.items():
        o = dict(pessoas={}, banheiro=[]); 
        for p, a in ag.items():
            tr, m, es = [], 0, 0
            for k in range(N):
                if a[k][2] or k == 0:
                    ant = a[k - 1][0]; r = rota(ant, a[k][0]) if ant != a[k][0] else None
                    if r: m += r['m']; es += r['esc']
                    tr.append(dict(k=k, lugar=a[k][0], faz=a[k][1], rota=r['tr'] if r else None))
            o['pessoas'][p] = dict(passos=tr, metros=round(m), escada=es)
        for l in {l for l in c.lug if c.lug[l].get('banheiro')}:
            for k in range(N):
                q = [p for p, a in ag.items() if c.lug[a[k][0]].get('banheiro') == c.lug[l]['banheiro']]
                if len(q) > 1: o['banheiro'].append((c.lug[l]['banheiro'], k, q))
        o['banheiro'] = [list(x) for x in {(b, k, tuple(q)) for b, k, q in o['banheiro']}]; out[t] = o
    return out, sorted((v for v in ap.values() if 'larg' in v), key=lambda v: v['larg']), [k for k, v in ap.items() if 'sem_passagem' in v]
def temporal(P):
    T = P['chuva']; o = {}; t = T['telhado']
    for tr, alt in T['alturas_mm'].items():
        ch = CH.tempestade({int(k): v for k, v in alt.items()}); q = {}
        q['tudo limpo'] = CH.cobertura(ch, t['recebe'], t['piso'], t['ralos'], t['tubo_lmin']); q['um ralo entupido'] = CH.cobertura(ch, t['recebe'], t['piso'], t['ralos'][1:], t['tubo_lmin']); q['todos entupidos'] = CH.cobertura(ch, t['recebe'], t['piso'], [], 0); q['todos entupidos, com saída de emergência'] = CH.cobertura(ch, t['recebe'], t['piso'], [], 0, tuple(t['emergencia']))
        s = T['terreno']; o[tr] = dict(mm_1h=round(sum(ch)), por_min=[round(x, 2) for x in ch], telhado=q, quintal={f'solo {i} mm/h, {"com" if dr else "sem"} dreno': CH.terreno(ch, s['verde'], s['duro'], i, dr, s.get('acumula')) for i in s['solo_mm_h'] for dr in (0, s['dreno_lmin'])})
        tot = T['tubo_final']; o[tr]['tubo_final'] = dict(pede=round(max(q['tudo limpo']['lmin']) + max(ch) * tot['area_extra']), cabe=tot['cabe_lmin'])
    return o
def pct(v, p): v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]
def resumo(c, rs, extra=()):
    P = c.P; r = dict(kwh_mes=round(sum(x['kwh'] for x in rs) / 12), solar_mes=round(sum(x['solar'] for x in rs) / 12), da_rede_mes=round(sum(x['rede'] for x in rs) / 12), injeta_mes=round(sum(x['inj'] for x in rs) / 12), pico_kw=round(max(x['pico'] for x in rs), 1), pico_essencial_kw=round(max(x['pico_ess'] for x in rs), 1), corrente={f: max(x['fase'][f] for x in rs) for f in 'ABC'})
    r['usa_na_hora'] = round(1 - r['injeta_mes'] / max(1, r['solar_mes']), 2); ci = {}
    for x in rs:
        for k, v in x['circ'].items(): ci[k] = ci.get(k, 0) + v / 12
    r['circuitos_mes'] = {k: round(v, 1) for k, v in sorted(ci.items(), key=lambda q: -q[1])}; ag = [x['agua'] for x in rs]; r['agua'] = dict(media_dia=round(sum(ag) / 365), maior_dia=round(max(ag)), quente_dia=round(sum(x['quente'] for x in rs) / 365), banhos_mornos_frios=sum(x['q38'] for x in rs), vazao_junta=max(x['vazao'] for x in rs), dias_sem_rua=round(P['agua']['caixa'] / (sum(ag) / 365), 1))
    r['conforto'] = {}
    for z in c.Z:
        h = [q for x in rs for q in x['hq'][z]]; s = [q[0] for q in h if not q[2]]
        r['conforto'][z] = dict(horas_com_gente=round(len(h) / 12 / 365, 1), sem_ar_media=round(sum(s) / len(s), 1) if s else None, sem_ar_pior=round(pct(s, .98), 1) if s else None, quente_demais=round(sum(t > P.get('limite_conforto', 29.6) for t in s) / 12 / 365, 1), ar_kwh_mes=round(sum(x['ar'][z] for x in rs) / 12))
    if P.get('bateria'):
        g = lambda v: dict(pior=round(min(v), 1), um_em_dez=round(pct(v, .1), 1), tipico=round(pct(v, .5), 1), passa_24h=round(sum(a >= 24 for a in v) / 365, 2)); r['falta_de_luz'] = {f'começa às {h}h': g(autonomia(c, rs, h)) for h in (0, 6, 12, 18)}
        r['falta_de_luz']['começa às 0h, gastando 50 % a mais'] = g(autonomia(c, rs, 0, 1.5)); r['falta_de_luz']['começa às 18h, gastando 50 % a mais'] = g(autonomia(c, rs, 18, 1.5)); r['falta_de_luz']['começa às 0h, reserva de 60 %'] = g(autonomia(c, rs, 0, 1, .6))
    return r
def variante(a):
    P, C, v = a; Q = json.loads(json.dumps(P))
    for cam, val in v.get('muda', {}).items():
        o = Q; ks = cam.split('/')
        for k in ks[:-1]: o = o[int(k)] if isinstance(o, list) else o[k]
        o[int(ks[-1]) if isinstance(o, list) else ks[-1]] = val
    cv = Casa(Q, C); return resumo(cv, ano(cv, v.get('extra', [])))
def rodar(P, C):
    t0 = time.time(); c = Casa(P, C); rs = ano(c); R = dict(ano=resumo(c, rs), variantes={}, dias={})
    R['gente'], R['apertos'], R['sem_passagem'] = pessoas(c); R['chuva'] = temporal(P)
    if P.get('variantes'):
        with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex: R['variantes'] = dict(zip(P['variantes'], ex.map(variante, [(P, C, v) for v in P['variantes'].values()])))
    for n, v in P['dias_para_ver'].items():
        d = v['dia']; e = c.novo(); sem = v.get('dia_semana', 2 if v['rotina'] == 'semana' else 5)
        for q in range(d - 4, d): c.dia(e, q % 365, v['rotina'], semana=sem)
        rd = (lambda k: True) if 'sem_luz' not in v else (lambda k, a=hm(v['sem_luz'][0]), b=(hm(v['sem_luz'][1]) if v['sem_luz'][1] != '24:00' else N): not a <= k < b)
        x = c.dia(e, d, v['rotina'], rede=rd, guarda=True, semana=sem); R['dias'][n] = dict(rotina=v['rotina'], nota=v.get('nota', ''), series=x['S'], kwh=round(x['kwh'], 1), solar=round(x['solar'], 1), agua=round(x['agua']), sem_luz=v.get('sem_luz'))
    R['segundos'] = round(time.time() - t0, 1); return R
if __name__ == '__main__':
    P, C = (json.load(open(a, encoding='utf-8')) for a in sys.argv[1:3]); R = rodar(P, C); json.dump(R, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    a = R['ano']; print('ANO', json.dumps({k: v for k, v in a.items() if k != 'circuitos_mes'}, ensure_ascii=False)); print('CIRCUITOS', a['circuitos_mes'])
    for n, v in R['variantes'].items(): print('VARIANTE', n, json.dumps({k: v[k] for k in v if k != 'circuitos_mes'}, ensure_ascii=False))
    for t, g in R['gente'].items(): print('GENTE', t, {p: (v['metros'], v['escada']) for p, v in g['pessoas'].items()}, 'banheiro disputado', len(g['banheiro']) * DT, 'min')
    print('APERTOS', R['apertos'][:8]); print('SEM PASSAGEM', R['sem_passagem'])
    for tr, x in R['chuva'].items(): print('CHUVA', tr, x['mm_1h'], 'mm/h', {k: v['max_cm'] for k, v in x['telhado'].items()}, x['quintal'], x['tubo_final'])
    print('segundos', R['segundos'])
    if R['sem_passagem']: sys.exit('ERRO: alguém não consegue chegar a ' + ', '.join(R['sem_passagem']) + '. O arquivo foi gravado, mas corrija a planta antes de usar.')
