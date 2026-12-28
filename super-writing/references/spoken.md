# Texto falado

Consultar quando o texto será ouvido: áudio, narração, roteiro ou podcast. Dispensar em texto feito só para leitura silenciosa em tela.

Módulos relacionados:
- Montagem de roteiro: `roteiro` (`super-writing-video`, fora da rota: +~5052 tokens est.)
- Entrega em dois arquivos (diretor e narração): `roteiro-entrega` (`super-writing-video`, fora da rota: +~3760 tokens est.)
- Página de leitura por blocos em tela: `narracao` (`super-writing-video`, fora da rota: +~3938 tokens est.)
- Gancho visual: `ganchos-formatos` (`super-writing-video`, fora da rota: +~3627 tokens est.)
- Calibração por amostra: [voice.md](voice.md) (se calibrar_com_amostra; senão +~1782 tokens est. fora da rota)

## Princípios de escrita para o ouvido

- Uma ideia por respiração: se a frase não cabe em um fôlego, divida. Se frases curtas demais em sequência virarem recortes soltos, devolva a ligação entre as ideias para o ouvinte não precisar adivinhar a relação.
- O ouvido não volta: repita o nome e o número que decidem o sentido, anuncie a virada só quando ela mudar o rumo e nunca leia lista longa em voz alta. Ligue uma fala à próxima pela ideia, não por bordão. Quem ouve uma única vez precisa saber quem fez o quê, quando e com qual consequência.
- Pausa como pontuação: fronteira é pacote, não silêncio isolado. Quem ouve usa alongamento, melodia, pausa e reinício para agrupar as palavras e decidir a sintaxe; pausa inserida sem melodia não desambigua e fronteira no lugar errado induz a leitura errada. Agrupe por ideia respirável, fronteira onde a sintaxe vira: subida deixa aberto, queda fecha, reinício mais alto abre tópico novo. Um acento principal por bloco, ênfase moderada no novo, na virada, na negação e no contraste ("não foi X, foi Y" ajuda a lembrar o contraste); ênfase em tudo apaga o mapa e soa locutor. Variação melódica média vence monotonia e montanha-russa. Proteja o meio: informação decisiva no anúncio ou no fechamento acentuado, não soterrada no meio de bloco longo, e recap depois de bloco denso.
- Velocidade pela densidade: não há palavras-por-minuto universal, e faixa de literatura em inglês ou espanhol não vira regra em português. Quanto mais informação nova por frase, mais devagar ou menos denso; tolerância de laboratório a fala rápida não é prazer nem memória. Clareza é articulação antes de lentidão: consoante final audível, nome e número por inteiro, última palavra sem engolir. Material novo ou complexo, ouvinte mais velho ou em segunda língua pedem fala mais devagar e pausa maior depois de número, nome e virada; trecho familiar pode andar. Acelerar a entrega para caber no tempo cobra compreensão e memória; corte texto antes de correr.
- Ritmo vivo, sem cota: o comprimento das frases segue a ideia. Olhe a margem direita do roteiro; se todas as frases terminam na mesma altura, o texto soará monótono. Alterne frases longas que constroem e curtas que aterrissam, sem fórmula fixa.
- Firmeza do tamanho da evidência: diga fatos sustentados como afirmação, sem "acho que", "talvez" ou "meio que" por mero hábito de fala, porque hesitação repetida faz o ouvinte duvidar do que já está provado. Preserve incertezas reais dizendo exatamente o que falta saber; confiança na entrega não transforma hipótese, opinião ou promessa em fato.
- Fale para uma pessoa: use "você" no singular e escreva como quem conversa com alguém à frente, não como anúncio para multidão. Tom de conversa não é gíria enxertada; a voz do autor manda ([voice.md](voice.md) (se calibrar_com_amostra; senão +~1782 tokens est. fora da rota)).
- Teste de escuta: leia em voz alta uma vez, em tom normal. Precisa funcionar na primeira audição, inclusive para quem perder uma ironia. Linha que pede piscadela, voz caricata ou pausa para riso volta para a escrita. Tropeço é reescrita, sempre. Se recebeu só texto, nunca afirme que ouviu o áudio.

## Normalização PT-BR para leitura e TTS

Número, moeda, data e sigla se escrevem como se falam; quem lê em voz alta ou sintetiza não deve adivinhar. Tabela fechada: forma fora dela se escreve por extenso do jeito que se fala e se testa no ouvido:

| Forma escrita | Como se fala e se escreve para a voz |
|---|---|
| 1.234 | mil duzentos e trinta e quatro (ponto de milhar não se lê) |
| 3,5 | três vírgula cinco; "três e meio" só quando o registro é coloquial e não há ambiguidade |
| R$ 1.234,56 | mil duzentos e trinta e quatro reais e cinquenta e seis centavos |
| R$ 1,00 / R$ 2,00 | um real / dois reais (singular e plural conferidos) |
| 12% | doze por cento |
| 12/03/2026 | doze de março de dois mil e vinte e seis |
| 19h30 | sete e meia da noite no registro coloquial; dezenove e trinta no formal, um só por texto |
| 1º, 2ª | primeiro, segunda (ordinal concorda com o substantivo) |
| 1/2, 3/4 | metade, três quartos; fração incomum, "três de quatro partes" |
| 10–15 | de dez a quinze (intervalo falado, não "dez traço quinze") |
| -5 °C | cinco graus negativos, ou cinco abaixo de zero |
| 5 km, 2 kg, 30 °C | cinco quilômetros, dois quilos, trinta graus |
| 2 milhões, 1 bilhão | dois milhões, um bilhão (concordância do milhão e do bilhão) |
| Sigla que se soletra (CPF, CNPJ) | escrever a leitura: "cê-pê-efe"; sigla que virou palavra (ONU) se lê como palavra |
| Telefone, código, placa | dígito a dígito, agrupado como a pessoa dita, com pausa entre grupos |

Ao entregar texto para voz sintetizada ou marcação de leitura, salve duas versões sincronizadas, na mesma revisão: a **marcada** (pausas, pronúncia, ênfase e, se o destino pedir, marcação do sintetizador) e a **limpa** (só a fala normalizada, sem marcação nenhuma). A limpa é a que se confere no ouvido e a que qualquer pessoa lê sem tropeçar; as duas nunca divergem em conteúdo: mudou uma, muda a outra e a revisão sobe junta.

## Imagem e áudio

Quando há imagem disponível, ela conta parte da história e a fala aponta onde olhar, dando tempo de ver sem descrever o que já se vê (gancho visual em `ganchos-formatos` (`super-writing-video`, fora da rota: +~3627 tokens est.); quadros ao longo do vídeo em `roteiro` (`super-writing-video`, fora da rota: +~5052 tokens est.)).

Quando houver só áudio (ou versão acessível para quem não vê a tela), a fala precisa identificar pessoa, gesto e o que mudou sem depender de "aqui" ou "isso". História atrasa quando a pessoa precisa de resposta para decidir: horário, preço e condição antes da cena, sempre.
