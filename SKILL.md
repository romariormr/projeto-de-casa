---
name: projeto-de-casa
description: Estuda e desenha casa nova, reforma, ampliação ou projeto simples (garagem, estacionamento, edícula) no Brasil, da entrevista à simulação - pesquisa o lugar e as leis, monta o roteiro do que perguntar à prefeitura, ao condomínio ou ao bairro, desenha a planta, faz imagens 3D realistas no Blender com o sol no lugar certo, entrega DXF para AutoCAD e IFC para Revit sem programa pago, monta passeio 360 e casa para andar no celular, e simula um ano de uso com as pessoas andando pela casa, calor, água fria e quente, energia (rede, placas e bateria), chuva forte e drenagem. Use quando a pessoa disser "projetar casa", "planta da casa", "tenho um lote", "casa em condomínio", "o que perguntar na prefeitura", "recuo", "simular a casa", "energia solar da casa", "drenagem do terreno", "imagem realista da casa", "estacionamento", "reforma", "planta em DXF", "passeio 360" ou "pré-modelo de casa".
---
# Projeto de casa

Ajuda uma família a entender a casa **antes** de pagar projeto e obra. O resultado é estudo: serve para decidir e para conversar melhor com os profissionais. **Não substitui arquiteto nem engenheiro, e não vai para a obra.** Diga isso uma vez no começo e nos documentos.

## Forma de pensar
1. **Primeiro o que pode derrubar o projeto.** Zona do lote, recuos, regulamento, solo, esgoto e norte vêm antes de cor e móvel. Uma resposta dessas pode mudar a planta toda.
2. **Toda informação tem um estado:** confirmada (com fonte e data), suposta ou pendente. Suposição nunca vira fato por repetição. Texto de outra IA, vendedor ou vizinho é pista, não resposta oficial.
3. **Medida em um lugar só.** Planta, 3D, canos, fios e simulação leem o mesmo arquivo. Mudou ali, mudou em tudo.
4. **Do barato para o caro:** maquete cinza, depois cor; imagem pequena, depois grande; uma planta aprovada, depois as instalações.
5. **Uma decisão da família por vez**, com recomendação e o que se perde em cada caminho.
6. **Conferir com número e com o olho.** O programa acha cano atravessando viga; só olhando a imagem se vê que a cama parece sofá.
7. **Simular gente, não só paredes.** É a família andando, tomando banho e cozinhando que mostra se a casa funciona.
8. **Dizer o que não foi feito.** Todo documento termina com limites e com quem resolve cada ponto.

## Etapas
| # | Etapa | Ler | Só passa adiante quando |
|---|---|---|---|
| 1 | Entrevista curta | [entrevista.md](references/entrevista.md) | tipo, lugar, medidas do lote e família estão anotados |
| 2 | Lugar e leis | [lugar-e-leis.md](references/lugar-e-leis.md) | zona, recuos e norte têm fonte, ou viraram pergunta enviada |
| 3 | Solo, chuva e drenagem | [solo-e-chuva.md](references/solo-e-chuva.md) | há destino para a água e a sondagem está na lista |
| 4 | Pré-modelo e 2 ou 3 propostas | seção abaixo | a família escolheu **uma** |
| 5 | Imagens e passeio | [realismo.md](references/realismo.md) | a maquete cinza foi aprovada |
| 6 | Estrutura, água, esgoto, elétrica, ar | [sistemas.md](references/sistemas.md) | nenhum cruzamento sem solução |
| 7 | Simulação do ano e das pessoas | [formato.md](references/formato.md) | teste passou, `SEM PASSAGEM []` e os achados foram explicados em linguagem simples |
| 8 | Conferência e pauta dos profissionais | [licoes.md](references/licoes.md) | cada pendência tem dono |

Projeto simples (garagem, edícula, pátio pequeno): etapas 1 a 4, uma ou duas imagens da etapa 5 e a conta da chuva. Não ofereça passeio 360 nem simulação de pessoas. Estacionamento de verdade tem roteiro próprio: [estacionamento.md](references/estacionamento.md).

Sem ninguém para responder ("invente tudo", "faça sozinho"): escolha, marque como **suposto** no `STATUS.md` e continue. Não pare para perguntar.

Enquanto a prefeitura e o condomínio não respondem, dá para fazer 1 a 5 e a simulação. **Não aprofunde estrutura e instalações** antes disso: é o que mais se perde se o recuo mudar.

## Começar por um pré-modelo
Antes de desenhar do zero, gere o modelo mais parecido, mostre à família e mude a partir dele:
```
python scripts/premodelo.py terrea casa.json --lat -16.7 --lon -49.3 --fuso -3 --frente 270
python scripts/premodelo.py sobrado casa.json --lat ... 
python scripts/premodelo.py estacionamento patio.json --largura 20 --fundo 30
```
Para a casa da pessoa, copie a função do tipo para `codigo/casa.py` no projeto dela e troque as medidas:
```python
import json, sys, types
sys.path.insert(0, r'PASTA_DA_SKILL/scripts')
from premodelo import Planta, muro, lado, comum, ar, pontos, CHUVA_EXEMPLO
def terrea(a): ...                      # copiada e alterada
o = terrea(types.SimpleNamespace(lat=-16.7, lon=-49.3, fuso=-3, frente=270))
json.dump(o, open('casa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
```
Ao mudar a planta, mantenha coerentes: `lug` (posição de cada lugar), `zo` (áreas, paredes e vidros de cada zona), `C(...)` (cômodos), `cameras` e `pontos` do passeio. A rotina de `comum()` usa estes lugares: `rua, quintal, sofa1, sofa2, mesa1, mesa2, mesa3, fogao, pia, cama1, cama2, cama3, vaso, chuveiro`. Segundo banheiro ou outra família: edite `o['rotinas']`.

Pátio e estacionamento: valem `planta.py`, `cad.py`, `cena.py`, `andar.py`, `choques.py` e `chuva.py` (com a chuva da cidade no JSON). `simular.py`, `pagina.py` e o 360 são só para casa. Lote com mais de 24 m de largura: comece por `exemplo/estacionamento-completo/`.

Os três modelos são inventados e estão prontos em `exemplo/`.

## Desenhar, imaginar e passear
Tudo sai do mesmo `casa.json`. Mudou uma parede em `casa.py`? Rode de novo o que já foi entregue.
```
PLANTA=python do ambiente com ezdxf e matplotlib
$PLANTA scripts/planta.py casa.json cad                          # planta.dxf (AutoCAD, LibreCAD, QCAD), PDF e PNG
PROJETO=casa.json SAIDA=cad freecadcmd scripts/cad.py            # casa.FCStd (FreeCAD) e casa.ifc (Revit, ArchiCAD)
python scripts/ativos.py ativos                                  # texturas e móveis CC0, uma vez
blender -b --factory-startup --python-exit-code 1 -P scripts/cena.py -- casa.json maquete.jpg frente --cinza
blender -b --factory-startup --python-exit-code 1 -P scripts/cena.py -- casa.json frente.jpg frente --hora 15.5 --ativos ativos
blender -b --factory-startup --python-exit-code 1 -P scripts/cena.py -- casa.json fotos360 360 --largura 4096 --amostras 32 --ativos ativos
python scripts/passeio.py casa.json fotos360 passeio-360         # página com o passeio
python scripts/teste_passeio.py passeio-360 capturas
python scripts/andar.py casa.json andar.html                     # andar por dentro, no computador ou no celular
python scripts/teste_andar.py andar.html capturas
python scripts/choques.py casa.json                              # canos e fios contra viga, porta, janela e outros tubos
```
Abra e olhe cada imagem antes de mostrar. Móvel novo: `p.modelo('nome_no_polyhaven', x, d, giro, larg=...)` e `ativos.py ativos m:nome`.

## Simular
```
python scripts/teste.py                                          # a skill está inteira?
python scripts/clima.py LAT LON clima.json                       # um ano típico, de hora em hora
python scripts/simular.py casa.json clima.json simulacao.json    # cerca de 1 min
python scripts/pagina.py casa.json simulacao.json dia-da-casa.html
python scripts/teste_pagina.py dia-da-casa.html capturas         # precisa de Playwright e Chrome
```
No Windows, use `python -X utf8`. Programas e instalação sem administrador: [programas.md](references/programas.md).

## Pasta do projeto
```
LEIA-ME.md  STATUS.md
docs/     REQUISITOS, LEIS, PERGUNTAS, ESTRUTURA, HIDRAULICA, ELETRICA, SIMULACAO, REVISAO
codigo/   casa.py (medidas), programas
cad/      planta.dxf, planta.pdf, casa.FCStd, casa.ifc
imagens/  imagens, passeio-360/, andar.html, dia-da-casa.html
```
`STATUS.md` guarda o que foi decidido, quem decidiu, a data e o próximo passo. `PERGUNTAS.md` é a lista única do que falta saber.

## Privacidade
- O projeto de uma família é **privado**: endereço, lote, matrícula, nomes, rotina, planta e a posição de câmeras e quadros não vão para repositório público, página pública nem busca na internet.
- Na busca use cidade, zona e nome do loteamento. O clima usa a coordenada arredondada em 0,1 grau.
- Antes de compartilhar a skill ou um exemplo, procure nomes, cidade, coordenadas e caminhos do computador nos arquivos.
- Só publique, envie mensagem ou mande arquivo a terceiros quando a pessoa pedir.
