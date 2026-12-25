# Formato do projeto.json
Veja `exemplo/terrea.json` (completo) e `exemplo/sobrado.json` (dois andares). Metros, graus, watts e litros. Eixos: **x** da divisa esquerda para a direita, **d** da rua para os fundos, **y** para cima. Quem olha da rua para a casa tem x crescendo para a direita.

| Campo | Conteúdo |
|---|---|
| `nome`, `subtitulo`, `fontes` | Textos da página. Em `fontes`, diga o que é hipótese |
| `local` | `lat`, `lon`, `fuso`, `frente` (graus para onde a frente olha: 0 norte, 90 leste, 180 sul, 270 oeste). Com frente F: fundos F+180, esquerda F+90, direita F−90 |
| `lote` | `[largura, fundo]` |
| `primeiro_dia_da_semana` | Dia da semana de 1º de janeiro, 0 = segunda |
| `limite_conforto` | Temperatura sentida (média de ar e paredes) acima da qual conta "quente demais" |
| `pisos[]` | `id`, `nome`, `paredes` `[x0,d0,x1,d1]` (desenho), `solidos` (tudo que barra gente), `moveis` (desenho), `blocos` (3D: `c` = `[x0,d0,x1,d1,y0,y1]`, `m` = material, `parte`) |
| `pisos[].y`, `pisos[].cad` | Altura do piso e paredes inteiras com vãos: `c` = `[x0,d0,x1,d1]`, `alt`, `m`, `vaos` = `[início, fim, base, topo, tipo]`. A classe `Planta` preenche. Lidos por `planta.py`, `cad.py` e `choques.py` |
| `pisos[].modelos[]` | Móveis do Poly Haven: `n`, `x`, `d`, `y`, `giro` (0 = de frente para a rua, 90 = olha para x crescente), `larg` ou `alt`. Bloco com `troca` some quando o modelo existe na pasta de ativos |
| `passeio{}` | Pontos do 360 e do andar livre: `nome`, `piso`, `pos` `[x,d]`, `olhar` `[x,d,altura]`, `vai` `[[ponto,x,d,altura]]` (toda ida tem volta), `expo`. Use `pontos()` de `premodelo.py` |
| `tubos[]`, `estrutura[]`, `furos[]` | Canos e fios em linha, pilares e vigas em caixa, furos aceitos. Explicado em `choques.py` |
| `escada` | `baixo`, `cima` (pontos), `linha` (desenho), `m` (comprimento) |
| `lugares{}` | `piso`, `pos`, `zona`; opcionais `banheiro` (nome: conta disputa), `espera_l` (litros até a água quente chegar), `tomadas` (circuito usado por `{lugar}`), `fim` (ponto final) |
| `atividades{}` | `corpo` (W), `liga` `{circuito: W ou [média, pico]}`, `fria`, `morna` (L a 38 °C), `vazao` (L/min), `sempre` (gasta água em todo passo), `fica` (parte do calor que fica no cômodo) |
| `rotinas{}` | `semana`, `fds` e outras. Por pessoa: `[hora, lugar, atividade]`, valendo até a próxima linha. A última continua depois da meia-noite |
| `compartilha` | Atividades cujo aparelho é um só, mesmo com várias pessoas |
| `zonas{}` | `nome`, `area`, `pe`, `luz` `[circuito, W]`, `massa` (padrão 260 kJ/m²K); `paredes[]` externas `az`, `m2`, `U`, `cor` (absorção), `sol` (parte que pega sol); `teto` `m2`, `U`, `cor`, `sombra`; `vidros[]` `az`, `w`, `h`, `beiral`, `folga`, `fator` (o que a proteção externa deixa passar); `vento` `az`, `entra`, `sai` (m² abertos), opcional `bairro` (quanto do vento chega, padrão 0,45); opcional `mostra` (aparece na página); `ar` `circuito`, `btu`, `w`, `ajuste`, `cop`, `quando` = `dormir` ou `gente` com `de` e `ate` |
| `cargas_fixas[]` | `circuito`, `w` (média), `pico`, `de`, `ate`, `dias` |
| `fases`, `essenciais`, `volts` | Fase A, B ou C de cada circuito; circuitos mantidos na falta de luz |
| `agua` | `caixa` (L), `t` (°C da rua), `rua_lmin`, `bomba` `[circuito, W]`, opcional `rua` (falso = sem água da rua) |
| `agua_quente` | `litros`, `w`, `pico`, `cop` (resistência = 1), `ajuste`, `minimo`, `de`, `ate`, `perda` (W/°C) |
| `solar`, `bateria` | `kwp`, `rend`; `kwh`, `kw`, `reserva` (parte guardada para a falta de luz), `efic` |
| `chuva` | `alturas_mm` por período; `telhado` (`recebe`, `piso`, `ralos` em m de diâmetro, `tubo_lmin`, `emergencia` `[altura, largura]`, `laje_kg_m2`); `terreno` (`verde`, `duro`, `solo_mm_h`, `dreno_lmin`, opcional `acumula`: m² do quintal onde a água fica; sem ele usa `verde`, ou `duro` se não houver verde); `tubo_final` (`area_extra`: m² de piso que também caem no tubo; `cabe_lmin`: L/min que o tubo leva). Só o trecho final é testado; confira os outros à parte |
| `variantes{}` | `muda` `{"zonas/sala/teto/U": 0.6}`, `extra` (cargas a mais). Cada variante refaz o ano |
| `dias_para_ver{}` | `dia` (0 a 364), `rotina`, `sem_luz` `[de, até]`, opcionais `nota` e `dia_semana` (0 = segunda; sem ele, rotina `semana` cai na quarta e as outras no sábado) |
| `comodos[]` | `nome`, `piso`, `ret`, `zona`, `temp` (mostra temperatura), `dy` (desloca o texto) |
| `cameras{}` | `[posição, alvo, lente em mm, exposição]`, pontos em `[x, d, y]` |

**Estacionamento** usa outro conteúdo: `tipo`, `vagas`, `corredor`, `permeavel` e `chuva.patio` (`duro`, `verde`). Serve para `cena.py` e `chuva.py`.

## Classe Planta (`premodelo.py`)
| Função | Desenha |
|---|---|
| `parede(x0,d0,x1,d1,[vãos],m)` | Parede com vãos `(início, fim, base, topo, tipo)`. Tipo `janela`, `livre`, `correr` ou `porta:a+` (dobradiça no começo `a` ou no fim `b`; abre para o lado `+` ou `-`) |
| `movel`, `bloco` | `movel` barra gente até 1,90 m do chão; `bloco` é só imagem |
| `sofa(..., 'x0' ou 'x1')`, `mesa`, `bancada`, `cama`, `carro` | Móveis prontos. O segundo valor do sofá é o lado das costas |
| `modelo(nome, x, d, giro, larg ou alt)` | Móvel do Poly Haven, só na imagem |

Materiais: `parede, externa, muro, laje, teto, piso, concreto, calcada, grama, folha, madeira, porta, tecido, bancada, louca, inox, preto, caixilho, carro, pintura, vidro`. Para pátio: `asfalto, concregrama, guia, azul, verdet, amarelo, vermelho, metal, tronco, luz, grelha`. Nome fora da lista sai cinza e o programa avisa. Vista `aerea*` esconde os blocos com parte `telhado`; use outra parte (`cobertura`) para mantê-los. Cômodo coberto ganha luz de teto na imagem; `luz: false` em `comodos[]` apaga.

Tubo e viga, exemplo: `"tubos": [{"n": "esgoto da pia", "s": "esgoto", "dn": 50, "p": [[2, 12, -0.2], [2, 5, -0.28]]}]`, `"estrutura": [{"n": "V1", "tipo": "viga", "c": [0, 5, 4, 5.15, 2.4, 2.8]}]`.

## Como o motor funciona
Passo de 5 minutos, 365 dias. Cada pessoa segue a rotina; a atividade liga aparelhos, gasta água e esquenta o cômodo. O cômodo tem dois corpos: ar e massa (parede, laje e piso). Sol por parede e vidro, com beiral. Placas alimentam a casa, depois a bateria, depois a rede. O caminho é o mais curto numa malha de 5 cm que evita raspar nos móveis.

## Conferir antes de acreditar
1. `teste.py` passou, e a página passou em `teste_pagina.py`.
2. Conta de luz: compare com a conta real da família ou com casa parecida.
3. Placas: kWh por kWp do mês contra gerador vizinho ou PVGIS.
4. Pico de sol na parede contra o cálculo separado.
5. Mude uma hipótese em 25 % e em 50 %. Se a conclusão vira, diga **isso** à família, e não o número.

## O que o motor não faz
Umidade e suor, vento detalhado, ar entre cômodos, sombra do vizinho, barulho, queda de tensão, golpe de pressão no cano, sombra parcial nas placas e envelhecimento da bateria. Rotina e consumo são hipóteses. Não use para dimensionar compra ou obra.
