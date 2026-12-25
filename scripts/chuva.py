"""Temporal de projeto na cobertura e no terreno. Alturas de chuva (mm) por duração (min), da equação IDF da cidade.
Para pátio ou estacionamento: python chuva.py patio.json   (lê chuva.alturas_mm e chuva.patio)"""
import json, math, sys
def tempestade(alt, dur=60, dt=1):
    """Blocos alternados: o pior trecho no meio. alt = {5: mm, 10: mm, ...}. Devolve mm por minuto."""
    ks = sorted(alt); f = lambda t: 0 if t <= 0 else (alt[ks[0]] * t / ks[0] if t <= ks[0] else next(alt[a] + (alt[b] - alt[a]) * (t - a) / (b - a) for a, b in zip(ks, ks[1:]) if t <= b))
    inc = sorted((f(t) - f(t - dt) for t in range(dt, dur + 1, dt)), reverse=True); s = [0] * len(inc); m = len(inc) // 2
    for k, v in enumerate(inc): s[m + (k + 1) // 2 * (-1 if k % 2 else 1)] = v
    return s
def ralo(h, d):
    """Vazão (L/min) que um ralo de diâmetro d (m) engole com h (m) de lâmina: vertedor até virar orifício. Sem grelha suja."""
    if h <= 0: return 0
    return min(1.7 * math.pi * d * h ** 1.5, .6 * math.pi * d * d / 4 * math.sqrt(2 * 9.81 * h)) * 60000
def cobertura(ch, area, piso, ralos, tubo_lmin, ladrao=None):
    """Enche e esvazia a laje minuto a minuto. area = que recebe chuva, piso = que guarda água, ralos = diâmetros abertos,
    tubo_lmin = limite do tubo que leva embora, ladrao = (altura, largura) da saída de emergência."""
    v = 0; hs, sai = [], []
    for mm in ch + [0] * 60:
        q_t = 0
        for k in range(20):
            v += mm * area / 20; h = v / 1000 / piso; q = min(sum(ralo(h, d) for d in ralos), tubo_lmin) if ralos else 0; e = 1.7 * ladrao[1] * max(0, h - ladrao[0]) ** 1.5 * 60000 if ladrao else 0
            q = min(q, max(0, v * 20 - e)); v = max(0, v - (q + e) / 20); q_t += q / 20
        hs.append(v / piso / 10); sai.append(q_t)                       # cm e L/min
    return dict(cm=[round(x, 2) for x in hs], lmin=[round(x) for x in sai], max_cm=round(max(hs), 1), kg_m2=round(max(hs) * 10), pico_lmin=round(max(sai)))
def terreno(ch, verde, duro, infil, dreno_lmin=0, acumula=None):
    """Lâmina no quintal: verde = m² que absorvem, duro = m² que escorrem para ele, infil = mm/h do solo, dreno = saída por ralo ou canaleta,
    acumula = m² onde a água fica (sem ele, o verde; sem verde, o piso duro)."""
    base = acumula or verde or duro
    v, m, seca = 0, 0, None
    for k, mm in enumerate(ch + [0] * 1440):
        v = max(0, v + mm * (verde + duro) - infil / 60 * verde - dreno_lmin); m = max(m, v / base / 10)
        if k > len(ch) and v == 0 and seca is None: seca = k - len(ch)
    return dict(max_cm=round(m, 1), some_em_min=seca)
if __name__ == '__main__':
    P = json.load(open(sys.argv[1], encoding='utf-8')); q = P['chuva']['patio']; C = dict(duro=.95, bloco=.55, verde=.15) | P['chuva'].get('coeficientes', {}); eq = sum(q.get(k, 0) * C[k] for k in ('duro', 'bloco', 'verde')); solta = P['chuva'].get('solta_lmin')      # quanto de cada piso escorre: supostos, o engenheiro confirma
    for tr, alt in P['chuva']['alturas_mm'].items():
        ch = tempestade({int(k): v for k, v in alt.items()}); v = cx = 0
        for mm in ch + [0] * 240: v = max(0, v + mm * eq - (solta or 0)); cx = max(cx, v)
        print(f'{tr}: {sum(ch):.0f} mm em 1 h; canaleta e tubo precisam levar {max(ch) * eq:.0f} L/min; ' + (f'soltando só {solta:g} L/min, a caixa precisa guardar {cx / 1000:.1f} m³' if solta else f'sem saída, junta {cx / 1000:.1f} m³'))
