# Estacionamento e pátio

## Perguntar à prefeitura
Uso permitido na zona, medida mínima de vaga e de corredor, recuo e área permeável, largura e posição do rebaixo de guia, entrada e saída na mesma rua, licença de trânsito, quanto de chuva pode soltar na galeria. Vagas para pessoa com deficiência e idoso têm reserva em lei federal e podem ter regra local: confirme o percentual e a medida na norma vigente (NBR 9050 e resoluções do Contran).

## Desenhar
1. **Comece pelo corredor, não pela vaga.** Vaga de 2,50 x 5,00 m a 90 graus com corredor de 6,00 m é ponto de partida, não regra.
2. Duas fileiras e um corredor pedem cerca de 16 m de largura. Quatro fileiras e dois corredores, cerca de 34 m com jardim e caminho de pedestre.
3. Mão única em volta evita dois carros frente a frente.
4. Vagas reservadas junto da saída a pé. O pedestre tem caminho próprio e faixa onde cruza o corredor.
5. Deixe espaço para dois carros esperarem **dentro** do lote, antes da cancela.
6. Árvore e bloco vazado reduzem calor e água. Quanto o bloco vale como permeável, a prefeitura diz.

## Conferir
| Pergunta | Programa |
|---|---|
| O carro entra e sai de cada vaga com o pátio lotado? | `manobra.py` (carro com raio de giro, para a frente e de ré) |
| Entra da rua, dá a volta e sai sem ré? A fila chega à calçada? | `acesso.py` |
| Quanta água, que canaleta, que caixa? | `chuva.py`, `drenagem.py` |
| Eletroduto bate em canaleta ou em base de poste? | `scripts/choques.py` |
| Quanto material? | `materiais.py` |

## Exemplo completo
`exemplo/estacionamento-completo/` tem um pátio inventado de 36 x 50 m: 48 vagas, guarita, cancelas, motos, luz, jardim de chuva e caixa de retenção. Copie a pasta para o projeto, mude as medidas em `patio.py` e aponte a variável `SKILL` para a pasta da skill. Rode dentro da pasta do projeto:
```
python codigo/patio.py patio.json
python codigo/planta_patio.py patio.json cad                    # Python com ezdxf
python codigo/acesso.py patio.json                              # pip install shapely numpy
python codigo/manobra.py patio.json manobra.json                # alguns minutos
python codigo/drenagem.py patio.json
python codigo/materiais.py patio.json MATERIAIS.csv
blender -b --factory-startup --python-exit-code 1 -P codigo/cena_patio.py -- patio.json rua.jpg frente --ativos ativos
python SKILL/scripts/andar.py patio.json andar.html
```
Várias posições (guarita, pontos de `acesso.py`, caixa em `drenagem.py`, vizinhos em `cena_patio.py`) são daquele lote. Ao mudar o tamanho, revise todas.

As imagens usam os itens padrão de `ativos.py` e mais `m:shrub_03`.

`NÃO` no resultado de `manobra.py` quer dizer que a busca em uma etapa não achou caminho. No exemplo, isso acontece nas vagas 40 e 41 (canto do fundo), ao sair depois de entrar de frente; uma conta à parte, em duas etapas, achou a saída. Trate como vaga ruim e confira.

## Não está feito
Nível de luz, carga elétrica, espessura do piso, bombeiros e projeto acessível: são do engenheiro e do arquiteto. A lista de materiais é estimativa para conversa.
