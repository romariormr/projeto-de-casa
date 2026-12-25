"""Pré-modelos inventados, para começar um projeto novo de um ponto que já funciona: casa térrea, sobrado e estacionamento.
Uso: python premodelo.py terrea|sobrado|estacionamento saida.json [--lat -16.7 --lon -49.3 --fuso -3 --frente 270] [--largura 20 --fundo 30]
frente = para onde a frente olha, em graus (0 norte, 90 leste, 180 sul, 270 oeste). largura e fundo valem só para o estacionamento.
Para a casa de verdade: copie a função do tipo mais parecido para um arquivo do projeto e troque as medidas. Formato: references/formato.md.
As alturas de chuva daqui são EXEMPLO; troque pela equação da cidade (references/solo-e-chuva.md)."""
import argparse, json
class Planta:
    """Um andar. Eixos: x da divisa esquerda para a direita, d da rua para os fundos, y para cima. Tudo em metros."""
    def __init__(s, id, nome, y=0, pe=2.7): s.id, s.nome, s.y, s.pe, s.paredes, s.solidos, s.moveis, s.blocos, s.cad, s.modelos = id, nome, y, pe, [], [], [], [], [], []
    def bloco(s, x0, d0, x1, d1, y0, y1, m, parte=None, troca=None): s.blocos.append(dict(c=[round(v, 3) for v in (x0, d0, x1, d1, s.y + y0, s.y + y1)], m=m, parte=parte or s.id, **({'troca': troca} if troca else {})))
    def parede(s, x0, d0, x1, d1, vaos=(), m='parede', alt=None):
        """vaos = [(início, fim, base, topo, tipo)] ao longo do lado maior. tipo: 'janela', 'livre' (sem folha), 'correr' (metade fixa de vidro, metade aberta) ou 'porta'.
        Porta: 'porta:a+' = dobradiça no começo do vão (a) ou no fim (b), abre para x ou d crescente (+) ou decrescente (-). Só 'porta' vale 'a+'."""
        ao_x = x1 - x0 > d1 - d0; a, b = (x0, x1) if ao_x else (d0, d1); alt = alt or s.pe; s.cad.append(dict(c=[x0, d0, x1, d1], alt=alt, m=m, vaos=[list(v) for v in sorted(vaos)])); k = a; r = lambda u, v: (u, d0, v, d1) if ao_x else (x0, u, x1, v)
        for u, v, ya, yb, t in sorted(vaos):
            assert a <= u < v <= b, ('vão fora da parede', u, v)
            if u > k: s._solido(r(k, u), alt, m)
            if ya > 0: s.bloco(*r(u, v), 0, ya, m)
            if yb < alt: s.bloco(*r(u, v), yb, alt, m)
            if t == 'janela':
                s.paredes.append(list(r(u, v))); s.solidos.append(list(r(u, v))); p = r(u, v); e = .02; c = ((p[1] + p[3]) / 2 if ao_x else (p[0] + p[2]) / 2); f = lambda q0, q1, y0, y1, w, mt: s.bloco(*((q0, c - w, q1, c + w) if ao_x else (c - w, q0, c + w, q1)), y0, y1, mt)
                f(u + .04, v - .04, ya + .04, yb - .04, .004, 'vidro'); f(u, u + .04, ya, yb, .03, 'caixilho'); f(v - .04, v, ya, yb, .03, 'caixilho'); f(u, v, ya, ya + .04, .03, 'caixilho'); f(u, v, yb - .04, yb, .03, 'caixilho'); f((u + v) / 2 - e, (u + v) / 2 + e, ya, yb, .02, 'caixilho')
            c = (d0 + d1) / 2 if ao_x else (x0 + x1) / 2; g = v - u
            if t == 'correr':
                M_ = (u + v) / 2; s.solidos.append(list(r(u, M_))); f = lambda q0, q1, y0, y1, o, w, mt: s.bloco(*((q0, c + o - w, q1, c + o + w) if ao_x else (c + o - w, q0, c + o + w, q1)), y0, y1, mt)
                for o in (-.03, .03): f(u + .04, M_, ya + .04, yb - .04, o, .004, 'vidro'); f(u, u + .04, ya, yb, o, .02, 'caixilho'); f(M_ - .04, M_, ya, yb, o, .02, 'caixilho')
                f(u, v, yb - .04, yb, 0, .05, 'caixilho'); f(v - .03, v, ya, yb, 0, .05, 'caixilho')
            if t.split(':')[0] == 'porta':                 # folha aberta a 90 graus, só na imagem: não barra ninguém
                fim, sinal = 'b' in t.split(':')[-1] and ':' in t, -1 if t.endswith('-') else 1; e = v if fim else u; q0, q1 = (e - .04, e) if fim else (e, e + .04); w0, w1 = sorted((c, c + sinal * g)); s.bloco(*((q0, w0, q1, w1) if ao_x else (w0, q0, w1, q1)), ya + .01, yb - .02, 'porta')
                h0, h1 = sorted((c + sinal * (g - .16), c + sinal * (g - .04))); s.bloco(*((q0 - .04, h0, q1 + .04, h1) if ao_x else (h0, q0 - .04, h1, q1 + .04)), ya + 1.0, ya + 1.02, 'preto')
            k = v
        if k < b: s._solido(r(k, b), alt, m)
    def _solido(s, q, alt, m): s.paredes.append(list(q)); s.solidos.append(list(q)); s.bloco(*q, 0, alt, m)
    def movel(s, x0, d0, x1, d1, alt, m='madeira', base=0):
        q = [x0, d0, x1, d1]; s.bloco(*q, base, alt, m)
        if base < 1.9: s.solidos.append(q); s.moveis.append(q)
    def modelo(s, n, x, d, giro=0, larg=None, alt=None, y=0):
        """Móvel de verdade do Poly Haven, só na imagem (cena.py --ativos). giro 0 = de frente para a rua; 90 = olha para x crescente. larg = maior lado na planta; alt = altura."""
        s.modelos.append(dict(n=n, x=x, d=d, y=round(s.y + y, 3), giro=giro, larg=larg, alt=alt))
    def sofa(s, x0, d0, x1, d1, costas):
        """costas = 'x0' ou 'x1'. O bloco some quando o modelo está na pasta de ativos."""
        q = [x0, d0, x1, d1]; s.solidos.append(q); s.moveis.append(q); s.bloco(*q, 0, .42, 'tecido', troca='sofa_02'); s.bloco(*((x0, d0, x0 + .2, d1) if costas == 'x0' else (x1 - .2, d0, x1, d1)), .42, .8, 'tecido', troca='sofa_02'); s.modelo('sofa_02', (x0 + x1) / 2, (d0 + d1) / 2, 90 if costas == 'x0' else 270, larg=d1 - d0)
    def mesa(s, x0, d0, x1, d1, cadeiras=2):
        q = [x0, d0, x1, d1]; s.solidos.append(q); s.moveis.append(q); s.bloco(*q, .71, .75, 'madeira')
        for x in (x0 + .05, x1 - .11):
            for d in (d0 + .05, d1 - .11): s.bloco(x, d, x + .06, d + .06, 0, .71, 'madeira')
        for k in range(cadeiras): d = d0 + (d1 - d0) * (k + .5) / cadeiras; s.modelo('dining_chair_02', x0 - .12, d, 90, alt=.82); s.modelo('dining_chair_02', x1 + .12, d, 270, alt=.82)
        s.modelo('wooden_bowl_01', (x0 + x1) / 2, (d0 + d1) / 2, 0, larg=.32, y=.75)
    def bancada(s, x0, d0, x1, d1, m='madeira'): s.movel(x0, d0, x1, d1, .87, m); s.bloco(x0 - .01, d0 - .02, x1 + .01, d1, .87, .90, 'bancada')
    def carro(s, x0, d0, x1, d1, troca='covered_car'):
        ini = len(s.blocos); s.modelo('covered_car', (x0 + x1) / 2, (d0 + d1) / 2, 0 if d1 - d0 > x1 - x0 else 90, larg=max(d1 - d0, x1 - x0)) if troca else None; s.solidos.append([x0, d0, x1, d1]); s.moveis.append([x0, d0, x1, d1]); ao_d = d1 - d0 > x1 - x0; L = max(d1 - d0, x1 - x0); s.bloco(x0, d0, x1, d1, .22, .85, 'carro'); a, b = .22 * L, .12 * L
        s.bloco(*((x0 + .1, d0 + a, x1 - .1, d1 - b) if ao_d else (x0 + a, d0 + .1, x1 - b, d1 - .1)), .85, 1.42, 'preto')
        for k in (.18, .82):
            c = (d0 if ao_d else x0) + k * L; s.bloco(*((x0 + .02, c - .3, x1 - .02, c + .3) if ao_d else (c - .3, d0 + .02, c + .3, d1 - .02)), -.02, .6, 'preto')
        if troca: [b.update(troca=troca) for b in s.blocos[ini:]]
    def cama(s, x0, d0, x1, d1): s.movel(x0, d0, x1, d1, .3, 'madeira'); s.bloco(x0 + .03, d0 + .03, x1 - .03, d1 - .03, .3, .55, 'tecido')      # cabeceira e travesseiros são de quem desenha
    def dados(s): return dict(id=s.id, nome=s.nome, y=s.y, cad=s.cad, modelos=s.modelos, solidos=s.solidos, moveis=s.moveis, paredes=s.paredes, blocos=s.blocos)
def muro(p, L, F):
    for q in ((0, 0, .12, F), (L - .12, 0, L, F), (.12, F - .12, L - .12, F)): p.parede(*q, m='muro', alt=2.0)
def lado(F): return dict(frente=F % 360, fundos=(F + 180) % 360, esquerda=(F + 90) % 360, direita=(F - 90) % 360)
CHUVA_EXEMPLO = {'10 anos': {'5': 14, '10': 24, '15': 32, '20': 38, '30': 47, '45': 56, '60': 62}, '25 anos': {'5': 16, '10': 28, '15': 37, '20': 44, '30': 55, '45': 66, '60': 73}, '100 anos': {'5': 20, '10': 35, '15': 46, '20': 55, '30': 69, '45': 82, '60': 91}}
def comum(a, nome, L, F, pisos, lugares, zonas, comodos, teto, verde, duro):
    """O que toda casa precisa para a simulação: gente, aparelhos, água, energia e chuva. São hipóteses: troque pelas da família."""
    at = dict(dormir=dict(corpo=70), sair=dict(corpo=100), banho=dict(corpo=100, morna=64, fria=8, vazao=8), banheiro=dict(fria=8, vazao=6), cafe=dict(corpo=110, fria=4, liga={'Cozinha': [500, 1500]}), cozinhar=dict(corpo=130, fria=12, liga={'Fogão': [1400, 4000]}), comer=dict(corpo=100), louca=dict(corpo=120, fria=15), estudar=dict(corpo=100, liga={'Tomadas dos quartos': 60}), tv=dict(corpo=90, liga={'Tomadas da sala': 120}), brincar=dict(corpo=130))
    A = [['22:30', 'cama1', 'dormir'], ['06:00', 'chuveiro', 'banho'], ['06:15', 'fogao', 'cafe'], ['06:35', 'mesa1', 'comer'], ['07:10', 'rua', 'sair'], ['18:00', 'fogao', 'cozinhar'], ['19:00', 'mesa1', 'comer'], ['19:30', 'pia', 'louca'], ['20:00', 'sofa1', 'tv']]
    B = [['22:30', 'cama2', 'dormir'], ['06:15', 'vaso', 'banheiro'], ['06:30', 'mesa2', 'comer'], ['07:10', 'rua', 'sair'], ['12:20', 'mesa2', 'comer'], ['13:10', 'pia', 'louca'], ['13:40', 'sofa2', 'tv'], ['18:15', 'chuveiro', 'banho'], ['18:35', 'sofa2', 'tv'], ['19:00', 'mesa2', 'comer'], ['19:30', 'sofa2', 'tv']]
    K = [['21:00', 'cama3', 'dormir'], ['06:25', 'vaso', 'banheiro'], ['06:35', 'mesa3', 'comer'], ['07:10', 'rua', 'sair'], ['12:30', 'mesa3', 'comer'], ['13:30', 'cama3', 'estudar'], ['16:00', 'quintal', 'brincar'], ['17:30', 'chuveiro', 'banho'], ['17:50', 'sofa2', 'tv'], ['19:00', 'mesa3', 'comer'], ['19:40', 'cama3', 'brincar']]
    fds = {'Adulto 1': [['23:00', 'cama1', 'dormir'], ['08:00', 'chuveiro', 'banho'], ['08:20', 'fogao', 'cafe'], ['08:40', 'mesa1', 'comer'], ['11:00', 'fogao', 'cozinhar'], ['12:30', 'mesa1', 'comer'], ['13:30', 'sofa1', 'tv'], ['16:00', 'quintal', 'brincar'], ['18:30', 'fogao', 'cozinhar'], ['19:30', 'mesa1', 'comer'], ['20:15', 'sofa1', 'tv']], 'Adulto 2': [['23:00', 'cama2', 'dormir'], ['08:30', 'mesa2', 'comer'], ['09:30', 'pia', 'louca'], ['10:00', 'quintal', 'brincar'], ['12:00', 'chuveiro', 'banho'], ['12:30', 'mesa2', 'comer'], ['13:30', 'sofa2', 'tv'], ['19:30', 'mesa2', 'comer'], ['20:15', 'sofa2', 'tv']], 'Criança': [['22:00', 'cama3', 'dormir'], ['08:30', 'mesa3', 'comer'], ['09:00', 'quintal', 'brincar'], ['11:45', 'chuveiro', 'banho'], ['12:30', 'mesa3', 'comer'], ['13:30', 'cama3', 'brincar'], ['16:00', 'quintal', 'brincar'], ['19:30', 'mesa3', 'comer'], ['20:00', 'cama3', 'brincar']]}
    return dict(nome=nome, subtitulo='Pré-modelo inventado, com uma família suposta de 3 pessoas. É estudo.', fontes='Medidas, rotina e aparelhos inventados. Clima: Open-Meteo, reanálise ERA5. Chuva forte: números de exemplo, não são de nenhuma cidade.', local=dict(lat=a.lat, lon=a.lon, fuso=a.fuso, frente=a.frente), lote=[L, F], primeiro_dia_da_semana=2, limite_conforto=29.0,
        pisos=pisos, lugares=lugares, comodos=comodos, zonas=zonas, atividades=at, rotinas=dict(semana={'Adulto 1': A, 'Adulto 2': B, 'Criança': K}, fds=fds), compartilha=['tv', 'cozinhar', 'cafe'],
        cargas_fixas=[dict(circuito='Geladeira', w=45, pico=250), dict(circuito='Internet', w=25), dict(circuito='Luz', w=20, de='18:00', ate='23:00'), dict(circuito='Máquina de lavar', w=350, pico=600, de='09:00', ate='10:00', dias=[1, 3, 5])],
        fases={'Fogão': 'A', 'Cozinha': 'B', 'Chuveiro e bomba de calor': 'C', 'Ar dos quartos': 'B', 'Geladeira': 'C', 'Tomadas da sala': 'A', 'Tomadas dos quartos': 'A', 'Luz': 'C', 'Máquina de lavar': 'C', 'Internet': 'C', 'Bomba de água': 'B'}, essenciais=['Geladeira', 'Internet', 'Luz', 'Bomba de água'], volts=220,
        agua=dict(caixa=1000, t=23, rua_lmin=8, bomba=['Bomba de água', 370]), agua_quente=dict(circuito='Chuveiro e bomba de calor', litros=200, w=800, pico=1500, cop=3, ajuste=55, minimo=42, de='09:30', ate='15:00', perda=2),
        solar=dict(kwp=3.3, rend=.77), bateria=dict(kwh=5, kw=3, reserva=.5, efic=.92),
        # cabe_lmin: exemplo de tubo de 150 mm com 1 % de caída; calcule o seu
        chuva=dict(alturas_mm=CHUVA_EXEMPLO, telhado=dict(recebe=teto, piso=round(teto * .92, 1), ralos=[.1, .1], tubo_lmin=600, emergencia=[.05, .3], laje_kg_m2=100), terreno=dict(verde=verde, duro=duro, solo_mm_h=[5, 15, 50], dreno_lmin=100), tubo_final=dict(area_extra=duro, cabe_lmin=800)),
        variantes={'telhado com isolante': dict(muda={f'zonas/{z}/teto/U': .6 for z, v in zonas.items() if v.get('teto')}), 'sem beiral': dict(muda={f'zonas/{z}/vidros/{i}/beiral': 0 for z, v in zonas.items() for i, j in enumerate(v['vidros']) if j.get('beiral')})},
        dias_para_ver={'Dia de semana': dict(dia=280, rotina='semana'), 'Fim de semana': dict(dia=285, rotina='fds'), 'Falta de luz das 18h à meia-noite': dict(dia=280, rotina='semana', sem_luz=['18:00', '24:00'])})
def pontos(piso, **k):
    """Pontos do passeio 360: nome, x, d, para onde olha, [(vizinho, x, d, altura da passagem)], exposição."""
    return {n: dict(nome=p[0], piso=piso, pos=[p[1], p[2]], olhar=list(p[3]), vai=[list(v) for v in p[4]], expo=p[5] if len(p) > 5 else .5) for n, p in k.items()}
def ar(q='dormir'): return dict(circuito='Ar dos quartos', btu=9000, w=800, ajuste=24, quando=q)
def terrea(a):
    L, F = 10, 20; p = Planta('terreo', 'Térreo'); W = p.parede; z = lado(a.frente); muro(p, L, F)
    W(1.5, 5, 8.5, 5.15, [(2, 2.9, 0, 2.1, 'porta'), (3.3, 4.6, .9, 2.1, 'janela'), (6, 7.5, .9, 2.1, 'janela')], 'externa'); W(1.5, 13.85, 8.5, 14, [(1.8, 2.7, 1.1, 2.1, 'janela'), (3, 3.9, 0, 2.1, 'porta:a-'), (6, 7.5, .9, 2.1, 'janela')], 'externa')
    W(1.5, 5.15, 1.65, 13.85, [], 'externa'); W(8.35, 5.15, 8.5, 13.85, [(9, 9.6, 1.6, 2.2, 'janela')], 'externa'); W(4.9, 5.15, 5.05, 13.85, [(7.2, 8, 0, 2.1, 'porta'), (8.5, 9.2, 0, 2.1, 'porta'), (10.6, 11.4, 0, 2.1, 'porta')]); W(5.05, 8.15, 8.35, 8.3); W(5.05, 10.3, 8.35, 10.45)
    p.sofa(1.65, 6.4, 2.5, 8.4, 'x0'); p.movel(4.55, 5.7, 4.9, 7.0, .5); p.bloco(4.86, 5.8, 4.9, 6.9, .8, 1.45, 'preto'); p.mesa(2.3, 9.6, 3.3, 10.9); p.bancada(1.65, 11.2, 2.25, 13.6); p.modelo('potted_plant_02', 1.95, 5.6, alt=.9); p.movel(4.2, 13.15, 4.9, 13.85, 1.8, 'inox')
    p.cama(6.35, 5.9, 8.35, 7.5); p.movel(5.05, 5.15, 5.65, 7.0, 2.3); p.movel(5.9, 8.3, 6.7, 8.75, .85, 'bancada'); p.movel(6.2, 9.65, 6.6, 10.3, .42, 'louca'); p.cama(7.45, 10.45, 8.35, 12.35); p.cama(5.05, 11.95, 5.95, 13.85); p.movel(7.4, 13.2, 8.35, 13.85, 2.3); p.carro(5.6, .4, 7.4, 4.6)
    p.bloco(1.5, 5, 8.5, 14, -.05, 0, 'piso'); p.bloco(4.8, 0, 8.2, 5, -.08, -.03, 'concreto'); p.bloco(1.9, 0, 3, 5, -.08, -.03, 'concreto'); p.bloco(0, 0, L, F, -.2, -.08, 'grama'); p.bloco(.9, 4.4, 9.1, 14.6, 2.7, 2.85, 'teto', 'telhado')
    P = lambda x, d, zn=None, **k: dict(piso='terreo', pos=[x, d], zona=zn, **k)
    lug = dict(rua=P(2.45, .4), quintal=P(4, 17), sofa1=P(2.9, 7.0, 'sala'), sofa2=P(2.9, 7.9, 'sala'), mesa1=P(3.6, 10.0, 'sala'), mesa2=P(3.6, 10.6, 'sala'), mesa3=P(2.0, 10.2, 'sala'), fogao=P(2.6, 12.0, 'sala'), pia=P(2.6, 13.0, 'sala'), cama1=P(6.0, 6.3, 'quarto1'), cama2=P(6.0, 7.1, 'quarto1'), cama3=P(7.1, 11.4, 'quarto2'), vaso=P(6.4, 9.35, banheiro='Banheiro'), chuveiro=P(7.8, 9.3, banheiro='Banheiro', espera_l=3))
    J = lambda l, w, h=1.2: dict(az=z[l], w=w, h=h, beiral=.6, folga=.6)
    zo = dict(sala=dict(nome='Sala e cozinha', area=28, pe=2.7, luz=['Luz', 60], paredes=[dict(az=z['frente'], m2=6), dict(az=z['esquerda'], m2=23), dict(az=z['fundos'], m2=6)], teto=dict(m2=28), vidros=[J('frente', 1.3), J('fundos', .9, 1)], vento=dict(az=z['frente'], entra=.9, sai=1.2)),
        quarto1=dict(nome='Quarto 1', area=9.9, pe=2.7, luz=['Luz', 25], paredes=[dict(az=z['frente'], m2=7), dict(az=z['direita'], m2=8)], teto=dict(m2=9.9), vidros=[J('frente', 1.5)], vento=dict(az=z['frente'], entra=.9, sai=.5), ar=ar()), quarto2=dict(nome='Quarto 2', area=11.2, pe=2.7, luz=['Luz', 25], paredes=[dict(az=z['fundos'], m2=7), dict(az=z['direita'], m2=9)], teto=dict(m2=11.2), vidros=[J('fundos', 1.5)], vento=dict(az=z['fundos'], entra=.9, sai=.5), ar=ar()))
    C = lambda n, *r, **k: dict(nome=n, piso='terreo', ret=list(r), **k)
    o = comum(a, 'Casa térrea de exemplo', L, F, [p.dados()], lug, zo, [C('Sala', 1.65, 5.15, 4.9, 9.4, zona='sala'), C('Cozinha', 1.65, 9.4, 4.9, 13.85, zona='sala', temp=False), C('Quarto 1', 5.05, 5.15, 8.35, 8.15, zona='quarto1'), C('Banheiro', 5.05, 8.3, 8.35, 10.3), C('Quarto 2', 5.05, 10.45, 8.35, 13.85, zona='quarto2'), C('Quintal', .12, 14, 9.88, 19.88), C('Garagem', 4.8, 0, 8.2, 5)], 75, 95, 25)
    o['cameras'] = dict(frente=[[-1.5, -8.5, 1.65], [5, 5, 1.5], 26, 0], aerea=[[15, -5, 17], [5, 9.2, 0], 32, 0], sala=[[3.1, 5.45, 1.5], [3.3, 13, 1.0], 18, .3])
    o['passeio'] = pontos('terreo', rua=('Rua', 5, -5, (5, 5, 2), [('sala', 2.45, 5, 1)], 0), sala=('Sala', 3.3, 6.2, (3.4, 11, 1), [('rua', 2.45, 5.1, 1), ('cozinha', 3.7, 11.2, .2), ('quarto1', 4.95, 7.6, 1)]), cozinha=('Cozinha', 3.6, 11.9, (1.9, 12.6, 1), [('sala', 3.4, 9.2, .2), ('banheiro', 4.95, 8.85, 1), ('quarto2', 4.95, 11, 1), ('quintal', 3.45, 13.9, 1)]), quarto1=('Quarto 1', 6.0, 7.75, (7.3, 6.4, .8), [('sala', 5.05, 7.6, 1)]), banheiro=('Banheiro', 5.6, 9.2, (7.6, 9.3, 1), [('cozinha', 5, 8.85, 1)]), quarto2=('Quarto 2', 6.5, 11.2, (7.5, 12.6, .8), [('cozinha', 5.05, 11, 1)]), quintal=('Quintal', 4.2, 17.2, (4.2, 14, 1.4), [('cozinha', 3.45, 14, 1)], 0)); return o
def sobrado(a):
    L, F = 6, 20; t = Planta('terreo', 'Térreo', 0, 2.8); c = Planta('cima', 'Andar de cima', 3.06, 2.6); z = lado(a.frente); muro(t, L, F)
    t.parede(0, 5, 5, 5.15, [(1.3, 2.2, 0, 2.1, 'porta'), (2.8, 4.5, .5, 2.2, 'janela')], 'externa'); t.parede(0, 12.85, 5, 13, [(1.5, 2.9, 1.1, 2.1, 'janela'), (3.95, 4.75, 0, 2.1, 'porta:b-')], 'externa'); t.parede(0, 5.15, .15, 12.85, [], 'externa'); t.parede(4.85, 5.15, 5, 12.85, [], 'externa')
    for k in range(16): t.bloco(.15, 7 + k * .28, 1.05, 7.28 + k * .28, 0, .18 * (k + 1), 'madeira')
    t.solidos.append([.15, 7, 1.05, 11.5]); t.moveis.append([.15, 7, 1.05, 11.5]); t.sofa(4.0, 6.0, 4.85, 8.0, 'x1'); t.movel(1.05, 7.2, 1.35, 8.6, .5); t.mesa(2.6, 9.0, 3.6, 10.2); t.bancada(1.2, 12.25, 3.6, 12.85); t.modelo('potted_plant_02', 4.5, 8.45, alt=.9); t.movel(.15, 12.15, .85, 12.85, 1.8, 'inox'); t.carro(2.9, .4, 4.7, 4.6)
    t.bloco(0, 5, 5, 13, -.05, 0, 'piso'); t.bloco(1.1, 0, 5, 5, -.08, -.03, 'concreto'); t.bloco(0, 0, L, F, -.2, -.08, 'grama')
    for q in ((0, 7, .15, 11.5), (0, 5, 5, 7), (1.05, 7, 5, 11.5), (0, 11.5, 5, 13)): c.bloco(*q, -.26, 0, 'laje')
    c.parede(0, 5, 5, 5.15, [(1.9, 3.9, .9, 2.1, 'janela')], 'externa'); c.parede(0, 12.85, 5, 13, [(2.8, 4.3, .9, 2.1, 'janela')], 'externa'); c.parede(0, 5.15, .15, 12.85, [], 'externa'); c.parede(4.85, 5.15, 5, 12.85, [(9, 9.6, 1.6, 2.2, 'janela')], 'externa')
    c.parede(.15, 6.85, 1.05, 7); c.parede(1.05, 6.85, 1.2, 11.5); c.parede(1.2, 8.4, 4.85, 8.55, [(1.25, 2.05, 0, 2.1, 'porta:a-')]); c.parede(2.1, 8.55, 2.25, 12.85, [(8.9, 9.6, 0, 2.1, 'porta:b+'), (10.5, 11.3, 0, 2.1, 'porta')]); c.parede(2.25, 10.1, 4.85, 10.25); c.solidos.append([.15, 7, 1.05, 11.5])
    c.cama(2.85, 5.5, 4.85, 7.1); c.movel(.15, 5.15, .75, 6.85, 2.3); c.movel(2.75, 8.55, 3.45, 9.0, .85, 'bancada'); c.movel(3.1, 9.45, 3.5, 10.1, .42, 'louca'); c.cama(3.95, 10.25, 4.85, 12.15); c.movel(2.25, 12.3, 2.75, 12.85, 2.3); c.bloco(-.0, 4.7, 5.3, 13.3, 2.6, 2.8, 'teto', 'telhado')
    P = lambda x, d, zn=None, piso='terreo', **k: dict(piso=piso, pos=[x, d], zona=zn, **k); U = lambda x, d, zn=None, **k: P(x, d, zn, 'cima', **k)
    lug = dict(rua=P(1.7, .4), quintal=P(3, 16), sofa1=P(3.7, 6.5, 'sala'), sofa2=P(3.7, 7.5, 'sala'), mesa1=P(3.9, 9.3, 'sala'), mesa2=P(3.9, 9.9, 'sala'), mesa3=P(2.3, 9.6, 'sala'), fogao=P(1.8, 11.9, 'sala'), pia=P(3.0, 11.9, 'sala'), cama1=U(2.5, 5.9, 'quarto1'), cama2=U(2.5, 6.7, 'quarto1'), cama3=U(3.6, 11.2, 'quarto2'), vaso=U(2.8, 9.35, banheiro='Banheiro'), chuveiro=U(4.3, 9.3, banheiro='Banheiro', espera_l=6))
    J = lambda l, w, h=1.2: dict(az=z[l], w=w, h=h, beiral=.3, folga=.5)
    zo = dict(sala=dict(nome='Sala e cozinha', area=34, pe=2.8, luz=['Luz', 60], paredes=[dict(az=z['frente'], m2=8), dict(az=z['direita'], m2=21), dict(az=z['fundos'], m2=9)], vidros=[J('frente', 1.7, 1.7), J('fundos', 1.4, 1)], vento=dict(az=z['frente'], entra=1.4, sai=1.2)),
        quarto1=dict(nome='Quarto 1', area=13.4, pe=2.6, luz=['Luz', 25], paredes=[dict(az=z['frente'], m2=10), dict(az=z['direita'], m2=8)], teto=dict(m2=13.4), vidros=[J('frente', 2)], vento=dict(az=z['frente'], entra=1.2, sai=.5), ar=ar()), quarto2=dict(nome='Quarto 2', area=6.8, pe=2.6, luz=['Luz', 25], paredes=[dict(az=z['fundos'], m2=5), dict(az=z['direita'], m2=7)], teto=dict(m2=6.8), vidros=[J('fundos', 1.5)], vento=dict(az=z['fundos'], entra=.9, sai=.5), ar=ar()))
    C = lambda n, pi, *r, **k: dict(nome=n, piso=pi, ret=list(r), **k)
    o = comum(a, 'Sobrado de exemplo', L, F, [t.dados(), c.dados()], lug, zo, [C('Sala', 'terreo', 1.05, 5.15, 4.85, 8.9, zona='sala'), C('Cozinha', 'terreo', 1.05, 10.2, 4.85, 12.85, zona='sala', temp=False), C('Garagem', 'terreo', 1.1, 0, 5, 5), C('Quintal', 'terreo', .12, 13, 5.88, 19.88), C('Quarto 1', 'cima', 1.2, 5.15, 4.85, 8.4, zona='quarto1'), C('Banheiro', 'cima', 2.25, 8.55, 4.85, 10.1), C('Quarto 2', 'cima', 2.25, 10.25, 4.85, 12.85, zona='quarto2'), C('Hall', 'cima', .15, 11.5, 2.1, 12.85)], 45, 45, 20)
    o['escada'] = dict(baixo=[.6, 6.7], cima=[.6, 11.8], linha=[[.6, 7.0], [.6, 11.5]], m=5.4); o['cameras'] = dict(frente=[[-2.5, -10, 1.65], [3, 5, 2.6], 27, 0], aerea=[[13, -5, 17], [3, 9.3, 1], 34, 0], sala=[[2.0, 5.5, 1.5], [3.0, 13, 1.1], 18, .3])
    o['passeio'] = {**pontos('terreo', rua=('Rua', 2.2, -5.5, (3, 5, 2.6), [('sala', 1.75, 5, 1)], 0), sala=('Sala', 2.2, 6.3, (3.2, 9.6, 1), [('rua', 1.75, 5.1, 1), ('cozinha', 2, 10.4, .2), ('hall', .6, 7.2, 1)]), cozinha=('Cozinha', 2.0, 11.2, (2.6, 12.7, .9), [('sala', 2.0, 8.4, .2), ('quintal', 4.35, 12.9, 1)]), quintal=('Quintal', 3.2, 16.4, (3, 13, 2.6), [('cozinha', 4.35, 13, 1)], 0)), **pontos('cima', hall=('Hall', 1.6, 12.0, (1.6, 9, 1.3), [('sala', .6, 11.3, 0), ('quarto1', 1.65, 8.5, 1), ('banheiro', 2.2, 9.25, 1), ('quarto2', 2.2, 10.9, 1)]), quarto1=('Quarto 1', 1.9, 7.6, (3.6, 6.2, .8), [('hall', 1.65, 8.45, 1)]), banheiro=('Banheiro', 2.65, 9.45, (4.4, 9.4, 1), [('hall', 2.25, 9.25, 1)]), quarto2=('Quarto 2', 3.1, 11.3, (4.4, 11.3, .8), [('hall', 2.25, 10.9, 1)]))}; return o
def estacionamento(a):
    """Vagas de 2,50 x 5,00 a 90 graus nos dois lados, corredor de pelo menos 6 m, vaga acessível com faixa de 1,20, canteiro com árvore a cada 5 vagas.
    Ponto de partida para lote de 11 a 24 m de largura. Mais largo que isso, com duas ou mais fileiras, comece por exemplo/estacionamento-completo."""
    L, F = a.largura, a.fundo; p = Planta('terreo', 'Pátio'); muro(p, L, F); lados = 2 if L - .24 >= 16 else 1; assert L - .24 >= 11, 'com vaga a 90 graus, a largura mínima é 11,3 m'; vagas = []; verde = 0
    p.bloco(0, 0, L, F, -.2, -.02, 'asfalto')
    for s in range(lados):
        d, n = 3.0, 0; x0, x1 = (.12, 5.12) if s == 0 else (L - 5.12, L - .12)
        while d + 2.5 <= F - .3:
            if n == 5: p.bloco(x0, d, x1, d + 1.2, -.02, .08, 'grama'); xc = (x0 + x1) / 2; p.movel(xc - .1, d + .5, xc + .1, d + .7, 2.6, 'madeira'); p.bloco(xc - 1.5, d - .9, xc + 1.5, d + 2.1, 2.4, 4.0, 'folha', troca='jacaranda_tree'); p.modelo('jacaranda_tree', xc, d + .6, alt=5); verde += 6; d += 1.2; n = 0; continue
            pcd = not vagas; vagas.append(dict(x=x0, d=round(d, 2), acessivel=pcd, ret=[x0, round(d, 2), x1, round(d + 2.5, 2)], **(dict(faixa=[x0, round(d + 2.5, 2), x1, round(d + 3.7, 2)]) if pcd else {}))); p.bloco(x0, d - .05, x1, d + .05, -.02, -.012, 'pintura')
            if len(vagas) % 2: p.carro(x0 + .35, d + .35, x1 - .4, d + 2.15)
            d += 2.5; n += 1
            if pcd: p.bloco(x0, d - .05, x1, d + .05, -.02, -.012, 'pintura'); d += 1.2
    p.bloco(L / 2 - 1.5, F - 1.2, L / 2 + 1.5, F - .4, -.02, .08, 'grama'); duro = round(L * F - verde, 1)
    return dict(nome='Estacionamento de exemplo', tipo='pátio', local=dict(lat=a.lat, lon=a.lon, fuso=a.fuso, frente=a.frente), lote=[L, F], pisos=[p.dados()], comodos=[dict(nome='Corredor', piso='terreo', ret=[round(L / 2 - 1.5, 2), 3, round(L / 2 + 1.5, 2), F - 1.5])], passeio=dict(rua=dict(nome='Rua', piso='terreo', pos=[L / 2, -4], olhar=[L / 2, F, 1], vai=[['patio', L / 2, 2, .1]], expo=0), patio=dict(nome='Pátio', piso='terreo', pos=[L / 2, F / 2], olhar=[L / 2, 0, 1], vai=[['rua', L / 2, 2, .1]], expo=0)), vagas=vagas, corredor=round(L - .24 - 5 * lados, 2), permeavel=round(verde / (L * F), 3), chuva=dict(alturas_mm=CHUVA_EXEMPLO, patio=dict(duro=duro, verde=verde)), cameras=dict(frente=[[L / 2, -9, 3.2], [L / 2, F / 2, .5], 24, 0], aerea=[[L + 9, -10, 24], [L / 2, F / 2, 0], 30, 0]))
TIPOS = dict(terrea=terrea, sobrado=sobrado, estacionamento=estacionamento)
if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('tipo', choices=TIPOS); q.add_argument('saida')
    for n, v in dict(lat=-16.7, lon=-49.3, fuso=-3, frente=270, largura=20, fundo=30).items(): q.add_argument('--' + n, type=float, default=v)
    a = q.parse_args(); o = TIPOS[a.tipo](a); json.dump(o, open(a.saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(a.saida, 'pronto:', o['nome'], f"{o['lote'][0]:g} x {o['lote'][1]:g} m")
    if a.tipo == 'estacionamento':
        if a.largura > 24: print('AVISO: lote largo, este desenho simples desperdiça o meio. Comece por exemplo/estacionamento-completo.')
        from chuva import tempestade
        ch = tempestade({int(k): v for k, v in o['chuva']['alturas_mm']['25 anos'].items()}); print(len(o['vagas']), 'vagas, corredor', o['corredor'], 'm, verde', round(o['permeavel'] * 100), '%; a canaleta precisa levar', round(max(ch) * o['chuva']['patio']['duro']), 'L/min na chuva forte de exemplo')
