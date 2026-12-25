# Solo, chuva e drenagem

## Solo
Nenhum programa adivinha o solo. Sem sondagem, fundação é **hipótese** e o custo pode mudar muito.
- **Sondagem SPT** (NBR 6484) antes do projeto de fundação. Fontes de divulgação citam no mínimo 2 furos para casa de até 200 m² de projeção e 3 entre 200 e 400 m²; elas divergem entre si, então o engenheiro confirma na NBR 8036.
- Peça no relatório: planta dos furos, camadas, N a cada metro, **nível da água** e data (na seca o nível engana).
- **Teste de infiltração** no lugar e na profundidade da grama ou do poço de infiltração. Sem ele, simule três solos: 5, 15 e 50 mm/h (ruim, médio, bom).
- Sinais de alerta: aterro, entulho, trinca nos vizinhos, solo que gruda e racha, água no buraco, barranco, árvore grande cortada há pouco, formigueiro.
- Movimento de terra: volume = área × altura média × empolamento (cerca de 1,2 a 1,4, conforme o solo). Quem recebe a terra? Precisa de licença?
- Arrimo: de quem é, quem calcula e por onde sai a água atrás dele.

## Chuva forte
O clima de hora em hora **suaviza temporal** e não serve para calha nem ralo. Use a **equação de chuva (IDF)** da cidade: SGB/CPRM (Atlas Pluviométrico), departamento de estradas do estado, universidade ou o programa Pluvio (UFV). Anote posto, período de dados e ano.
- Da equação, tire a altura em mm para 5, 10, 15, 20, 30, 45 e 60 min, em 10, 25 e 100 anos, e ponha em `chuva.alturas_mm`.
- `scripts/chuva.py` monta a tempestade com o pior trecho no meio e calcula a água na laje, no ralo e no quintal.

### O que testar
| Teste | Pergunta |
|---|---|
| Tudo limpo | O tubo dá conta? |
| Um ralo entupido | Ainda dá? Laje com um ralo só não passa neste teste |
| **Todos entupidos** | Quantos centímetros sobem? 1 cm = 10 kg/m². Passa do peso previsto na laje? |
| Com saída de emergência | Buraco na mureta, mais alto que o ralo e **à vista**: se pingar, alguém percebe. É o item mais barato e mais esquecido |
| Quintal sem dreno | A água chega à soleira? Compare com o desnível entre piso e grama |
| Quintal com canaleta | Quantos L/min precisa levar, e **para onde**? |

### Regras de bolso para o estudo
- Vazão (L/min) = chuva (mm/min) × área (m²). 100 mm/h em 60 m² = 100 L/min.
- Piso da casa pelo menos 10 a 15 cm acima do terreno; caimento **para fora** da casa.
- Varanda, sacada, garagem, corredor e poço de luz também recebem chuva: cada um precisa de ralo e caminho.
- Confira **cada trecho** do tubo, não só o último: juntar o quintal num trecho fino estoura antes da rua.
- Chuva e esgoto em tubos separados. Nada de despejar no vizinho.
- Água do quintal que sai mais baixa que a rua pede bomba, e bomba falha quando falta luz.
- Cidade pode exigir retenção (caixa que segura e solta devagar). Perguntar.
