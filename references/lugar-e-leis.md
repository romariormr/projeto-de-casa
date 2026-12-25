# Lugar e leis
Meta: saber o que pode **antes** de desenhar, para não refazer projeto nem levar multa ou embargo.

## Como pesquisar
1. **Fonte oficial primeiro:** site da prefeitura (plano diretor, uso e ocupação do solo, código de obras), câmara municipal, diário oficial. Páginas como LeisMunicipais ajudam a achar, mas confira se há lei mais nova que altera.
2. Guarde: número da lei, artigo ou anexo, link e **data em que leu**. Abra a tabela como imagem: texto copiado de PDF troca coluna.
3. Leia as notas de rodapé e os asteriscos. É ali que mora a exceção.
4. **Achar a zona é o passo mais importante.** O nome do bairro não basta; peça o trecho do mapa oficial.
5. Regra que não achou por escrito vira pergunta. Site fora do ar ou com certificado errado: não contorne, pergunte.
6. Loteamento pode ter regra própria aprovada. Vale a **mais restritiva** entre prefeitura e condomínio.

## Dados do lugar
| Dado | Onde |
|---|---|
| Norte | Planta do loteamento e satélite, os dois. **Confirme com a família:** "de tarde o sol bate na frente?" |
| Sol, vento, temperatura | `scripts/clima.py` (Open-Meteo, reanálise ERA5) |
| Chuva forte | Equação de chuva da cidade; ver [solo-e-chuva.md](solo-e-chuva.md) |
| Distância do mar | Mapa. Perto do mar muda ferragem, ar-condicionado, placa e esquadria |
| Enchente, encosta, rio, mangue | Prefeitura, Defesa Civil, SGB/CPRM, órgão ambiental |
| Linha de transmissão, rodovia, ferrovia, aeroporto | Mapa e matrícula: podem ter faixa onde não se constrói |

## Regras nacionais que costumam pegar (confira a versão em vigor)
- **Código Civil, arts. 1.299 a 1.313:** janela, terraço ou varanda a menos de 1,50 m da divisa não pode; a exceção de 0,75 m vale para janela perpendicular ou que não olha para a divisa. Água do telhado não pode cair no vizinho. A prefeitura pode exigir mais.
- **Lei 6.766/1979** (loteamentos) e **Lei 12.651/2012** (beira de rio, nascente, encosta, mangue).
- **Lei 14.300/2022** e regras da ANEEL: conexão de placas solares.
- **Receita Federal, CNO:** inscrever a obra em até 30 dias do início; no fim, a aferição (SERO) para a certidão.
- **Normas ABNT mais usadas:** 5410 (elétrica), 16690 (placas), 5626 (água fria e quente, de 2020, que substituiu também a 7198), 8160 (esgoto), 10844 (chuva), 6118 (concreto), 6122 (fundações), 6484 e 8036 (sondagem), 15575 (desempenho), 9050 (acessibilidade), 16280 (reforma). São pagas: não finja ter lido; diga "conferir na norma".

## Roteiro para a prefeitura
Peça **por escrito** (e-mail ou protocolo), com o número da lei e do artigo. Leve matrícula e planta do lote. Muitas cidades emitem um documento com isso: consulta prévia, certidão de uso do solo ou diretrizes.

**Antes de desenhar**
1. Em que **zona** está o lote? Podem mandar o trecho do mapa oficial?
2. Quais são os recuos de frente, lados e fundos, **por andar**? O recuo lateral muda com a altura ou com janela?
3. Pode **encostar na divisa**? Em quantos lados, até que altura e que comprimento? Com janela, com varanda?
4. Taxa de ocupação, coeficiente, altura máxima, número de andares e **área permeável** mínima?
5. O que conta como permeável: brita, bloco vazado, grama sob placa?
6. Sacada, beiral, marquise, jardineira, escada, piscina, casa de máquinas e garagem coberta **entram** no recuo e na área?
7. A rua é local, coletora ou arterial? Há previsão de alargamento? É de esquina: tem dois recuos de frente?
8. O loteamento está aprovado e recebido? Tem regra própria?
9. Há restrição ambiental, de patrimônio, de aeroporto ou de faixa de servidão?

**Para aprovar e construir**

10. Que documentos pedem para o **alvará**, quanto custa, quanto demora e por quanto tempo vale?
11. Precisa de projeto de esgoto, de chuva (retenção), de bombeiros ou de calçada acessível?
12. Rebaixo de guia: largura máxima, distância da esquina, da árvore e do poste?
13. Posso cortar árvore? Pedir a quem?
14. Regras de tapume, caçamba, entulho, horário e ruído?
15. Existe rede de esgoto na rua? Se não, que fossa aceitam e a que distância de poço e divisa?
16. A água da chuva vai para sarjeta ou galeria? Pode ligar no esgoto? (Em regra, não.)
17. Se eu mudar o projeto durante a obra, como regularizo? Quais as multas mais comuns?
18. O que pedem para o **habite-se**? E o ISS da obra?

## Se for condomínio ou loteamento fechado
1. **Regulamento de obras** completo, convenção e ata que o alterou. Qual a versão em vigor?
2. Recuos, altura, ocupação e divisa: iguais ou mais duros que os da prefeitura?
3. Quem aprova, taxa, prazo e **ordem:** primeiro condomínio ou prefeitura?
4. Fachada: cor, telhado aparente, muro na frente, material proibido, prazo para plantar?
5. Placas, caixa d'água, antena, condensadora, varal e escada de telhado podem ficar à vista?
6. De que lado, em que profundidade e bitola passam **esgoto, água e chuva**? Já estão prontos?
7. Pressão da água e frequência de falta?
8. Energia: aérea ou enterrada, monofásica ou trifásica, **limite de carga** por casa? Tomada para carro?
9. Existe **sondagem** do loteamento? O lote foi aterrado, com que controle? Muro de arrimo é de quem?
10. Horário de obra, dias proibidos, cadastro de operário, caução, multa, banheiro de obra, uso do lote vizinho?
11. Prazo para começar e terminar? Taxa sobe com o lote vazio?
12. Data de entrega da infraestrutura e o que acontece se atrasar?

## Se for casa solta, no bairro
Não há regulamento privado, mas há mais coisas para olhar. Vá ao local em **três momentos:** dia de semana à noite, fim de semana e **durante ou logo depois de chuva forte**.
1. A rua alaga? Até onde sobe? A água do vizinho de cima passa pelo lote? Pergunte a dois moradores.
2. Matrícula atualizada no cartório, IPTU, dívida, inventário, restrição de construção. A medida real confere com a matrícula? Contrate levantamento se houver dúvida.
3. Muro e parede do vizinho estão dentro do lote? A parede dele é de divisa? Combine por escrito antes de escavar junto e **fotografe as casas vizinhas** antes da obra (vistoria cautelar).
4. Barulho, cheiro, comércio, terreno baldio, iluminação, segurança do material na obra.
5. Calçada: largura, árvore, poste, ponto de ônibus, boca de lobo e rampa.
6. Existe esgoto de verdade na rua ou só na placa? Água todo dia? Coleta de lixo?
7. Área rural ou de posse: zona, módulo mínimo, cadastro (INCRA, CAR), acesso e licença mudam tudo. Consulte advogado antes de comprar ou construir.

## Distribuidora de energia e companhia de água
- Carga total e número de fases disponíveis; onde fica o medidor; modelo do poste ou da caixa; prazo e custo se a rede precisar de reforço.
- Placas: potência permitida, formulário, prazo da vistoria e da troca do medidor, regra para **bateria** e inversor híbrido.
- Ligação provisória de obra. Hidrômetro: posição, bitola, pressão mínima e máxima.

## Mensagem pronta
> Olá. Tenho o lote [quadra e lote] no [loteamento], em [cidade], e estou no estudo de uma casa de [n] andares. Antes de contratar o projeto, preciso confirmar **por escrito**: 1) a zona do lote, com o trecho do mapa; 2) os recuos de frente, lados e fundos em cada andar, e se é permitido encostar na divisa; 3) ocupação, altura e área permeável. Podem indicar a lei e o artigo? Obrigado.

Mande curta. As outras perguntas vão depois, com quem respondeu. Anote na tabela de `PERGUNTAS.md`: pergunta, resposta, quem, data e documento.
