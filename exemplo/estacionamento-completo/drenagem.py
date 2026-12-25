"""Canaletas, tubos e caixa de retenção. Usa tempestade() da skill. Uso: python codigo/drenagem.py patio.json"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.environ.get('SKILL') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'), 'scripts')); from chuva import tempestade
P = json.load(open(sys.argv[1], encoding='utf-8')); a = P['areas']; tot = a['total']
def tubo(D, s, n=.013): return math.pi * D * D / 4 * (D / 4) ** (2 / 3) * s ** .5 / n * 60000       # cheio, L/min
def canal(b, h, s, n=.015): return b * h * (b * h / (b + 2 * h)) ** (2 / 3) * s ** .5 / n * 60000
print('canaleta 0,20 x 0,20 a 1%%: %.0f L/min | 0,30 x 0,30: %.0f' % (canal(.2, .2, .01), canal(.3, .3, .01))); print('tubo DN300 a 1%%: %.0f | DN250: %.0f | DN200 a 1,3%%: %.0f L/min' % (tubo(.3, .01), tubo(.25, .01), tubo(.2, .013)))
for tr, alt in P['chuva']['alturas_mm'].items():
    ch = tempestade({int(k): v for k, v in alt.items()}); eq = a['equivalente']; pico = max(ch) * eq; bruto = max(ch) * tot
    antes = max(ch) * tot * .25                       # terreno natural, coeficiente 0,25 SUPOSTO
    for lim in (900,):
        v = m = 0
        for mm in ch + [0] * 240: v = max(0, v + mm * eq - lim); m = max(m, v)
        print(f'{tr}: pico {max(ch):.2f} mm/min; bruto {bruto:.0f}; equivalente {pico:.0f} L/min; por canaleta {pico / 2:.0f}; terreno natural {antes:.0f}; soltando {lim} L/min a caixa guarda {m / 1000:.1f} m³')
c = P['patio']['caixa']; A = (c[2] - c[0] - .3) * (c[3] - c[1] - .3); print('caixa: %.1f m² x 1,20 m úteis = %.1f m³' % (A, A * 1.2)); g = P['patio']['verde']
print('jardim de chuva: 5,05 x 11,95 m x 0,15 m de lâmina = %.1f m³' % (5.05 * 11.95 * .15))
