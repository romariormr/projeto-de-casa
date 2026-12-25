"""Baixa o clima de hora em hora do lugar (Open-Meteo, reanálise ERA5) e grava um arquivo pequeno.
Uso: python clima.py LAT LON saida.json [ano_inicial ano_final]
Só a coordenada arredondada em 0,1 grau (cerca de 11 km) sai do computador: nunca o endereço.
A reanálise suaviza temporal: para calha, tubo e laje use a equação de chuva da cidade, não este arquivo."""
import json, sys, urllib.request, statistics as st
def baixar(lat, lon, a0, a1):
    v = 'temperature_2m,relative_humidity_2m,shortwave_radiation,direct_normal_irradiance,diffuse_radiation,wind_speed_10m,wind_direction_10m,precipitation'
    u = f'https://archive-api.open-meteo.com/v1/archive?latitude={lat:.1f}&longitude={lon:.1f}&start_date={a0}-01-01&end_date={a1}-12-31&hourly={v}&timezone=auto'
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'estudo-de-casa'}), timeout=90) as r: return json.load(r)
def ano_tipico(h):
    """Mês a mês, escolhe o ano mais perto da média de temperatura, sol e chuva; junta tudo num ano de 365 dias."""
    anos = sorted({t[:4] for t in h['time']}); ks = ['temperature_2m', 'shortwave_radiation', 'precipitation']; ix = {}
    for i, t in enumerate(h['time']):
        if t[5:10] != '02-29': ix.setdefault((t[:4], t[5:7]), []).append(i)
    esc, out = {}, []
    for m in (f'{k:02d}' for k in range(1, 13)):
        md = {(a, k): st.mean(h[k][i] for i in ix[a, m]) for a in anos for k in ks}; ref = {k: st.mean(md[a, k] for a in anos) for k in ks}; dp = {k: st.pstdev([md[a, k] for a in anos]) or 1 for k in ks}
        esc[m] = min(anos, key=lambda a: sum(abs(md[a, k] - ref[k]) / dp[k] for k in ks)); out += ix[esc[m], m]
    return esc, out
if __name__ == '__main__':
    lat, lon, saida = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; a0, a1 = (sys.argv[4:6] + [2019, 2024])[:2] if len(sys.argv) > 5 else (2019, 2024)
    c = baixar(lat, lon, a0, a1); h = c['hourly']; esc, ix = ano_tipico(h); p = lambda k, f=1, n=1: [round((h[k][i] or 0) * f, n) for i in ix]
    d = dict(fonte='Open-Meteo, reanálise ERA5', lat=round(lat, 1), lon=round(lon, 1), anos=[int(a0), int(a1)], meses=esc, t=p('temperature_2m'), ur=p('relative_humidity_2m', 1, 0), ghi=p('shortwave_radiation', 1, 0), dni=p('direct_normal_irradiance', 1, 0), dif=p('diffuse_radiation', 1, 0), v=p('wind_speed_10m', 1 / 3.6), vd=p('wind_direction_10m', 1, 0), mm=p('precipitation'))
    assert len(d['t']) == 8760, len(d['t']); json.dump(d, open(saida, 'w', encoding='utf-8'), separators=(',', ':')); print('clima gravado:', saida, 'média', round(st.mean(d['t']), 1), '°C; sol', round(sum(d['ghi']) / 365000, 2), 'kWh/m² por dia; chuva', round(sum(d['mm'])), 'mm/ano')
