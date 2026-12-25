# Imagens realistas e passeio
Blender com Cycles. `scripts/cena.py` já traz luz, vidro, materiais e câmera; use como base e vá trocando blocos por móveis.

## O que dá realismo, em ordem de efeito
1. **Luz certa.** Sol no azimute e na altura do lugar, dia e hora (`sol.py`), mais céu. Se usar foto de céu (HDRI), tire o sol da foto ou some um só: dois sóis dão sombra dupla.
2. **Medida real.** Porta 0,80 × 2,10, bancada 0,90, tomada a 0,30, rodapé, puxador, espessura de caixilho.
3. **Canto quebrado.** Chanfro de 3 a 4 mm em tudo. Quina viva denuncia computador.
4. **Textura no tamanho real**, projetada em caixa: sem esticar e sem costura. Junta de porcelanato e de tábua. Veio da madeira no sentido certo.
5. **Reflexo e aspereza.** Parede quase fosca com grão fino de reboco; piso com reflexo borrado.
6. **Câmera de gente:** olho a 1,50–1,65 m, linhas verticais retas (alvo na mesma altura e deslocamento de lente), lente 18–24 mm dentro e 28–35 fora.
7. **Vida discreta:** cortina, planta, livro, toalha. Pouco.
8. Tom **AgX**, exposição por cena; branco levemente quente dentro.

## Passo a passo
Maquete cinza (`--cinza`) → a família aprova volume e luz → materiais → móveis → imagem pequena (900 px, 40 amostras) → olhar → final (1600 px ou mais, 80 a 200 amostras com redução de ruído).

## Problemas já resolvidos
| Sintoma | Causa e solução |
|---|---|
| Vidro vira espelho ou escurece a sala | Não use vidro com refração em lâmina fina: misture transparente e reflexo de Schlick (está em `cena.py`) |
| Tecido azul, reboco manchado, grama seca | A textura é assim: olhe antes, reduza a saturação e multiplique por uma tinta |
| Sala escura com fora estourado | Luz de área suave no teto, invisível à câmera e ao reflexo, e exposição própria |
| Parede de cor errada vista da rua | Pele externa de 5 mm com o material de fora |
| Placa de vídeo de 4 GB cai | Textura limitada a 2K, uma imagem por vez, modelos repetidos com a mesma malha |
| Pontos brilhantes | Limite de luz indireta (6) e redução de ruído |
| Espelho no passeio em tempo real | Refletor é caro: um por vez, só o que está à vista |
| Pessoa atravessa móvel | Caixas de colisão simples; teste automático que anda por todos os cômodos |

## Ativos livres
- **Poly Haven** (CC0: texturas, céus, modelos): `python scripts/ativos.py ativos t:NOME m:NOME c:NOME`. O pacote básico sai sem argumentos.
- ambientCG (CC0). Em outros sites, leia a licença de **cada** modelo. Bibliotecas de fabricantes costumam permitir uso no projeto, não redistribuição.
- Não copie foto de imobiliária ou de arquiteto: guarde link e descrição.
- Peça que não existe se modela com blocos chanfrados: cama com gavetões, painel ripado, bancada.

## Passeios
- **360:** `cena.py ... 360` faz uma foto por ponto de `passeio` e `passeio.py` monta a página. Todo cômodo com porta precisa de ponto: porta fechada no passeio parece cômodo vazio.
- **Andar livre:** `andar.py` gera a casa em volumes simples, com sol e sombra, num arquivo só. No celular: tocar no chão leva até lá, arrastar olha para o lado do dedo, círculo para andar.
- **Andar livre realista:** calcule a luz no Blender (lightmap), exporte e abra com three.js. Não está pronto aqui e dá muito mais trabalho: só para a planta já escolhida.
- **Dia da casa:** a página da simulação, com as pessoas andando na planta. É leve e é a que mais ensina.
