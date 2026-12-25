# Estrutura, água, esgoto, elétrica e ar
Ordem: **estrutura → esgoto → chuva → água → ar (dreno) → elétrica.** O que é grosso e precisa de caimento escolhe primeiro; fio desvia.

## Estrutura (só estudo)
Pilares alinhados nos dois andares, vigas sob paredes, vão e balanço razoáveis, peso de caixa d'água, boiler, placas e **água da chuva parada** na laje. Entregue ao engenheiro: planta, cargas, furos previstos e perguntas. O peso de uso da laje (gente, manutenção) **não** é reserva para água parada: peça as duas cargas. Não dimensione ferro.

## Esgoto e água
- Banheiros empilhados e colunas em canto ou armário. Desenhe o esgoto **antes de fechar a altura do forro**: caimento e viga decidem o rebaixo.
- Ventilação até a cobertura, caixa de gordura acessível e longe da mesa, caixas de inspeção.
- Caixa d'água: dias sem rua = litros ÷ consumo do dia. Prever extravasor, limpeza e como tirar a caixa velha.
- Pressão: a caixa em cima do chuveiro do último andar quase nunca basta; prever bomba, e ela nos circuitos essenciais.
- **Água quente:** some os banhos seguidos no pior horário, meça os metros entre boiler e chuveiro (água fria que se joga fora) e veja quanto sobra **quando falta luz**.
- Lava-louças, filtro, geladeira com água, chuveirão e torneira do quintal são esquecidos com frequência.

## Elétrica: rede da rua, placas e bateria juntas
Decida o nome certo com a família:
| Sistema | Na falta de luz |
|---|---|
| Ligado à rede, sem bateria | **Desliga**, mesmo com sol |
| **Híbrido:** rede + placas + bateria | Mantém só o quadro de essenciais |
| Isolado (off-grid) | Não tem rede; bateria muito maior e mais cara |

Roteiro:
1. Liste os aparelhos com potência e horário. Some por circuito, por fase e no **pico** (o que liga junto).
2. Separe os **essenciais** em quadro próprio: geladeira, internet, luz, bomba, portão, um ar. Fogão, forno, chuveiro e boiler ficam fora, a menos que a família pague por isso.
3. Quadro geral embaixo e quadro em cima: menos fio, manutenção mais simples. Mais um na cobertura para placas. Deixe espaço livre, longe de água e à mão.
4. Desenhe o caminho de cada fio, conte furos em viga e confira cruzamento com cano.
5. Placas: área livre, sombra de caixa e mureta, inclinação, passagem para limpar, vento. Proteção e desligamento rápido com o instalador.
6. **Bateria:** simule a falta de luz começando em horas diferentes. À meia-noite é o pior caso, porque o uso do começo da noite já gastou a carga. Teste a **reserva mínima** guardada para a falta de luz e também gastando 25 % e 50 % a mais que o previsto.
7. Tomada para carro: fio e espaço no quadro já na obra, mesmo sem carro elétrico.

## Ar e vento
Ponto elétrico, dreno com caimento, tubo e lugar da condensadora com ar livre e acesso. Sala integrada à cozinha gasta mais. Janela só ajuda se o ar tem por onde sair. Sombra do lado de **fora** do vidro vale mais que cortina.

## Conferência automática
Guarde cada tubo e fio como linha com diâmetro, em `projeto['tubos']`, e rode `scripts/choques.py`. O programa testa cada trecho contra pilar, viga, porta, janela e os outros tubos; degrau, forro e móvel você confere olhando. Tubo e viga **não** aparecem no DXF, no IFC nem na imagem: leve a lista ao profissional. Escreva a exceção permitida (furo em viga: quantos, onde, tamanho) e leve ao engenheiro.
