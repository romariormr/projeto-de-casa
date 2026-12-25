"""Posição do sol, sombra de beiral e sol que atravessa o vidro. Sem dependências."""
import math
def sol(lat, lon, fuso, n, hora):
    """(azimute, altura) em graus. n = dia do ano (1 a 365), hora de relógio."""
    b = math.radians(360 * (n - 81) / 364); eq = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    de, la, h = math.radians(23.45 * math.sin(b)), math.radians(lat), math.radians(15 * (hora + (4 * (lon - 15 * fuso) + eq) / 60 - 12))
    al = math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(h)); az = math.atan2(-math.cos(de) * math.sin(h), math.sin(de) * math.cos(la) - math.cos(de) * math.sin(la) * math.cos(h))
    return math.degrees(az) % 360, math.degrees(al)
def na_parede(az, al, dni, dif, ghi, azp):
    """W/m² que chegam a uma parede virada para azp: direto, difuso do céu e reflexo do chão (20 %)."""
    c = math.cos(math.radians(al)) * math.cos(math.radians(az - azp)) if al > 2 else 0
    return max(0, c) * dni, .5 * dif + .1 * ghi
def vidro(j, az, al, dni, dif, ghi):
    """Watts que entram por uma janela j = dict(az, w, h, beiral, folga, fator). beiral = avanço (m), folga = altura entre o topo do vidro e o beiral; fator = o que a veneziana ou cortina externa deixa passar."""
    d, f = na_parede(az, al, dni, dif, ghi, j['az']); s = 1
    if d and j.get('beiral'):
        t = math.tan(math.radians(al)) / max(.05, math.cos(math.radians(az - j['az']))); s = 1 - min(1, max(0, j['beiral'] * t - j.get('folga', 0)) / j['h'])
    return (d * s * .8 + f * (.7 if j.get('beiral') else 1) * .75) * j['w'] * j['h'] * j.get('fator', 1)
