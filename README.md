![Projeto de casa: skill para o Claude Code, com sala em 3D, planta, vista aérea e a casa no celular](imagens/capa.jpg)

# Projeto de casa

Skill para o [Claude Code](https://claude.com/claude-code) que ajuda uma família a **entender a casa antes de pagar projeto e obra**, no Brasil. Você conta o lote e a família; ela pergunta o que falta, desenha, mostra e simula.

> **É estudo.** Não substitui arquiteto nem engenheiro e não serve para executar obra.

**Autor:** [romariormr](https://github.com/romariormr) · **Licença:** [MIT](LICENSE) · **Idioma:** português do Brasil

## O que você recebe

| | Entrega | Para quem |
|---|---|---|
| 📋 | Perguntas certas para a prefeitura, o condomínio e a distribuidora de energia | Família |
| 📐 | Planta com medidas em **DXF** (abre no AutoCAD), PDF e PNG | Arquiteto |
| 🧱 | Modelo 3D em **IFC** (abre no Revit e no ArchiCAD) e FreeCAD | Arquiteto e engenheiro |
| 🖼️ | Imagens no **Blender**, com o sol na posição certa do lugar, do dia e da hora | Família |
| 👀 | **Passeio 360** e casa para **andar por dentro**, no computador ou no celular | Família |
| 🚿 | Conferência de canos e fios contra viga, porta, janela e outros canos | Instaladores |
| 📊 | **Um ano simulado:** gente andando, calor, água, energia com placas e bateria, chuva forte | Todos |
| 🅿️ | Projeto simples também: estacionamento, garagem, edícula | |

Nenhum programa pago é necessário.

## Como fica

| Sala, no Blender | Vista aérea, sem o telhado |
|---|---|
| ![Sala com escada de madeira, mesa e sofá](imagens/sala.jpg) | ![Casa térrea de exemplo vista de cima](imagens/aerea.jpg) |

| Planta para o arquiteto | Andar pela casa, no celular |
|---|---|
| <img src="imagens/planta.png" alt="Planta da casa térrea com medidas" width="420"> | <img src="imagens/celular.jpg" alt="Casa em 3D no celular, com o círculo para andar" width="260"> |

**Um dia na casa:** quem está onde, a temperatura de cada cômodo, a água e a energia, de 5 em 5 minutos.

![Página com a planta, as pessoas e os gráficos do dia](imagens/dia-da-casa.png)

Todas as casas daqui são inventadas.

## Instalar

```bash
git clone https://github.com/romariormr/projeto-de-casa ~/.claude/skills/projeto-de-casa
```

No PowerShell, o destino é `"$HOME\.claude\skills\projeto-de-casa"`. Abra uma sessão nova do Claude Code e peça com as suas palavras:

- *"Tenho um lote de 10 x 25 e quero estudar uma casa térrea de 3 quartos."*
- *"O que preciso perguntar na prefeitura antes de comprar este lote?"*
- *"Quero um estacionamento num terreno de 20 x 40."*

## Do que ela precisa

| Para | Programa |
|---|---|
| Simular e fazer a casa para andar | Só **Python 3.11** ou mais novo |
| Planta em DXF e PDF | `pip install ezdxf matplotlib` |
| Imagens e 360 | **Blender** 4.5 ou mais novo (testado no 5.3) |
| IFC | **FreeCAD** |
| Testar as páginas | `pip install playwright` e o Chrome |

Tudo funciona em versão portátil, sem senha de administrador: veja [programas.md](references/programas.md). Uma placa de vídeo de 4 GB basta.

## Experimentar sem o Claude

```bash
python scripts/teste.py
python scripts/simular.py exemplo/sobrado.json exemplo/clima-exemplo.json simulacao.json
python scripts/pagina.py exemplo/sobrado.json simulacao.json dia-da-casa.html
python scripts/andar.py exemplo/sobrado.json andar.html
```

No Windows, use `python -X utf8`. Os dois arquivos `.html` abrem com dois cliques, sem internet.

## Como ela trabalha

1. **Primeiro o que pode derrubar o projeto:** zona, recuos, solo, esgoto e norte vêm antes de cor e móvel.
2. **Toda informação tem um estado:** confirmada, suposta ou pendente. Suposição não vira fato.
3. **Medida em um lugar só:** planta, 3D, canos e simulação leem o mesmo arquivo.
4. **Do barato para o caro:** maquete cinza, depois cor, depois instalações.
5. **Confere com número e com o olho,** e diz o que não foi feito.

## Testada às cegas

Antes de publicar, dois projetos inventados foram feitos do começo ao fim por agentes que só tinham a skill e o pedido. O que falhou foi corrigido, e as entregas abaixo foram refeitas com a versão corrigida.

**Casa térrea, 3 quartos, lote de 12 x 25 m**

| Sala | Frente |
|---|---|
| ![Sala e cozinha integradas da casa de teste](imagens/teste-casa-sala.jpg) | ![Frente da casa de teste, com dois carros cobertos](imagens/teste-casa-frente.jpg) |

Planta, IFC, passeio 360 com 13 pontos, casa para andar, um ano simulado e canos sem choque.

**Estacionamento, 48 vagas, terreno de 36 x 50 m**

| Vista aérea | Rua | Planta |
|---|---|---|
| ![Estacionamento visto de cima, com carros, árvores e guarita](imagens/teste-patio-aerea.jpg) | ![Entrada do estacionamento, com cancela e guarita](imagens/teste-patio-rua.jpg) | ![Planta com vagas numeradas](imagens/teste-patio-planta.png) |

Aqui a skill sozinha **não bastou**: o agente precisou escrever programas próprios para as vagas, os carros, a manobra e a drenagem. Eles agora fazem parte dela, em [`exemplo/estacionamento-completo`](exemplo/estacionamento-completo). Com o pátio cheio, um carro de 4,75 m entra de ré nas 48 vagas.

O que os testes **não** cobriram: abrir o DXF no AutoCAD, abrir o IFC no Revit e usar um celular de verdade (foi simulado).

## Limites

- As imagens dependem dos móveis escolhidos. O pré-modelo é simples de propósito.
- O passeio 360 é a parte lenta: 13 fotos levaram 24 minutos numa placa de 4 GB.
- Lei e norma mudam e variam por cidade. Sem fonte e data, a regra fica como pendência.
- Temperatura e energia são estimativas. O clima vem de reanálise, que suaviza temporais.
- Fundação, viga e ferro não são calculados: isso é do engenheiro.

## Privacidade

**Não envie a este repositório** o projeto de uma família. Endereço, matrícula, planta, rotina e posição de câmeras são privados. Para o clima, só a coordenada arredondada em 0,1 grau sai do computador.

## Créditos

- Clima: [Open-Meteo](https://open-meteo.com) (CC BY 4.0), com dados ERA5 do Copernicus Climate Change Service. O exemplo foi reduzido a um ano típico.
- Texturas e móveis: [Poly Haven](https://polyhaven.com) (CC0), baixados da origem e não incluídos aqui.
- 3D no navegador: [three.js](https://threejs.org) (MIT), dentro de `scripts/andar/andar.min.js`.
